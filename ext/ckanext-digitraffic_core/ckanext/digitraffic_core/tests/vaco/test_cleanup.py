import json
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from ckan import model
from ckan.tests import helpers
from ckanext.digitraffic_core.orm_model.vaco_entry import VacoEntry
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
TWO_DAYS_AGO = NOW - timedelta(days=2)
YESTERDAY = NOW - timedelta(days=1)
AN_HOUR_AGO = NOW - timedelta(hours=1)


def key(source, file_format="netex"):
    return file_key(ResourceInDataset(source["package_id"], source["id"]), file_format)


def dated_key(source):
    """A key in the layout used before each source resource had one file."""
    return f"converted-files/{source['package_id']}/{source['id']}_2026-01-09_netex.zip"


def converted(source, current_key):
    """Adds a conversion of `source` whose address is the file `current_key`."""
    return upsert_converted_resource(
        source["id"], "gtfs2netex.fintraffic", file_url(current_key), file_changed=True
    )


class TestFileKey:
    def test_the_source_resource_is_read_back_from_a_key(self):
        source = ResourceInDataset(str(uuid.uuid4()), str(uuid.uuid4()))

        assert read_file_key(file_key(source, "gtfs")) == source

    def test_a_key_in_an_earlier_layout_names_no_resource(self):
        source = {"package_id": str(uuid.uuid4()), "id": str(uuid.uuid4())}

        assert read_file_key(dated_key(source)) is None
        assert read_file_key("converted-files/resource-id/gtfs2netex.fintraffic.zip") is None


@pytest.mark.usefixtures("vaco_table", "clean_index")
class TestCleanup:
    def test_the_file_a_conversion_points_to_is_kept_however_old(self):
        source = gtfs_resource()
        current = key(source)
        converted(source, current)
        bucket = FakeConvertedFiles()
        bucket.files[dated_key(source)] = EIGHT_DAYS_AGO
        bucket.files[current] = EIGHT_DAYS_AGO

        cleanup_all(bucket, now=NOW)

        assert list(bucket.files) == [current]

    def test_a_file_no_conversion_points_to_is_deleted_after_a_day(self):
        source = gtfs_resource()
        current = key(source)
        converted(source, current)
        # Left from when the original was NeTEx, and a first conversion not yet added
        no_longer_used = key(source, "gtfs")
        not_yet_added = key(gtfs_resource())
        bucket = FakeConvertedFiles()
        bucket.files[current] = TWO_DAYS_AGO
        bucket.files[no_longer_used] = TWO_DAYS_AGO
        bucket.files[not_yet_added] = AN_HOUR_AGO

        result = cleanup_all(bucket, now=NOW)

        assert sorted(bucket.files) == sorted([current, not_yet_added])
        assert (result.files_deleted, result.files_kept) == (1, 2)

    def test_a_file_from_an_earlier_layout_is_deleted_after_a_day(self):
        bucket = FakeConvertedFiles()
        bucket.files["converted-files/resource-id/gtfs2netex.fintraffic.zip"] = (
            TWO_DAYS_AGO
        )
        bucket.files["converted-files/resource-id/new.zip"] = AN_HOUR_AGO

        cleanup_all(bucket, now=NOW)

        assert list(bucket.files) == ["converted-files/resource-id/new.zip"]

    def test_the_files_of_a_deleted_resource_are_deleted_at_once(self):
        source = gtfs_resource()
        current = key(source)
        converted(source, current)
        helpers.call_action("resource_delete", id=source["id"])
        unknown = {"package_id": source["package_id"], "id": str(uuid.uuid4())}
        bucket = FakeConvertedFiles()
        bucket.files[current] = YESTERDAY
        bucket.files[key(unknown)] = YESTERDAY

        cleanup_all(bucket, now=NOW)

        assert bucket.files == {}

    def test_the_files_of_a_deleted_dataset_are_deleted_at_once(self):
        source = gtfs_resource()
        current = key(source)
        converted(source, current)
        helpers.call_action("package_delete", id=source["package_id"])
        bucket = FakeConvertedFiles()
        bucket.files[current] = YESTERDAY

        cleanup_all(bucket, now=NOW)

        assert bucket.files == {}

    def test_the_conversion_and_files_left_in_a_private_dataset_are_deleted(self):
        source = gtfs_resource()
        current = key(source)
        converted(source, current)
        # Made private without a dataset save, so the conversion is still there and the search
        # index still shows the dataset as public
        model.Package.get(source["package_id"]).private = True
        model.Session.commit()
        bucket = FakeConvertedFiles()
        bucket.files[current] = YESTERDAY

        cleanup_all(bucket, now=NOW)

        assert bucket.files == {}
        assert converted_resources(source["package_id"]) == []
        model.Session.expire_all()
        assert model.Package.get(source["package_id"]).private

    def test_a_private_dataset_that_fails_validation_still_loses_its_files(self):
        invalid, valid = gtfs_resource(), gtfs_resource()
        for source in (invalid, valid):
            converted(source, key(source))
            model.Package.get(source["package_id"]).private = True
        # Without an English title, saving the dataset fails validation
        package = model.Package.get(invalid["package_id"])
        package.extras = {
            **package.extras,
            "title_translated": json.dumps({"fi": "Nimi", "sv": "Titel"}),
        }
        model.Session.commit()
        bucket = FakeConvertedFiles()
        for source in (invalid, valid):
            bucket.files[key(source)] = YESTERDAY

        cleanup_all(bucket, now=NOW)

        assert bucket.files == {}
        assert converted_resources(valid["package_id"]) == []

    def test_the_file_of_a_conversion_left_without_its_original_is_kept(self):
        source = gtfs_resource()
        current = key(source)
        converted(source, current)
        # Deleted the way it happened before conversions were deleted with their original
        model.Resource.get(source["id"]).state = "deleted"
        model.Session.commit()
        bucket = FakeConvertedFiles()
        bucket.files[current] = EIGHT_DAYS_AGO

        cleanup_all(bucket, now=NOW)

        assert current in bucket.files
        assert len(converted_resources(source["package_id"])) == 1


def entry(source, days_ago, public_id="entry", checksum=None):
    """Adds an entry for `source` sent `days_ago` days ago, and returns its id."""
    vaco_entry = VacoEntry(
        source["id"],
        source["package_id"],
        NOW - timedelta(days=days_ago),
        entry_public_id=public_id,
        complete=True,
    )
    vaco_entry.converted_file_checksum = checksum
    model.Session.add(vaco_entry)
    model.Session.commit()
    return vaco_entry.id


def entry_ids():
    return {entry_id for (entry_id,) in model.Session.query(VacoEntry.id)}


@pytest.mark.usefixtures("vaco_table", "clean_index")
class TestEntryCleanup:
    def test_old_entries_are_deleted_except_the_ones_still_read(self):
        source = gtfs_resource()
        entry(source, 12, checksum="a")
        latest_with_checksum = entry(source, 11, checksum="b")
        entry(source, 10, public_id=None)
        latest_accepted = entry(source, 9)

        result = cleanup_all(None, now=NOW)

        assert entry_ids() == {latest_with_checksum, latest_accepted}
        assert result.entries_deleted == 2

    def test_entries_from_the_last_7_days_are_kept(self):
        source = gtfs_resource()
        recent = {entry(source, 6), entry(source, 1), entry(source, 0, public_id=None)}

        cleanup_all(None, now=NOW)

        assert entry_ids() == recent

    def test_the_old_entries_of_a_deleted_resource_are_all_deleted(self):
        source = gtfs_resource()
        entry(source, 9, checksum="a")
        recent = entry(source, 1)
        helpers.call_action("resource_delete", id=source["id"])

        cleanup_all(None, now=NOW)

        assert entry_ids() == {recent}
