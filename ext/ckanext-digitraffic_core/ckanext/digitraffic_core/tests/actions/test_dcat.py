"""The RDF catalog (catalog.ttl) and a dataset's RDF publish only datasets whose metadata passes the
dataset form's validation."""

import pytest
from ckan import model
from ckan.plugins.toolkit import url_for
from ckan.tests import factories, helpers
from ckanext.dcat.utils import dataset_uri
from rdflib import Graph, URIRef
from rdflib.namespace import DCAT, RDF

from ckanext.digitraffic_core.model.format import Format
from ckanext.digitraffic_core.model.mobility_data_standard import MobilityDataStandard
from ckanext.digitraffic_core.model.rights_type import RightsType
from ckanext.digitraffic_core.profiles.metadata_validity import dataset_metadata_problems
from ckanext.digitraffic_core.tests.organization_contacts.contact_test_util import (
    linked_dataset,
    reindex,
)


def _resource() -> dict:
    return {
        "url": "http://localhost:8080/foo",
        "format": Format(list(Format.get_iris())[0]).get_label("en"),
        "mobility_data_standard": list(MobilityDataStandard.get_iris())[0],
        "rights_type": list(RightsType.get_iris())[0],
    }


def _remove_resource_field(dataset: dict, field: str) -> None:
    """Drop a field of the dataset's resource past validation, as data written straight into the
    database can lack it."""
    resource = model.Session.get(model.Resource, dataset["resources"][0]["id"])
    resource.extras = {key: value for key, value in resource.extras.items() if key != field}
    model.Session.commit()
    reindex(dataset["id"])


@pytest.fixture
def datasets() -> tuple[dict, dict]:
    """A dataset saved through validation, and one whose resource lost its required rights type."""
    organization = factories.Organization()
    valid = linked_dataset(organization, resources=[_resource()])
    invalid = linked_dataset(organization, resources=[_resource()])
    _remove_resource_field(invalid, "rights_type")
    return valid, invalid


@pytest.mark.usefixtures("clean_db", "clean_index", "with_plugins")
class TestDcatPublication:
    def test_catalog_lists_only_datasets_with_valid_metadata(self, app, datasets):
        # given
        valid, _ = datasets

        # when
        turtle = app.get("/catalog.ttl").body

        # then
        graph = Graph().parse(data=turtle, format="turtle")
        assert set(graph.subjects(RDF.type, DCAT.Dataset)) == {URIRef(dataset_uri(valid))}

    def test_dataset_rdf_of_invalid_metadata_is_not_found(self, app, datasets):
        valid, invalid = datasets

        app.get(f"/dataset/{valid['id']}.ttl", status=200)
        app.get(f"/dataset/{invalid['id']}.ttl", status=404)

    def test_distribution_stored_without_format_iri_is_not_published(self, app, datasets):
        # given: validation would fill in the format IRI, but the RDF is built from the stored
        # distribution
        valid, _ = datasets
        _remove_resource_field(valid, "format_iri")

        # when
        turtle = app.get("/catalog.ttl").body

        # then
        graph = Graph().parse(data=turtle, format="turtle")
        assert not set(graph.subjects(RDF.type, DCAT.Dataset))
        app.get(f"/dataset/{valid['id']}.ttl", status=404)
        problems = dataset_metadata_problems(valid["id"])
        assert problems["resources"][0]["fields"] == ["Format"]

    def test_editing_the_distribution_stores_its_format_iri(self, app, datasets):
        # given
        valid, _ = datasets
        _remove_resource_field(valid, "format_iri")
        stored = helpers.call_action("resource_show", id=valid["resources"][0]["id"])

        # when: CKAN skips validation, which fills in the IRI, if no field changed
        description = {**stored["description_translated"], "en": "Edited"}
        helpers.call_action("resource_update", **dict(stored, description_translated=description))

        # then
        app.get(f"/dataset/{valid['id']}.ttl", status=200)
        graph = Graph().parse(data=app.get("/catalog.ttl").body, format="turtle")
        assert set(graph.subjects(RDF.type, DCAT.Dataset)) == {URIRef(dataset_uri(valid))}

    def test_dataset_page_links_rdf_of_valid_metadata(self, app, datasets):
        valid, _ = datasets

        page = app.get(url_for("dataset.read", id=valid["name"])).body

        assert f"/dataset/{valid['id']}.ttl" in _rdf_section(page)

    def test_only_users_who_may_edit_the_dataset_see_what_keeps_the_metadata_unpublished(self, app, datasets):
        # given: the resource lacks its rights type and the dataset its spatial coverage
        _, invalid = datasets
        package = model.Session.get(model.Package, invalid["id"])
        package.extras = {key: value for key, value in package.extras.items() if key != "spatial"}
        model.Session.commit()
        editor = factories.Sysadmin()
        token = factories.APIToken(user=editor["name"])["token"]
        url = url_for("dataset.read", id=invalid["name"])

        # when
        editor_page = app.get(url, headers={"Authorization": token}).body
        anonymous_page = app.get(url).body

        # then: the dataset's fields are listed first, then the resources with links to their forms
        section = _rdf_section(editor_page)
        assert f"/dataset/{invalid['id']}.ttl" not in section
        dataset_part = section.index("metadata-problems-dataset")
        resources_part = section.index("metadata-problems-resources")
        resource_edit = section.index(
            f"/dataset/{invalid['name']}/resource/{invalid['resources'][0]['id']}/edit"
        )
        assert dataset_part < resources_part < resource_edit
        # others are only told that the RDF is not available
        anonymous_section = _rdf_section(anonymous_page)
        assert f"/dataset/{invalid['id']}.ttl" not in anonymous_section
        assert "metadata-problems" not in anonymous_section


def _rdf_section(page: str) -> str:
    return page.split('class="rdf-links"')[1].split("</section>")[0]
