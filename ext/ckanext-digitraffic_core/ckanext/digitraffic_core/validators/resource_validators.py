import os
import yaml

from typing import Any
from ckan import authz, model
from ckan.types import Context
import ckan.plugins.toolkit as toolkit

from ckanext.digitraffic_core.model.format import Format, is_valid_format_label
from ckanext.digitraffic_core.model.data_grammar import DataGrammar
from ckanext.digitraffic_core.model.mobility_data_standard import MobilityDataStandard
from ckanext.digitraffic_core.model.communication_method import CommunicationMethod
from ckanext.digitraffic_core.model.rights_type import RightsType
from ckanext.digitraffic_core.model.character_encoding import CharacterEncoding
from ckanext.digitraffic_core.model.standard_license import StandardLicense
from ckanext.digitraffic_core.model.application_layer_protocol import (
    ApplicationLayerProtocol,
)


from ckanext.digitraffic_core.validators.dataset_validators import (
    multiple_urls_validator,
    multiple_vocabulary_validator,
    vocabulary_validator,
)

from ckan.common import _


current_dir = os.path.dirname(__file__)
yaml_path = os.path.join(current_dir, "..", "schemas/mobility_dcat.yaml")

with open(yaml_path, "r") as file:
    schema = yaml.safe_load(file)


def find_field(schema, field_name):
    for field in schema.get("resource_fields", []):
        if field.get("field_name") == field_name:
            return field
    return None


def data_grammar_validator(value: Any, context: Context):
    return vocabulary_validator(value, DataGrammar)


def mobility_data_standard_validator(value: Any, context: Context):
    return vocabulary_validator(value, MobilityDataStandard)


def communication_method_validator(value: Any, context: Context):
    return vocabulary_validator(value, CommunicationMethod)


def rights_type_validator(value: Any, context: Context):
    return multiple_vocabulary_validator(value, RightsType, context)


def sample_validator(value: Any, context: Context):
    return multiple_urls_validator(value, context)


def standard_license_validator(value: Any, context: Context):
    return vocabulary_validator(value, StandardLicense)


def application_layer_protocol_validator(value: Any, context: Context):
    return vocabulary_validator(value, ApplicationLayerProtocol)


def character_encoding_validator(value: Any, context: Context):
    if value:
        if CharacterEncoding.is_known_label(value):
            return value
        else:
            raise toolkit.Invalid(
                _("{value} is not a valid character encoding").format(value=value)
            )
    return value


# set field format_iri for resource on the basis of current format label if it passes validation
def set_format_iri(key, data, errors, context):
    if "resources" in key and len(key) > 1:
        format_key = ("resources", key[1], "format")
        format_value = data.get(format_key)
        if format_value:
            # validate format label
            if is_valid_format_label(format_value):
                format_iri = None
                format_field = find_field(schema, "format")
                if format_field:
                    format_choices = format_field.get("choices", [])
                    for choice in format_choices:
                        if choice["label"]["en"] == format_value:
                            format_iri = choice["iri"]
                if format_iri:
                    data[key] = format_iri
                    return True
            else:
                raise toolkit.Invalid(
                    _("Value does not belong to {namespace}").format(
                        namespace=Format.namespace
                    )
                )
    return False


def converted_from_validator(key, data, errors, context):
    """
    `converted_from` marks a distribution made by the VACO poll job from another distribution.
    Only the poll job, which runs without authorization checks, and sysadmins may set or change it.
    A save that does not include the field keeps the stored value, because the form has no input
    for it.
    """
    value = data.get(key)
    if value is toolkit.missing or value == "":
        value = None
    resource_id = data.get(key[:-1] + ("id",))
    resource = model.Resource.get(resource_id) if resource_id else None
    stored = (resource.extras or {}).get("converted_from") if resource else None

    if value is None:
        if stored is None:
            data.pop(key, None)
            raise toolkit.StopOnError
        data[key] = stored
        return
    if value == stored:
        return
    if context.get("ignore_auth") or authz.is_sysadmin(context.get("user")):
        return
    errors[key].append(_("Only a system administrator can set this field."))
