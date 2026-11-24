import uuid
from datetime import date, datetime, timedelta, timezone

import pytest
from ckan import model
from ckan.tests import helpers
from ckanext.digitraffic_core.tests.vaco.conftest import FakeConvertedFiles
from ckanext.digitraffic_core.tests.vaco.test_poll import (
    converted_resources,
    gtfs_resource,
)
from ckanext.digitraffic_core.vaco.cleanup import cleanup_all
from ckanext.digitraffic_core.vaco.converted_files import (
    ResourceInDataset,
    file_key,
    read_file_key,
)
from ckanext.digitraffic_core.vaco.converted_resources import (
    file_url,
    upsert_converted_resource,
)

NOW = datetime.now(timezone.utc)
EIGHT_DAYS_AGO = NOW - timedelta(days=8)
YESTERDAY = NOW - timedelta(days=1)


def key(source, day):
    return file_key(
        ResourceInDataset(source["package_id"], source["id"]),
        date.fromisoformat(day),
        "netex",
    )


def converted(source, current_key):
    """Adds a conversion of `source` whose address is the file `current_key`."""
    return upsert_converted_resource(
        source["id"], "gtfs2netex.fintraffic", file_url(current_key), file_changed=True
    )


class TestFileKey:
    def test_the_source_resource_is_read_back_from_a_key(self):
        source = ResourceInDataset(str(uuid.uuid4()), str(uuid.uuid4()))

        assert read_file_key(file_key(source, date(2026, 1, 9), "gtfs")) == source

    def test_a_key_in_an_earlier_layout_names_no_resource(self):
        assert read_file_key("converted-files/resource-id/gtfs2netex.fintraffic.zip") is None


@pytest.mark.usefixtures("vaco_table", "clean_index")
class TestCleanup:
    def test_the_file_a_conversion_points_to_is_kept_however_old(self):
        source = gtfs_resource()
        current = key(source, "2026-01-02")
        earlier = key(source, "2026-01-01")
        converted(source, current)
        bucket = FakeConvertedFiles()
        bucket.files[earlier] = EIGHT_DAYS_AGO
        bucket.files[current] = EIGHT_DAYS_AGO

        cleanup_all(bucket, now=NOW)

        assert list(bucket.files) == [current]

    def test_an_earlier_file_is_deleted_after_7_days(self):
        source = gtfs_resource()
        current = key(source, "2026-01-09")
        converted(source, current)
        bucket = FakeConvertedFiles()
        bucket.files[current] = YESTERDAY
        bucket.files[key(source, "2026-01-01")] = EIGHT_DAYS_AGO
        bucket.files[key(source, "2026-01-07")] = YESTERDAY

        result = cleanup_all(bucket, now=NOW)

        assert sorted(bucket.files) == [key(source, "2026-01-07"), current]
        assert (result.files_deleted, result.files_kept) == (1, 2)

    def test_a_file_from_an_earlier_layout_is_deleted_after_7_days(self):
        bucket = FakeConvertedFiles()
        bucket.files["converted-files/resource-id/gtfs2netex.fintraffic.zip"] = (
            EIGHT_DAYS_AGO
        )
        bucket.files["converted-files/resource-id/new.zip"] = YESTERDAY

        cleanup_all(bucket, now=NOW)

        assert list(bucket.files) == ["converted-files/resource-id/new.zip"]

    def test_the_files_of_a_deleted_resource_are_deleted_at_once(self):
        source = gtfs_resource()
        current = key(source, "2026-01-09")
        converted(source, current)
        helpers.call_action("resource_delete", id=source["id"])
        unknown = {"package_id": source["package_id"], "id": str(uuid.uuid4())}
        bucket = FakeConvertedFiles()
        bucket.files[current] = YESTERDAY
        bucket.files[key(unknown, "2026-01-09")] = YESTERDAY

        cleanup_all(bucket, now=NOW)

        assert bucket.files == {}

    def test_the_files_of_a_deleted_dataset_are_deleted_at_once(self):
        source = gtfs_resource()
        current = key(source, "2026-01-09")
        converted(source, current)
        helpers.call_action("package_delete", id=source["package_id"])
        bucket = FakeConvertedFiles()
        bucket.files[current] = YESTERDAY

        cleanup_all(bucket, now=NOW)

        assert bucket.files == {}

    def test_the_file_of_a_conversion_left_without_its_original_is_kept(self):
        source = gtfs_resource()
        current = key(source, "2026-01-09")
        converted(source, current)
        # Deleted the way it happened before conversions were deleted with their original
        model.Resource.get(source["id"]).state = "deleted"
        model.Session.commit()
        bucket = FakeConvertedFiles()
        bucket.files[current] = EIGHT_DAYS_AGO

        cleanup_all(bucket, now=NOW)

        assert current in bucket.files
        assert len(converted_resources(source["package_id"])) == 1
