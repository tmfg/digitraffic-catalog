"""`OrganizationContactRepository` against the database: storage and uniqueness."""

import pytest
from ckan import model
from ckan.tests import factories, helpers
from ckanext.digitraffic_core.organization_contacts.exceptions import (
    DuplicateOrganizationContact,
    UnknownOrganizationContact,
)
from ckanext.digitraffic_core.organization_contacts.organization_contact import OrganizationContact
from ckanext.digitraffic_core.orm_model.organization_contact_repository import (
    OrganizationContactRepository,
)


@pytest.fixture
def repository():
    return OrganizationContactRepository(model.Session)


def new_contact(organization_id: str, name: str = "Asiakaspalvelu", email: str = "info@example.com", **fields):
    return OrganizationContact(None, organization_id, name, email, **fields)


@pytest.mark.usefixtures("clean_db", "clean_index", "with_plugins")
class TestOrganizationContactRepository:
    def test_add_returns_the_contact_with_an_id_from_the_database(self, repository):
        # given
        organization = factories.Organization()

        # when
        stored = repository.add(new_contact(organization["id"], telephone="+358401234567"))

        # then
        assert stored.id
        assert repository.contact(stored.id) == stored

    def test_unknown_contact(self, repository):
        # when / then
        with pytest.raises(UnknownOrganizationContact):
            repository.contact("no-such-contact")

    def test_same_identity_twice_in_one_organisation_is_refused(self, repository):
        # given
        organization = factories.Organization()
        first = repository.add(new_contact(organization["id"]))
        model.Session.commit()

        # when / then
        with pytest.raises(DuplicateOrganizationContact):
            repository.add(new_contact(organization["id"], name=" asiakaspalvelu ", email="INFO@example.com"))
        model.Session.rollback()
        assert repository.contacts_of(organization["id"]) == [first]

    def test_same_identity_in_another_organisation_is_allowed(self, repository):
        # given
        one, other = factories.Organization(), factories.Organization()
        repository.add(new_contact(one["id"]))

        # when
        stored = repository.add(new_contact(other["id"]))

        # then
        assert stored.organization_id == other["id"]

    def test_update_to_another_contacts_identity_is_refused(self, repository):
        # given
        organization = factories.Organization()
        repository.add(new_contact(organization["id"], email="first@example.com"))
        second = repository.add(new_contact(organization["id"], email="second@example.com"))

        # when / then
        with pytest.raises(DuplicateOrganizationContact):
            repository.update(OrganizationContact(second.id, organization["id"], "Asiakaspalvelu", "First@example.com"))

    def test_update_stores_new_values(self, repository):
        # given
        organization = factories.Organization()
        stored = repository.add(new_contact(organization["id"]))

        # when
        repository.update(OrganizationContact(stored.id, organization["id"], "Avoin data", "data@example.com"))

        # then
        assert repository.contact(stored.id).name == "Avoin data"

    def test_contacts_by_id_returns_only_the_requested(self, repository):
        # given
        organization = factories.Organization()
        one = repository.add(new_contact(organization["id"], email="one@example.com"))
        repository.add(new_contact(organization["id"], email="two@example.com"))

        # when
        found = repository.contacts_by_id([one.id, "no-such-contact"])

        # then
        assert found == {one.id: one}

    def test_contacts_of_returns_only_that_organisations_contacts_ordered_by_name(self, repository):
        # given
        one, other, empty = factories.Organization(), factories.Organization(), factories.Organization()
        b = repository.add(new_contact(one["id"], name="B", email="b@example.com"))
        a = repository.add(new_contact(one["id"], name="A", email="a@example.com"))
        repository.add(new_contact(other["id"], name="C", email="c@example.com"))

        # when / then
        assert repository.contacts_of(one["id"]) == [a, b]
        assert repository.contacts_of(empty["id"]) == []

    def test_delete(self, repository):
        # given
        organization = factories.Organization()
        stored = repository.add(new_contact(organization["id"]))

        # when
        repository.delete(stored)

        # then
        with pytest.raises(UnknownOrganizationContact):
            repository.contact(stored.id)

    def test_purging_the_organisation_removes_its_contacts(self, repository):
        # given
        organization = factories.Organization()
        stored = repository.add(new_contact(organization["id"]))
        model.Session.commit()

        # when
        helpers.call_action("group_purge", id=organization["id"])

        # then
        with pytest.raises(UnknownOrganizationContact):
            repository.contact(stored.id)

    def test_soft_deleting_the_organisation_keeps_its_contacts(self, repository):
        # given
        organization = factories.Organization()
        stored = repository.add(new_contact(organization["id"]))
        model.Session.commit()

        # when
        helpers.call_action("organization_delete", id=organization["id"])

        # then
        assert repository.contact(stored.id) == stored
