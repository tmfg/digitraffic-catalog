from test_dataset_validators import create_dataset
import pytest
from ckan.tests import factories, helpers
from ckan.logic import ValidationError
from ckanext.digitraffic_core.model.standard_license import StandardLicense
from ckanext.digitraffic_core.model.mobility_data_standard import MobilityDataStandard
from ckanext.digitraffic_core.model.data_grammar import DataGrammar
from ckanext.digitraffic_core.model.communication_method import CommunicationMethod
from ckanext.digitraffic_core.model.rights_type import RightsType
from ckanext.digitraffic_core.model.format import Format
from ckanext.digitraffic_core.model.application_layer_protocol import (
    ApplicationLayerProtocol,
)
from ckanext.digitraffic_core.model.character_encoding import CharacterEncoding


def create_resource(package_id):
    url = "http://test.resource"
    resource = factories.Resource(
        package_id=package_id,
        url=url,
        format=Format(list(Format.get_iris())[0]).labels['en'],
        mobility_data_standard=list(MobilityDataStandard.get_iris())[0],
        rights_type=list(RightsType.get_iris())[0],
    )

    return resource


@pytest.mark.usefixtures("clean_db", "clean_index", "with_plugins")
class TestResourceValidators:
    def vocabulary_test(self, field_name, valid_value, invalid_value, match_message):
        """
        :param field_name: The name of the field being validated.
        :param valid_value: A valid value for the field.
        :param invalid_value: An invalid value for the field.
        :param match_message: The error message to match for invalid values.
        """
        organization = factories.Organization()
        dataset = create_dataset(organization)
        resource = create_resource(dataset["id"])

        resource[field_name] = valid_value
        helpers.call_action("resource_update", **resource)

        assert (
            helpers.call_action("resource_show", id=resource["id"])[field_name]
            == valid_value
        )

        resource[field_name] = invalid_value
        with pytest.raises(ValidationError, match=match_message):
            helpers.call_action("resource_update", **resource)

    def test_data_grammar_validator(self):
        self.vocabulary_test(
            field_name="data_grammar",
            valid_value=list(DataGrammar.get_iris())[0],
            invalid_value="json schema",
            match_message="does not belong to",
        )

    def test_mobility_data_standard_validator(self):
        self.vocabulary_test(
            field_name="mobility_data_standard",
            valid_value=list(MobilityDataStandard.get_iris())[0],
            invalid_value="gtfs",
            match_message="does not belong to",
        )

    def test_communication_method_validator(self):
        self.vocabulary_test(
            field_name="communication_method",
            valid_value=list(CommunicationMethod.get_iris())[0],
            invalid_value="other",
            match_message="does not belong to",
        )

    def test_rights_type_validator(self):
        self.vocabulary_test(
            field_name="rights_type",
            valid_value=sorted(RightsType.get_iris())[:2],
            invalid_value="free",
            match_message="does not belong to",
        )

    @pytest.mark.parametrize(
        "invalid_entries", [[""], ["  "], [[]], [["https://w3id.org/mobilitydcat-ap/conditions-for-access-and-usage/fee-required"]], [123]]
    )
    def test_rights_type_validator_rejects_blank_and_non_string_entries(self, invalid_entries):
        self.vocabulary_test(
            field_name="rights_type",
            valid_value=sorted(RightsType.get_iris())[:1],
            invalid_value=invalid_entries,
            match_message="does not belong to",
        )

    def test_sample_validator(self):
        self.vocabulary_test(
            field_name="sample",
            valid_value=[
                "https://example.com/sample/a.csv",
                "https://example.com/sample/b.csv",
            ],
            invalid_value=["https://example.com/sample/a.csv", "not a url"],
            match_message="Please provide a valid URL",
        )

    @pytest.mark.parametrize("entry", ["https://example.com/sample report", "https://example.com/a\tb", "https://example.com/<a>", "https://:443/file"])
    def test_sample_validator_rejects_invalid_urls(self, entry):
        self.vocabulary_test(
            field_name="sample",
            valid_value=["https://example.com/sample/a.csv"],
            invalid_value=[entry],
            match_message="Please provide a valid URL",
        )

    @pytest.mark.parametrize("entry", [123, 0, False, None, []])
    def test_sample_validator_rejects_non_string_entries(self, entry):
        self.vocabulary_test(
            field_name="sample",
            valid_value=["https://example.com/sample/a.csv"],
            invalid_value=[entry],
            match_message="Please provide a valid URL",
        )

    def test_standard_license_validator(self):
        self.vocabulary_test(
            field_name="license_id",
            valid_value=list(StandardLicense.get_iris())[0],
            invalid_value="invalid_license",
            match_message="does not belong to",
        )

    def test_application_layer_protocol_validator(self):
        self.vocabulary_test(
            field_name="application_layer_protocol",
            valid_value=list(ApplicationLayerProtocol.get_iris())[0],
            invalid_value="ftp",
            match_message="does not belong to",
        )

    def test_character_encoding_validator(self):
        self.vocabulary_test(
            field_name="character_encoding",
            valid_value=list(CharacterEncoding.labels)[0],
            invalid_value="utf-666",
            match_message="is not a valid character encoding",
        )

    def test_set_format_iri(self):
        organization = factories.Organization()
        dataset = create_dataset(organization)
        resource = create_resource(dataset["id"])

        resource["format"] = "ZIP"
        helpers.call_action("resource_update", **resource)

        updated_resource = helpers.call_action("resource_show", **resource)
        assert "format_iri" in updated_resource
        assert (
            updated_resource["format_iri"]
            == "http://publications.europa.eu/resource/authority/file-type/ZIP"
        )

        resource["format"] = "Invalid Format"
        with pytest.raises(ValidationError, match="Value does not belong to"):
            helpers.call_action("resource_update", **resource)
