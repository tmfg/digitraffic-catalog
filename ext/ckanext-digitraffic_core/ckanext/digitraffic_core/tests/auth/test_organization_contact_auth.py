"""Who may see and manage an organisation's contacts (D3, D4, D13)."""

import pytest
from ckan.logic import NotAuthorized
from ckan.tests import factories, helpers
from ckanext.digitraffic_core.tests.organization_contacts.contact_test_util import organization_contact


@pytest.fixture
def setting():
    """
    An organisation with one contact, and users in every role around it.
    """
    admin, editor, member = factories.User(), factories.User(), factories.User()
    other_admin, outsider, sysadmin = factories.User(), factories.User(), factories.Sysadmin()
    organization = factories.Organization(
        users=[
            {"name": admin["name"], "capacity": "admin"},
            {"name": editor["name"], "capacity": "editor"},
            {"name": member["name"], "capacity": "member"},
        ]
    )
    other = factories.Organization(users=[{"name": other_admin["name"], "capacity": "admin"}])
    return {
        "organization": organization,
        "other": other,
        "contact": organization_contact(organization),
        "other_contact": organization_contact(other),
        "users": {
            "sysadmin": sysadmin["name"],
            "admin": admin["name"],
            "editor": editor["name"],
            "member": member["name"],
            "other_admin": other_admin["name"],
            "outsider": outsider["name"],
            "anonymous": None,
        },
    }


def allowed(auth: str, user, **data) -> bool:
    try:
        helpers.call_auth(auth, {"user": user}, **data)
        return True
    except NotAuthorized:
        return False


MANAGERS = {"sysadmin", "admin"}
PICKERS = {"sysadmin", "admin", "editor"}
EVERYONE = ("sysadmin", "admin", "editor", "member", "other_admin", "outsider", "anonymous")


@pytest.mark.usefixtures("clean_db", "with_plugins")
class TestOrganizationContactAuth:
    @pytest.mark.parametrize("role", EVERYONE)
    def test_create_only_by_admins_and_sysadmins(self, setting, role):
        # when / then
        user = setting["users"][role]
        assert allowed("organization_contact_create", user, organization_id=setting["organization"]["id"]) == (role in MANAGERS)

    @pytest.mark.parametrize("auth", ["organization_contact_update", "organization_contact_delete"])
    @pytest.mark.parametrize("role", EVERYONE)
    def test_update_and_delete_only_by_admins_and_sysadmins(self, setting, auth, role):
        # when / then
        assert allowed(auth, setting["users"][role], id=setting["contact"]["id"]) == (role in MANAGERS)

    @pytest.mark.parametrize("auth", ["organization_contact_update", "organization_contact_delete"])
    def test_the_contacts_own_organisation_decides(self, setting, auth):
        # given: an admin of the organisation names the other organisation's contact
        user = setting["users"]["admin"]

        # when / then
        assert not allowed(auth, user, id=setting["other_contact"]["id"], organization_id=setting["organization"]["id"])

    @pytest.mark.parametrize("role", EVERYONE)
    def test_list_for_those_who_may_create_datasets(self, setting, role):
        # when / then
        user = setting["users"][role]
        assert allowed("organization_contact_list", user, organization_id=setting["organization"]["id"]) == (role in PICKERS)
