"""The user profile page's summary of the viewed user."""

import re

import pytest
from ckan.tests import factories


def organizations_count(body: str) -> int:
    return int(re.search(r"Organisaatiot</dt>\s*<dd>(\d+)</dd>", body).group(1))


@pytest.mark.usefixtures("with_plugins", "clean_db")
class TestProfileOrganizationCount:
    def test_counts_the_organizations_of_the_viewed_user(self, app):
        # given
        user = factories.UserWithToken()
        for _ in range(2):
            factories.Organization(users=[{"name": user["name"], "capacity": "member"}])
        factories.Organization()

        # when
        body = app.get(f"/fi/user/{user['name']}", headers={"Authorization": user["token"]}).body

        # then
        assert organizations_count(body) == 2

    @pytest.mark.parametrize("tab", ["organizations", "api-tokens"])
    def test_counts_them_on_the_other_profile_tabs(self, app, tab):
        # given
        user = factories.UserWithToken()
        factories.Organization(users=[{"name": user["name"], "capacity": "member"}])

        # when
        body = app.get(
            f"/fi/user/{user['name']}/{tab}", headers={"Authorization": user["token"]}
        ).body

        # then
        assert organizations_count(body) == 1
