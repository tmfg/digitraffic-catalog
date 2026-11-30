from rdflib import Namespace
from ckanext.scheming.helpers import scheming_field_by_name
from ckanext.digitraffic_core.model.schema_vocabulary import SchemaVocabularyType, get_digitraffic_schema
from ckanext.digitraffic_core.model.schema_choice_vocabulary import SchemaChoiceVocabulary

class Country(SchemaChoiceVocabulary):
    namespace = Namespace("http://publications.europa.eu/resource/authority/country")
    schema_vocabulary_type = SchemaVocabularyType.DATASET
    field_name = ["contact_point", "country_name"]

    def __init__(self, iri):
        super().__init__(iri)

    @classmethod
    def _get_field(cls):
        """
        The country field of a resolved contact point (`contact_point.contact_fields`); the dataset
        form's contact point is a link to an organisation contact and has no country input.
        """
        contact_point = scheming_field_by_name(get_digitraffic_schema()["dataset_fields"], "contact_point")
        return scheming_field_by_name(contact_point["contact_fields"], "country_name")
