import hashlib
import logging
from dataclasses import dataclass
from datetime import date
from typing import Any, Optional

import boto3

log = logging.getLogger(__name__)


KEY_PREFIX = "converted-files"


@dataclass(frozen=True)
class ResourceInDataset:
    dataset_id: str
    resource_id: str


def file_key(source: ResourceInDataset, day: date, file_format: str) -> str:
    """Where a converted file is stored: a folder per dataset, and a file name that starts with the
    source resource's id, so a downloaded file still tells where it came from, followed by the day
    it was converted and its format, for example netex."""
    return (
        f"{KEY_PREFIX}/{source.dataset_id}/"
        f"{source.resource_id}_{day.isoformat()}_{file_format}.zip"
    )


@dataclass(frozen=True)
class StoredFile:
    key: str
    checksum: str


class ConvertedFiles:
    """The S3 bucket of the GTFS and NeTEx files VACO has converted."""

    def __init__(self, bucket: str, s3: Optional[Any] = None):
        self._bucket = bucket
        self._s3 = s3 or boto3.client("s3")

    def store(self, key: str, path: str) -> StoredFile:
        """Stores the file at `path` under `key`, a key from file_key.

        The file name has the day it was converted, so a conversion made on a later day gets a new
        address and the earlier file stays in the bucket.
        """
        # CloudFront serves the bucket under the same path on the catalog's own address
        self._s3.upload_file(
            path, self._bucket, key, ExtraArgs={"ContentType": "application/zip"}
        )
        log.info("Uploaded s3://%s/%s", self._bucket, key)
        return StoredFile(key, _sha256(path))


def _sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()
