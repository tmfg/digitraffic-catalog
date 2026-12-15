"""Group pages and group API actions are removed."""

import pytest
from ckan.plugins.toolkit import url_for
from ckan.tests import factories
from ckanext.digitraffic_core.tests.validators.test_dataset_validators import (
    create_dataset,
)


@pytest.mark.usefixtures("with_plugins", "clean_db")
class TestGroupRoutesRemoved:
    @pytest.mark.parametrize(
        "path",
        [
            "/group/",
            "/fi/group/",
            "/group/new",
            "/dashboard/groups",
        ],
    )
    def test_group_pages_are_not_found(self, app, path):
        assert app.get(path, status=404)

    @pytest.mark.parametrize("path", ["/group/{}", "/group/about/{}"])
    def test_existing_group_pages_are_not_found(self, app, path):
        group = factories.Group()

        assert app.get(path.format(group["name"]), status=404)

    def test_user_groups_tab_is_not_found(self, app):
        user = factories.User()

        assert app.get(url_for("user.read_groups", id=user["name"]), status=404)

    def test_dataset_groups_tab_is_not_found_for_an_existing_dataset(self, app):
        dataset = create_dataset(factories.Organization())

        assert app.get(f"/dataset/groups/{dataset['name']}", status=404)

    @pytest.mark.parametrize("action", ["group_list", "group_show", "group_create"])
    def test_group_api_actions_are_not_found(self, app, action):
        response = app.post(f"/api/3/action/{action}", json={}, status=404)

        assert response.json["success"] is False

    def test_organization_api_actions_still_work(self, app):
        assert app.get("/api/3/action/organization_list", status=200)
