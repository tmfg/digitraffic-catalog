"""`DatasetContactPointDao` against the database: which datasets link a contact."""

import pytest
from ckan import model
from ckan.tests import factories, helpers
from ckanext.digitraffic_core.orm_model.dataset_contact_point_dao import (
    DatasetContactPointDao,
    DatasetRef,
)
from ckanext.digitraffic_core.tests.organization_contacts.contact_test_util import (
    linked_dataset,
    organization_contact,
)


@pytest.fixture
def datasets():
    return DatasetContactPointDao(model.Session)


@pytest.mark.usefixtures("clean_db", "clean_index", "with_plugins")
class TestDatasetContactPointDao:
    def test_datasets_linking_finds_datasets_in_every_state(self, datasets):
        # given
        organization = factories.Organization()
        contact = organization_contact(organization)
        other = organization_contact(organization, fn="Avoin data", has_email="data@example.com")
        active = linked_dataset(organization, contact, name="active-dataset")
        private = linked_dataset(organization, contact, name="private-dataset", private=True)
        draft = linked_dataset(organization, contact, name="draft-dataset", state="draft")
        trashed = linked_dataset(organization, contact, name="trashed-dataset")
        helpers.call_action("package_delete", id=trashed["id"])
        linked_dataset(organization, other, name="other-dataset")

        # when
        linking = datasets.datasets_linking(contact["id"])

        # then
        assert set(linking) == {
            DatasetRef(active["name"], "active"),
            DatasetRef(draft["name"], "draft"),
            DatasetRef(private["name"], "active"),
            DatasetRef(trashed["name"], "deleted"),
        }

    def test_purged_dataset_no_longer_links(self, datasets):
        # given
        organization = factories.Organization()
        contact = organization_contact(organization)
        dataset = linked_dataset(organization, contact)
        helpers.call_action("dataset_purge", id=dataset["id"])

        # when / then
        assert datasets.datasets_linking(contact["id"]) == []
