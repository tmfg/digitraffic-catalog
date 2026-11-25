"""Migration a0e6e1aa79ae moves LDK's inline dataset contact points into organisation contacts."""

import importlib
import json

import pytest
from ckan import model
from ckan.tests import factories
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

    def test_named_persons_invalid_entries_and_entries_without_an_organisation_are_deleted(self):
        # given
        organization = factories.Organization()
        person = inline_entry(contact_point_type=INDIVIDUAL_TYPE, fn="Matti", has_email="matti@example.com")
        only_deleted = inline_dataset(organization, [person, inline_entry(has_email="not an e-mail")])
        mixed = inline_dataset(organization, [person, inline_entry()])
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
