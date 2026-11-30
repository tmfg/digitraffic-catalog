"""Domain tests of `OrganizationContact`; no CKAN, no database."""

import pytest
from ckanext.digitraffic_core.organization_contacts.contact_kind import ContactKind
from ckanext.digitraffic_core.organization_contacts.exceptions import InvalidOrganizationContact
from ckanext.digitraffic_core.organization_contacts.organization_contact import OrganizationContact

ORG = "org-1"
CONSULTANCY = "org-2"
ORGANIZATION_TYPE = "http://www.w3.org/2006/vcard/ns#Organization"
INDIVIDUAL_TYPE = "http://www.w3.org/2006/vcard/ns#Individual"


def contact(**fields) -> OrganizationContact:
    values = {"id": None, "organization_id": ORG, "name": "Asiakaspalvelu", "email": "info@example.com"}
    values.update(fields)
    return OrganizationContact(**values)


class TestConstruction:
    def test_name_and_email_are_enough(self):
        # given / when
        result = contact()

        # then
        assert result.id is None
        assert result.organization_id == ORG
        assert result.name == "Asiakaspalvelu"
        assert result.email == "info@example.com"
        assert (result.telephone, result.url, result.street_address, result.locality) == (None,) * 4
        assert (result.postal_code, result.region, result.country) == (None,) * 3
        assert result.kind is ContactKind.ORGANIZATION
        assert result.affiliation_id is None

    def test_values_are_trimmed_and_blank_counts_as_not_given(self):
        # given / when
        result = contact(name="  Asiakaspalvelu ", email=" info@example.com ", locality="   ", region="")

        # then
        assert result.name == "Asiakaspalvelu"
        assert result.email == "info@example.com"
        assert result.locality is None
        assert result.region is None

    @pytest.mark.parametrize("name", [None, "", "   "])
    def test_name_is_required(self, name):
        # when / then
        with pytest.raises(InvalidOrganizationContact) as raised:
            contact(name=name)
        assert (raised.value.field, raised.value.problem) == ("name", "missing")

    @pytest.mark.parametrize("email", [None, "", "  "])
    def test_email_is_required(self, email):
        # when / then
        with pytest.raises(InvalidOrganizationContact) as raised:
            contact(email=email)
        assert (raised.value.field, raised.value.problem) == ("email", "missing")

    @pytest.mark.parametrize("email", ["foo", "foo@", ".foo@example.com", "foo..bar@example.com", "foo bar@example.com"])
    def test_malformed_email_is_refused(self, email):
        # when / then
        with pytest.raises(InvalidOrganizationContact) as raised:
            contact(email=email)
        assert (raised.value.field, raised.value.problem) == ("email", "invalid")

    @pytest.mark.parametrize("email", ["foo@example.com", "first.last+tag@sub.example.fi"])
    def test_wellformed_email_is_accepted(self, email):
        # when / then
        assert contact(email=email).email == email

    @pytest.mark.parametrize("telephone", ["1234567", "+999 123", "not a number"])
    def test_malformed_phone_is_refused(self, telephone):
        # when / then
        with pytest.raises(InvalidOrganizationContact) as raised:
            contact(telephone=telephone)
        assert (raised.value.field, raised.value.problem) == ("telephone", "invalid")

    def test_phone_is_kept_in_international_format(self):
        # when
        result = contact(telephone="+358401234567")

        # then
        assert result.telephone == "+358 40 1234567"

    @pytest.mark.parametrize("url", ["example.com", "ftp://example.com", "https://exa mple.com"])
    def test_malformed_url_is_refused(self, url):
        # when / then
        with pytest.raises(InvalidOrganizationContact) as raised:
            contact(url=url)
        assert (raised.value.field, raised.value.problem) == ("url", "invalid")

    def test_https_url_is_accepted(self):
        # when / then
        assert contact(url="https://www.example.com/contact").url == "https://www.example.com/contact"

    def test_every_invalid_field_is_reported_at_once(self):
        # when / then
        with pytest.raises(InvalidOrganizationContact) as raised:
            contact(name="", email="foo", telephone="1234567", url="example.com")
        assert raised.value.problems == {
            "name": "missing",
            "email": "invalid",
            "telephone": "invalid",
            "url": "invalid",
        }


class TestKind:
    def test_a_person_keeps_their_affiliation(self):
        # when
        result = contact(kind=ContactKind.INDIVIDUAL, affiliation_id=f" {CONSULTANCY} ")

        # then
        assert result.kind is ContactKind.INDIVIDUAL
        assert result.affiliation_id == CONSULTANCY

    def test_a_person_may_have_no_affiliation(self):
        # when / then
        assert contact(kind=ContactKind.INDIVIDUAL, affiliation_id=" ").affiliation_id is None

    def test_a_company_contact_has_no_affiliation(self):
        # when / then
        assert contact(kind=ContactKind.ORGANIZATION, affiliation_id=CONSULTANCY).affiliation_id is None

    @pytest.mark.parametrize(
        "vcard_type, kind",
        [
            (ORGANIZATION_TYPE, ContactKind.ORGANIZATION),
            (INDIVIDUAL_TYPE, ContactKind.INDIVIDUAL),
            (None, ContactKind.ORGANIZATION),
            ("  ", ContactKind.ORGANIZATION),
        ],
    )
    def test_kind_of_a_vcard_type(self, vcard_type, kind):
        # when / then
        assert ContactKind.of_vcard_type(vcard_type) is kind

    @pytest.mark.parametrize("vcard_type", ["http://www.w3.org/2006/vcard/ns#Group", 123, [], [INDIVIDUAL_TYPE], {}])
    def test_unknown_vcard_type_is_refused(self, vcard_type):
        # when / then
        with pytest.raises(InvalidOrganizationContact) as raised:
            ContactKind.of_vcard_type(vcard_type)
        assert (raised.value.field, raised.value.problem) == ("kind", "invalid")

    @pytest.mark.parametrize("kind", list(ContactKind))
    def test_vcard_type_round_trips(self, kind):
        # when / then
        assert ContactKind.of_vcard_type(kind.vcard_type) is kind


class TestIdentity:
    def test_case_and_whitespace_do_not_matter(self):
        # given
        one = contact(name="Asiakas  palvelu", email="Info@Example.com")
        other = contact(name="  asiakas palvelu ", email="info@example.com")

        # when / then
        assert one.identity() == other.identity()
        assert str(one.identity()) == str(other.identity())

    def test_email_tells_contacts_apart(self):
        # when / then
        assert contact(email="a@example.com").identity() != contact(email="b@example.com").identity()

    def test_name_tells_contacts_apart(self):
        # when / then
        assert contact(name="Asiakaspalvelu").identity() != contact(name="Avoin data").identity()

    def test_kind_does_not_matter(self):
        # when / then
        assert contact(kind=ContactKind.INDIVIDUAL).identity() == contact(kind=ContactKind.ORGANIZATION).identity()

    def test_optional_fields_do_not_matter(self):
        # when / then
        assert contact(telephone="+358401234567").identity() == contact(url="https://example.com").identity()


class TestMerge:
    def test_filled_from_takes_only_empty_optional_fields(self):
        # given
        kept = contact(id="c-1", telephone="+358401234567")
        other = contact(name="ASIAKASPALVELU", email="INFO@example.com", telephone="+358501234567", locality="Helsinki")

        # when
        merged = kept.filled_from(other)

        # then
        assert (merged.id, merged.organization_id, merged.name, merged.email) == ("c-1", ORG, kept.name, kept.email)
        assert merged.telephone == kept.telephone
        assert merged.locality == "Helsinki"

    def test_conflicting_fields_are_those_both_give_differently(self):
        # given
        one = contact(telephone="+358401234567", locality="Helsinki", region="Uusimaa")
        other = contact(telephone="+358501234567", locality="Helsinki", postal_code="00100")

        # when / then
        assert one.conflicting_fields(other) == ["telephone"]

    def test_filled_from_takes_a_missing_affiliation_of_a_person(self):
        # given
        kept = contact(kind=ContactKind.INDIVIDUAL)
        other = contact(kind=ContactKind.INDIVIDUAL, affiliation_id=CONSULTANCY)

        # when / then
        assert kept.filled_from(other).affiliation_id == CONSULTANCY

    def test_filled_from_keeps_the_first_kind(self):
        # given
        kept = contact()
        other = contact(kind=ContactKind.INDIVIDUAL, affiliation_id=CONSULTANCY, locality="Helsinki")

        # when
        merged = kept.filled_from(other)

        # then
        assert (merged.kind, merged.affiliation_id, merged.locality) == (ContactKind.ORGANIZATION, None, "Helsinki")

    def test_kind_and_affiliation_conflict_when_both_differ(self):
        # given
        person = contact(kind=ContactKind.INDIVIDUAL, affiliation_id=CONSULTANCY)

        # when / then
        assert contact().conflicting_fields(person) == ["kind"]
        assert person.conflicting_fields(contact(kind=ContactKind.INDIVIDUAL, affiliation_id=ORG)) == ["affiliation_id"]
        assert person.conflicting_fields(contact(kind=ContactKind.INDIVIDUAL)) == []


class TestBoundary:
    def test_as_vcard_uses_the_dataset_contact_point_keys(self):
        # given
        full = contact(
            id="c-1",
            telephone="+358401234567",
            url="https://example.com",
            street_address="Testikatu 1",
            locality="Helsinki",
            postal_code="00100",
            region="Uusimaa",
            country="http://publications.europa.eu/resource/authority/country/FIN",
        )

        # when / then
        assert full.as_vcard() == {
            "organization_contact": "c-1",
            "contact_point_type": "http://www.w3.org/2006/vcard/ns#Organization",
            "fn": "Asiakaspalvelu",
            "has_email": "info@example.com",
            "has_telephone": "+358 40 1234567",
            "has_url": "https://example.com",
            "street_address": "Testikatu 1",
            "locality": "Helsinki",
            "postal_code": "00100",
            "region": "Uusimaa",
            "country_name": "http://publications.europa.eu/resource/authority/country/FIN",
        }

    def test_as_vcard_leaves_empty_fields_out(self):
        # when / then
        assert contact(id="c-1").as_vcard() == {
            "organization_contact": "c-1",
            "contact_point_type": "http://www.w3.org/2006/vcard/ns#Organization",
            "fn": "Asiakaspalvelu",
            "has_email": "info@example.com",
        }

    def test_as_vcard_of_a_person_has_their_type_and_affiliation(self):
        # given
        person = contact(id="c-1", name="Maija Konsultti", kind=ContactKind.INDIVIDUAL, affiliation_id=CONSULTANCY)

        # when / then
        assert person.as_vcard("Konsultointi Oy") == {
            "organization_contact": "c-1",
            "contact_point_type": INDIVIDUAL_TYPE,
            "fn": "Maija Konsultti",
            "has_email": "info@example.com",
            "affiliation": CONSULTANCY,
            "affiliation_title": "Konsultointi Oy",
        }

    def test_as_vcard_leaves_an_affiliation_without_a_title_out(self):
        # given
        person = contact(id="c-1", kind=ContactKind.INDIVIDUAL, affiliation_id=CONSULTANCY)

        # when / then
        assert "affiliation" not in person.as_vcard()
        assert "affiliation" not in person.as_vcard("")

    def test_choice_label(self):
        # when / then
        assert contact().as_choice_label() == "Asiakaspalvelu <info@example.com>"

    def test_choice_label_of_a_person_names_the_affiliation(self):
        # given
        person = contact(name="Maija Konsultti", kind=ContactKind.INDIVIDUAL, affiliation_id=CONSULTANCY)

        # when / then
        assert person.as_choice_label("Konsultointi Oy") == "Maija Konsultti, Konsultointi Oy <info@example.com>"
        assert person.as_choice_label(None) == "Maija Konsultti <info@example.com>"
