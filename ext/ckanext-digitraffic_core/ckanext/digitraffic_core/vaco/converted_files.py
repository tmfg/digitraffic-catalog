import hashlib
import logging
from dataclasses import dataclass
from typing import Any, Optional

import boto3

log = logging.getLogger(__name__)


KEY_PREFIX = "converted-files"


@dataclass(frozen=True)
class StoredFile:
    key: str
    checksum: str


class ConvertedFiles:
    """The S3 bucket of the GTFS and NeTEx files VACO has converted."""

    def __init__(self, bucket: str, s3: Optional[Any] = None):
        self._bucket = bucket
        self._s3 = s3 or boto3.client("s3")

    def store(self, resource_id: str, file_name: str, path: str) -> StoredFile:
        """Stores the file at `path` as the latest conversion of the resource.

        Each resource has its own folder. The file name starts with the date, so a conversion made
        on a later day gets a new address and the earlier file stays in the bucket.
        """
        # CloudFront serves the bucket under the same path on the catalog's own address
        key = f"{KEY_PREFIX}/{resource_id}/{file_name}"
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
