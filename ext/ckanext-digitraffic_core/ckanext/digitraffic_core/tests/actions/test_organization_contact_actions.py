"""The `organization_contact_*` actions: values, errors, re-indexing and the deletion rule."""

import pytest
from unittest import mock

from ckan.lib import search
from ckan.logic import NotFound, ValidationError
from ckan.tests import factories, helpers
from ckanext.digitraffic_core.tests.organization_contacts.contact_test_util import (
    FINLAND,
    linked_dataset,
    organization_contact,
)


def contacts_of(organization: dict) -> list[dict]:
    return helpers.call_action("organization_contact_list", organization_id=organization["id"])


@pytest.mark.usefixtures("clean_db", "clean_index", "with_plugins")
class TestCreate:
    def test_creates_a_contact_with_the_contact_point_keys(self):
        # given
        organization = factories.Organization()

        # when
        created = organization_contact(
            organization,
            fn="Asiakaspalvelu",
            has_email="info@example.com",
            has_telephone="+358401234567",
            has_url="https://example.com",
            street_address="Testikatu 1",
            locality="Helsinki",
            postal_code="00100",
            region="Uusimaa",
            country_name=FINLAND,
        )

        # then
        assert created["id"]
        assert created == {
            "id": created["id"],
            "fn": "Asiakaspalvelu",
            "has_email": "info@example.com",
            "has_telephone": "+358 40 1234567",
            "has_url": "https://example.com",
            "street_address": "Testikatu 1",
            "locality": "Helsinki",
            "postal_code": "00100",
            "region": "Uusimaa",
            "country_name": FINLAND,
        }
        assert contacts_of(organization) == [created]

    @pytest.mark.parametrize(
        "fields, error_key",
        [
            ({"has_email": "not-an-email"}, "has_email"),
            ({"has_email": ""}, "has_email"),
            ({"fn": ""}, "fn"),
            ({"has_telephone": "1234567"}, "has_telephone"),
            ({"has_url": "example.com"}, "has_url"),
        ],
    )
    def test_invalid_field_is_reported_on_its_form_key(self, fields, error_key):
        # given
        organization = factories.Organization()

        # when / then
        with pytest.raises(ValidationError) as raised:
            organization_contact(organization, **fields)
        assert error_key in raised.value.error_dict
        assert contacts_of(organization) == []

    def test_country_outside_the_vocabulary_is_refused(self):
        # given
        organization = factories.Organization()

        # when / then
        with pytest.raises(ValidationError, match="does not belong to") as raised:
            organization_contact(organization, country_name="phrygia")
        assert "country_name" in raised.value.error_dict

    def test_duplicate_contact_is_refused(self):
        # given
        organization = factories.Organization()
        organization_contact(organization)

        # when / then
        with pytest.raises(ValidationError) as raised:
            organization_contact(organization, fn=" ASIAKASPALVELU", has_email="Info@Example.com")
        assert {"fn", "has_email"} & set(raised.value.error_dict)
        assert len(contacts_of(organization)) == 1

    def test_unknown_organisation(self):
        # when / then
        with pytest.raises(NotFound):
            helpers.call_action(
                "organization_contact_create", organization_id="no-such-org", fn="A", has_email="a@example.com"
            )


@pytest.mark.usefixtures("clean_db", "clean_index", "with_plugins")
class TestUpdate:
    def test_changes_the_stored_values(self):
        # given
        organization = factories.Organization()
        contact = organization_contact(organization)

        # when
        helpers.call_action("organization_contact_update", id=contact["id"], fn="Avoin data", has_email="data@example.com")

        # then
        assert [(c["fn"], c["has_email"]) for c in contacts_of(organization)] == [("Avoin data", "data@example.com")]

    def test_linking_datasets_show_and_find_the_new_values_without_being_saved(self):
        # given
        organization = factories.Organization()
        contact = organization_contact(organization)
        dataset = linked_dataset(organization, contact)
        modified_before = helpers.call_action("package_show", id=dataset["id"])["metadata_modified"]

        # when
        helpers.call_action("organization_contact_update", id=contact["id"], fn="Avoin data", has_email="data@example.com")

        # then
        shown = helpers.call_action("package_show", id=dataset["id"])
        assert shown["contact_point"][0]["has_email"] == "data@example.com"
        assert shown["metadata_modified"] == modified_before
        found = helpers.call_action("package_search", q="id:{}".format(dataset["id"]))["results"][0]
        assert found["contact_point"][0]["has_email"] == "data@example.com"

    def test_a_failing_reindex_does_not_undo_the_update_or_stop_the_others(self):
        # given
        organization = factories.Organization()
        contact = organization_contact(organization)
        first = linked_dataset(organization, contact)
        second = linked_dataset(organization, contact)
        original = search.rebuild

        def rebuild(name, *args, **kwargs):
            if name == first["name"]:
                raise search.SearchIndexError("simulated failure")
            return original(name, *args, **kwargs)

        # when
        with mock.patch.object(search, "rebuild", rebuild):
            updated = helpers.call_action(
                "organization_contact_update", id=contact["id"], fn="Avoin data", has_email="data@example.com"
            )

        # then
        assert updated["has_email"] == "data@example.com"
        found = helpers.call_action("package_search", fq=f'id:"{second["id"]}"')["results"][0]
        assert found["contact_point"][0]["has_email"] == "data@example.com"

    def test_datasets_linking_another_contact_are_not_affected(self):
        # given
        organization = factories.Organization()
        contact = organization_contact(organization)
        other = organization_contact(organization, fn="Avoin data", has_email="data@example.com")
        dataset = linked_dataset(organization, other)

        # when
        helpers.call_action("organization_contact_update", id=contact["id"], fn="Muutettu", has_email="new@example.com")

        # then
        assert helpers.call_action("package_show", id=dataset["id"])["contact_point"][0]["has_email"] == "data@example.com"

    def test_invalid_values_are_refused(self):
        # given
        organization = factories.Organization()
        contact = organization_contact(organization)

        # when / then
        with pytest.raises(ValidationError) as raised:
            helpers.call_action("organization_contact_update", id=contact["id"], fn="Asiakaspalvelu", has_email="nope")
        assert "has_email" in raised.value.error_dict

    def test_unknown_contact(self):
        # when / then
        with pytest.raises(NotFound):
            helpers.call_action("organization_contact_update", id="no-such-contact", fn="A", has_email="a@example.com")


@pytest.mark.usefixtures("clean_db", "clean_index", "with_plugins")
class TestDelete:
    def test_unlinked_contact_is_deleted(self):
        # given
        organization = factories.Organization()
        contact = organization_contact(organization)

        # when
        helpers.call_action("organization_contact_delete", id=contact["id"])

        # then
        assert contacts_of(organization) == []

    def test_contact_linked_by_a_dataset_is_kept_and_the_dataset_listed(self):
        # given
        organization = factories.Organization()
        contact = organization_contact(organization)
        dataset = linked_dataset(organization, contact)

        # when / then
        with pytest.raises(ValidationError, match=dataset["name"]):
            helpers.call_action("organization_contact_delete", id=contact["id"])
        assert [c["id"] for c in contacts_of(organization)] == [contact["id"]]

    def test_trashed_dataset_blocks_until_purged(self):
        # given
        organization = factories.Organization()
        contact = organization_contact(organization)
        dataset = linked_dataset(organization, contact)
        helpers.call_action("package_delete", id=dataset["id"])

        # when / then
        with pytest.raises(ValidationError) as raised:
            helpers.call_action("organization_contact_delete", id=contact["id"])
        message = str(raised.value.error_dict)
        assert dataset["name"] in message
        assert "deleted" in message

        # when
        helpers.call_action("dataset_purge", id=dataset["id"])
        helpers.call_action("organization_contact_delete", id=contact["id"])

        # then
        assert contacts_of(organization) == []

    def test_unknown_contact(self):
        # when / then
        with pytest.raises(NotFound):
            helpers.call_action("organization_contact_delete", id="no-such-contact")


@pytest.mark.usefixtures("clean_db", "clean_index", "with_plugins")
class TestList:
    def test_lists_only_the_organisations_contacts_ordered_by_name(self):
        # given
        organization, other = factories.Organization(), factories.Organization()
        b = organization_contact(organization, fn="B", has_email="b@example.com")
        a = organization_contact(organization, fn="A", has_email="a@example.com")
        organization_contact(other, fn="C", has_email="c@example.com")

        # when / then
        assert [c["id"] for c in contacts_of(organization)] == [a["id"], b["id"]]

    def test_organisation_actions_show_no_contacts(self):
        # given
        organization = factories.Organization()
        organization_contact(organization, fn="Salainen", has_email="secret@example.com")

        # when
        shown = helpers.call_action("organization_show", id=organization["id"])
        listed = helpers.call_action("organization_list", all_fields=True, include_extras=True)

        # then
        assert "secret@example.com" not in str(shown)
        assert "secret@example.com" not in str(listed)
        assert "Salainen" not in str(shown) + str(listed)
