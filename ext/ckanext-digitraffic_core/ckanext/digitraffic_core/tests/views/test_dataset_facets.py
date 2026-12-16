"""The search facets that are not in use."""

import pytest
from ckan.tests import factories


@pytest.mark.usefixtures("with_plugins", "clean_db")
class TestTagsFacetRemoved:
    def test_dataset_search_has_no_tags_facet(self, app):
        body = app.get("/fi/dataset/").body

        assert "Avainsanat" not in body

    def test_organization_page_has_no_tags_facet(self, app):
        organization = factories.Organization()

        body = app.get(f"/fi/organization/{organization['name']}").body

        assert "Avainsanat" not in body
