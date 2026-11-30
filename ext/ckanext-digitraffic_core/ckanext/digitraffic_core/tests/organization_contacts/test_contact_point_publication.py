"""Linked contacts are resolved on every read, and their id is shown only to those who may edit."""

import json
from unittest import mock

import pytest
from ckan import model
from ckan.tests import factories, helpers
from ckan.plugins.toolkit import url_for
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import DCAT

import ckanext.digitraffic_core.search.contact_point_publication as contact_point_publication
from ckanext.digitraffic_core.search.search import before_dataset_index
from ckanext.digitraffic_core.orm_model.organization_contact_repository import (
    OrganizationContactRepository,
)
from ckanext.digitraffic_core.tests.organization_contacts.contact_test_util import (
    INDIVIDUAL_TYPE,
    inline_entry,
    linked_dataset,
    organization_contact,
    reindex,
    store_contact_point,
)

VCARD = Namespace("http://www.w3.org/2006/vcard/ns#")
VCARD_ORGANIZATION = "http://www.w3.org/2006/vcard/ns#Organization"
NO_REINDEX = "ckanext.digitraffic_core.actions.organization_contact.reindex_datasets"


def show_as(user, dataset_id: str, **params) -> dict:
    return helpers.call_action("package_show", context={"user": user, "ignore_auth": False}, id=dataset_id, **params)


def search_as(user, dataset_id: str, **params) -> dict:
    results = helpers.call_action(
        "package_search", context={"user": user, "ignore_auth": False}, fq=f'id:"{dataset_id}"', **params
    )["results"]
    assert len(results) == 1
    return results[0]


def default_schema_contact_point(dataset_dict: dict) -> list[dict]:
    """
    The contact points of a default-schema dict: package_show keeps a top-level list, package_search
    the stored JSON in an `extras` item.
    """
    if isinstance(dataset_dict.get("contact_point"), list):
        return dataset_dict["contact_point"]
    return json.loads(next(extra["value"] for extra in dataset_dict["extras"] if extra["key"] == "contact_point"))


@pytest.fixture
def published():
    """
    A public dataset of an organisation with an admin and an editor, linking one full contact.
    """
    admin, editor, outsider = factories.User(), factories.User(), factories.User()
    organization = factories.Organization(
        users=[{"name": admin["name"], "capacity": "admin"}, {"name": editor["name"], "capacity": "editor"}]
    )
    contact = organization_contact(
        organization, fn="Asiakaspalvelu", has_email="info@example.com", has_telephone="+358401234567"
    )
    dataset = linked_dataset(organization, contact)
    return {
        "organization": organization,
        "contact": contact,
        "dataset": dataset,
        "admin": admin["name"],
        "editor": editor["name"],
        "outsider": outsider["name"],
        "sysadmin": factories.Sysadmin()["name"],
    }


@pytest.mark.usefixtures("clean_db", "clean_index", "with_plugins")
class TestContactPointPublication:
    def test_anonymous_reader_gets_the_contact_without_its_id(self, published):
        # when
        shown = show_as("", published["dataset"]["id"])

        # then
        assert shown["contact_point"] == [
            {
                "contact_point_type": VCARD_ORGANIZATION,
                "fn": "Asiakaspalvelu",
                "has_email": "info@example.com",
                "has_telephone": "+358 40 1234567",
            }
        ]

    def test_a_person_is_shown_with_the_current_title_of_their_affiliation(self, published):
        # given
        consultancy = factories.Organization(title="Konsultointi Oy")
        person = organization_contact(
            published["organization"],
            contact_point_type=INDIVIDUAL_TYPE,
            fn="Maija Konsultti",
            has_email="maija@example.com",
            affiliation=consultancy["id"],
        )
        dataset = linked_dataset(published["organization"], person)
        helpers.call_action("organization_patch", id=consultancy["id"], title="Konsultointi Oyj")

        # when
        shown = show_as("", dataset["id"])
        found = search_as("", dataset["id"])

        # then
        expected = {
            "contact_point_type": INDIVIDUAL_TYPE,
            "fn": "Maija Konsultti",
            "has_email": "maija@example.com",
            "affiliation": consultancy["id"],
            "affiliation_title": "Konsultointi Oyj",
        }
        assert shown["contact_point"] == [expected]
        assert found["contact_point"] == [expected]

    def test_the_index_text_names_the_affiliation_by_title_without_ids(self, published):
        # given
        consultancy = factories.Organization(title="Konsultointi Oy")
        person = organization_contact(
            published["organization"],
            contact_point_type=INDIVIDUAL_TYPE,
            fn="Maija Konsultti",
            has_email="maija@example.com",
            affiliation=consultancy["id"],
        )
        dataset = linked_dataset(published["organization"], person)
        indexed = helpers.call_action("package_show", context={"ignore_auth": True}, id=dataset["id"])

        # when
        text = before_dataset_index({"validated_data_dict": json.dumps(indexed)})["contact_point"].split("\n")

        # then
        assert {"Konsultointi Oy", "Maija Konsultti", "maija@example.com"} <= set(text)
        assert consultancy["id"] not in text
        assert person["id"] not in text

    def test_an_affiliation_that_is_no_longer_an_active_organisation_is_left_out(self, published):
        # given
        consultancy = factories.Organization()
        person = organization_contact(
            published["organization"],
            contact_point_type=INDIVIDUAL_TYPE,
            fn="Matti Konsultti",
            has_email="matti@example.com",
            affiliation=consultancy["id"],
        )
        dataset = linked_dataset(published["organization"], person)
        helpers.call_action("organization_delete", id=consultancy["id"])

        # when
        (entry,) = show_as("", dataset["id"])["contact_point"]

        # then
        assert entry["contact_point_type"] == INDIVIDUAL_TYPE
        assert "affiliation" not in entry
        assert "affiliation_title" not in entry

    @pytest.mark.parametrize("role", ["editor", "admin", "sysadmin"])
    def test_those_who_may_edit_get_the_id(self, published, role):
        # when
        shown = show_as(published[role], published["dataset"]["id"])

        # then
        assert shown["contact_point"][0]["organization_contact"] == published["contact"]["id"]

    def test_logged_in_reader_who_may_not_edit_gets_no_id(self, published):
        # when / then
        assert "organization_contact" not in show_as(published["outsider"], published["dataset"]["id"])["contact_point"][0]

    @pytest.mark.parametrize("role", ["anonymous", "outsider", "editor", "sysadmin"])
    def test_search_results_never_carry_the_id(self, published, role):
        # given
        user = "" if role == "anonymous" else published[role]

        # when
        found = search_as(user, published["dataset"]["id"])

        # then
        assert found["contact_point"][0]["has_email"] == "info@example.com"
        assert "organization_contact" not in found["contact_point"][0]

    def test_default_schema_show_and_search_are_resolved_without_ids(self, published):
        # when
        shown = show_as("", published["dataset"]["id"], use_default_schema=True)
        found = search_as("", published["dataset"]["id"], use_default_schema=True)

        # then
        for result in (shown, found):
            entries = default_schema_contact_point(result)
            assert entries[0]["has_email"] == "info@example.com"
            assert "organization_contact" not in entries[0]

    def test_dataset_dicts_asked_for_through_fl_carry_no_ids(self, published):
        # when
        found = search_as("", published["dataset"]["id"], fl="id,validated_data_dict,data_dict")

        # then
        validated = json.loads(found["validated_data_dict"])
        assert validated["contact_point"][0]["has_email"] == "info@example.com"
        assert "organization_contact" not in validated["contact_point"][0]
        assert published["contact"]["id"] not in found["data_dict"]

    def test_cached_dataset_shows_the_current_contact_before_reindexing(self, published):
        # given: the index still holds the old values
        with mock.patch(NO_REINDEX, return_value=[]):
            helpers.call_action(
                "organization_contact_update",
                id=published["contact"]["id"],
                fn="Avoin data",
                has_email="data@example.com",
            )

        # when
        shown = show_as("", published["dataset"]["id"])

        # then
        assert shown["contact_point"][0]["has_email"] == "data@example.com"

    def test_the_index_keeps_the_id_for_editors(self, published):
        # given
        reindex(published["dataset"]["id"])

        # when: served from the search index's cached copy
        shown = show_as(published["editor"], published["dataset"]["id"])

        # then
        assert shown["contact_point"][0]["organization_contact"] == published["contact"]["id"]

    def test_link_to_a_missing_contact_is_left_out_and_logged_without_values(self, published):
        # given
        organization = published["organization"]
        second = organization_contact(organization, fn="Toinen", has_email="second@example.com")
        dataset = linked_dataset(organization, published["contact"], second)
        repository = OrganizationContactRepository(model.Session)
        repository.delete(repository.contact(second["id"]))
        model.Session.commit()

        # when
        with mock.patch.object(contact_point_publication.log, "warning") as warning:
            shown = show_as("", dataset["id"])

        # then
        assert [entry["has_email"] for entry in shown["contact_point"]] == ["info@example.com"]
        logged = " ".join(str(arg) for call in warning.call_args_list for arg in call.args)
        assert second["id"] in logged
        assert "second@example.com" not in logged

    def test_an_entry_that_is_not_a_link_is_not_published(self, published):
        # given
        link = {"organization_contact": published["contact"]["id"]}
        store_contact_point(published["dataset"]["id"], [inline_entry(fn="Matti", has_email="matti@example.com"), link])
        reindex(published["dataset"]["id"])

        # when
        shown = show_as("", published["dataset"]["id"])

        # then
        assert [entry["has_email"] for entry in shown["contact_point"]] == [published["contact"]["has_email"]]

    def test_rdf_publishes_the_current_contact(self, published):
        # given
        helpers.call_action(
            "organization_contact_update", id=published["contact"]["id"], fn="Avoin data", has_email="data@example.com"
        )

        # when
        turtle = helpers.call_action(
            "dcat_dataset_show", context={"user": "", "ignore_auth": False}, id=published["dataset"]["id"], format="ttl"
        )

        # then
        graph = Graph().parse(data=turtle, format="turtle")
        contact_refs = list(graph.objects(None, DCAT.contactPoint))
        assert len(contact_refs) == 1
        assert str(graph.value(contact_refs[0], VCARD.fn)) == "Avoin data"
        assert graph.value(contact_refs[0], VCARD.hasEmail) == URIRef("mailto:data@example.com")

    def test_only_linked_contacts_are_public(self, app, published):
        # given: three contacts, one linked by a public dataset
        organization = published["organization"]
        organization_contact(organization, fn="Sisäinen A", has_email="internal-a@example.com")
        organization_contact(organization, fn="Sisäinen B", has_email="internal-b@example.com")

        # when
        dataset_page = app.get(url_for("dataset.read", id=published["dataset"]["name"])).body
        searched = helpers.call_action("package_search", context={"user": "", "ignore_auth": False})
        organization_shown = helpers.call_action(
            "organization_show", context={"user": "", "ignore_auth": False}, id=organization["id"]
        )
        organization_pages = app.get(url_for("organization.read", id=organization["name"])).body + app.get(
            url_for("organization.about", id=organization["name"])
        ).body

        # then
        assert "info@example.com" in dataset_page
        public = dataset_page + json.dumps(searched) + json.dumps(organization_shown) + organization_pages
        assert "internal-a@example.com" not in public
        assert "internal-b@example.com" not in public
        assert "info@example.com" not in json.dumps(organization_shown) + organization_pages
