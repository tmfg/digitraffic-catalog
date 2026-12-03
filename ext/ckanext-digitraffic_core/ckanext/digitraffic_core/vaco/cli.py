import logging
import sys
import time
from contextlib import contextmanager
from typing import Generator, Optional

import click
from ckan import model
from ckan.plugins import toolkit
from ckanext.digitraffic_core.vaco.cleanup import cleanup_all
from ckanext.digitraffic_core.vaco.client import VacoClient
from ckanext.digitraffic_core.vaco.converted_files import ConvertedFiles
from ckanext.digitraffic_core.vaco.login import TrivoreLogin
from ckanext.digitraffic_core.vaco.poll import poll_all
from ckanext.digitraffic_core.vaco.submit import (
    SubmitOutcome,
    SubmitRefused,
    submit_all,
    submit_one,
)
from sqlalchemy import text

log = logging.getLogger(__name__)

VACO_ENABLED = "ckanext.digitraffic_core.vaco.enabled"
API_BASE_URL = "ckanext.digitraffic_core.vaco.api_base_url"
TOKEN_URL = "ckanext.digitraffic_core.vaco.token_url"
CLIENT_ID = "ckanext.digitraffic_core.vaco.client_id"
CLIENT_SECRET = "ckanext.digitraffic_core.vaco.client_secret"
CONVERTED_FILES_BUCKET = "ckanext.digitraffic_core.vaco.converted_files_bucket"


@click.group(name="digitraffic-vaco", short_help="Validate resources in VACO")
def vaco():
    pass


# ckan digitraffic-vaco submit [--resource <id>]
@vaco.command()
@click.option(
    "--resource",
    "resource_id",
    help="Send only this resource, for example to validate it again after a fix.",
)
def submit(resource_id: Optional[str]):
    """Send every public GTFS, NeTEx and GBFS resource to VACO for validation, or only the
    resource given with --resource."""
    _set_log_event("vaco.submit")
    if resource_id:
        _submit_one(resource_id)
        return
    try:
        client = _vaco_client()
        if client is None:
            return
        with _only_run("digitraffic-vaco submit") as started:
            if not started:
                return
            started_at = time.monotonic()
            result = submit_all(client)
        log.info(
            "VACO submit done in %.1f s: sent %d, failed %d, skipped %d (organization without a Y-tunnus)",
            time.monotonic() - started_at,
            result.sent,
            result.failed,
            result.skipped,
        )
    except Exception:
        log.exception("'digitraffic-vaco submit' failed")
        sys.exit(1)


def _submit_one(resource_id: str) -> None:
    # Not "VACO submit done": the monitor for the nightly run looks for that line
    try:
        client = _vaco_client()
        if client is None:
            return
        outcome = submit_one(client, resource_id)
    except SubmitRefused as e:
        raise click.ClickException(str(e))
    except Exception:
        log.exception("'digitraffic-vaco submit --resource %s' failed", resource_id)
        sys.exit(1)
    log.info("VACO submit of resource %s: %s", resource_id, outcome.value)
    if outcome == SubmitOutcome.FAILED:
        sys.exit(1)


# ckan digitraffic-vaco poll
@vaco.command()
def poll():
    """Collect the results of the validation requests sent in the last 7 days."""
    _set_log_event("vaco.poll")
    try:
        client = _vaco_client()
        if client is None:
            return
        with _only_run("digitraffic-vaco poll") as started:
            if not started:
                return
            started_at = time.monotonic()
            result = poll_all(client, _converted_files())
        log.info(
            "VACO poll done in %.1f s: finished %d, still in progress %d, failed to poll %d",
            time.monotonic() - started_at,
            result.finished,
            result.unfinished,
            result.failed,
        )
    except Exception:
        log.exception("'digitraffic-vaco poll' failed")
        sys.exit(1)


# ckan digitraffic-vaco cleanup
@vaco.command()
def cleanup():
    """Delete VACO entries older than 7 days that are no longer needed, converted files no
    distribution links to, and the converted files of deleted resources."""
    _set_log_event("vaco.cleanup")
    try:
        converted_files = _converted_files()
        with _only_run("digitraffic-vaco cleanup") as started:
            if not started:
                return
            started_at = time.monotonic()
            result = cleanup_all(converted_files)
        log.info(
            "VACO cleanup done in %.1f s: deleted %d entries, deleted %d files, kept %d files",
            time.monotonic() - started_at,
            result.entries_deleted,
            result.files_deleted,
            result.files_kept,
        )
    except Exception:
        log.exception("'digitraffic-vaco cleanup' failed")
        sys.exit(1)


def _set_log_event(event: str) -> None:
    """Adds `event` to every later log line of this process, also from CKAN and other libraries."""
    # The deployed log formatter writes it as the `event` field, for searching a job's lines in OpenSearch
    make_record = logging.getLogRecordFactory()

    def make_record_with_event(*args, **kwargs) -> logging.LogRecord:
        record = make_record(*args, **kwargs)
        record.event = event
        return record

    logging.setLogRecordFactory(make_record_with_event)


@contextmanager
def _only_run(command: str) -> Generator[bool, None, None]:
    """Yields `False` when the same command is already running, started by the schedule or by hand."""
    # The database releases the lock if the process dies, so a crashed run does not block the next one
    with model.Session.get_bind().connect() as connection:
        got_lock = connection.execute(
            text("SELECT pg_try_advisory_lock(hashtext(:command))"),
            {"command": command},
        ).scalar()
        if not got_lock:
            log.warning("'%s' is already running, not starting another", command)
        try:
            yield bool(got_lock)
        finally:
            if got_lock:
                connection.execute(
                    text("SELECT pg_advisory_unlock(hashtext(:command))"),
                    {"command": command},
                )


def _converted_files() -> Optional[ConvertedFiles]:
    bucket = toolkit.config.get(CONVERTED_FILES_BUCKET)
    if not bucket:
        log.info("Converted files are not stored (%s is not set)", CONVERTED_FILES_BUCKET)
        return None
    return ConvertedFiles(bucket)


def _vaco_client() -> Optional[VacoClient]:
    if not toolkit.asbool(toolkit.config.get(VACO_ENABLED)):
        log.info("VACO validation is off (%s)", VACO_ENABLED)
        return None
    login = TrivoreLogin(
        toolkit.config.get(TOKEN_URL),
        toolkit.config.get(CLIENT_ID),
        toolkit.config.get(CLIENT_SECRET),
    )
    return VacoClient(toolkit.config.get(API_BASE_URL), login.auth_header)
