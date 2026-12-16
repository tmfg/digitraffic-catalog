import pytest
from ckan.plugins import toolkit
from ckan.tests import factories, helpers
from ckanext.digitraffic_core.tests.validators.test_dataset_validators import (
    create_dataset,
)
from ckanext.digitraffic_core.tests.vaco.test_submit import STANDARD, resource
from ckanext.digitraffic_core.vaco.converted_resources import (
    upsert_converted_resource,
)
from ckanext.digitraffic_core.vaco.submit import build_payload


@pytest.fixture
def editor_and_dataset():
    editor = factories.User()
    organization = factories.Organization(
        users=[{"name": editor["name"], "capacity": "editor"}]
    )
    dataset = create_dataset(
        organization,
        resources=[resource("https://feed.example/gtfs.zip", "gtfs", "GTFS")],
    )
    source = dataset["resources"][0]
    converted_id = upsert_converted_resource(
        source["id"],
        "gtfs2netex.fintraffic",
        "https://catalog.example/converted-files/a.zip",
        file_changed=True,
    )
    return editor, dataset["id"], source["id"], converted_id


def as_user(user, action, **data):
    return helpers.call_action(
        action, context={"user": user["name"], "ignore_auth": False}, **data
    )


def resources_of(package_id):
    return helpers.call_action("package_show", id=package_id)["resources"]


@pytest.mark.usefixtures("vaco_table", "clean_index", "with_plugins")
class TestConvertedResource:
    def test_an_editor_cannot_change_or_delete_it(self, editor_and_dataset):
        editor, _, _, converted_id = editor_and_dataset

        with pytest.raises(toolkit.NotAuthorized):
            as_user(editor, "resource_patch", id=converted_id, url="https://x.example")
        with pytest.raises(toolkit.NotAuthorized):
            as_user(editor, "resource_delete", id=converted_id)

    def test_an_editor_cannot_mark_a_resource_as_converted(self, editor_and_dataset):
        editor, _, source_id, _ = editor_and_dataset

        with pytest.raises(toolkit.ValidationError) as error:
            as_user(editor, "resource_patch", id=source_id, converted_from="other")

        assert "converted_from" in str(error.value.error_dict)

    def test_a_dataset_save_by_an_editor_keeps_it(self, editor_and_dataset):
        editor, package_id, source_id, converted_id = editor_and_dataset
        package = helpers.call_action("package_show", id=package_id)
        source = next(r for r in package["resources"] if r["id"] == source_id)

        as_user(
            editor,
            "package_update",
            **{**package, "notes_translated": {"en": "Changed"}, "resources": [source]},
        )

        assert converted_id in [r["id"] for r in resources_of(package_id)]
        shown = helpers.call_action("package_show", id=package_id)
        assert shown["notes_translated"]["en"] == "Changed"

    def test_a_second_copy_in_a_dataset_save_cannot_change_it(self, editor_and_dataset):
        editor, package_id, _, converted_id = editor_and_dataset
        package = helpers.call_action("package_show", id=package_id)
        converted = next(r for r in package["resources"] if r["id"] == converted_id)
        edited_copy = {**converted, "url": "https://attacker.example/a.zip"}

        as_user(
            editor,
            "package_update",
            **{**package, "resources": package["resources"] + [edited_copy]},
        )

        assert all(
            r["url"] == converted["url"]
            for r in resources_of(package_id)
            if r["id"] == converted_id
        )

    def test_saving_the_dataset_edit_form_keeps_the_conversion(
        self, editor_and_dataset
    ):
        editor, package_id, source_id, converted_id = editor_and_dataset
        package = helpers.call_action("package_show", id=package_id)
        del package["resources"]

        # The dataset's edit form sends no resources
        as_user(
            editor,
            "package_update",
            **{**package, "notes_translated": {"en": "Changed"}},
        )

        shown = helpers.call_action("package_show", id=package_id)
        assert shown["notes_translated"]["en"] == "Changed"
        assert [r["id"] for r in shown["resources"]] == [source_id, converted_id]

    def test_an_editor_can_reorder_the_resources(self, editor_and_dataset):
        editor, package_id, source_id, converted_id = editor_and_dataset

        as_user(
            editor,
            "package_resource_reorder",
            id=package_id,
            order=[converted_id, source_id],
        )

        assert [r["id"] for r in resources_of(package_id)] == [converted_id, source_id]

    def test_a_sysadmin_can_delete_it(self, editor_and_dataset):
        _, package_id, _, converted_id = editor_and_dataset
        sysadmin = factories.Sysadmin()

        as_user(sysadmin, "resource_delete", id=converted_id)

        assert converted_id not in [r["id"] for r in resources_of(package_id)]

    @pytest.mark.parametrize("way", ["edit form", "organization bulk action"])
    def test_making_the_dataset_private_deletes_it(self, editor_and_dataset, way):
        editor, package_id, source_id, converted_id = editor_and_dataset
        if way == "edit form":
            package = helpers.call_action("package_show", id=package_id)
            del package["resources"]
            as_user(editor, "package_update", **{**package, "private": True})
        else:
            helpers.call_action(
                "bulk_update_private",
                datasets=[package_id],
                org_id=helpers.call_action("package_show", id=package_id)["owner_org"],
            )

        assert [r["id"] for r in resources_of(package_id)] == [source_id]

    def test_it_is_deleted_with_its_original(self, editor_and_dataset):
        editor, package_id, source_id, converted_id = editor_and_dataset

        as_user(editor, "resource_delete", id=source_id)

        remaining = [r["id"] for r in resources_of(package_id)]
        assert source_id not in remaining
        assert converted_id not in remaining

    @pytest.mark.parametrize(
        "standard, kept", [("gtfs", True), ("netex", False), ("gbfs", False)]
    )
    def test_it_is_deleted_when_its_original_is_no_longer_converted_to_it(
        self, editor_and_dataset, standard, kept
    ):
        editor, package_id, source_id, converted_id = editor_and_dataset

        as_user(
            editor,
            "resource_patch",
            id=source_id,
            mobility_data_standard=STANDARD + standard,
        )

        assert (converted_id in [r["id"] for r in resources_of(package_id)]) == kept

    def test_it_is_deleted_when_its_originals_format_changes_from_gtfs(self):
        # Recognised as GTFS only by its format, not its mobility data standard
        dataset = create_dataset(
            factories.Organization(),
            resources=[resource("https://feed.example/gtfs.zip", "other", "GTFS")],
        )
        source = dataset["resources"][0]
        converted_id = upsert_converted_resource(
            source["id"],
            "gtfs2netex.fintraffic",
            "https://catalog.example/converted-files/a.zip",
            file_changed=True,
        )

        helpers.call_action("resource_patch", id=source["id"], format="XML")

        assert converted_id not in [r["id"] for r in resources_of(dataset["id"])]

    def test_it_is_sent_for_validation_but_not_converted_again(self):
        payload = build_payload(
            {"id": "dataset", "name": "dataset"},
            {"id": "netex", "url": "https://x.example/a.zip", "converted_from": "gtfs"},
            "netex",
            "9000001-1",
            "Operator",
            "netex",
        )

        assert payload["validations"] == [{"name": "netex.entur"}]
        assert "conversions" not in payload
