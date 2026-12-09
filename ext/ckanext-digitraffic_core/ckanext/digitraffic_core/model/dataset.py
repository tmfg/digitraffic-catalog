from typing import TypedDict, List, NotRequired, Optional

from rdflib import Literal, DCAT, DCTERMS, RDF, URIRef, OWL
from ckanext.digitraffic_core.rdf.adms import ADMS
from ckanext.digitraffic_core.model.agent import Agent

from ckanext.digitraffic_core.model.assessment import Assessment
from ckanext.digitraffic_core.model.class_instance import ClassInstance
from ckanext.digitraffic_core.model.contact_point import ContactPoint
from ckanext.digitraffic_core.model.distribution import Distribution
from ckanext.digitraffic_core.model.frequency import Frequency
from ckanext.digitraffic_core.model.intended_information_service import (
    IntendedInformationService,
)
from ckanext.digitraffic_core.model.location import Location
from ckanext.digitraffic_core.model.georeferencing_method import GeoreferencingMethod
from ckanext.digitraffic_core.model.network_coverage import NetworkCoverage
from ckanext.digitraffic_core.model.spatial_reference import SpatialReference
from ckanext.digitraffic_core.model.theme import Theme
from ckanext.digitraffic_core.model.transport_mode import TransportMode
from ckanext.digitraffic_core.model.mobility_theme import (
    MobilityTheme,
    MobilityThemeSub,
    is_valid_mobility_theme_sub,
)
from ckanext.digitraffic_core.model.period_of_time import PeriodOfTime
from ckanext.digitraffic_core.model.quality_annotation import QualityAnnotation
from ckanext.digitraffic_core.rdf.mobility_dcat_ap import MOBILITYDCATAP
from ckanext.digitraffic_core.rdf.dcat_ap import DCATAP
from ckanext.digitraffic_core.rdf.dqv import DQV


class DatasetInput(TypedDict):
    # Mandatory properties
    description: List[Literal]
    distribution: List[Distribution]
    accrualPeriodicity: Frequency
    mobility_theme: MobilityTheme
    mobility_theme_sub: NotRequired[MobilityThemeSub]
    spatial: Location
    title: Literal
    publisher: Agent
    # Recommended properties
    georeferencing_methods: NotRequired[List[GeoreferencingMethod]]
    contact_points: NotRequired[List[ContactPoint]]
    network_coverage: NotRequired[List[NetworkCoverage]]
    conforms_to: NotRequired[List[SpatialReference]]
    rights_holders: NotRequired[List[Agent]]
    temporal: NotRequired[PeriodOfTime]
    theme: NotRequired[List[Theme]]
    transport_mode: NotRequired[TransportMode]
    # Optional properties
    assessment: NotRequired[Assessment]
    intended_information_service: NotRequired[List[IntendedInformationService]]
    quality_annotations: NotRequired[List[QualityAnnotation]]
    language: NotRequired[List[URIRef]]
    related_resource: NotRequired[List[URIRef]]
    is_referenced_by: NotRequired[List[URIRef]]
    version_info: NotRequired[Literal]
    version_notes: NotRequired[List[Literal]]
    applicable_legislation: NotRequired[List[URIRef]]


class Dataset(ClassInstance):

    def __init__(self, iri: str, input: DatasetInput):
        super().__init__(iri, DCAT.Dataset)
        if not self._is_valid_input(input):
            raise ValueError(f"{input} is not a valid input for Dataset")
        # Mandatory properties
        self.description = input["description"]
        self.distribution = input["distribution"]
        self.accrualPeriodicity = input["accrualPeriodicity"]
        self.mobility_theme = input["mobility_theme"]
        self.mobility_theme_sub = input.get("mobility_theme_sub")
        self.spatial = input["spatial"]
        self.title = input["title"]
        self.publisher = input["publisher"]
        # Recommended properties
        self.georeferencing_methods = input.get("georeferencing_methods")
        self.contact_points = input.get("contact_points")
        self.network_coverage = input.get("network_coverage")
        self.conforms_to = input.get("conforms_to")
        self.rights_holders = input.get("rights_holders")
        self.temporal = input.get("temporal")
        self.theme = input.get("theme")
        self.transport_mode = input.get("transport_mode")
        # Optional properties
        self.assessment = input.get("assessment")
        self.intended_information_service = input.get("intended_information_service")
        self.quality_annotations = input.get("quality_annotations")
        self.language = input.get("language")
        self.related_resource = input.get("related_resource")
        self.is_referenced_by = input.get("is_referenced_by")
        self.version_info = input.get("version_info")
        self.version_notes = input.get("version_notes")
        self.applicable_legislation = input.get("applicable_legislation")

    def _is_valid_input(self, input: DatasetInput) -> bool:
        mobility_theme_sub = input.get("mobility_theme_sub")
        if mobility_theme_sub:
            return is_valid_mobility_theme_sub(
                input["mobility_theme"], mobility_theme_sub
            )
        return True

    def predicate_objects(self):
        pos = [
            (RDF.type, self.type),
            # multilingual field
            *[(DCTERMS.description, entry) for entry in self.description],
            (DCTERMS.accrualPeriodicity, self.accrualPeriodicity),
            (MOBILITYDCATAP.mobilityTheme, self.mobility_theme),
            (
                (MOBILITYDCATAP.mobilityTheme, self.mobility_theme_sub)
                if self.mobility_theme_sub
                else None
            ),
            (DCTERMS.spatial, self.spatial),
            (DCTERMS.title, self.title),
            (DCTERMS.publisher, self.publisher),
            *[(DCAT.distribution, dist) for dist in self.distribution],
            *(
                [
                    (MOBILITYDCATAP.georeferencingMethod, method)
                    for method in self.georeferencing_methods
                ]
                if self.georeferencing_methods
                else []
            ),
            *(
                [
                    (DCAT.contactPoint, contact_point)
                    for contact_point in self.contact_points
                ]
                if self.contact_points
                else []
            ),
            *(
                [
                    (MOBILITYDCATAP.networkCoverage, coverage)
                    for coverage in self.network_coverage
                ]
                if self.network_coverage
                else []
            ),
            *(
                [(DCTERMS.conformsTo, reference) for reference in self.conforms_to]
                if self.conforms_to
                else []
            ),
            *(
                [
                    (DCTERMS.rightsHolder, rights_holder)
                    for rights_holder in self.rights_holders
                ]
                if self.rights_holders
                else []
            ),
            (DCTERMS.temporal, self.temporal) if self.temporal else None,
            *(
                [(DCAT.theme, theme) for theme in self.theme]
                if self.theme
                else []
            ),
            (
                (MOBILITYDCATAP.transportMode, self.transport_mode)
                if self.transport_mode
                else None
            ),
            *(
                [
                    (DCTERMS.rightsHolder, rights_holder)
                    for rights_holder in self.rights_holders
                ]
                if self.rights_holders
                else []
            ),
            (
                (MOBILITYDCATAP.assessmentResult, self.assessment)
                if self.assessment
                else None
            ),
            *(
                [
                    (MOBILITYDCATAP.intendedInformationService, service)
                    for service in self.intended_information_service
                ]
                if self.intended_information_service
                else []
            ),
            *(
                [
                    (DQV.hasQualityAnnotation, annotation)
                    for annotation in self.quality_annotations
                ]
                if self.quality_annotations
                else []
            ),
            *(
                [(DCTERMS.language, language) for language in self.language]
                if self.language
                else []
            ),
            *(
                [
                    (DCTERMS.relation, dataset_url)
                    for dataset_url in self.related_resource
                ]
                if self.related_resource
                else []
            ),
            (
                (OWL.versionInfo, self.version_info)
                if self.version_info
                else None
            ),
            *(
                [
                    (ADMS.versionNotes, version_note)
                    for version_note in self.version_notes
                ]
                if self.version_notes
                else []
            ),
            *(
                [
                    (DCTERMS.isReferencedBy, dataset_url)
                    for dataset_url in self.is_referenced_by
                ]
                if self.is_referenced_by
                else []
            ),
            *(
                [
                    (DCATAP.applicableLegislation, legislation)
                    for legislation in self.applicable_legislation
                ]
                if self.applicable_legislation
                else []
            ),
        ]
        return [po for po in pos if po is not None]
