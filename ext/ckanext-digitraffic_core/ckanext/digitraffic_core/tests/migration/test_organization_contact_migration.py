"""Migration a0e6e1aa79ae moves LDK's inline dataset contact points into organisation contacts."""

import importlib
import json
import logging

import pytest
from ckan import model
from ckan.tests import factories
from ckanext.digitraffic_core.organization_contacts.contact_kind import ContactKind
from ckanext.digitraffic_core.orm_model.organization_contact import OrganizationContactRow
from ckanext.digitraffic_core.orm_model.organization_contact_repository import (
    OrganizationContactRepository,
)
from ckanext.digitraffic_core.tests.organization_contacts.contact_test_util import (
    INDIVIDUAL_TYPE,
    ORGANIZATION_TYPE,
    inline_entry,
    linked_dataset,
    store_contact_point,
)

migration = importlib.import_module(
    "ckanext.digitraffic_core.migration.digitraffic_core.versions.a0e6e1aa79ae_organisation_contacts"
)


def inline_dataset(organization: dict, entries: list[dict]) -> dict:
    """
    A dataset of `organization` with contact points as they were before the migration.
    """
    dataset = linked_dataset(organization)
    store_contact_point(dataset["id"], entries)
    return dataset


def as_before_the_migration() -> None:
    model.Session.query(OrganizationContactRow).delete()
    model.Session.commit()


def stored(dataset_id: str):
    model.Session.expire_all()
    value = model.Package.get(dataset_id).extras.get("contact_point")
    return None if value is None else json.loads(value)


def contacts_of(organization: dict):
    return OrganizationContactRepository(model.Session).contacts_of(organization["id"])


@pytest.mark.usefixtures("clean_db", "clean_index", "with_plugins")
class TestOrganizationContactMigration:
    def test_company_entries_become_one_contact_per_identity_and_links(self):
        # given
        organization = factories.Organization()
        first = inline_dataset(
            organization,
            [inline_entry(has_telephone="+358 40 1234567"), inline_entry(fn="Avoin data", has_email="data@example.com")],
        )
        second = inline_dataset(
            organization,
            [
                inline_entry(
                    fn=" ASIAKASPALVELU", has_email="Info@Example.com", has_telephone="+358 50 7654321", locality="Helsinki"
                )
            ],
        )
        modified_before = model.Package.get(first["id"]).metadata_modified
        as_before_the_migration()

        # when
        migration.link_contact_points(model.Session.connection())

        # then
        customer_service, open_data = contacts_of(organization)
        assert (customer_service.name, customer_service.email) == ("Asiakaspalvelu", "info@example.com")
        assert (customer_service.telephone, customer_service.locality) == ("+358 40 1234567", "Helsinki")
        assert stored(first["id"]) == [
            {"organization_contact": customer_service.id},
            {"organization_contact": open_data.id},
        ]
        assert stored(second["id"]) == [{"organization_contact": customer_service.id}]
        assert model.Package.get(first["id"]).metadata_modified == modified_before

    def test_invalid_entries_and_entries_without_an_organisation_are_deleted(self):
        # given
        organization = factories.Organization()
        only_deleted = inline_dataset(
            organization, [inline_entry(has_email="not an e-mail"), inline_entry(contact_point_type="urn:unknown")]
        )
        mixed = inline_dataset(organization, [inline_entry(fn=None), inline_entry()])
        orphan = inline_dataset(factories.Organization(), [inline_entry(fn="Orpo", has_email="orphan@example.com")])
        model.Package.get(orphan["id"]).owner_org = None
        as_before_the_migration()

        # when
        migration.link_contact_points(model.Session.connection())

        # then
        (contact,) = contacts_of(organization)
        assert contact.email == "info@example.com"
        assert stored(only_deleted["id"]) is None
        assert stored(mixed["id"]) == [{"organization_contact": contact.id}]
        assert stored(orphan["id"]) is None
        assert model.Session.query(OrganizationContactRow).count() == 1

    def test_urls_a_uri_cannot_contain_are_percent_encoded_or_dropped_and_the_contact_kept(self):
        # given
        organization = factories.Organization()
        inline_dataset(
            organization,
            [
                inline_entry(fn="Spaced", has_email="spaced@example.com", has_url="https://example.com/contact page"),
                inline_entry(fn="Hostless", has_email="hostless@example.com", has_url="https://:443/contact"),
                inline_entry(
                    fn="Valid",
                    has_email="valid@example.com",
                    has_url="https://example.com:8080/c%20p?source=https://other.example/file",
                ),
            ],
        )
        as_before_the_migration()

        # when
        migration.link_contact_points(model.Session.connection())

        # then
        urls = {contact.name: contact.url for contact in contacts_of(organization)}
        assert urls == {
            "Spaced": "https://example.com/contact%20page",
            "Hostless": None,
            "Valid": "https://example.com:8080/c%20p?source=https://other.example/file",
        }

    def test_persons_become_person_contacts_affiliated_by_organisation_title(self, caplog):
        # given
        organization = factories.Organization()
        consultancy = factories.Organization(title="Konsultointi Oy")
        factories.Organization(title="Kaksoisnimi Oy")
        factories.Organization(title="kaksoisnimi oy")
        dataset = inline_dataset(
            organization,
            [
                inline_entry(
                    contact_point_type=INDIVIDUAL_TYPE,
                    fn="Maija Konsultti",
                    has_email="maija@example.com",
                    organization_name="  konsultointi   OY ",
                ),
                inline_entry(
                    contact_point_type=INDIVIDUAL_TYPE,
                    fn="Matti Vapaa",
                    has_email="matti@example.com",
                    organization_name="Tuntematon Oy",
                ),
                inline_entry(
                    contact_point_type=INDIVIDUAL_TYPE,
                    fn="Liisa Kaksoinen",
                    has_email="liisa@example.com",
                    organization_name="Kaksoisnimi Oy",
                ),
                inline_entry(contact_point_type=INDIVIDUAL_TYPE, fn="Pekka", has_email="pekka@example.com"),
            ],
        )
        as_before_the_migration()

        # when
        with caplog.at_level(logging.INFO, logger="alembic.digitraffic_core"):
            migration.link_contact_points(model.Session.connection())

        # then
        by_name = {contact.name: contact for contact in contacts_of(organization)}
        assert {contact.kind for contact in by_name.values()} == {ContactKind.INDIVIDUAL}
        assert by_name["Maija Konsultti"].affiliation_id == consultancy["id"]
        assert by_name["Matti Vapaa"].affiliation_id is None
        assert by_name["Liisa Kaksoinen"].affiliation_id is None
        assert by_name["Pekka"].affiliation_id is None
        assert len(stored(dataset["id"])) == 4
        assert "affiliations_unmatched=2" in caplog.text

    def test_the_first_kind_of_an_identity_wins(self):
        # given
        organization = factories.Organization()
        inline_dataset(organization, [inline_entry(contact_point_type=INDIVIDUAL_TYPE)])
        inline_dataset(organization, [inline_entry()])
        as_before_the_migration()

        # when
        migration.link_contact_points(model.Session.connection())

        # then
        (contact,) = contacts_of(organization)
        assert contact.kind is ContactKind.INDIVIDUAL

    def test_downgrade_puts_the_contacts_back_inline(self):
        # given
        organization = factories.Organization()
        dataset = inline_dataset(organization, [inline_entry(has_telephone="+358 40 1234567")])
        as_before_the_migration()
        migration.link_contact_points(model.Session.connection())

        # when
        migration.inline_contact_points(model.Session.connection())

        # then
        assert stored(dataset["id"]) == [
            {
                "contact_point_type": ORGANIZATION_TYPE,
                "fn": "Asiakaspalvelu",
                "has_email": "info@example.com",
                "has_telephone": "+358 40 1234567",
            }
        ]

    def test_downgrade_puts_a_person_back_with_the_affiliation_title(self):
        # given
        organization = factories.Organization()
        factories.Organization(title="Konsultointi Oy")
        person = inline_entry(
            contact_point_type=INDIVIDUAL_TYPE, fn="Maija Konsultti", organization_name="Konsultointi Oy"
        )
        dataset = inline_dataset(organization, [person])
        as_before_the_migration()
        migration.link_contact_points(model.Session.connection())

        # when
        migration.inline_contact_points(model.Session.connection())

        # then
        assert stored(dataset["id"]) == [person]
