"""The dataset form's contact picker offers only the contacts of the dataset's organisation."""

import pytest
from ckan.tests import factories

from ckanext.digitraffic_core.tests.organization_contacts.contact_test_util import (
    INDIVIDUAL_TYPE,
    linked_dataset,
    organization_contact,
)


@pytest.mark.usefixtures("clean_db", "clean_index", "with_plugins")
class TestDatasetContactPicker:
    def test_edit_form_offers_only_the_dataset_organisations_contacts(self, app):
        # given
        editor = factories.UserWithToken()
        members = [{"name": editor["name"], "capacity": "editor"}]
        own, other = factories.Organization(users=members), factories.Organization(users=members)
        own_contact = organization_contact(own, fn="Oma palvelu", has_email="own@example.com")
        organization_contact(other, fn="Toinen palvelu", has_email="other@example.com")
        dataset = linked_dataset(own, own_contact)

        # when
        body = app.get(f"/dataset/edit/{dataset['id']}", headers={"Authorization": editor["token"]}).body

        # then
        assert f'value="{own_contact["id"]}" selected' in body
        assert "other@example.com" not in body

    def test_a_person_is_offered_with_their_affiliation(self, app):
        # given
        editor = factories.UserWithToken()
        own = factories.Organization(users=[{"name": editor["name"], "capacity": "editor"}])
        consultancy = factories.Organization(title="Konsultointi Oy")
        person = organization_contact(
            own,
            contact_point_type=INDIVIDUAL_TYPE,
            fn="Maija Konsultti",
            has_email="maija@example.com",
            affiliation=consultancy["id"],
        )
        dataset = linked_dataset(own, person)

        # when
        body = app.get(f"/dataset/edit/{dataset['id']}", headers={"Authorization": editor["token"]}).body

        # then
        assert "Maija Konsultti, Konsultointi Oy &lt;maija@example.com&gt;" in body
