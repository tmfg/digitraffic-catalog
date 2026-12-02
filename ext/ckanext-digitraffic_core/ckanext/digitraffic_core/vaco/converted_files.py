import hashlib
import logging
import re
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, Optional

import boto3
from boto3.exceptions import S3UploadFailedError

log = logging.getLogger(__name__)


KEY_PREFIX = "converted-files"
# The key layout file_key builds; read_file_key reads the ids back out of it
_KEY_PATTERN = re.compile(
    rf"^{KEY_PREFIX}/(?P<dataset_id>[^/]+)/(?P<resource_id>[^/_]+)"
    r"_\d{4}-\d{2}-\d{2}_[a-z]+\.zip$"
)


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


def read_file_key(key: str) -> Optional[ResourceInDataset]:
    """The source resource a key from file_key names, or None for a key in another layout, such as
    the layouts used before this one."""
    match = _KEY_PATTERN.match(key)
    return ResourceInDataset(match["dataset_id"], match["resource_id"]) if match else None


@dataclass(frozen=True)
class StoredFile:
    key: str
    checksum: str


@dataclass(frozen=True)
class FileInBucket:
    key: str
    last_modified: datetime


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
        try:
            self._s3.upload_file(
                path, self._bucket, key, ExtraArgs={"ContentType": "application/zip"}
            )
        except S3UploadFailedError as e:
            # boto3 raises this instead of the ClientError S3 answered with, and it is neither a
            # ClientError nor an OSError
            raise OSError(str(e)) from e
        log.info("Uploaded s3://%s/%s", self._bucket, key)
        return StoredFile(key, checksum(path))

    def list_files(self) -> list[FileInBucket]:
        """Every converted file in the bucket."""
        files = []
        paginator = self._s3.get_paginator("list_objects_v2")
        for page in paginator.paginate(Bucket=self._bucket, Prefix=f"{KEY_PREFIX}/"):
            for item in page.get("Contents", []):
                files.append(FileInBucket(item["Key"], item["LastModified"]))
        return files

    def delete(self, keys: list[str]) -> None:
        # S3 deletes at most 1000 objects in one request
        for start in range(0, len(keys), 1000):
            batch = keys[start : start + 1000]
            response = self._s3.delete_objects(
                Bucket=self._bucket,
                Delete={"Objects": [{"Key": key} for key in batch], "Quiet": True},
            )
            errors = response.get("Errors") or []
            if errors:
                raise OSError(
                    f"Deleting {len(errors)} files from s3://{self._bucket} failed, first: "
                    f"{errors[0].get('Key')}: {errors[0].get('Message')}"
                )
            for key in batch:
                log.info("Deleted s3://%s/%s", self._bucket, key)


def checksum(path: str) -> str:
    """The SHA-256 checksum of the file at `path`, to tell whether a converted file has changed."""
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()
