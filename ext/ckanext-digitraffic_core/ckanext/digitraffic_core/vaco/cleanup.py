import logging
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from ckan import model
from ckan.plugins import toolkit
from ckanext.digitraffic_core.orm_model.vaco_entry import VacoEntry
from ckanext.digitraffic_core.vaco.converted_files import (
    ConvertedFiles,
    FileInBucket,
    ResourceInDataset,
    read_file_key,
)
from ckanext.digitraffic_core.vaco.converted_resources import (
    dataset_errors_by_id,
    file_url,
    log_fields,
)

log = logging.getLogger(__name__)

MAX_AGE = timedelta(days=7)


@dataclass(frozen=True)
class CleanupResult:
    entries_deleted: int
    files_deleted: int
    files_kept: int


def cleanup_all(
    converted_files: Optional[ConvertedFiles], now: Optional[datetime] = None
) -> CleanupResult:
    """Deletes the VACO entries and the converted files in the bucket that are no longer needed.

    Both are kept for 7 days. After that, an entry is deleted unless the catalog still reads it,
    and a file is deleted unless a conversion's address points to it. A file is also deleted at
    once when the resource it was converted from has been deleted, or its dataset is private:
    the bucket is served publicly. Converted resources left in private datasets are deleted
    first, so their addresses no longer point to the files. Files are left alone when
    `converted_files` is not given.
    """
    oldest_kept = (now or datetime.now(timezone.utc)) - MAX_AGE
    entries_deleted = _delete_old_entries(_active_resources(), oldest_kept)
    if converted_files is None:
        return CleanupResult(entries_deleted, 0, 0)
    _delete_conversions_in_private_datasets()
    to_delete, kept = _files_to_delete(
        converted_files.list_files(),
        _active_resources(public_only=True),
        _addresses_in_use(),
        oldest_kept,
    )
    converted_files.delete(to_delete)
    return CleanupResult(entries_deleted, len(to_delete), kept)


def _delete_old_entries(
    active_resources: set[ResourceInDataset], oldest_kept: datetime
) -> int:
    """Deletes the entries sent before `oldest_kept`, except the two the catalog still reads for
    each active resource: the latest one VACO accepted, whose badge and link the resource page
    shows, and the latest one with a converted file, whose checksum tells the poll job whether
    the next converted file has changed. The poll job asks VACO only about entries from the last
    7 days, so the others are no longer polled."""
    still_read = _latest_entry_ids(VacoEntry.entry_public_id) | _latest_entry_ids(
        VacoEntry.converted_file_checksum
    )
    old_entries = (
        model.Session.query(VacoEntry.id, VacoEntry.package_id, VacoEntry.resource_id)
        .filter(VacoEntry.submitted_at < oldest_kept)
        .all()
    )
    to_delete = [
        entry_id
        for entry_id, dataset_id, resource_id in old_entries
        if entry_id not in still_read
        or ResourceInDataset(dataset_id, resource_id) not in active_resources
    ]
    for start in range(0, len(to_delete), 1000):
        model.Session.query(VacoEntry).filter(
            VacoEntry.id.in_(to_delete[start : start + 1000])
        ).delete(synchronize_session=False)
    model.Session.commit()
    log.debug("Deleted %d VACO entries sent before %s", len(to_delete), oldest_kept)
    return len(to_delete)


def _latest_entry_ids(column: Any) -> set[int]:
    """The id of each resource's latest entry in which `column` is set."""
    return {
        entry_id
        for (entry_id,) in model.Session.query(VacoEntry.id)
        .filter(column.isnot(None))
        .distinct(VacoEntry.resource_id)
        .order_by(VacoEntry.resource_id, VacoEntry.submitted_at.desc())
    }


def _active_resources(public_only: bool = False) -> set[ResourceInDataset]:
    """Every active resource in an active dataset, or only in an active public one. Resources and
    datasets in any other state, such as deleted or draft, are left out."""
    query = (
        model.Session.query(model.Resource.id, model.Resource.package_id)
        .join(model.Package, model.Package.id == model.Resource.package_id)
        .filter(model.Resource.state == "active", model.Package.state == "active")
    )
    if public_only:
        query = query.filter(model.Package.private.isnot(True))
    return {
        ResourceInDataset(dataset_id, resource_id)
        for resource_id, dataset_id in query.all()
    }


def _addresses_in_use() -> set[str]:
    """The addresses of every active conversion in an active public dataset."""
    return {
        resource.url
        for resource in _active_conversions(private=False)
    }


def _active_conversions(private: bool) -> list[model.Resource]:
    """The active converted resources in active datasets that are private, or public."""
    resources = (
        model.Session.query(model.Resource)
        .join(model.Package, model.Package.id == model.Resource.package_id)
        .filter(
            model.Resource.state == "active",
            model.Package.state == "active",
            model.Package.private.is_(True)
            if private
            else model.Package.private.isnot(True),
        )
        .all()
    )
    return [
        resource
        for resource in resources
        if (resource.extras or {}).get("converted_from")
    ]


def _delete_conversions_in_private_datasets() -> None:
    """Deletes the converted resources left in private datasets. A save that makes a dataset
    private deletes its converted resources already; this catches those it misses, such as one
    the poll job adds while the dataset is being made private, or any in a dataset made private
    directly in the database."""
    site_user = toolkit.get_action("get_site_user")({"ignore_auth": True}, {})
    conversions = [
        (resource.id, resource.extras["converted_from"], resource.package_id)
        for resource in _active_conversions(private=True)
    ]
    for resource_id, original_id, dataset_id in conversions:
        # Deleting a resource saves its whole dataset, which fails if the dataset no longer
        # passes validation. Its files are deleted from the bucket anyway, because the dataset
        # is private. CKAN's resource_delete raises KeyError, not ValidationError, for an error
        # outside the resources, so the dataset is checked first.
        errors = dataset_errors_by_id(dataset_id)
        if not errors:
            try:
                # Read the dataset from the database, not the search index: a dataset still
                # public in an out-of-date index would be saved back as public
                toolkit.get_action("resource_delete")(
                    {"user": site_user["name"], "ignore_auth": True, "use_cache": False},
                    {"id": resource_id},
                )
            except toolkit.ValidationError as e:
                errors = e.error_dict
        if errors:
            model.Session.rollback()
            log.warning(
                "Resource %s converted from resource %s in dataset %s: not deleted, its "
                "dataset does not pass validation: %s",
                resource_id,
                original_id,
                dataset_id,
                errors,
                extra=log_fields("failed", original_id, dataset_id),
            )
            continue
        log.info(
            "Resource %s converted from resource %s in dataset %s: deleted, its dataset is "
            "private",
            resource_id,
            original_id,
            dataset_id,
            extra=log_fields("deleted", original_id, dataset_id),
        )


def _files_to_delete(
    files: list[FileInBucket],
    active_resources: set[ResourceInDataset],
    in_use: set[str],
    oldest_kept: datetime,
) -> tuple[list[str], int]:
    """The keys to delete, and how many files are kept."""
    to_delete = []
    for file in files:
        if file_url(file.key) in in_use:
            continue
        original = read_file_key(file.key)
        # Files stored under earlier key layouts don't name their original, so only their age counts
        orphaned = original is not None and original not in active_resources
        if orphaned or file.last_modified < oldest_kept:
            to_delete.append(file.key)
    return to_delete, len(files) - len(to_delete)
