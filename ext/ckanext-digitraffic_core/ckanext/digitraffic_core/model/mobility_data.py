import json
import re
from datetime import datetime
from typing import Any, Dict, Optional

from ckan import model
from ckanext.dcat.profiles import VCARD
from ckanext.dcat.utils import (
    catalog_uri,
    publisher_uri_organization_fallback,
    resource_uri,
)
from ckanext.digitraffic_core.helpers import helpers
from ckanext.digitraffic_core.helpers.helpers import url_from_dataset_id
from ckanext.digitraffic_core.model.address import VCARDAddress
from ckanext.digitraffic_core.model.agent import Agent
from ckanext.digitraffic_core.model.application_layer_protocol import (
    ApplicationLayerProtocol,
)
from ckanext.digitraffic_core.model.assessment import Assessment
from ckanext.digitraffic_core.model.catalog_record import CatalogRecord
from ckanext.digitraffic_core.model.communication_method import CommunicationMethod
from ckanext.digitraffic_core.model.contact_point import ContactPoint
from ckanext.digitraffic_core.model.data_service import DataService
from ckanext.digitraffic_core.model.dataset import Dataset
from ckanext.digitraffic_core.model.distribution import Distribution
from ckanext.digitraffic_core.model.format import Format
from ckanext.digitraffic_core.model.frequency import Frequency
from ckanext.digitraffic_core.model.georeferencing_method import GeoreferencingMethod
from ckanext.digitraffic_core.model.intended_information_service import (
    IntendedInformationService,
)
from ckanext.digitraffic_core.model.license_document import LicenseDocument
from ckanext.digitraffic_core.model.location import Location
from ckanext.digitraffic_core.model.mobility_data_standard import MobilityDataStandard
from ckanext.digitraffic_core.model.mobility_theme import (
    MobilityTheme,
    MobilityThemeSub,
)
from ckanext.digitraffic_core.model.network_coverage import NetworkCoverage
from ckanext.digitraffic_core.model.organization import Organization
from ckanext.digitraffic_core.model.period_of_time import PeriodOfTime
from ckanext.digitraffic_core.model.quality_annotation import QualityAnnotation
from ckanext.digitraffic_core.model.rights_statement import RightsStatement
from ckanext.digitraffic_core.model.spatial_reference import SpatialReference
from ckanext.digitraffic_core.model.standard_license import StandardLicense
from ckanext.digitraffic_core.model.theme import Theme
from ckanext.digitraffic_core.model.transport_mode import TransportMode
from rdflib import XSD, Literal, URIRef


class MobilityData:
    catalog_record: CatalogRecord

    def __init__(self, dataset_dict: dict[str, Any], dataset_ref: URIRef):
        organization_ref = dataset_dict.get(
            "publisher_uri", publisher_uri_organization_fallback(dataset_dict)
        )

        contact_points = (
            {
                "contact_points": [
                    ContactPoint(
                        None,
                        {
                            "email": self._mail_to_uri(contact_point["has_email"]),
                            "full_name": Literal(contact_point["fn"]),
                            "website": (
                                self._url_to_uri(contact_point.get("has_url"))
                                if contact_point.get("has_url")
                                else None
                            ),
                            "address": self._optional_resource(
                                VCARDAddress,
                                {
                                    "country_name": self._optional_literal(
                                        contact_point.get("country_name")
                                    ),
                                    "locality": self._optional_literal(
                                        contact_point.get("locality")
                                    ),
                                    "postal_code": self._optional_literal(
                                        contact_point.get("postal_code")
                                    ),
                                    "region": self._optional_literal(
                                        contact_point.get("region")
                                    ),
                                    "street_address": self._optional_literal(
                                        contact_point.get("street_address")
                                    ),
                                },
                            ),
                            "kind": self._vcard_kind(
                                contact_point.get("contact_point_type")
                            ),
                            "affiliation": self._optional_literal(
                                contact_point.get("affiliation_title")
                            ),
                            "telephone": (
                                self._phonenumber_to_uri(
                                    contact_point.get("has_telephone")
                                )
                                if contact_point.get("has_telephone")
                                else None
                            ),
                        },
                    )
                    for contact_point in dataset_dict["contact_point"]
                ]
            }
            if dataset_dict.get("contact_point")
            else {}
        )

        assessment = self._build_assessment(dataset_dict)

        quality_annotations = (
            {
                "quality_annotations": [
                    QualityAnnotation(
                        None,
                        {
                            "quality_annotation_resource": URIRef(entry),
                            "quality_annotation_target": dataset_ref,
                        },
                    )
                    for entry in dataset_dict["quality_description"]
                ]
            }
            if dataset_dict.get("quality_description")
            else {}
        )

        is_referenced_by = (
            {
                "is_referenced_by": [
                    URIRef(url_from_dataset_id(dataset_id))
                    for dataset_id in dataset_dict["is_referenced_by"]
                    if dataset_id and helpers.is_dataset_public(dataset_id)
                ]
            }
            if dataset_dict.get("is_referenced_by")
            else {}
        )

        related_resource = (
            {
                "related_resource": [
                    URIRef(url_from_dataset_id(dataset_id))
                    for dataset_id in dataset_dict["related_resource"]
                    if dataset_id and helpers.is_dataset_public(dataset_id)
                ]
            }
            if dataset_dict.get("related_resource")
            else {}
        )

        def create_organization_agent(ref: str | None, name: str):
            return Organization(ref, {"name": Literal(name)})

        def create_rights_holder(rights_holder_data: Dict[str, Any]):
            organization = model.Group.get(rights_holder_data.get("organization"))
            if organization is None or organization.state != "active":
                return None
            return create_organization_agent(
                f"{catalog_uri().rstrip('/')}/organization/{organization.id}",
                organization.title or organization.name,
            )

        # Left out: rights holders saved before they were tied to an organisation, and deleted organisations
        rights_holders = [
            agent
            for agent in map(
                create_rights_holder, dataset_dict.get("rights_holder") or []
            )
            if agent is not None
        ]
        rights_holder = {"rights_holders": rights_holders} if rights_holders else {}
        start_timestamp_str = (
            dataset_dict.get("start_timestamp") + "Z"
            if dataset_dict.get("start_timestamp")
            else None
        )
        end_timestamp_str = (
            dataset_dict.get("end_timestamp") + "Z"
            if dataset_dict.get("end_timestamp")
            else None
        )

        def create_distribution(dist: dict) -> Distribution:
            start_timestamp_str = (
                dist["start_timestamp"] + "Z" if dist.get("start_timestamp") else None
            )
            end_timestamp_str = (
                dist["end_timestamp"] + "Z" if dist.get("end_timestamp") else None
            )

            def data_service_ref(service_endpoint_url: str) -> URIRef:
                ref_base = catalog_uri().rstrip("/") + "/"
                unique_service_name = re.sub(
                    r"-+",
                    "-",
                    re.sub(
                        r"[^a-zA-Z0-9]",
                        "-",
                        service_endpoint_url.split("?")[0].rstrip("/"),
                    ),
                )
                return URIRef(f"{ref_base}data-service/{unique_service_name}")

            temporal = (
                {
                    "temporal": PeriodOfTime(
                        None,
                        {
                            **(
                                {
                                    "start_timestamp": Literal(
                                        datetime.fromisoformat(start_timestamp_str)
                                    )
                                }
                                if start_timestamp_str
                                else {}
                            ),
                            **(
                                {
                                    "end_timestamp": Literal(
                                        datetime.fromisoformat(end_timestamp_str)
                                    )
                                }
                                if end_timestamp_str
                                else {}
                            ),
                        },
                    )
                }
                if dist.get("start_timestamp") or dist.get("end_timestamp")
                else {}
            )
            access_service = (
                {
                    "access_service": DataService(
                        data_service_ref(
                            dist["data_service"][0]["data_service_endpoint_url"]
                        ),
                        {
                            **(dist["data_service"][0]),
                            "access_rights": RightsStatement(None, dist["rights_type"]),
                            "dataset_ref": dataset_ref,
                        },  # type: ignore
                    )
                }
                if dist.get("data_service")
                else {}
            )
            print(access_service)

            return Distribution(
                resource_uri(dist),
                {
                    "access_url": Literal(dist["url"]),
                    "format": Format(dist["format_iri"]),
                    "description": [
                        Literal(
                            dist.get("description_translated", {}).get(key, ""),
                            lang=key,
                        )
                        for key in (dist.get("description_translated") or {}).keys()
                    ],
                    "mobility_data_standard": MobilityDataStandard(
                        dist["mobility_data_standard"],
                    ),
                    "rights": RightsStatement(None, dist["rights_type"]),
                    **(
                        {
                            "application_layer_protocol": ApplicationLayerProtocol(
                                dist.get("application_layer_protocol")
                            )
                        }
                        if dist.get("application_layer_protocol")
                        else {}
                    ),
                    **(
                        {
                            "license": LicenseDocument(
                                None,
                                {
                                    **(
                                        {
                                            "identifier": StandardLicense(
                                                dist.get("license_id")
                                            )
                                        }
                                        if dist.get("license_id")
                                        else {}
                                    ),
                                    **(
                                        {"label": Literal(dist.get("license_text"))}
                                        if dist.get("license_text")
                                        else {}
                                    ),
                                },
                            )
                        }
                        if dist.get("license_id") or dist.get("license_text")
                        else {}
                    ),
                    "data_format_notes": [
                        Literal(
                            dist.get("data_format_notes_translated", {}).get(key, ""),
                            lang=key,
                        )
                        for key in (
                            dist.get("data_format_notes_translated") or {}
                        ).keys()
                    ],
                    "communication_method": (
                        CommunicationMethod(dist["communication_method"])
                        if dist.get("communication_method")
                        else None
                    ),
                    "character_encoding": (
                        Literal(dist["character_encoding"])
                        if dist.get("character_encoding")
                        else None
                    ),
                    "download_url": (
                        URIRef(dist["download_url"])
                        if dist.get("download_url")
                        else None
                    ),
                    "data_grammar": (
                        URIRef(dist["data_grammar"])
                        if dist.get("data_grammar")
                        else None
                    ),
                    "sample": [URIRef(entry) for entry in dist.get("sample") or []],
                    **temporal,
                    **access_service,
                    **(
                        {
                            "title": [
                                Literal(
                                    dist.get("name_translated", {}).get(key, ""),
                                    lang=key,
                                )
                                for key in (dist.get("name_translated") or {}).keys()
                                if dist.get("name_translated")[key] != ""
                            ],
                        }
                    ),
                },
            )

        distribution = [create_distribution(dist) for dist in dataset_dict["resources"]]

        temporal = (
            {
                "temporal": PeriodOfTime(
                    None,
                    {
                        **(
                            {
                                "start_timestamp": Literal(
                                    datetime.fromisoformat(start_timestamp_str)
                                )
                            }
                            if start_timestamp_str
                            else {}
                        ),
                        **(
                            {
                                "end_timestamp": Literal(
                                    datetime.fromisoformat(end_timestamp_str)
                                )
                            }
                            if end_timestamp_str
                            else {}
                        ),
                    },
                )
            }
            if dataset_dict.get("start_timestamp") or dataset_dict.get("end_timestamp")
            else {}
        )
        theme = (
            {"theme": [Theme(entry) for entry in dataset_dict["theme"]]}
            if dataset_dict.get("theme")
            else {}
        )
        transport_mode = (
            {
                "transport_mode": [
                    TransportMode(entry) for entry in dataset_dict["transport_mode"]
                ]
            }
            if dataset_dict.get("transport_mode")
            else {}
        )

        spatial = {"spatial": [Location(entry) for entry in dataset_dict["spatial"]]}

        def maybe_many(value, model):
            if isinstance(value, list):
                return [model(v) for v in value]
            return model(value)

        dataset = Dataset(
            dataset_ref,
            {
                "description": [
                    Literal(
                        dataset_dict.get("notes_translated", {}).get(key, ""), lang=key
                    )
                    for key in (dataset_dict.get("notes_translated") or {}).keys()
                ],
                "distribution": distribution,
                "accrualPeriodicity": maybe_many(dataset_dict["frequency"], Frequency),
                "mobility_theme": [
                    MobilityTheme(entry) for entry in dataset_dict["mobility_theme"]
                ],
                "title": [
                    Literal(dataset_dict["title_translated"][key], lang=key)
                    for key in (dataset_dict.get("title_translated", {})).keys()
                    if dataset_dict["title_translated"][key] != ""
                ],
                "publisher": create_organization_agent(
                    organization_ref,
                    dataset_dict["organization"]["title"]
                    or dataset_dict["organization"]["name"],
                ),
                **(
                    {
                        "mobility_theme_sub": [
                            MobilityThemeSub(entry)
                            for entry in dataset_dict["mobility_theme_sub"]
                        ]
                    }
                    if dataset_dict.get("mobility_theme_sub")
                    else {}
                ),
                **(
                    {
                        "georeferencing_methods": [
                            GeoreferencingMethod(entry)
                            for entry in dataset_dict["georeferencing_method"]
                        ]
                    }
                    if dataset_dict.get("georeferencing_method")
                    else {}
                ),
                **(
                    {
                        "network_coverage": [
                            NetworkCoverage(entry)
                            for entry in dataset_dict["network_coverage"]
                        ]
                    }
                    if dataset_dict.get("network_coverage")
                    else {}
                ),
                **(
                    {
                        "conforms_to": [
                            SpatialReference(entry)
                            for entry in dataset_dict["conforms_to"]
                        ]
                    }
                    if dataset_dict.get("conforms_to")
                    else {}
                ),
                **(
                    {"version_info": Literal(dataset_dict.get("version"))}
                    if dataset_dict.get("version")
                    else {}
                ),
                **(
                    {
                        "version_notes": [
                            Literal(
                                dataset_dict.get("version_notes_translated", {}).get(
                                    key, ""
                                ),
                                lang=key,
                            )
                            for key in (
                                dataset_dict.get("version_notes_translated") or {}
                            ).keys()
                            if dataset_dict.get("version_notes_translated")[key] != ""
                        ],
                    }
                ),
                **contact_points,
                **rights_holder,
                **(
                    {
                        "intended_information_service": [
                            IntendedInformationService(entry)
                            for entry in dataset_dict["intended_information_service"]
                        ]
                    }
                    if dataset_dict.get("intended_information_service")
                    else {}
                ),
                **(
                    {"language": [URIRef(entry) for entry in dataset_dict["language"]]}
                    if dataset_dict.get("language")
                    else {}
                ),
                **(
                    {
                        "applicable_legislation": [
                            URIRef(entry)
                            for entry in dataset_dict["applicable_legislation"]
                        ]
                    }
                    if dataset_dict.get("applicable_legislation")
                    else {}
                ),
                **quality_annotations,
                **assessment,
                **related_resource,
                **is_referenced_by,
                **temporal,
                **theme,
                **transport_mode,
                **spatial,
            },
        )

        # Catalog Record
        self.catalog_record = CatalogRecord(
            None,
            {
                "created": Literal(dataset_dict["metadata_created"]),
                "primary_topic": dataset,
                "modified": Literal(dataset_dict["metadata_modified"]),
            },
        )

    def _optional_literal(self, value: Any, datatype: str = None) -> Optional[Literal]:
        return Literal(value, datatype=datatype) if value else None

    def _vcard_kind(self, contact_point_type: Any) -> Optional[URIRef]:
        """
        The contact point's vCard subclass; anything else leaves the contact a vcard:Kind.
        """
        kinds = (VCARD.Organization, VCARD.Individual)
        return next((kind for kind in kinds if str(kind) == contact_point_type), None)

    def _build_assessment(self, dataset_dict: dict[str, Any]) -> dict:
        """
        Build Assessment from flat extras format.
        
        Migration transforms assessment storage from nested list to flat extras:
          Before: "assessment": [{"assessment_date": "2026-01-15", "assessment_result": "uri"}]
          After:  "assessment_date": "2026-01-15"
                  "assessment_result": "uri"
        
        The migration is guaranteed to complete successfully, so only the new
        flat extras format is supported. No backward compatibility needed.
        
        Returns dict with 'assessment' key containing Assessment object, or empty dict.
        """
        assessment_date = dataset_dict.get("assessment_date")
        assessment_result = dataset_dict.get("assessment_result")
        
        # Both fields are optional; return empty dict if neither present
        if not assessment_date and not assessment_result:
            return {}
        
        return {
            "assessment": Assessment(
                None,
                {
                    "assessment_date": self._optional_literal(
                        assessment_date,
                        datatype=XSD.date,
                    ),
                    "assessment_result": (
                        URIRef(assessment_result)
                        if assessment_result
                        else None
                    ),
                },
            )
        }

    def _optional_resource(self, resource_constructor, values_dict: dict[str, Any]):
        is_values_given = any(values_dict.values())
        return (
            resource_constructor(
                None,
                values_dict,
            )
            if is_values_given
            else None
        )

    def _mail_to_uri(self, email: str) -> URIRef:
        if email.startswith("mailto:"):
            return URIRef(email)
        return URIRef(f"mailto:{email}")

    def _url_to_uri(self, url: str) -> URIRef:
        if url.startswith("http://") or url.startswith("https://"):
            return URIRef(url)
        return URIRef(f"http://{url}")

    def _phonenumber_to_uri(self, phone: str) -> URIRef:
        if phone.startswith("tel:"):
            return URIRef(phone)
        normalized_phone = phone.replace(" ", "")
        return URIRef(f"tel:{normalized_phone}")
