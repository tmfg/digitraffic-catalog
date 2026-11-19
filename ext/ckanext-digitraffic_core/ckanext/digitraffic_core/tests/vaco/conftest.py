import hashlib
from typing import Any, Optional

import pytest
from ckanext.digitraffic_core.vaco.client import VacoApiError
from ckanext.digitraffic_core.vaco.converted_files import StoredFile


@pytest.fixture
def vaco_table(clean_db, with_plugins, migrate_db_for):
    migrate_db_for("digitraffic_core")


class FakeVacoClient:
    """Answers validation requests the way VACO does, without calling it."""

    queue_url = "https://vaco.example/api/queue"

    def __init__(
        self,
        failing_url: Optional[str] = None,
        entries: Optional[dict[str, Any]] = None,
        links: Optional[dict[str, Any]] = None,
        results: Optional[dict[str, Any]] = None,
    ):
        self.payloads: list[dict[str, Any]] = []
        self.fetched: list[str] = []
        self.downloaded: list[str] = []
        self._failing_url = failing_url
        # Entry public id -> the entry VACO returns, or an exception to raise
        self._entries = entries or {}
        # Entry public id -> the links VACO returns with the entry
        self._links = links or {}
        # Result address -> the file's content, or an exception to raise
        self._results = results or {}

    def queue_create(self, payload: dict[str, Any]) -> dict[str, Any]:
        self.payloads.append(payload)
        if payload["url"] == self._failing_url:
            raise VacoApiError("POST /api/queue returned 500: boom")
        public_id = f"entry-{len(self.payloads)}"
        return {
            "data": {"publicId": public_id, "status": "received"},
            "error": None,
            "links": {
                "refs": {"magic": {"href": f"https://vaco.example/ui/{public_id}"}}
            },
        }

    def queue_fetch(self, public_id: str) -> dict[str, Any]:
        self.fetched.append(public_id)
        entry = self._entries[public_id]
        if isinstance(entry, Exception):
            raise entry
        return {"data": entry, "error": None, "links": self._links.get(public_id, {})}

    def download_result(self, href: str, destination: str) -> None:
        self.downloaded.append(href)
        result = self._results[href]
        if isinstance(result, Exception):
            raise result
        with open(destination, "wb") as file:
            file.write(result)


class FakeConvertedFiles:
    """Records what would be stored in the bucket, without S3."""

    def __init__(self, error: Optional[Exception] = None):
        self.stored: list[tuple[str, str, bytes]] = []
        self._error = error

    def store(self, resource_id: str, file_name: str, path: str) -> StoredFile:
        if self._error:
            raise self._error
        with open(path, "rb") as file:
            content = file.read()
        self.stored.append((resource_id, file_name, content))
        return StoredFile(
            f"converted-files/{resource_id}/{file_name}",
            hashlib.sha256(content).hexdigest(),
        )
