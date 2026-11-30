"""The organisation's Contacts pages: who sees them, and managing contacts through the forms."""

import re

import pytest
from ckan.plugins.toolkit import url_for
from ckan.tests import factories, helpers

from ckanext.digitraffic_core.tests.organization_contacts.contact_test_util import (
    INDIVIDUAL_TYPE,
    ORGANIZATION_TYPE,
    linked_dataset,
    organization_contact,
)


def contacts_path(organization: dict, suffix: str = "") -> str:
    return f"/organization/contacts/{organization['name']}{suffix}"


def get(app, path: str, user: dict | None, status: int = 200):
    headers = {"Authorization": user["token"]} if user else {}
    return app.get(path, headers=headers, status=status)


def post(app, path: str, user: dict, data: dict, status: int = 200):
    return app.post(path, headers={"Authorization": user["token"]}, data=data, status=status)


@pytest.fixture
def people():
    admin, editor, member = factories.UserWithToken(), factories.UserWithToken(), factories.UserWithToken()
    organization = factories.Organization(
        users=[
            {"name": admin["name"], "capacity": "admin"},
            {"name": editor["name"], "capacity": "editor"},
            {"name": member["name"], "capacity": "member"},
        ]
    )
    return {"organization": organization, "admin": admin, "editor": editor, "member": member}


def selected(body: str, value: str) -> bool:
    return re.search(f'<option value="{re.escape(value)}"\\s*selected', body) is not None


def listed_emails(organization: dict) -> list[str]:
    return [c["has_email"] for c in helpers.call_action("organization_contact_list", organization_id=organization["id"])]


@pytest.mark.usefixtures("clean_db", "clean_index", "with_plugins")
class TestOrganizationContactsView:
    def test_admin_sees_the_contacts_tab_and_others_do_not(self, app, people):
        # given
        edit_page = url_for("organization.edit", id=people["organization"]["name"])

        # when / then
        assert contacts_path(people["organization"]) in get(app, edit_page, people["admin"]).body
        assert contacts_path(people["organization"]) not in get(app, url_for("organization.read", id=people["organization"]["name"]), people["editor"]).body
        assert contacts_path(people["organization"]) not in get(app, url_for("organization.read", id=people["organization"]["name"]), None).body

    def test_admin_sees_the_contacts(self, app, people):
        # given
        organization_contact(
            people["organization"], fn="Asiakaspalvelu", has_email="info@example.com",
            has_telephone="+358401234567", has_url="https://example.com/contact",
        )

        # when
        body = get(app, contacts_path(people["organization"]), people["admin"]).body

        # then
        for shown in ("Asiakaspalvelu", "info@example.com", "+358 40 1234567", "https://example.com/contact"):
            assert shown in body

    @pytest.mark.parametrize("role", ["editor", "member"])
    def test_other_members_may_not_open_the_page(self, app, people, role):
        # when / then
        get(app, contacts_path(people["organization"]), people[role], status=403)

    def test_anonymous_visitor_may_not_open_the_page(self, app, people):
        # when
        response = app.get(contacts_path(people["organization"]), follow_redirects=False)

        # then
        assert response.status_code in (302, 403)

    def test_empty_organisation_shows_a_notice(self, app, people):
        # when / then
        assert "No contacts yet" in get(app, "/en" + contacts_path(people["organization"]), people["admin"]).body

    @pytest.mark.ckan_config("WTF_CSRF_ENABLED", False)
    def test_adding_a_contact_returns_to_the_list(self, app, people):
        # when
        response = post(
            app, contacts_path(people["organization"], "/new"), people["admin"],
            {"fn": "Asiakaspalvelu", "has_email": "info@example.com", "save": ""},
        )

        # then
        assert response.request.path == contacts_path(people["organization"])
        assert "info@example.com" in response.body
        assert listed_emails(people["organization"]) == ["info@example.com"]

    @pytest.mark.ckan_config("WTF_CSRF_ENABLED", False)
    def test_invalid_email_is_shown_on_its_field_and_other_values_are_kept(self, app, people):
        # when
        response = post(
            app, contacts_path(people["organization"], "/new"), people["admin"],
            {"fn": "Asiakaspalvelu", "has_email": "not-an-email", "locality": "Helsinki", "save": ""},
        )

        # then
        assert 'id="field-has_email"' in response.body
        assert "error" in response.body
        assert 'value="Helsinki"' in response.body
        assert listed_emails(people["organization"]) == []

    @pytest.mark.ckan_config("WTF_CSRF_ENABLED", False)
    def test_editing_a_contact(self, app, people):
        # given
        contact = organization_contact(people["organization"])

        # when
        post(
            app, contacts_path(people["organization"], f"/{contact['id']}/edit"), people["admin"],
            {"fn": "Avoin data", "has_email": "data@example.com", "save": ""},
        )

        # then
        assert listed_emails(people["organization"]) == ["data@example.com"]

    @pytest.mark.ckan_config("WTF_CSRF_ENABLED", False)
    def test_deleting_an_unlinked_contact(self, app, people):
        # given
        contact = organization_contact(people["organization"])
        delete_path = contacts_path(people["organization"], f"/{contact['id']}/delete")
        assert "info@example.com" in get(app, delete_path, people["admin"]).body

        # when
        post(app, delete_path, people["admin"], {"delete": ""})

        # then
        assert listed_emails(people["organization"]) == []

    @pytest.mark.ckan_config("WTF_CSRF_ENABLED", False)
    def test_deleting_a_linked_contact_lists_the_datasets(self, app, people):
        # given
        contact = organization_contact(people["organization"])
        active = linked_dataset(people["organization"], contact)
        trashed = linked_dataset(people["organization"], contact)
        helpers.call_action("package_delete", id=trashed["id"])

        # when
        response = post(app, "/en" + contacts_path(people["organization"], f"/{contact['id']}/delete"), people["admin"], {"delete": ""})

        # then
        assert url_for("dataset.read", id=active["name"]) in response.body
        assert trashed["name"] in response.body
        assert "deleted" in response.body.lower()
        assert listed_emails(people["organization"]) == ["info@example.com"]

    def test_forms_carry_the_csrf_token(self, app, people):
        # when
        body = get(app, contacts_path(people["organization"], "/new"), people["admin"]).body

        # then
        assert 'name="_csrf_token"' in body

    def test_new_form_offers_the_type_the_affiliations_and_the_privacy_hint(self, app, people):
        # given
        consultancy = factories.Organization(title="Konsultointi Oy")

        # when
        body = get(app, "/en" + contacts_path(people["organization"], "/new"), people["admin"]).body

        # then
        assert 'id="field-contact_point_type"' in body
        assert selected(body, ORGANIZATION_TYPE)
        assert 'id="field-affiliation"' in body
        assert f'value="{consultancy["id"]}"' in body
        assert f'value="{people["organization"]["id"]}"' in body
        assert "made public in every dataset that uses this contact" in body
        assert 'data-module="organization-contact-form"' in body

    @pytest.mark.ckan_config("WTF_CSRF_ENABLED", False)
    def test_adding_a_person_with_an_affiliation(self, app, people):
        # given
        consultancy = factories.Organization(title="Konsultointi Oy")

        # when
        response = post(
            app, "/en" + contacts_path(people["organization"], "/new"), people["admin"],
            {
                "contact_point_type": INDIVIDUAL_TYPE, "fn": "Maija Konsultti", "has_email": "maija@example.com",
                "affiliation": consultancy["id"], "save": "",
            },
        )

        # then
        (person,) = helpers.call_action("organization_contact_list", organization_id=people["organization"]["id"])
        assert (person["contact_point_type"], person["affiliation"]) == (INDIVIDUAL_TYPE, consultancy["id"])
        assert "Person" in response.body

    def test_editing_a_person_preselects_their_type_and_affiliation(self, app, people):
        # given
        consultancy = factories.Organization(title="Konsultointi Oy")
        person = organization_contact(
            people["organization"], contact_point_type=INDIVIDUAL_TYPE, affiliation=consultancy["id"]
        )

        # when
        body = get(app, contacts_path(people["organization"], f"/{person['id']}/edit"), people["admin"]).body

        # then
        assert selected(body, INDIVIDUAL_TYPE)
        assert selected(body, consultancy["id"])

    def test_page_is_translated(self, app, people):
        # when
        body = get(app, "/fi" + contacts_path(people["organization"]), people["admin"]).body

        # then
        assert "Yhteystiedot" in body
        assert "Ei vielä yhteystietoja" in body
