"""Group pages and group API actions are removed."""

import pytest
from ckan.tests import factories


@pytest.mark.usefixtures("with_plugins", "clean_db")
class TestGroupRoutesRemoved:
    @pytest.mark.parametrize(
        "path",
        [
            "/group/",
            "/fi/group/",
            "/group/new",
            "/group/some-group",
            "/group/activity/some-group",
            "/dashboard/groups",
        ],
    )
    def test_group_pages_are_not_found(self, app, path):
        assert app.get(path, status=404)

    def test_dataset_groups_tab_is_not_found(self, app):
        dataset = factories.Dataset()

        assert app.get(f"/dataset/groups/{dataset['name']}", status=404)

    @pytest.mark.parametrize("action", ["group_list", "group_show", "group_create"])
    def test_group_api_actions_are_not_found(self, app, action):
        response = app.post(f"/api/3/action/{action}", json={}, status=404)

        assert response.json["success"] is False

    def test_organization_api_actions_still_work(self, app):
        assert app.get("/api/3/action/organization_list", status=200)
