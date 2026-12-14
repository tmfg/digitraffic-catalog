import json
import logging
from typing import Any, Callable, Type, TypeVar

import ckan.authz as authz
import ckan.model as model
import ckan.plugins.toolkit as toolkit
import phonenumbers
from ckan.common import _
from ckan.model.package import Package
from ckan.types import Context
from ckanext.digitraffic_core.model.country import Country
from ckanext.digitraffic_core.model.frequency import Frequency
from ckanext.digitraffic_core.model.georeferencing_method import GeoreferencingMethod
from ckanext.digitraffic_core.model.intended_information_service import (
    IntendedInformationService,
)
from ckanext.digitraffic_core.model.language import Language
from ckanext.digitraffic_core.model.location import Location
from ckanext.digitraffic_core.model.mobility_theme import (
    MobilityTheme,
    MobilityThemeSub,
    applicable_legislation_for,
    is_valid_mobility_theme_sub,
    theme_iris,
)
from ckanext.digitraffic_core.model.network_coverage import NetworkCoverage
from ckanext.digitraffic_core.model.schema_choice_vocabulary import (
    SchemaChoiceVocabulary,
)
from ckanext.digitraffic_core.model.spatial_reference import SpatialReference
from ckanext.digitraffic_core.model.theme import Theme
from ckanext.digitraffic_core.model.transport_mode import TransportMode
from ckanext.digitraffic_core.organization_contacts.contact_point_links import ContactPointLinks
from ckanext.digitraffic_core.organization_contacts.exceptions import (
    RepeatedContactPointLink,
    UnknownOrganizationContact,
)
from ckanext.digitraffic_core.organization_contacts.formats import is_web_url
from ckanext.digitraffic_core.orm_model.organization_contact_repository import (
    OrganizationContactRepository,
)
from sqlalchemy import exists

logger = logging.getLogger(__name__)


def mobility_theme_sub_validator(value: Any, context: Context):
    return multiple_vocabulary_validator(value, MobilityThemeSub, context)


def mobility_theme_sub_category_validator(key, data, errors, context):
    """Every chosen data content subcategory must belong to one of the chosen categories."""
    mobility_themes = [
        MobilityTheme(iri)
        for iri in theme_iris(data.get(("mobility_theme",)))
        if MobilityTheme.is_known_iri(iri)
    ]
    for iri in theme_iris(data.get(key)):
        # Unknown subcategories are already reported by mobility_theme_sub_validator
        if MobilityThemeSub.is_known_iri(iri) and not is_valid_mobility_theme_sub(
            mobility_themes, MobilityThemeSub(iri)
        ):
            raise toolkit.Invalid(_("Invalid value of mobility theme sub category"))


def mobility_theme_validator(value: Any, context: Context):
    return multiple_vocabulary_validator(value, MobilityTheme, context)


def phone_number_validator(value: Any, context: Context):
    if value:
        try:
            phone_number = phonenumbers.parse(value)
            is_valid = phonenumbers.is_valid_number(phone_number)
            if is_valid:
                return phonenumbers.format_number(
                    phone_number, phonenumbers.PhoneNumberFormat.INTERNATIONAL
                )
        except:
            is_valid = False
        if not is_valid:
            raise toolkit.Invalid(
                _(
                    "Phone number is not in a valid format. Make sure it starts with a valid country code. e.g. +358"
                )
            )
    return value


def vocabulary_validator(value: Any, _class: type):
    def iris_are_valid(iri_or_iris: Any, _class: type) -> bool:
        values = iri_or_iris if isinstance(iri_or_iris, (list, set)) else [iri_or_iris]
        return all(_class.is_known_iri(iri) for iri in values)

    if value:
        if issubclass(_class, SchemaChoiceVocabulary) and iris_are_valid(value, _class):
            return value
        else:
            logger.info("%s of type %s does not belong to %s", value, type(value), _class.namespace)
            raise _not_in_vocabulary(_class)
    return value


def _not_in_vocabulary(_class: type) -> toolkit.Invalid:
    return toolkit.Invalid(
        _("Provided value does not belong to {namespace}").format(
            namespace=_field_label(_class)
        )
    )


def multiple_vocabulary_validator(value: Any, _class: type, context: Context):
    """
    Validate every entry of a repeating vocabulary field. Unlike a single value, an entry must be
    a non-empty string: blanks and nested lists would break RDF generation.
    """

    def validator(val, *args):
        if not isinstance(val, str) or not val.strip():
            raise _not_in_vocabulary(_class)
        return vocabulary_validator(val, _class)

    return multiple_values_converter(validator, value, context)


def _field_label(_class: type) -> str:
    """The vocabulary field's label in the user's language; English outside a request."""
    labels = _class.field_labels()
    if not isinstance(labels, dict):
        # Some fields, such as language, have a single untranslated label.
        return str(labels) if labels else str(_class.namespace)
    try:
        lang = toolkit.h.lang()
    except RuntimeError:
        lang = None
    return labels.get(lang) or labels.get("en") or str(_class.namespace)


def spatial_reference_validator(value: Any, context: Context):
    def validator(val, *args):
        if val:
            if not SpatialReference.is_known_iri(val):
                value_with_prefix = str(SpatialReference.namespace[val])
                if SpatialReference.is_known_iri(value_with_prefix):
                    return value_with_prefix
                raise toolkit.Invalid(
                    _("Provide a valid EPSG number between 2000 and 69036405")
                )
        return val

    if isinstance(value, list):
        # Blank inputs of the repeating form field are not values
        value = [
            item.strip() if isinstance(item, str) else item
            for item in value
            if item and (not isinstance(item, str) or item.strip())
        ]
        if not value:
            return ""

    return multiple_values_converter(validator, value, context)


def multiple_urls_validator(value: Any, context: Context):
    def validator(val, *args):
        if not is_web_url(val):
            raise toolkit.Invalid(
                "{}. {}".format(
                    _("Please provide a valid URL"),
                    _("Make sure the URL starts with http:// or https://"),
                )
            )
        return val

    if isinstance(value, list):
        # Blank inputs of the repeating form field are not values. Only blank strings are
        # dropped: other falsy JSON values (0, false, null, []) must reach the validator.
        value = [
            item.strip() if isinstance(item, str) else item
            for item in value
            if not isinstance(item, str) or item.strip()
        ]
        if not value:
            return ""

    return multiple_values_converter(validator, value, context)


def quality_description_validator(value: Any, context: Context):
    return multiple_urls_validator(value, context)


ValueType = TypeVar("ValueType")


def multiple_values_converter(
    validator: Callable[[Type[ValueType], ...], Any],
    value: list[Type[ValueType]] | str,
    *args,
    **kwargs
):
    if not value:
        return value

    def json_to_list(value: str) -> list[Type[ValueType]]:
        if isinstance(value, str):
            # If the value is a string, assume it to be a JSON list
            try:
                value = json.loads(value)
                return [validator(item, *args, **kwargs) for item in value]
            except json.JSONDecodeError:
                raise toolkit.Invalid(_("Value must be a JSON list"))
        raise toolkit.Invalid(_("Value must be a JSON list"))

    def list_to_json(value: list[Type[ValueType]]) -> str:
        return json.dumps([validator(item, *args, **kwargs) for item in value])

    # determine which converter to use and call it
    if isinstance(value, str):
        return json_to_list(value)
    if isinstance(value, list):
        return list_to_json(value)
    raise toolkit.Invalid(_("Value must either be a JSON list (str) or a list"))


def value_to_list(value: Any):
    if isinstance(value, list):
        return value
    elif value is None:
        return None
    elif value == "":
        return ""
    return [value]


def frequency_validator(value: Any, context: Context):
    return vocabulary_validator(value, Frequency)


def transport_mode_validator(value: Any, context: Context):
    return multiple_vocabulary_validator(value, TransportMode, context)


def theme_validator(value: Any, context: Context):
    return multiple_vocabulary_validator(value, Theme, context)


def location_validator(value: Any, context: Context):
    return multiple_vocabulary_validator(value, Location, context)


def language_validator(value: Any, context: Context):
    return multiple_vocabulary_validator(value, Language, context)


def georeferencing_method_validator(value: Any, context: Context):
    return multiple_vocabulary_validator(value, GeoreferencingMethod, context)


def network_coverage_validator(value: Any, context: Context):
    return multiple_vocabulary_validator(value, NetworkCoverage, context)


def intended_information_service_validator(value: Any, context: Context):
    return multiple_vocabulary_validator(value, IntendedInformationService, context)


def country_validator(value: Any, context: Context):
    return vocabulary_validator(value, Country)


def rights_holder_organization_validator(value: Any, context: Context):
    if not value:
        return value
    organization = model.Group.get(value)
    if (
        not organization
        or not organization.is_organization
        or organization.state != "active"
    ):
        raise toolkit.Invalid(_("Organization does not exist"))
    package = context.get("package")
    if package is not None:
        # Keeps rights holders added earlier by users of other organisations
        stored_rights_holders = json.loads(package.extras.get("rights_holder") or "[]")
        if organization.id in {
            rights_holder.get("organization") for rights_holder in stored_rights_holders
        }:
            return organization.id
    if context.get("ignore_auth"):
        return organization.id
    user = model.User.get(context.get("user") or "")
    # Same rule as CKAN's owner_org_validator uses for the dataset's own organisation
    if not user or not (
        user.sysadmin
        or authz.has_user_permission_for_group_or_org(
            organization.id, user.name, "create_dataset"
        )
    ):
        raise toolkit.Invalid(_("You cannot add this organization as a rights holder"))
    return organization.id


def single_is_referenced_by_validator(value: str, context: Context):
    return value


def is_referenced_by_validator(value: Any, context: Context):
    package = context.get("package", None)
    # not doing this will result in is_referenced_by being reset for the
    # currently edited dataset on form submit (because form data for the field will always be empty)
    if package and value is None:
        package_details = toolkit.get_action("package_show")(
            context,
            {"id": package.id},
        )

        value = package_details.get("is_referenced_by", None)
    return multiple_values_converter(single_is_referenced_by_validator, value, context)


def related_resource_validator(value: str, context: Context):
    """
    Validate a related resource.

    It should be a valid id of a dataset that is referenced by the current dataset. The
    referenced dataset should already exist in the database.
    """
    session = context["session"]
    if not value:
        raise toolkit.Invalid(_("Related resource id cannot be empty."))
    if not isinstance(value, str) or not session.query(
        exists().select_from(Package).where(Package.id == value)
    ).scalar():
        raise toolkit.Invalid(
            _(
                "Related resource with id {value} does not exist or is not a valid dataset."
            ).format(value=value)
        )
    return value


def dataset_reference_validator(value: Any, context: Context):
    return multiple_values_converter(related_resource_validator, value, context)


def applicable_legislation_from_mobility_theme(key, data, errors, context):
    """
    Set the dataset's applicable legislation from its data content categories and subcategories.

    Any value sent by the form or the API is replaced. When no legislation applies,
    the field is left out so that a previously stored value is removed.
    """
    # Field validators run in alphabetical order, so the theme fields are not validated
    # yet and may be a list or a single address; unknown themes give no legislation and
    # fail in their own validators.
    legislation = applicable_legislation_for(
        data.get(("mobility_theme",)), data.get(("mobility_theme_sub",))
    )
    if not legislation:
        data.pop(key, None)
        raise toolkit.StopOnError
    data[key] = json.dumps(legislation)


def contact_point_required_validator(key, data, errors, context):
    has_contact_point = any(len(k) == 3 and k[0] == "contact_point" for k in data)
    if not has_contact_point:
        errors.setdefault(("contact_point",), []).append(
            _("At least one contact point is required")
        )


def _owner_org_id(data, context) -> str | None:
    value = data.get(("owner_org",))
    if value is toolkit.missing or not value:
        package = context.get("package")
        value = package.owner_org if package is not None else None
    organization = model.Group.get(value) if value else None
    return organization.id if organization is not None else None


def organization_contact_validator(key, data, errors, context):
    """
    A contact point links a contact of the dataset's own organisation, at most once.

    Runs per entry; the entries before it are checked again so that a repeat is reported on the
    later entry only, and an unknown earlier entry does not hide this one's problem.
    """
    value = data.get(key)
    # scheming_required, which runs first, has already reported an empty entry.
    if value is toolkit.missing or not value:
        return
    if not isinstance(value, str):
        raise toolkit.Invalid(
            _("This contact does not belong to the dataset's organisation or no longer exists.")
        )
    index = key[1]
    linked = sorted(
        (k[1], v)
        for k, v in data.items()
        if len(k) == 3
        and k[0] == "contact_point"
        and k[2] == "organization_contact"
        and k[1] <= index
        and isinstance(v, str)
        and v
    )
    owner_org = _owner_org_id(data, context)
    repository = OrganizationContactRepository(context["session"])
    found = repository.contacts_to_link(contact_id for _, contact_id in linked)
    accepted: list[str] = []
    for entry_index, contact_id in linked:
        try:
            ContactPointLinks(accepted + [contact_id]).check_against(found, owner_org or "")
        except UnknownOrganizationContact:
            if entry_index == index:
                raise toolkit.Invalid(
                    _("This contact does not belong to the dataset's organisation or no longer exists.")
                )
            continue
        except RepeatedContactPointLink:
            if entry_index == index:
                raise toolkit.Invalid(_("This contact is already selected."))
            continue
        accepted.append(contact_id)
