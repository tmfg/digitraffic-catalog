"""Domain tests of `ContactPointLinks`; no CKAN, no database."""

import pytest
from ckanext.digitraffic_core.organization_contacts.contact_point_links import ContactPointLinks
from ckanext.digitraffic_core.organization_contacts.exceptions import (
    RepeatedContactPointLink,
    UnknownOrganizationContact,
)
from ckanext.digitraffic_core.organization_contacts.organization_contact import OrganizationContact


def contact(contact_id: str, organization_id: str = "org-1") -> OrganizationContact:
    return OrganizationContact(contact_id, organization_id, f"Contact {contact_id}", f"{contact_id}@example.com")


@pytest.fixture
def found():
    return {"c-1": contact("c-1"), "c-2": contact("c-2"), "c-foreign": contact("c-foreign", "org-2")}


def test_links_to_own_contacts_pass_and_keep_their_order(found):
    # given
    links = ContactPointLinks(["c-2", "c-1"])

    # when
    links.check_against(found, "org-1")

    # then
    assert list(links) == ["c-2", "c-1"]


def test_only_links_of_the_given_organisation_belong_to_it(found):
    # given: the dataset moved to org-2 while it still links org-1's contacts
    links = ContactPointLinks(["c-1", "c-foreign", "c-missing", "c-2"])

    # when / then
    assert list(links.belonging_to(found, "org-1")) == ["c-1", "c-2"]
    assert list(links.belonging_to(found, "org-2")) == ["c-foreign"]
    assert list(links.belonging_to(found, None)) == []


def test_link_not_found_is_unknown(found):
    # when / then
    with pytest.raises(UnknownOrganizationContact) as raised:
        ContactPointLinks(["c-1", "c-missing"]).check_against(found, "org-1")
    assert raised.value.contact_id == "c-missing"


def test_link_to_another_organisations_contact_is_unknown(found):
    # when / then
    with pytest.raises(UnknownOrganizationContact) as raised:
        ContactPointLinks(["c-foreign"]).check_against(found, "org-1")
    assert raised.value.contact_id == "c-foreign"


def test_same_contact_twice_is_refused(found):
    # when / then
    with pytest.raises(RepeatedContactPointLink) as raised:
        ContactPointLinks(["c-1", "c-2", "c-1"]).check_against(found, "org-1")
    assert raised.value.contact_id == "c-1"
