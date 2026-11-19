import pytest
from ckan.plugins import toolkit
from ckan.tests import factories, helpers
from ckanext.digitraffic_core.tests.validators.test_dataset_validators import (
    create_dataset,
)
from ckanext.digitraffic_core.tests.vaco.test_submit import resource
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


@pytest.mark.usefixtures("vaco_table", "clean_index", "with_plugins")
class TestConvertedResource:
    def test_an_editor_cannot_mark_a_resource_as_converted(self, editor_and_dataset):
        editor, _, source_id, _ = editor_and_dataset

        with pytest.raises(toolkit.ValidationError) as error:
            as_user(editor, "resource_patch", id=source_id, converted_from="other")

        assert "converted_from" in str(error.value.error_dict)

    def test_it_is_sent_for_validation_but_not_converted_again(self):
        payload = build_payload(
            {"id": "dataset", "name": "dataset"},
            {"id": "netex", "url": "https://x.example/a.zip", "converted_from": "gtfs"},
            "netex",
            "9000001-1",
            "Operator",
        )

        assert payload["validations"] == [{"name": "netex.entur"}]
        assert "conversions" not in payload
