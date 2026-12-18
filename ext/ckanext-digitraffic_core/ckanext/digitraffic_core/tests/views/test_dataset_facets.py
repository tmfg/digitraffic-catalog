"""The search facets that are not in use."""

import pytest
from ckan.tests import factories


@pytest.mark.usefixtures("with_plugins", "clean_db")
class TestUnusedFacetsRemoved:
    @pytest.mark.parametrize("facet_title", ["Avainsanat", "Lisenssit", "Ryhmät"])
    def test_dataset_search_does_not_have_the_facet(self, app, facet_title):
        body = app.get("/fi/dataset/").body

        assert facet_title not in body

    @pytest.mark.parametrize("facet_title", ["Avainsanat", "Lisenssit", "Ryhmät"])
    def test_organization_page_does_not_have_the_facet(self, app, facet_title):
        organization = factories.Organization()

        body = app.get(f"/fi/organization/{organization['name']}").body

        assert facet_title not in body
