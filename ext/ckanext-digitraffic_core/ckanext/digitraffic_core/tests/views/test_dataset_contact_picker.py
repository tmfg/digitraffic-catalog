"""The dataset form's contact picker offers only the contacts of the dataset's organisation."""

import pytest
from ckan.tests import factories

from ckanext.digitraffic_core.tests.organization_contacts.contact_test_util import (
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
