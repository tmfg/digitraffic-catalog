"""Domain tests of `LegacyContactPoint`; no CKAN, no database."""

import pytest
from ckanext.digitraffic_core.organization_contacts.exceptions import (
    InvalidOrganizationContact,
    PersonalContactPoint,
)
from ckanext.digitraffic_core.organization_contacts.legacy_contact_point import LegacyContactPoint

ORGANIZATION = "http://www.w3.org/2006/vcard/ns#Organization"
INDIVIDUAL = "http://www.w3.org/2006/vcard/ns#Individual"


def legacy(**fields) -> LegacyContactPoint:
    values = {"kind": ORGANIZATION, "name": "Asiakaspalvelu", "email": "info@example.com"}
    values.update(fields)
    return LegacyContactPoint(**values)


def test_company_entry_becomes_an_unstored_contact_with_all_fields():
    # given
    entry = legacy(
        telephone="+358401234567",
        url="https://example.com",
        street_address="Testikatu 1",
        locality="Helsinki",
        postal_code="00100",
        region="Uusimaa",
        country="http://publications.europa.eu/resource/authority/country/FIN",
    )

    # when
    contact = entry.organization_contact("org-1")

    # then
    assert contact.id is None
    assert contact.organization_id == "org-1"
    assert (contact.name, contact.email) == ("Asiakaspalvelu", "info@example.com")
    assert contact.telephone == "+358 40 1234567"
    assert (contact.url, contact.street_address, contact.locality) == ("https://example.com", "Testikatu 1", "Helsinki")
    assert (contact.postal_code, contact.region) == ("00100", "Uusimaa")
    assert contact.country == "http://publications.europa.eu/resource/authority/country/FIN"


def test_entry_without_a_type_counts_as_company():
    # when
    contact = legacy(kind=None).organization_contact("org-1")

    # then
    assert contact.name == "Asiakaspalvelu"


def test_named_person_never_becomes_an_organisation_contact():
    # when / then
    with pytest.raises(PersonalContactPoint):
        legacy(kind=INDIVIDUAL, name="Matti Meikäläinen", organization_name="Yritys Oy").organization_contact("org-1")


def test_organization_name_is_not_carried_over():
    # when
    contact = legacy(organization_name="Yritys Oy").organization_contact("org-1")

    # then
    assert "Yritys Oy" not in contact.as_vcard().values()


@pytest.mark.parametrize("email", [None, "not-an-email"])
def test_invalid_entry_is_refused(email):
    # when / then
    with pytest.raises(InvalidOrganizationContact) as raised:
        legacy(email=email).organization_contact("org-1")
    assert raised.value.field == "email"
