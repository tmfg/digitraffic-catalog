import ckan.tests.factories as factories
import pytest
from ckanext.dcat.processors import RDFSerializer
from ckanext.digitraffic_core.model.format import Format
from ckanext.digitraffic_core.model.frequency import Frequency
from ckanext.digitraffic_core.model.location import Location
from ckanext.digitraffic_core.model.mobility_data_standard import MobilityDataStandard
from ckanext.digitraffic_core.model.mobility_theme import (
    MOBILITY_THEME_TREE,
    MobilityTheme,
    MobilityThemeSub,
)
from ckanext.digitraffic_core.model.rights_type import RightsType
from ckanext.digitraffic_core.rdf.mobility_dcat_ap import MOBILITYDCATAP
from ckanext.digitraffic_core.tests.organization_contacts.contact_test_util import (
    links,
    organization_contact,
)
from rdflib import DCAT, DCTERMS, FOAF, RDF, URIRef, Namespace

VCARD = Namespace("http://www.w3.org/2006/vcard/ns#")


# @pytest.mark.ckan_config('ckan.plugins', 'digitraffic_core')
@pytest.mark.usefixtures("clean_db", "with_plugins")
class TestProfile:
    def test_graph_from_dataset(self):
        user = factories.User()
        owner_org = factories.Organization(
            users=[{"name": user["id"], "capacity": "admin"}]
        )
        dataset_name = "foo"
        notes = {
            "en": "English description",
            "fi": "Suomenkielinen kuvaus",
            "sv": "Svensk beskrivning",
        }
        titles = {
            "en": "English title",
            "fi": "Suomenkielinen nimi",
            "sv": "Svensk titel",
        }
        dataset_frequency = list(Frequency.get_iris())[0]
        dataset_mobility_theme = str(
            [
                main_theme
                for main_theme, sub_themes in MOBILITY_THEME_TREE.items()
                if len(sub_themes) > 0
            ][0]
        )
        dataset_mobility_theme_sub = str(
            list(MOBILITY_THEME_TREE[URIRef(dataset_mobility_theme)])[0]
        )
        dataset_spatial = list(Location.get_iris())[0]
        dataset = factories.Dataset(
            owner_org=owner_org["id"],
            name=dataset_name,
            type="dataset",
            frequency=dataset_frequency,
            mobility_theme=dataset_mobility_theme,
            mobility_theme_sub=dataset_mobility_theme_sub,
            spatial=dataset_spatial,
            resources=[
                {
                    "url": "http://localhost:8080/foo",
                    "format": Format(list(Format.get_iris())[0]).get_label("en"),
                    "mobility_data_standard_version": "3",
                    "mobility_data_standard": list(MobilityDataStandard.get_iris())[0],
                    "rights_type": list(RightsType.get_iris())[0],
                }
            ],
            notes_translated=notes,
            title_translated=titles,
            is_referenced_by=[],
            contact_point=links(
                organization_contact(owner_org, fn="Foo Bar", has_email="foo@example.com")
            ),
        )
        serializer = RDFSerializer()
        dataset_ref = serializer.graph_from_dataset(dataset)
        print(dataset_ref)
        g = serializer.g

        # CORRECT TYPES

        assert (dataset_ref, RDF.type, DCAT.Dataset) in g
        distribution_ref = g.value(dataset_ref, DCAT.distribution, None)
        assert distribution_ref is not None
        assert (distribution_ref, RDF.type, DCAT.Distribution) in g

        # DATASET VALUE

        # description values for all languages exist
        descriptions = list(g.objects(dataset_ref, DCTERMS.description))

        for description in descriptions:
            assert (description.toPython()) in notes.values()

        assert (len(descriptions)) == len(notes.keys())

        assert (
            dataset_ref,
            DCTERMS.accrualPeriodicity,
            Frequency(dataset_frequency).iri,
        ) in g
        assert (
            dataset_ref,
            MOBILITYDCATAP.mobilityTheme,
            MobilityTheme(dataset_mobility_theme).iri,
        ) in g
        assert (
            dataset_ref,
            MOBILITYDCATAP.mobilityTheme,
            MobilityThemeSub(dataset_mobility_theme_sub).iri,
        ) in g
        assert (dataset_ref, DCTERMS.spatial, Location(dataset_spatial).iri) in g
        # the linked organisation contact is published as before, as a vCard
        contact_ref = g.value(dataset_ref, DCAT.contactPoint, None)
        assert (contact_ref, RDF.type, VCARD.Kind) in g
        assert str(g.value(contact_ref, VCARD.fn, None)) == "Foo Bar"
        assert g.value(contact_ref, VCARD.hasEmail, None) == URIRef("mailto:foo@example.com")
        assert str(g.value(dataset_ref, DCTERMS.title, None)) != dataset_name
        assert dataset["id"] == dataset["name"]
        publisher_ref = g.value(dataset_ref, DCTERMS.publisher, None)
        # the publisher is named once, by the organisation's title — not by its slug
        assert owner_org["title"] != owner_org["name"]
        assert [str(name) for name in g.objects(publisher_ref, FOAF.name)] == [
            owner_org["title"]
        ]
