from functools import partial
from typing import Any, Dict, List

from ckan_schema.mobility_dcat_ap_converter.class_converter import ClassConverter
from ckan_schema.mobility_dcat_ap_converter.classes.agent import Agent
from ckan_schema.mobility_dcat_ap_converter.classes.dataset import DCATDataset
from ckan_schema.mobility_dcat_ap_converter.classes.distribution import Distribution
from ckan_schema.mobility_dcat_ap_converter.classes.license_document import (
    LicenseDocument,
)
from ckan_schema.mobility_dcat_ap_converter.classes.locn_address import LOCNAddress
from ckan_schema.mobility_dcat_ap_converter.classes.organization import Organization
from ckan_schema.mobility_dcat_ap_converter.classes.rights_statement import (
    RightsStatement,
)
from ckan_schema.mobility_dcat_ap_converter.range_value_converter import Necessity
from ckan_schema.mobility_dcat_ap_converter.i18n.translations import TRANSLATIONS
from mobility_dcat_ap.namespace import MOBILITYDCATAP
from rdflib import Dataset
from rdflib.namespace import DCAT, DCTERMS, FOAF, ORG, OWL, SKOS

from dcat_schema_transpiler.mobility_dcat_ap.dataset import CNT, OA
from dcat_schema_transpiler.namespaces.ADMS import ADMS
from dcat_schema_transpiler.namespaces.DQV import DQV
from dcat_schema_transpiler.namespaces.LOCN import LOCN
from dcat_schema_transpiler.rdfs.rdfs_class import RDFSClass
from dcat_schema_transpiler.namespaces.VCARD import VCARD


def sort_by_field_name(order_list: List[str], field: Dict[str, Any]):
    try:
        return order_list.index(field["field_name"])
    except:
        return 9999


def sort_by_label(field: Dict[str, Any]):
    return field["label"]


def sort_by_en_label(field: Dict[str, Any]):
    return (
        field["label"]["en"]
        if (not isinstance(field["label"], str) and field.get("label", {}).get("en"))
        else field["label"]
    )


def sort_location(field: Dict[str, Any]):
    return (
        0 if "http://data.europa.eu/nuts/code" in field["value"] else 1,
        field["label"]["en"],
    )


def sort_dropdowns(schemas: List[Dict[str, Any]]):
    for schema in schemas:
        # sort here fields needing a specific order of choices
        if (
            schema.get("preset", "") == "select"
            or schema.get("preset", "") == "multi_select"
        ):
            if schema.get("field_name") == "spatial":
                schema["choices"].sort(key=sort_location)
            else:
                # default alphabetic sorting of form choices can be achieved by setting "sorted_choices: true" in the schema
                # sort here for convenience so that field order is not random in the generated schema
                schema["choices"].sort(key=sort_by_en_label)


def sort_repeating_subfields(schemas: List[Dict[str, Any]]):
    for schema in schemas:
        if schema.get("repeating_subfields") is not None:
            if schema.get("field_name") == "data_service":
                order = [
                    "data_service_title_translated",
                    "data_service_description_translated",
                    "data_service_endpoint_url",
                    "data_service_endpoint_description",
                ]
                schema["repeating_subfields"].sort(
                    key=partial(sort_by_field_name, order)
                )
            else:
                schema["repeating_subfields"].sort(key=sort_by_en_label)


def modifications_to_dataset_spec(dataset_fields: List[Dict[str, Any]]):
    """
    Modify the dataset fields in such a way that the app can use them. The resulting dataset fields
    should be compatible with the spec.
    """
    contact_point = list(
        filter(lambda x: x.get("field_name") == "contact_point", dataset_fields)
    )[0]
    # Recommended in mobilityDCAT-AP, but we require at least one contact point per dataset.
    contact_point["required"] = True
    contact_point["error_snippet"] = "repeating_field_errors.html"
    contact_point["form_blanks"] = 1
    contact_point["display_snippet"] = "contact_points.html"
    contact_point["contact_fields"] = [
        {
            "field_name": "contact_point_type",
            "label": TRANSLATIONS[VCARD.Kind]["contact_point_type"],
            "required": True,
            "necessity": Necessity.MANDATORY.value,
            "preset": "select",
            "form_include_blank_choice": False,
            "default": str(VCARD.Organization),
            "choices": [
                {"value": str(VCARD.Organization), "label": TRANSLATIONS[VCARD.Organization]["label"]},
                {"value": str(VCARD.Individual), "label": TRANSLATIONS[VCARD.Individual]["label"]},
            ],
        },
        *contact_point["repeating_subfields"],
    ]
    for field in contact_point["contact_fields"]:
        if field["field_name"] == "affiliation":
            field["form_snippet"] = "affiliation_organization.html"
    # Scheming expands presets only in its own field lists, so the Contacts form needs the snippet.
    for field in contact_point["contact_fields"]:
        if field.get("preset") == "select":
            field["form_snippet"] = "select.html"
    contact_point["repeating_subfields"] = [
        {
            "field_name": "organization_contact",
            "label": TRANSLATIONS[VCARD.Kind]["label"],
            "help_text": TRANSLATIONS[VCARD.Kind]["help_text"],
            "required": True,
            "necessity": Necessity.MANDATORY.value,
            "form_snippet": "organization_contact.html",
            "validators": "scheming_required organization_contact_validator",
        },
    ]
    rights_holder = list(
        filter(lambda x: x.get("field_name") == "rights_holder", dataset_fields)
    )[0]
    rights_holder["repeating_subfields"] = [
        {
            "field_name": "organization",
            "label": {"en": "Organization", "fi": "Organisaatio", "sv": "Organisation"},
            "required": True,
            "necessity": Necessity.MANDATORY.value,
            "form_snippet": "rights_holder_organization.html",
            "display_snippet": "rights_holder_organization.html",
            "validators": "scheming_required rights_holder_organization_validator",
        },
    ]


def sort_dataset_fields(dataset_fields: List[Dict[str, Any]]):
    order = [
        "owner_org",
        "title_translated",
        "name",
        "notes_translated",
        "frequency",
        "mobility_theme",
        "mobility_theme_sub",
        "theme",
        "start_timestamp",
        "end_timestamp",
        "transport_mode",
        "spatial",
        "version",
        "version_notes_translated",
        "language",
        "georeferencing_method",
        "contact_point",
        "network_coverage",
        "conforms_to",
        "intended_information_service",
        "quality_description",
        "assessment",
        "related_resource",
        "is_referenced_by",
    ]
    dataset_fields.sort(key=partial(sort_by_field_name, order))
    sort_repeating_subfields(dataset_fields)
    sort_dropdowns(dataset_fields)


def sort_resource_fields(resource_fields: List[Dict[str, Any]]):
    order = [
        "url",
        "download_url",
        "data_service",
        "name_translated",
        "description_translated",
        "format",
        "application_layer_protocol",
        "data_grammar",
        "data_format_notes_translated",
        "character_encoding",
        "communication_method",
        "sample",
        "mobility_data_standard",
        "mobility_data_standard_schema",
        "mobility_data_standard_version",
        "rights_type",
        "license_id",
        "license_text",
        "start_timestamp",
        "end_timestamp",
    ]
    resource_fields.sort(key=partial(sort_by_field_name, order))
    sort_dropdowns(resource_fields)
    sort_repeating_subfields(resource_fields)


def sort_contact_point_fields(contact_point_fields: List[Dict[str, Any]]):
    order = [
        "fn",
        "affiliation",
        "has_email",
        "has_telephone",
        "has_url",
        "street_address",
        "locality",
        "postal_code",
        "region",
        "country_name",
    ]
    contact_point_fields.sort(key=partial(sort_by_field_name, order))
    sort_dropdowns(contact_point_fields)


def resource_fields(ds: Dataset) -> List:
    print(" # Creating Distribution fields...")
    distribution = RDFSClass.from_ds(DCAT.Distribution, ds)

    ckan_defaults = {DCTERMS.license, DCTERMS.title, DCTERMS.description}

    distribution_fields_to_omit = (
        (Distribution.recommended_properties | Distribution.optional_properties)
        - {
            ADMS.sample,
            CNT.characterEncoding,
            DCAT.accessService,
            DCAT.downloadURL,
            DCTERMS.temporal,
            MOBILITYDCATAP.communicationMethod,
            MOBILITYDCATAP.dataFormatNotes,
            MOBILITYDCATAP.grammar,
            MOBILITYDCATAP.applicationLayerProtocol,
        }
    ) - ckan_defaults

    class_converter = ClassConverter(distribution, ds)
    resource_fields = class_converter.convert(
        {
            DCAT.Distribution: distribution_fields_to_omit,
            DCTERMS.RightsStatement: RightsStatement.recommended_properties,
            DCAT.DataService: {
                DCAT.servesDataset,
                DCTERMS.license,
                DCTERMS.accessRights,
            },
        },
        True,
    )

    # append custom field needed to store format iri in ckan
    resource_fields.append(
        {
            "field_name": "format_iri",
            "required": False,
            "form_snippet": None,
            "validators": "set_format_iri",
        }
    )

    # The id of the distribution a converted distribution was made from; set by the VACO poll job
    resource_fields.append(
        {
            "field_name": "converted_from",
            "required": False,
            "form_snippet": None,
            "display_snippet": None,
            "validators": "converted_from_validator",
        }
    )

    sort_resource_fields(resource_fields)

    print(" # Distribution fields created!")

    return resource_fields


def dataset_fields(ds: Dataset) -> List:
    print(" # Creating Dataset fields...")
    catalog_record = RDFSClass.from_ds(DCAT.CatalogRecord, ds)

    class_converter = ClassConverter(catalog_record, ds)

    omitted_catalog_record_fields = {
        # Generated by CKAN
        DCTERMS.created,
        # Generated by CKAN
        DCTERMS.modified,
        # Should be omitted for now
        DCTERMS.language,
        DCTERMS.publisher,
    }

    omitted_dataset_fields = {
        # Dataset publisher is set to the organization
        DCTERMS.publisher,
        # Keywords, i.e. tags, are not implemented
        DCAT.keyword,
    } | (
        DCATDataset.optional_properties
        - {
            OWL.versionInfo,
            ADMS.versionNotes,
            MOBILITYDCATAP.assessmentResult,
            MOBILITYDCATAP.intendedInformationService,
            DQV.hasQualityAnnotation,
            DCTERMS.language,
            DCTERMS.relation,
            DCTERMS.isReferencedBy,
        }
    )

    all_FOAF_properties = {
        FOAF[name] for name in FOAF.__annotations__.keys() if not name[0].isupper()
    }
    all_ORG_properties = {
        ORG[name] for name in ORG.__annotations__.keys() if not name[0].isupper()
    } | {FOAF.name}
    all_LOCN_properties = {
        LOCN[name] for name in LOCN.__annotations__.keys() if not name[0].isupper()
    }
    relevant_agent_properties = (
        Agent.mandatory_properties
        | Agent.recommended_properties
        | Agent.optional_properties
    )
    relevant_organization_properties = (
        Organization.mandatory_properties
        | Organization.recommended_properties
        | Organization.optional_properties
    )
    relevant_locn_properties = (
        LOCNAddress.mandatory_properties
        | LOCNAddress.recommended_properties
        | LOCNAddress.optional_properties
    )

    omitted_agent_fields = (
        all_FOAF_properties | all_ORG_properties
    ) - relevant_agent_properties
    # org:Organization is a subclass of foaf:Agent. Therefore, it would be correct to include all properties
    # from foaf:Agent class. However, if we did that, it would create an infinite loop when creating fields
    omitted_organization_fields = all_ORG_properties - relevant_organization_properties
    omitted_locn_address_fields = all_LOCN_properties - relevant_locn_properties

    dataset_fields_schema_map = class_converter.convert(
        {
            DCAT.CatalogRecord: omitted_catalog_record_fields,
            DCAT.Distribution: "all",
            DCAT.Dataset: omitted_dataset_fields,
            DQV.QualityAnnotation: {OA.hasTarget},
            FOAF.Agent: omitted_agent_fields,
            ORG.Organization: omitted_organization_fields,
            LOCN.Address: omitted_locn_address_fields,
        },
        True,
    )

    dataset_fields_required_by_ckan = [
        {
            "field_name": "owner_org",
            "label": "Organization",
            "preset": "dataset_organization",
            "necessity": Necessity.MANDATORY.value,
            "required": True,
        },
    ]

    dataset_fields = dataset_fields_required_by_ckan + dataset_fields_schema_map

    sort_dataset_fields(dataset_fields)

    # sort contact_point subfields
    contact_point_fields = next(
        (field for field in dataset_fields if field["field_name"] == "contact_point"),
        None,
    )
    if contact_point_fields and contact_point_fields.get("repeating_subfields"):
        sort_contact_point_fields(contact_point_fields["repeating_subfields"])

    print(" # Dataset fields created!")

    modifications_to_dataset_spec(dataset_fields)

    # Filled in on save from the legislation that the mobility theme vocabulary links
    # to the dataset's data content category and subcategory, so there is no form input.
    dataset_fields.append(
        {
            "field_name": "applicable_legislation",
            "label": {
                "en": "Applicable legislation",
                "fi": "Sovellettava lainsäädäntö",
                "sv": "Tillämplig lagstiftning",
            },
            "required": False,
            "form_snippet": None,
            "display_snippet": "display_snippets/applicable_legislation.html",
            "validators": "applicable_legislation_from_mobility_theme",
            "output_validators": "scheming_multiple_choice_output",
        }
    )

    return dataset_fields


def schema(ds: Dataset):
    return {
        "scheming_version": 2,
        "dataset_type": "dataset",
        # ckanext-scheming ignores "required" on fields with repeating subfields
        "after_validators": "contact_point_required_validator",
        "dataset_fields": dataset_fields(ds),
        "resource_fields": resource_fields(ds),
    }
