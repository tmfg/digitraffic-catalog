import json
from datetime import datetime, timedelta, timezone

import pytest
import requests
from boto3.exceptions import S3UploadFailedError
from ckan import model
from ckan.plugins import toolkit
from ckan.tests import factories, helpers
from ckanext.digitraffic_core.model.rights_type import RightsType
from ckanext.digitraffic_core.orm_model.vaco_entry import VacoEntry
from ckanext.digitraffic_core.tests.validators.test_dataset_validators import (
    create_dataset,
)
from ckanext.digitraffic_core.tests.vaco.conftest import (
    FakeConvertedFiles,
    FakeVacoClient,
)
from ckanext.digitraffic_core.tests.vaco.test_submit import STANDARD, resource
from ckanext.digitraffic_core.vaco.client import VacoApiError
from ckanext.digitraffic_core.vaco.converted_files import ConvertedFiles
from ckanext.digitraffic_core.vaco.converted_resources import file_url
from ckanext.digitraffic_core.vaco.poll import poll_all
from sqlalchemy import text
from sqlalchemy.exc import OperationalError


class RefusingS3:
    """An S3 client whose uploads S3 refuses. boto3 reports a refused upload this way."""

    def upload_file(self, path, bucket, key, ExtraArgs=None):
        raise S3UploadFailedError(
            f"Failed to upload {path} to {bucket}/{key}: An error occurred (AccessDenied)"
        )


def sent(public_id, submitted_at=None, complete=False, resource_id=None):
    validation = VacoEntry(
        resource_id or f"resource-of-{public_id}",
        "package-id",
        submitted_at or datetime.now(timezone.utc),
        entry_public_id=public_id,
        status="received",
        complete=complete,
    )
    model.Session.add(validation)
    model.Session.commit()
    return validation.id


def converted_by_vaco(public_id, content):
    """A client for which VACO has finished the entry and converted the feed to `content`."""
    result_href = f"https://vaco.example/packages/{public_id}/gtfs2netex.fintraffic/result"
    return FakeVacoClient(
        entries={public_id: entry("success", CONVERTED_TASKS)},
        links={public_id: {"gtfs2netex.fintraffic": {"result": {"href": result_href}}}},
        results={result_href: content},
    )


def gtfs_resource():
    organization = factories.Organization()
    dataset = create_dataset(
        organization,
        resources=[resource("https://feed.example/gtfs.zip", "gtfs", "GTFS")],
    )
    return dataset["resources"][0]


def converted_resources(package_id):
    package = helpers.call_action("package_show", id=package_id)
    return [r for r in package["resources"] if r.get("converted_from")]


def entry(status, tasks, etag=None):
    return {
        "status": status,
        "etag": etag,
        "tasks": [
            {"name": name, "status": task_status} for name, task_status in tasks.items()
        ],
    }


def row(validation_id):
    model.Session.expire_all()
    return model.Session.get(VacoEntry, validation_id)


CONVERTED_TASKS = {
    "prepare.download": "success",
    "gtfs.canonical": "success",
    "gtfs2netex.fintraffic": "success",
}


@pytest.mark.usefixtures("vaco_table")
class TestPoll:
    def test_a_finished_request_stores_the_validation_result_and_etag(self):
        validation_id = sent("entry-1")
        client = FakeVacoClient(
            entries={
                "entry-1": entry(
                    "warnings",
                    {"prepare.download": "success", "gtfs.canonical": "warnings"},
                    etag='"feed-etag"',
                )
            }
        )

        result = poll_all(client, FakeConvertedFiles())

        assert (result.finished, result.unfinished, result.failed) == (1, 0, 0)
        validation = row(validation_id)
        assert validation.complete
        assert validation.status == "warnings"
        assert validation.validation_status == "warnings"
        assert validation.etag == '"feed-etag"'
        assert validation.polled_at is not None

    def test_a_request_still_in_progress_stays_unfinished(self):
        validation_id = sent("entry-1")
        client = FakeVacoClient(
            entries={
                "entry-1": entry(
                    "processing",
                    {"prepare.download": "success", "netex.entur": "processing"},
                    etag='"feed-etag"',
                )
            }
        )

        result = poll_all(client, FakeConvertedFiles())

        assert (result.finished, result.unfinished) == (0, 1)
        validation = row(validation_id)
        assert not validation.complete
        assert validation.status == "processing"
        assert validation.validation_status == "processing"
        assert validation.etag is None

    def test_a_cancelled_download_keeps_vacos_status(self):
        validation_id = sent("entry-1")
        client = FakeVacoClient(
            entries={
                "entry-1": entry(
                    "cancelled",
                    {"prepare.download": "cancelled", "gtfs.canonical": "cancelled"},
                    etag='"feed-etag"',
                )
            }
        )

        poll_all(client, FakeConvertedFiles())

        validation = row(validation_id)
        assert validation.complete
        assert validation.status == "cancelled"
        assert validation.validation_status == "cancelled"
        assert validation.etag == '"feed-etag"'

    def test_a_finished_request_stores_the_conversion_result(self):
        validation_id = sent("entry-1")
        client = FakeVacoClient(
            entries={
                "entry-1": entry(
                    "success",
                    {
                        "prepare.download": "success",
                        "gtfs.canonical": "success",
                        "gtfs2netex.fintraffic": "warnings",
                    },
                )
            }
        )

        poll_all(client, FakeConvertedFiles())

        validation = row(validation_id)
        assert validation.complete
        assert validation.validation_status == "success"
        assert validation.conversion_status == "warnings"

    def test_a_request_whose_conversion_is_still_running_stays_unfinished(self):
        validation_id = sent("entry-1")
        client = FakeVacoClient(
            entries={
                "entry-1": entry(
                    "processing",
                    {
                        "prepare.download": "success",
                        "netex.entur": "success",
                        "netex2gtfs.entur": "processing",
                    },
                )
            }
        )

        result = poll_all(client, FakeConvertedFiles())

        assert result.unfinished == 1
        validation = row(validation_id)
        assert not validation.complete
        assert validation.validation_status == "success"
        assert validation.conversion_status == "processing"

    @pytest.mark.usefixtures("clean_index")
    def test_a_finished_conversion_is_stored_and_added_to_the_dataset(self):
        source = gtfs_resource()
        validation_id = sent("entry-1", resource_id=source["id"])
        converted_files = FakeConvertedFiles()

        result = poll_all(converted_by_vaco("entry-1", b"netex zip"), converted_files)

        assert result.finished == 1
        key = f"converted-files/{source['package_id']}/{source['id']}/netex.zip"
        assert converted_files.stored == [(key, b"netex zip")]
        [converted] = converted_resources(source["package_id"])
        site_url = toolkit.config.get("ckan.site_url").rstrip("/")
        assert converted["url"] == f"{site_url}/{key}"
        assert converted["converted_from"] == source["id"]
        assert converted["format"] == "XML"
        assert converted["mobility_data_standard"] == STANDARD + "netex"
        assert converted["name_translated"]["en"] == "NeTEx – converted file"
        assert converted["description_translated"]["en"].startswith(
            "Converted automatically from the resource "
        )
        assert converted["communication_method"].endswith("/pull")
        assert converted["application_layer_protocol"].endswith("/http-https")
        assert converted["rights_type"] == source["rights_type"]
        validation = row(validation_id)
        assert validation.complete
        assert validation.converted_resource_id == converted["id"]
        assert validation.converted_file_checksum

    @pytest.mark.usefixtures("clean_index")
    @pytest.mark.parametrize(
        "second_file, updated", [(b"netex zip", False), (b"changed netex zip", True)]
    )
    def test_the_converted_distribution_is_updated_only_when_the_file_changes(
        self, second_file, updated
    ):
        source = gtfs_resource()
        sent("entry-1", resource_id=source["id"])
        poll_all(converted_by_vaco("entry-1", b"netex zip"), FakeConvertedFiles())
        [first] = converted_resources(source["package_id"])
        sent("entry-2", resource_id=source["id"])
        second_bucket = FakeConvertedFiles()

        poll_all(converted_by_vaco("entry-2", second_file), second_bucket)

        [second] = converted_resources(source["package_id"])
        assert second["id"] == first["id"]
        assert second["url"] == first["url"]
        assert (second["last_modified"] != first["last_modified"]) == updated
        assert bool(second_bucket.stored) == updated
        assert (second["metadata_modified"] != first["metadata_modified"]) == updated

    @pytest.mark.usefixtures("clean_index")
    def test_an_unchanged_file_at_an_earlier_layouts_address_is_stored_at_the_new_one(self):
        source = gtfs_resource()
        dated_key = f"converted-files/{source['package_id']}/{source['id']}_2026-01-09_netex.zip"
        sent("entry-1", resource_id=source["id"])
        poll_all(converted_by_vaco("entry-1", b"netex zip"), FakeConvertedFiles())
        [first] = converted_resources(source["package_id"])
        helpers.call_action(
            "resource_update", **{**first, "url": file_url(dated_key)}
        )
        sent("entry-2", resource_id=source["id"])
        bucket = FakeConvertedFiles()

        poll_all(converted_by_vaco("entry-2", b"netex zip"), bucket)

        key = f"converted-files/{source['package_id']}/{source['id']}/netex.zip"
        assert bucket.stored == [(key, b"netex zip")]
        [converted] = converted_resources(source["package_id"])
        assert converted["url"] == file_url(key)

    @pytest.mark.usefixtures("clean_index")
    def test_an_older_request_finishing_late_keeps_the_newer_conversion(self):
        source = gtfs_resource()
        now = datetime.now(timezone.utc)
        older_id = sent("entry-1", now - timedelta(hours=2), resource_id=source["id"])
        sent("entry-2", now - timedelta(hours=1), resource_id=source["id"])
        # The older request is still being converted when the newer one is published
        newer_href = "https://vaco.example/packages/entry-2/gtfs2netex.fintraffic/result"
        poll_all(
            FakeVacoClient(
                entries={
                    "entry-1": entry("processing", {"gtfs2netex.fintraffic": "processing"}),
                    "entry-2": entry("success", CONVERTED_TASKS),
                },
                links={"entry-2": {"gtfs2netex.fintraffic": {"result": {"href": newer_href}}}},
                results={newer_href: b"newer netex zip"},
            ),
            FakeConvertedFiles(),
        )
        [published] = converted_resources(source["package_id"])
        late_bucket = FakeConvertedFiles()

        result = poll_all(converted_by_vaco("entry-1", b"older netex zip"), late_bucket)

        assert (result.finished, result.failed) == (1, 0)
        assert late_bucket.stored == []
        [converted] = converted_resources(source["package_id"])
        assert converted["url"] == published["url"]
        assert converted["last_modified"] == published["last_modified"]
        older = row(older_id)
        assert older.complete
        assert older.validation_status == "success"
        assert older.converted_file_checksum is None

    @pytest.mark.usefixtures("clean_index")
    @pytest.mark.parametrize("already_converted", [False, True], ids=["added", "updated"])
    def test_a_conversion_does_not_save_an_out_of_date_search_index_copy(
        self, already_converted
    ):
        source = gtfs_resource()
        if already_converted:
            sent(
                "entry-0",
                datetime.now(timezone.utc) - timedelta(hours=1),
                resource_id=source["id"],
            )
            poll_all(converted_by_vaco("entry-0", b"netex zip"), FakeConvertedFiles())
        # Changed in the database only, so the search index still has the old description
        package = model.Package.get(source["package_id"])
        changed = {"en": "Changed", "fi": "Muutettu", "sv": "Ändrad"}
        package.extras = {**package.extras, "notes_translated": json.dumps(changed)}
        model.Session.commit()
        sent("entry-1", resource_id=source["id"])

        poll_all(converted_by_vaco("entry-1", b"changed netex zip"), FakeConvertedFiles())

        shown = helpers.call_action(
            "package_show", context={"use_cache": False}, id=source["package_id"]
        )
        assert shown["notes_translated"] == changed
        assert len([r for r in shown["resources"] if r.get("converted_from")]) == 1

    @pytest.mark.usefixtures("clean_index")
    def test_a_change_in_the_originals_terms_of_use_reaches_the_conversion(self):
        source = gtfs_resource()
        sent("entry-1", resource_id=source["id"])
        poll_all(converted_by_vaco("entry-1", b"netex zip"), FakeConvertedFiles())
        other_rights_type = next(
            iri for iri in RightsType.get_iris() if iri not in source["rights_type"]
        )
        helpers.call_action(
            "resource_patch", id=source["id"], rights_type=[other_rights_type]
        )
        sent("entry-2", resource_id=source["id"])

        poll_all(converted_by_vaco("entry-2", b"netex zip"), FakeConvertedFiles())

        [converted] = converted_resources(source["package_id"])
        assert converted["rights_type"] == [other_rights_type]

    @pytest.mark.usefixtures("clean_index")
    def test_a_dataset_that_does_not_pass_validation_gets_no_converted_distribution(
        self,
    ):
        source = gtfs_resource()
        # A dataset saved before the English title became required
        package = model.Package.get(source["package_id"])
        package.extras["title_translated"] = json.dumps({"fi": "Vain suomeksi"})
        model.Session.commit()
        validation_id = sent("entry-1", resource_id=source["id"])
        converted_files = FakeConvertedFiles()

        result = poll_all(converted_by_vaco("entry-1", b"netex zip"), converted_files)

        assert result.finished == 1
        assert converted_files.stored == []
        assert converted_resources(source["package_id"]) == []
        validation = row(validation_id)
        assert validation.complete
        assert validation.error is None

    @pytest.mark.usefixtures("clean_index")
    def test_a_resource_whose_format_changed_after_sending_gets_no_conversion(self):
        source = gtfs_resource()
        validation_id = sent("entry-1", resource_id=source["id"])
        helpers.call_action(
            "resource_patch", id=source["id"], mobility_data_standard=STANDARD + "gbfs"
        )
        converted_files = FakeConvertedFiles()

        result = poll_all(converted_by_vaco("entry-1", b"netex zip"), converted_files)

        assert result.finished == 1
        assert converted_files.stored == []
        assert converted_resources(source["package_id"]) == []
        assert row(validation_id).error is None

    @pytest.mark.usefixtures("clean_index")
    @pytest.mark.parametrize(
        "hide",
        [
            lambda source: helpers.call_action("resource_delete", id=source["id"]),
            lambda source: helpers.call_action(
                "package_patch", id=source["package_id"], private=True
            ),
        ],
        ids=["resource deleted", "dataset made private"],
    )
    def test_no_conversion_is_added_for_a_resource_no_longer_public(self, hide):
        source = gtfs_resource()
        validation_id = sent("entry-1", resource_id=source["id"])
        hide(source)
        converted_files = FakeConvertedFiles()

        result = poll_all(converted_by_vaco("entry-1", b"netex zip"), converted_files)

        assert result.finished == 1
        assert converted_files.stored == []
        assert converted_resources(source["package_id"]) == []
        validation = row(validation_id)
        assert validation.complete
        assert validation.error is None

    @pytest.mark.usefixtures("clean_index")
    @pytest.mark.parametrize(
        "change",
        [
            lambda source: helpers.call_action(
                "package_patch", id=source["package_id"], private=True
            ),
            lambda source: helpers.call_action(
                "resource_patch",
                id=source["id"],
                mobility_data_standard=STANDARD + "gbfs",
            ),
        ],
        ids=["dataset made private", "format changed to GBFS"],
    )
    def test_no_file_is_stored_when_the_resource_changes_during_the_download(self, change):
        source = gtfs_resource()
        validation_id = sent("entry-1", resource_id=source["id"])
        client = converted_by_vaco("entry-1", b"netex zip")
        download = client.download_result

        def download_while_changed(href, destination):
            download(href, destination)
            change(source)

        client.download_result = download_while_changed
        converted_files = FakeConvertedFiles()

        result = poll_all(client, converted_files)

        assert result.finished == 1
        assert converted_files.stored == []
        assert converted_resources(source["package_id"]) == []
        assert row(validation_id).validation_status == "success"

    @pytest.mark.usefixtures("clean_index")
    def test_the_dataset_is_locked_while_its_file_is_stored_but_not_while_downloaded(self):
        source = gtfs_resource()
        sent("entry-1", resource_id=source["id"])
        client = converted_by_vaco("entry-1", b"netex zip")
        converted_files = FakeConvertedFiles()
        download, store = client.download_result, converted_files.store
        locked = {}

        def is_locked():
            # Another database connection, as a dataset save in the web service would use
            with model.Session.get_bind().connect() as other:
                try:
                    other.execute(
                        text("SELECT 1 FROM package WHERE id = :id FOR UPDATE NOWAIT"),
                        {"id": source["package_id"]},
                    )
                    return False
                except OperationalError:
                    return True
                finally:
                    other.rollback()

        def download_and_check(href, destination):
            locked["download"] = is_locked()
            download(href, destination)

        def store_and_check(key, path):
            locked["store"] = is_locked()
            return store(key, path)

        client.download_result = download_and_check
        converted_files.store = store_and_check

        poll_all(client, converted_files)

        assert locked == {"download": False, "store": True}
        assert len(converted_resources(source["package_id"])) == 1

    @pytest.mark.usefixtures("clean_index")
    @pytest.mark.parametrize(
        "download, bucket",
        [
            (VacoApiError("GET returned 404"), FakeConvertedFiles()),
            # The real ConvertedFiles, with S3 refusing the upload the way boto3 reports it
            (b"netex zip", ConvertedFiles("bucket", s3=RefusingS3())),
        ],
        ids=["download failed", "upload refused"],
    )
    def test_a_conversion_that_could_not_be_stored_is_tried_again(
        self, download, bucket
    ):
        source = gtfs_resource()
        validation_id = sent("entry-1", resource_id=source["id"])
        result_href = "https://vaco.example/packages/entry-1/gtfs2netex.fintraffic/result"
        client = FakeVacoClient(
            entries={"entry-1": entry("success", CONVERTED_TASKS)},
            links={"entry-1": {"gtfs2netex.fintraffic": {"result": {"href": result_href}}}},
            results={result_href: download},
        )

        result = poll_all(client, bucket)

        assert result.failed == 1
        validation = row(validation_id)
        assert not validation.complete
        assert validation.error
        assert validation.converted_file_checksum is None

    def test_a_finished_conversion_completes_without_storing_when_there_is_no_bucket(
        self,
    ):
        validation_id = sent("entry-1")
        result_href = "https://vaco.example/packages/entry-1/gtfs2netex.fintraffic/result"
        client = FakeVacoClient(
            entries={"entry-1": entry("success", CONVERTED_TASKS)},
            links={"entry-1": {"gtfs2netex.fintraffic": {"result": {"href": result_href}}}},
        )

        result = poll_all(client, None)

        assert result.finished == 1
        assert client.downloaded == []
        assert row(validation_id).complete

    def test_nothing_is_stored_when_vaco_made_no_file(self):
        validation_id = sent("entry-1")
        client = FakeVacoClient(
            entries={
                "entry-1": entry(
                    "failed",
                    {"gtfs.canonical": "success", "gtfs2netex.fintraffic": "failed"},
                )
            }
        )
        converted_files = FakeConvertedFiles()

        poll_all(client, converted_files)

        assert converted_files.stored == []
        assert row(validation_id).complete

    @pytest.mark.parametrize(
        "error",
        [requests.ConnectionError("no route"), VacoApiError("GET returned 502: boom")],
    )
    def test_a_failed_poll_is_tried_again_on_the_next_run(self, error):
        validation_id = sent("entry-1")

        result = poll_all(
            FakeVacoClient(entries={"entry-1": error}), FakeConvertedFiles()
        )

        assert result.failed == 1
        validation = row(validation_id)
        assert not validation.complete
        assert validation.error

    def test_only_unfinished_requests_from_the_last_7_days_are_polled(self):
        sent("recent")
        sent("old", submitted_at=datetime.now(timezone.utc) - timedelta(days=8))
        sent("finished", complete=True)
        model.Session.add(
            VacoEntry(
                "resource-not-sent",
                "package-id",
                datetime.now(timezone.utc),
                status="send_failed",
                complete=False,
            )
        )
        model.Session.commit()
        client = FakeVacoClient(
            entries={"recent": entry("processing", {"gtfs.canonical": "processing"})}
        )

        poll_all(client, FakeConvertedFiles())

        assert client.fetched == ["recent"]
