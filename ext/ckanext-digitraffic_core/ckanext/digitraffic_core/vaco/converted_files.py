import hashlib
import logging
from dataclasses import dataclass
from typing import Any, Optional

import boto3

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class StoredFile:
    key: str
    checksum: str


class ConvertedFiles:
    """The S3 bucket of the GTFS and NeTEx files VACO has converted."""

    def __init__(self, bucket: str, s3: Optional[Any] = None):
        self._bucket = bucket
        self._s3 = s3 or boto3.client("s3")

    def store(self, resource_id: str, conversion: str, path: str) -> StoredFile:
        """Stores the file at `path` as the latest conversion of the resource.

        Each resource and conversion has one fixed key, so the file's address stays the same.
        """
        key = f"{resource_id}/{conversion}.zip"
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
