import json
import logging
import os
import tempfile
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Iterable, Optional

import requests
from botocore.exceptions import BotoCoreError, ClientError
from ckan import model
from ckan.plugins import toolkit
from ckanext.digitraffic_core.orm_model.vaco_entry import VacoEntry
from ckanext.digitraffic_core.vaco.client import VacoApiError, VacoClient
from ckanext.digitraffic_core.vaco.converted_files import ConvertedFiles, checksum
from ckanext.digitraffic_core.vaco.converted_resources import (
    converted_file_key,
    converted_resource_url,
    dataset_errors,
    file_url,
    is_still_converted_by,
    lock_dataset,
    log_fields,
    upsert_converted_resource,
)
from ckanext.digitraffic_core.vaco.submit import CONVERSION_RULES, VALIDATION_RULES
from sqlalchemy import text

log = logging.getLogger(__name__)

MAX_AGE = timedelta(days=7)
UNFINISHED_STATUSES = {"received", "processing"}


@dataclass(frozen=True)
class PollResult:
    finished: int
    unfinished: int
    failed: int


@dataclass(frozen=True)
class PollOutcome:
    """What one poll learned about a validation request."""

    status: Optional[str] = None
    validation_rule: Optional[str] = None
    validation_status: Optional[str] = None
    conversion_rule: Optional[str] = None
    conversion_status: Optional[str] = None
    # Address of the converted file, when VACO made one
    conversion_result_href: Optional[str] = None
    complete: bool = False
    etag: Optional[str] = None
    # Set when VACO could not be asked; the request is asked again on the next run
    error: Optional[str] = None


@dataclass(frozen=True)
class PublishedConversion:
    """The result of storing a converted file and adding it to the dataset as a distribution."""

    checksum: Optional[str] = None
    resource_id: Optional[str] = None
    # Set when the file could not be downloaded, stored or added; the request is asked again on
    # the next run
    error: Optional[str] = None


def poll_all(
    client: VacoClient, converted_files: Optional[ConvertedFiles]
) -> PollResult:
    """Ask VACO for the state of every unfinished validation request sent in the last 7 days.
    When `converted_files` is given, store the files of finished conversions and add them to
    their datasets."""
    entries = (
        model.Session.query(VacoEntry)
        .filter(
            VacoEntry.complete.is_(False),
            VacoEntry.entry_public_id.isnot(None),
            VacoEntry.submitted_at >= datetime.now(timezone.utc) - MAX_AGE,
        )
        .order_by(VacoEntry.submitted_at)
        .all()
    )
    log.info("Polling %d unfinished VACO entries sent in the last 7 days", len(entries))
    finished = unfinished = failed = 0
    for entry in entries:
        outcome = _poll(client, entry)
        published = None
        if (
            converted_files is not None
            and outcome.complete
            and outcome.conversion_result_href
        ):
            published = _publish_conversion(client, converted_files, entry, outcome)
        _save(entry, outcome, published)
        model.Session.commit()
        if outcome.error is not None or (published and published.error is not None):
            failed += 1
        elif outcome.complete:
            finished += 1
        else:
            unfinished += 1
    return PollResult(finished, unfinished, failed)


def _poll(client: VacoClient, entry: VacoEntry) -> PollOutcome:
    resource_name = _english_name(entry.resource_id)
    log.debug(
        "Polling VACO entry %s of resource %s (%s)",
        entry.entry_public_id,
        entry.resource_id,
        resource_name,
    )
    try:
        response = client.queue_fetch(entry.entry_public_id)
    except (requests.RequestException, VacoApiError) as e:
        log.exception("Polling VACO entry %s failed", entry.entry_public_id)
        return PollOutcome(error=str(e))

    outcome = _outcome_from(response.get("data") or {}, response.get("links") or {})
    log.debug(
        "VACO entry %s of resource %s (%s): validation %s status: %s, conversion %s status: %s",
        entry.entry_public_id,
        entry.resource_id,
        resource_name,
        outcome.validation_rule,
        outcome.validation_status,
        outcome.conversion_rule,
        outcome.conversion_status,
    )
    return outcome


def _outcome_from(vaco_entry: dict[str, Any], links: dict[str, Any]) -> PollOutcome:
    """Reads the state of the validation and the conversion from VACO's entry."""
    tasks = {
        task.get("name"): task.get("status") for task in vaco_entry.get("tasks") or []
    }
    status = vaco_entry.get("status")
    # VACO changes the entry's status from "received" or "processing" only after both the
    # validation and the conversion have finished
    complete = status not in UNFINISHED_STATUSES
    validation_rule = _first_rule(VALIDATION_RULES.values(), tasks)
    conversion_rule = _first_rule(CONVERSION_RULES.values(), tasks)
    return PollOutcome(
        status=status,
        validation_rule=validation_rule,
        validation_status=tasks.get(validation_rule),
        conversion_rule=conversion_rule,
        conversion_status=tasks.get(conversion_rule),
        conversion_result_href=(
            ((links.get(conversion_rule) or {}).get("result") or {}).get("href")
            if conversion_rule
            else None
        ),
        complete=complete,
        # VACO sets the feed's ETag only after downloading it
        etag=vaco_entry.get("etag") if complete else None,
    )


def _publish_conversion(
    client: VacoClient,
    converted_files: ConvertedFiles,
    entry: VacoEntry,
    outcome: PollOutcome,
) -> PublishedConversion:
    try:
        source = model.Resource.get(entry.resource_id)
        if (
            source is None
            or source.state != "active"
            or source.package.state != "active"
            or source.package.private
        ):
            _log_not_public(entry)
            return PublishedConversion()
        if not is_still_converted_by(entry.resource_id, outcome.conversion_rule):
            _log_format_changed(entry)
            return PublishedConversion()
        if _newer_conversion_published(entry):
            log.info(
                "Resource converted from resource %s: not added, VACO entry %s finished after "
                "a later request whose conversion is already published",
                entry.resource_id,
                entry.entry_public_id,
                extra=log_fields("not_added", entry.resource_id, entry.package_id),
            )
            return PublishedConversion()
        errors = dataset_errors(entry.resource_id)
        if errors:
            log.warning(
                "Resource converted from resource %s: not added, its dataset does not pass "
                "validation: %s",
                entry.resource_id,
                errors,
                extra=log_fields("not_added", entry.resource_id, entry.package_id),
            )
            return PublishedConversion()
        # dataset_errors reads the dataset with for_update, which locks its row. Nothing has been
        # written yet, so end the transaction: a dataset save need not wait for the download.
        model.Session.rollback()
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "result.zip")
            client.download_result(outcome.conversion_result_href, path)
            file_checksum = checksum(path)
            # The dataset may have been made private, or the resource's format changed, during
            # the download. From here until the distribution is saved, a save that changes the
            # dataset waits for this lock.
            if not _lock_and_check_public(source.package_id, entry.resource_id):
                _log_not_public(entry)
                return PublishedConversion()
            if not is_still_converted_by(entry.resource_id, outcome.conversion_rule):
                _log_format_changed(entry)
                return PublishedConversion()
            current_url = converted_resource_url(entry.resource_id)
            file_changed = file_checksum != _previous_checksum(entry)
            # An unchanged file keeps its address, so harvesters don't see the dataset as changed
            if file_changed or current_url is None:
                stored = converted_files.store(
                    converted_file_key(entry.resource_id, outcome.conversion_rule),
                    path,
                )
                current_url = file_url(stored.key)
            else:
                log.debug(
                    "Converted file of resource %s from VACO entry %s has not changed, not "
                    "stored; the conversion keeps the address %s",
                    entry.resource_id,
                    entry.entry_public_id,
                    current_url,
                )
        resource_id = upsert_converted_resource(
            entry.resource_id,
            outcome.conversion_rule,
            current_url,
            file_changed=file_changed,
        )
    except (
        requests.RequestException,
        VacoApiError,
        BotoCoreError,
        ClientError,
        OSError,
        toolkit.ValidationError,
        toolkit.ObjectNotFound,
    ) as e:
        log.exception(
            "Resource converted from resource %s: failed, VACO entry %s is tried again on "
            "the next run",
            entry.resource_id,
            entry.entry_public_id,
            extra=log_fields("failed", entry.resource_id, entry.package_id),
        )
        return PublishedConversion(error=str(e))
    return PublishedConversion(checksum=file_checksum, resource_id=resource_id)


def _lock_and_check_public(dataset_id: str, resource_id: str) -> bool:
    """Locks the dataset (see lock_dataset) and tells whether the resource and its dataset are
    still active and the dataset public, as committed by now."""
    dataset = lock_dataset(dataset_id)
    resource_state = model.Session.execute(
        text("SELECT state FROM resource WHERE id = :id"), {"id": resource_id}
    ).scalar()
    return dataset == ("active", False) and resource_state == "active"


def _log_not_public(entry: VacoEntry) -> None:
    # The bucket is served publicly, so no file is stored for a dataset that is private, deleted
    # or a draft
    log.info(
        "Resource converted from resource %s: not added, the resource is not active or its "
        "dataset is not active and public",
        entry.resource_id,
        extra=log_fields("not_added", entry.resource_id, entry.package_id),
    )


def _log_format_changed(entry: VacoEntry) -> None:
    log.info(
        "Resource converted from resource %s: not added, the resource's format has changed "
        "since it was sent to VACO",
        entry.resource_id,
        extra=log_fields("not_added", entry.resource_id, entry.package_id),
    )


def _newer_conversion_published(entry: VacoEntry) -> bool:
    """Whether a request sent after this one for the same resource has already published its
    conversion. This request's file is then older than the one served, and must not replace it.
    """
    return (
        model.Session.query(VacoEntry.id)
        .filter(
            VacoEntry.resource_id == entry.resource_id,
            VacoEntry.submitted_at > entry.submitted_at,
            VacoEntry.converted_file_checksum.isnot(None),
        )
        .first()
        is not None
    )


def _previous_checksum(entry: VacoEntry) -> Optional[str]:
    """The checksum of the converted file stored for the resource before this request."""
    return (
        model.Session.query(VacoEntry.converted_file_checksum)
        .filter(
            VacoEntry.resource_id == entry.resource_id,
            VacoEntry.id != entry.id,
            VacoEntry.converted_file_checksum.isnot(None),
        )
        .order_by(VacoEntry.submitted_at.desc())
        .limit(1)
        .scalar()
    )


def _save(
    entry: VacoEntry, outcome: PollOutcome, published: Optional[PublishedConversion]
) -> None:
    # On either error, the last known state is kept, so the next run asks again
    if outcome.error is not None:
        entry.error = outcome.error
        return
    if published is not None and published.error is not None:
        entry.error = published.error
        return
    entry.polled_at = datetime.now(timezone.utc)
    entry.error = None
    entry.status = outcome.status
    entry.validation_status = outcome.validation_status
    entry.conversion_status = outcome.conversion_status
    entry.complete = outcome.complete
    if outcome.complete:
        entry.etag = outcome.etag
    if published is not None:
        entry.converted_file_checksum = published.checksum
        entry.converted_resource_id = published.resource_id


def _english_name(resource_id: str) -> str:
    resource = model.Resource.get(resource_id)
    names = resource.extras.get("name_translated") if resource else None
    if isinstance(names, str):
        names = json.loads(names)
    return (names or {}).get("en") or "no English name"


def _first_rule(rules: Iterable[str], tasks: dict[str, Any]) -> Optional[str]:
    return next((rule for rule in rules if rule in tasks), None)
