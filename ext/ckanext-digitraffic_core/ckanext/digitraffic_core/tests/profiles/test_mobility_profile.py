import ckan.tests.factories as factories
import pytest
from ckanext.dcat.processors import RDFSerializer
from ckanext.digitraffic_core.model.format import Format
from ckanext.digitraffic_core.model.frequency import Frequency
from ckanext.digitraffic_core.model.georeferencing_method import GeoreferencingMethod
from ckanext.digitraffic_core.model.intended_information_service import (
    IntendedInformationService,
)
from ckanext.digitraffic_core.model.language import Language
from ckanext.digitraffic_core.model.location import Location
from ckanext.digitraffic_core.model.network_coverage import NetworkCoverage
from ckanext.digitraffic_core.model.mobility_data_standard import MobilityDataStandard
from ckanext.digitraffic_core.model.mobility_theme import (
    MOBILITY_THEME_TREE,
    MobilityTheme,
    MobilityThemeSub,
)
from ckanext.digitraffic_core.model.rights_type import RightsType
from ckanext.digitraffic_core.model.theme import Theme
from ckanext.digitraffic_core.rdf.adms import ADMS
from ckanext.digitraffic_core.rdf.dqv import DQV
from ckanext.digitraffic_core.rdf.mobility_dcat_ap import MOBILITYDCATAP
from ckanext.digitraffic_core.rdf.oa import OA
from ckanext.digitraffic_core.tests.organization_contacts.contact_test_util import (
    INDIVIDUAL_TYPE,
    links,
    organization_contact,
)
from rdflib import DCAT, DCTERMS, FOAF, RDF, URIRef, XSD, Namespace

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
        # the linked organisation contact is published as a vCard of its subclass
        contact_ref = g.value(dataset_ref, DCAT.contactPoint, None)
        assert (contact_ref, RDF.type, VCARD.Organization) in g
        assert (contact_ref, RDF.type, VCARD.Kind) not in g
        assert g.value(contact_ref, VCARD["organization-name"], None) is None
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

    def _create_base_dataset(self):
        """Helper to create minimal dataset for assessment testing."""
        user = factories.User()
        owner_org = factories.Organization(
            users=[{"name": user["id"], "capacity": "admin"}]
        )
        dataset_frequency = list(Frequency.get_iris())[0]
        dataset_spatial = list(Location.get_iris())[0]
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
        return owner_org, {
            "owner_org": owner_org["id"],
            "type": "dataset",
            "frequency": dataset_frequency,
            "mobility_theme": dataset_mobility_theme,
            "mobility_theme_sub": dataset_mobility_theme_sub,
            "spatial": dataset_spatial,
            "title_translated": {"en": "English title"},
            "notes_translated": {"en": "English description"},
            "resources": [
                {
                    "url": "http://localhost:8080/foo",
                    "format": Format(list(Format.get_iris())[0]).get_label("en"),
                    "mobility_data_standard": list(MobilityDataStandard.get_iris())[0],
                    "rights_type": list(RightsType.get_iris())[0],
                }
            ],
            "contact_point": links(
                organization_contact(owner_org, fn="Test Contact", has_email="test@example.com")
            ),
        }

    def test_person_contact_point_with_affiliation(self):
        owner_org, dataset_dict = self._create_base_dataset()
        consultancy = factories.Organization(title="Konsultointi Oy")
        dataset_dict["contact_point"] = links(
            organization_contact(
                owner_org,
                contact_point_type=INDIVIDUAL_TYPE,
                fn="Maija Konsultti",
                has_email="maija@example.com",
                affiliation=consultancy["name"],
            )
        )
        dataset = factories.Dataset(**dataset_dict)

        serializer = RDFSerializer()
        dataset_ref = serializer.graph_from_dataset(dataset)
        g = serializer.g

        contact_ref = g.value(dataset_ref, DCAT.contactPoint, None)
        assert (contact_ref, RDF.type, VCARD.Individual) in g
        assert str(g.value(contact_ref, VCARD.fn, None)) == "Maija Konsultti"
        assert [str(name) for name in g.objects(contact_ref, VCARD["organization-name"])] == ["Konsultointi Oy"]

    def test_assessment_absent(self):
        """Test RDF generation when assessment fields are absent."""
        owner_org, dataset_dict = self._create_base_dataset()
        dataset = factories.Dataset(**dataset_dict)
        
        serializer = RDFSerializer()
        dataset_ref = serializer.graph_from_dataset(dataset)
        g = serializer.g
        
        # No assessment triples should exist
        assessment_triples = list(
            g.triples((dataset_ref, MOBILITYDCATAP.assessmentResult, None))
        )
        assert len(assessment_triples) == 0

    def test_assessment_date_only(self):
        """Test RDF generation with assessment_date but no assessment_result."""
        owner_org, dataset_dict = self._create_base_dataset()
        assessment_date = "2026-01-15"
        dataset_dict["assessment_date"] = assessment_date
        
        dataset = factories.Dataset(**dataset_dict)
        
        serializer = RDFSerializer()
        dataset_ref = serializer.graph_from_dataset(dataset)
        g = serializer.g
        
        # Assessment should exist with one triple (date + type)
        assessment_refs = list(
            g.objects(dataset_ref, MOBILITYDCATAP.assessmentResult)
        )
        assert len(assessment_refs) == 1
        
        assessment_ref = assessment_refs[0]
        
        # Check Assessment type
        assert (assessment_ref, RDF.type, MOBILITYDCATAP.Assessment) in g
        
        # Check date is present and has correct datatype
        dates = list(g.objects(assessment_ref, DCTERMS.issued))
        assert len(dates) == 1
        assert dates[0].datatype == XSD.date
        assert str(dates[0]) == assessment_date
        
        # Check result is absent
        results = list(g.objects(assessment_ref, OA.hasBody))
        assert len(results) == 0

    def test_assessment_result_only(self):
        """Test RDF generation with assessment_result but no assessment_date."""
        owner_org, dataset_dict = self._create_base_dataset()
        assessment_result = "https://example.com/assessment/result"
        dataset_dict["assessment_result"] = assessment_result
        
        dataset = factories.Dataset(**dataset_dict)
        
        serializer = RDFSerializer()
        dataset_ref = serializer.graph_from_dataset(dataset)
        g = serializer.g
        
        # Assessment should exist
        assessment_refs = list(
            g.objects(dataset_ref, MOBILITYDCATAP.assessmentResult)
        )
        assert len(assessment_refs) == 1
        
        assessment_ref = assessment_refs[0]
        
        # Check Assessment type
        assert (assessment_ref, RDF.type, MOBILITYDCATAP.Assessment) in g
        
        # Check result is present and is a URI
        results = list(g.objects(assessment_ref, OA.hasBody))
        assert len(results) == 1
        assert isinstance(results[0], URIRef)
        assert str(results[0]) == assessment_result
        
        # Check date is absent
        dates = list(g.objects(assessment_ref, DCTERMS.issued))
        assert len(dates) == 0

    def test_assessment_both_fields(self):
        """Test RDF generation with both assessment_date and assessment_result."""
        owner_org, dataset_dict = self._create_base_dataset()
        assessment_date = "2026-02-20"
        assessment_result = "https://example.com/assessment/pass"
        dataset_dict["assessment_date"] = assessment_date
        dataset_dict["assessment_result"] = assessment_result
        
        dataset = factories.Dataset(**dataset_dict)
        
        serializer = RDFSerializer()
        dataset_ref = serializer.graph_from_dataset(dataset)
        g = serializer.g
        
        # Assessment should exist as single instance (0..1 cardinality)
        assessment_refs = list(
            g.objects(dataset_ref, MOBILITYDCATAP.assessmentResult)
        )
        assert len(assessment_refs) == 1, "Assessment cardinality must be 0..1 (single instance)"
        
        assessment_ref = assessment_refs[0]
        
        # Check Assessment type
        assert (assessment_ref, RDF.type, MOBILITYDCATAP.Assessment) in g
        
        # Count total triples for assessment (type + date + result = 3)
        assessment_triples = list(g.triples((assessment_ref, None, None)))
        # Should have exactly 3 triples: RDF.type, DCTERMS.issued, OA.hasBody
        assert len(assessment_triples) == 3, (
            f"Expected 3 assessment triples (type, date, result), got {len(assessment_triples)}: "
            f"{[(str(p), str(o)) for s, p, o in assessment_triples]}"
        )
        
        # Check date with correct datatype
        dates = list(g.objects(assessment_ref, DCTERMS.issued))
        assert len(dates) == 1
        assert dates[0].datatype == XSD.date
        assert str(dates[0]) == assessment_date
        
        # Check result URI
        results = list(g.objects(assessment_ref, OA.hasBody))
        assert len(results) == 1
        assert isinstance(results[0], URIRef)
        assert str(results[0]) == assessment_result

    def test_quality_annotation_target_uses_oa_has_target(self):
        owner_org, dataset_dict = self._create_base_dataset()
        quality_description = "https://example.com/quality/description"
        dataset_dict["quality_description"] = [quality_description]

        dataset = factories.Dataset(**dataset_dict)

        serializer = RDFSerializer()
        dataset_ref = serializer.graph_from_dataset(dataset)
        g = serializer.g

        annotation_refs = list(g.objects(dataset_ref, DQV.hasQualityAnnotation))
        assert len(annotation_refs) == 1
        annotation_ref = annotation_refs[0]

        assert list(g.objects(annotation_ref, OA.hasTarget)) == [dataset_ref]
        assert list(g.objects(annotation_ref, OA.hasBody)) == [
            URIRef(quality_description)
        ]
        assert (annotation_ref, DCAT.Dataset, None) not in g

    def test_quality_annotation_multiple_values(self):
        """Quality annotation is repeating (0..n) in mobilityDCAT-AP."""
        owner_org, dataset_dict = self._create_base_dataset()
        descriptions = [
            "https://example.com/quality/description",
            "https://example.com/quality/other-description",
        ]
        dataset_dict["quality_description"] = descriptions

        dataset = factories.Dataset(**dataset_dict)

        serializer = RDFSerializer()
        dataset_ref = serializer.graph_from_dataset(dataset)
        g = serializer.g

        annotation_refs = list(g.objects(dataset_ref, DQV.hasQualityAnnotation))
        assert len(annotation_refs) == 2
        assert {
            str(body)
            for annotation_ref in annotation_refs
            for body in g.objects(annotation_ref, OA.hasBody)
        } == set(descriptions)

    def test_georeferencing_method_multiple_values(self):
        """Georeferencing method is repeating (0..n) in mobilityDCAT-AP."""
        owner_org, dataset_dict = self._create_base_dataset()
        methods = sorted(GeoreferencingMethod.get_iris())[:2]
        dataset_dict["georeferencing_method"] = methods

        dataset = factories.Dataset(**dataset_dict)

        serializer = RDFSerializer()
        dataset_ref = serializer.graph_from_dataset(dataset)

        assert {
            str(o)
            for o in serializer.g.objects(
                dataset_ref, MOBILITYDCATAP.georeferencingMethod
            )
        } == set(methods)

    def test_network_coverage_multiple_values(self):
        """Network coverage is repeating (0..n) in mobilityDCAT-AP."""
        owner_org, dataset_dict = self._create_base_dataset()
        coverages = sorted(NetworkCoverage.get_iris())[:2]
        dataset_dict["network_coverage"] = coverages

        dataset = factories.Dataset(**dataset_dict)

        serializer = RDFSerializer()
        dataset_ref = serializer.graph_from_dataset(dataset)

        assert {
            str(o)
            for o in serializer.g.objects(
                dataset_ref, MOBILITYDCATAP.networkCoverage
            )
        } == set(coverages)

    def test_intended_information_service_multiple_values(self):
        """Intended information service is repeating (0..n) in mobilityDCAT-AP."""
        owner_org, dataset_dict = self._create_base_dataset()
        services = sorted(IntendedInformationService.get_iris())[:2]
        dataset_dict["intended_information_service"] = services

        dataset = factories.Dataset(**dataset_dict)

        serializer = RDFSerializer()
        dataset_ref = serializer.graph_from_dataset(dataset)

        assert {
            str(o)
            for o in serializer.g.objects(
                dataset_ref, MOBILITYDCATAP.intendedInformationService
            )
        } == set(services)

    def test_language_multiple_values(self):
        """Dataset language is repeating (0..n) in mobilityDCAT-AP."""
        owner_org, dataset_dict = self._create_base_dataset()
        languages = sorted(Language.get_iris())[:2]
        dataset_dict["language"] = languages

        dataset = factories.Dataset(**dataset_dict)

        serializer = RDFSerializer()
        dataset_ref = serializer.graph_from_dataset(dataset)

        assert {
            str(o) for o in serializer.g.objects(dataset_ref, DCTERMS.language)
        } == set(languages)

    def test_mobility_theme_multiple_values(self):
        """Mobility theme is repeating (1..n) in mobilityDCAT-AP."""
        owner_org, dataset_dict = self._create_base_dataset()
        theme = "https://w3id.org/mobilitydcat-ap/mobility-theme/"
        themes = [
            theme + "parking-service-and-rest-area-information",
            theme + "real-time-traffic-data",
            theme + "bike-parking-locations",
        ]
        dataset_dict["mobility_theme"] = themes[:2]
        dataset_dict["mobility_theme_sub"] = themes[2:]

        dataset = factories.Dataset(**dataset_dict)

        serializer = RDFSerializer()
        dataset_ref = serializer.graph_from_dataset(dataset)

        assert {
            str(o) for o in serializer.g.objects(dataset_ref, MOBILITYDCATAP.mobilityTheme)
        } == set(themes)

    def test_applicable_legislation_multiple_values(self):
        owner_org, dataset_dict = self._create_base_dataset()
        mobility_theme = "https://w3id.org/mobilitydcat-ap/mobility-theme/"
        dataset_dict["mobility_theme"] = mobility_theme + "parking-service-and-rest-area-information"
        del dataset_dict["mobility_theme_sub"]

        dataset = factories.Dataset(**dataset_dict)

        serializer = RDFSerializer()
        dataset_ref = serializer.graph_from_dataset(dataset)

        assert {
            str(o)
            for o in serializer.g.objects(
                dataset_ref, URIRef("http://data.europa.eu/r5r/applicableLegislation")
            )
        } == {
            "https://eur-lex.europa.eu/eli/reg_del/2013/885/oj",
            "https://eur-lex.europa.eu/eli/reg_del/2022/670/oj",
            "https://eur-lex.europa.eu/eli/reg_del/2024/490/oj",
        }

    def test_theme_multiple_values(self):
        """Dataset theme is repeating (0..n) in DCAT-AP."""
        owner_org, dataset_dict = self._create_base_dataset()
        themes = sorted(Theme.get_iris())[:2]
        dataset_dict["theme"] = themes

        dataset = factories.Dataset(**dataset_dict)

        serializer = RDFSerializer()
        dataset_ref = serializer.graph_from_dataset(dataset)

        assert {
            str(o) for o in serializer.g.objects(dataset_ref, DCAT.theme)
        } == set(themes)

    def test_rights_type_multiple_values(self):
        """Rights statement type is repeating (1..n) in mobilityDCAT-AP."""
        owner_org, dataset_dict = self._create_base_dataset()
        rights_types = sorted(RightsType.get_iris())[:2]
        dataset_dict["resources"][0]["rights_type"] = rights_types

        dataset = factories.Dataset(**dataset_dict)

        serializer = RDFSerializer()
        dataset_ref = serializer.graph_from_dataset(dataset)
        g = serializer.g
        distribution_ref = g.value(dataset_ref, DCAT.distribution, None)
        rights_ref = g.value(distribution_ref, DCTERMS.rights, None)

        assert {str(o) for o in g.objects(rights_ref, DCTERMS.type)} == set(
            rights_types
        )

    def test_sample_multiple_values(self):
        """Distribution sample is repeating (0..n) in mobilityDCAT-AP."""
        owner_org, dataset_dict = self._create_base_dataset()
        samples = [
            "https://example.com/sample/a.csv",
            "https://example.com/sample/b.csv",
        ]
        dataset_dict["resources"][0]["sample"] = samples

        dataset = factories.Dataset(**dataset_dict)

        serializer = RDFSerializer()
        dataset_ref = serializer.graph_from_dataset(dataset)
        g = serializer.g
        distribution_ref = g.value(dataset_ref, DCAT.distribution, None)

        assert {str(o) for o in g.objects(distribution_ref, ADMS.sample)} == set(
            samples
        )

    def test_conforms_to_multiple_values(self):
        """Spatial reference system is repeating (0..n) in mobilityDCAT-AP."""
        owner_org, dataset_dict = self._create_base_dataset()
        references = [
            "https://www.opengis.net/def/crs/EPSG/0/3067",
            "https://www.opengis.net/def/crs/EPSG/0/4326",
        ]
        dataset_dict["conforms_to"] = references

        dataset = factories.Dataset(**dataset_dict)

        serializer = RDFSerializer()
        dataset_ref = serializer.graph_from_dataset(dataset)

        assert {
            str(o) for o in serializer.g.objects(dataset_ref, DCTERMS.conformsTo)
        } == set(references)
