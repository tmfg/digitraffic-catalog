from typing import Dict

from rdflib import DCTERMS, Dataset, RDFS, URIRef

from ckan_schema.mobility_dcat_ap_converter.range_value_converter import (
    RangeValueConverter,
)
from dcat_schema_transpiler.rdfs.rdfs_class import RDFSClass
from dcat_schema_transpiler.rdfs.rdfs_property import RDFSProperty
from mobility_dcat_ap.dataset import CVOCAB_RIGHTS_STATEMENT_TYPE


class RightsStatement(RangeValueConverter):
    iri = DCTERMS.RightsStatement
    mandatory_properties = {DCTERMS.type}
    recommended_properties = {RDFS.label}

    def __init__(self, clazz: RDFSClass, parent_class_iri: URIRef = None):
        super().__init__(clazz)

    def ckan_field(self, p: RDFSProperty, pointer: str = None) -> str:
        mappings = {DCTERMS.type: "rights_type"}
        field_name = mappings.get(p.iri)

        if field_name is not None:
            return field_name
        else:
            raise ValueError(
                f"A mapping was not found between the class {self.clazz.iri} property {p.iri} and CKAN datamodel"
            )

    def get_range_value(self, ds: Dataset, clazz_p: RDFSProperty) -> RDFSClass | None:
        return super().get_range_value(ds, clazz_p)

    def get_schema(self, ds: Dataset, clazz_p: RDFSProperty, is_required: bool = False):
        if clazz_p.is_iri(RDFS.label):
            schema = dict(
                field_name=self.ckan_field(clazz_p),
                required=is_required,
                **super().get_property_label_with_help_text(clazz_p.iri),
            )
        elif clazz_p.iri in DCTERMS.type:
            schema = self.controlled_vocab_field(clazz_p, ds, is_required)
        else:
            schema = super().get_schema(ds, clazz_p, is_required)
        if schema is None:
            return None
        return {
            **schema,
            **super().get_necessity_mapping(clazz_p.iri),
        }

    def controlled_vocab_field(
        self, p: RDFSProperty, ds: Dataset, is_required: bool
    ) -> Dict:
        match p.iri:
            case DCTERMS.type:
                g = ds.get_graph(URIRef(CVOCAB_RIGHTS_STATEMENT_TYPE))
                return {
                    "field_name": self.ckan_field(p),
                    **super().get_property_label_with_help_text(p.iri),
                    "required": is_required,
                    "preset": "multi_select",
                    "sorted_choices": True,
                    "form_include_blank_choice": True,
                    "choices": RangeValueConverter.vocab_choices(
                        graph=g, vocab=CVOCAB_RIGHTS_STATEMENT_TYPE
                    ),
                    "validators": super().get_validators(
                        ["value_to_list", "rights_type_validator"]
                    ),
                    "output_validators": "rights_type_validator",
                }

    def is_property_required(self, property: RDFSProperty) -> bool:
        return property.iri in RightsStatement.mandatory_properties
