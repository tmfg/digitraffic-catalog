import logging
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Optional

from ckan import model
from ckanext.digitraffic_core.vaco.converted_files import (
    ConvertedFiles,
    FileInBucket,
    ResourceInDataset,
    read_file_key,
)
from ckanext.digitraffic_core.vaco.converted_resources import file_url

log = logging.getLogger(__name__)

MAX_AGE = timedelta(days=7)


@dataclass(frozen=True)
class CleanupResult:
    files_deleted: int
    files_kept: int


def cleanup_all(
    converted_files: ConvertedFiles, now: Optional[datetime] = None
) -> CleanupResult:
    """Deletes the converted files in the bucket that are no longer needed.

    A file is deleted when the resource it was converted from has been deleted, or when it is
    older than 7 days. The file a conversion's address points to is always kept, so the latest
    conversion of every resource stays available even when VACO has not converted it for a long
    time.
    """
    to_delete, kept = _files_to_delete(
        converted_files.list_files(),
        _active_resources(),
        _addresses_in_use(),
        (now or datetime.now(timezone.utc)) - MAX_AGE,
    )
    converted_files.delete(to_delete)
    return CleanupResult(len(to_delete), kept)


def _active_resources() -> set[ResourceInDataset]:
    """Every active resource in an active dataset. Resources and datasets in any other state, such
    as deleted or draft, are left out."""
    return {
        ResourceInDataset(dataset_id, resource_id)
        for resource_id, dataset_id in model.Session.query(
            model.Resource.id, model.Resource.package_id
        )
        .join(model.Package, model.Package.id == model.Resource.package_id)
        .filter(model.Resource.state == "active", model.Package.state == "active")
        .all()
    }


def _addresses_in_use() -> set[str]:
    """The addresses of every active conversion in an active dataset."""
    resources = (
        model.Session.query(model.Resource)
        .join(model.Package, model.Package.id == model.Resource.package_id)
        .filter(model.Resource.state == "active", model.Package.state == "active")
        .all()
    )
    return {
        resource.url
        for resource in resources
        if (resource.extras or {}).get("converted_from")
    }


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
