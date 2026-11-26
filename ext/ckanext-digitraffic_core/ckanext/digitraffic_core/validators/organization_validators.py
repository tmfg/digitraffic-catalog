"""CKAN validators for the organisation identifiers declared in `schemas/organization_schema.yaml`.

They translate between CKAN and the domain classes in `ckanext.digitraffic_core.identifiers`, which own the rules."""

import logging
from typing import Any, Optional, Union

import ckan.plugins.toolkit as toolkit
from ckan import authz, model
from ckan.lib.navl.dictization_functions import StopOnError, missing
from ckan.types import Context, FlattenDataDict, FlattenErrorDict, FlattenKey

from ckanext.digitraffic_core.identifiers.eudi import Eudi
from ckanext.digitraffic_core.identifiers.euid import Euid
from ckanext.digitraffic_core.identifiers.exceptions import (
    IdentifierChangeNotAllowed,
    IdentifierMismatch,
    InvalidFinnishEuid,
    InvalidIdentifier,
    MissingIdentifier,
)
from ckanext.digitraffic_core.identifiers.identifier_holders import IdentifierHolders
from ckanext.digitraffic_core.identifiers.organization_identifiers import (
    OrganizationIdentifiers,
)
from ckanext.digitraffic_core.identifiers.ytunnus import Ytunnus

IDENTIFIER_REQUIRED_OPTION = "ckanext.digitraffic_core.organization_identifier_required"

logger = logging.getLogger(__name__)

IdentifierClass = Union[type[Ytunnus], type[Euid], type[Eudi]]


def _is_blank(value: Any) -> bool:
    return value is missing or value is None or (isinstance(value, str) and not value.strip())


def _given(value: Any) -> Any:
    """CKAN's `missing` marker as `None`; any other value unchanged."""
    return None if value is missing else value


def _invalid_message(identifier_class: IdentifierClass, error: InvalidIdentifier) -> str:
    if identifier_class is Ytunnus and error.problem == "check_digit":
        return toolkit._("Not a valid Y-tunnus: the check digit does not match.")
    if identifier_class is Ytunnus:
        return toolkit._("Not a Y-tunnus; expected the form 1234567-8.")
    if identifier_class is Euid:
        return toolkit._(
            "Not an EUID; expected a country code, a register code, a dot and a registration number, "
            "e.g. FIFPRO.1234567-8."
        )
    return toolkit._("An EUDI must not be blank.")


def _invalid_finnish_euid_message() -> str:
    return toolkit._("Not a valid Finnish EUID: the registration number must be a valid Y-tunnus.")


def _parse(identifier_class: IdentifierClass, value: Any) -> str:
    if not isinstance(value, str):
        raise toolkit.Invalid(toolkit._("The identifier must be text."))
    try:
        return str(identifier_class.parse(value))
    except InvalidIdentifier as error:
        raise toolkit.Invalid(_invalid_message(identifier_class, error))


def _own_organization(data: FlattenDataDict) -> Optional[model.Group]:
    """The stored organisation being updated, or `None` when it is being created."""
    own_id = data.get(("id",))
    if _is_blank(own_id):
        return None
    return model.Group.get(own_id)


def ignore_blank_validator(
    key: FlattenKey, data: FlattenDataDict, errors: FlattenErrorDict, context: Context
) -> None:
    """Treat a missing, empty or whitespace-only value as not given: drop it and skip the remaining validators.

    CKAN replaces an organisation's extras with the ones an update sends, so an identifier dropped here is
    deleted. A non-sysadmin's missing or blank value has already been replaced with the stored one by
    `organization_identifier_sysadmin_only_validator`, so it is kept."""
    if not _is_blank(data.get(key)):
        return
    data.pop(key, None)
    raise StopOnError


def ytunnus_validator(value: Any, context: Context) -> Any:
    """Accept a Y-tunnus only in its stored form `1234567-8` (whitespace trimmed) with a valid check digit."""
    return _parse(Ytunnus, value)


def euid_validator(value: Any, context: Context) -> Any:
    """Accept an EUID in the generic EU structure, stored as entered (whitespace trimmed).

    Whether a `FIFPRO.` EUID names a valid Y-tunnus is checked with the other identifiers."""
    return _parse(Euid, value)


def eudi_validator(value: Any, context: Context) -> Any:
    """Trim an EUDI; any non-blank text is accepted."""
    return _parse(Eudi, value)


def organization_identifier_unique_validator(
    key: FlattenKey, data: FlattenDataDict, errors: FlattenErrorDict, context: Context
) -> None:
    """Reject an identifier another active organisation already holds, also across a Y-tunnus and its
    Finnish EUID, and a Finnish EUID without a valid Y-tunnus.

    The message does not name the other organisation."""
    value = data.get(key)
    if errors.get(key) or _is_blank(value):
        return

    try:
        identifiers = OrganizationIdentifiers.parse(**{key[-1]: value})
    except InvalidFinnishEuid:
        raise toolkit.Invalid(_invalid_finnish_euid_message())
    own = _own_organization(data)
    own_id = own.id if own is not None else None
    holder_id = IdentifierHolders(context["session"]).find_other_holder(identifiers, own_id)
    if holder_id is not None:
        logger.info(
            "Organisation identifier already in use: field=%s organization_id=%s holder_id=%s",
            key[-1],
            own_id,
            holder_id,
        )
        raise toolkit.Invalid(toolkit._("This identifier is already in use."))


def organization_identifier_sysadmin_only_validator(
    key: FlattenKey, data: FlattenDataDict, errors: FlattenErrorDict, context: Context
) -> None:
    """Let only a sysadmin set or change an identifier; for anyone else keep the stored value.

    A missing or blank value from a non-sysadmin is replaced by the stored one, so a form or API
    call that leaves the identifier out does not delete it."""
    if context.get("ignore_auth") or authz.is_sysadmin(context.get("user")):
        return

    own = _own_organization(data)
    try:
        stored = OrganizationIdentifiers.from_extras(own.extras if own is not None else {})
    except InvalidIdentifier:
        logger.warning(
            "Stored organisation identifiers break the identifier rules: organization_id=%s",
            own.id if own is not None else None,
        )
        errors[key].append(
            toolkit._("The stored identifiers are invalid; ask a system administrator to correct them.")
        )
        raise StopOnError
    try:
        kept = stored.keep_stored(key[-1], _given(data.get(key)))
    except IdentifierChangeNotAllowed:
        logger.warning(
            "Rejected organisation identifier change by a non-sysadmin: field=%s organization_id=%s",
            key[-1],
            own.id if own is not None else None,
        )
        errors[key].append(
            toolkit._("Only a system administrator can set or change this identifier.")
        )
        raise StopOnError
    if kept is not None:
        data[key] = kept


def organization_identifiers_validator(
    key: FlattenKey, data: FlattenDataDict, errors: FlattenErrorDict, context: Context
) -> None:
    """Organisation-level rules: a `FIFPRO.` EUID must name a valid Y-tunnus and match the given one, and, when
    `ckanext.digitraffic_core.organization_identifier_required` is on, at least one identifier is required.

    Fields that already failed their own validators are left out; they are not blank, so they also
    satisfy the requirement. CKAN also runs this validator when it shows an organisation, without the
    field validators, so a stored value that breaks the format rules is left to the field validators."""
    valid = {
        field: _given(data.get((field,)))
        for field in OrganizationIdentifiers.KEYS
        if not errors.get((field,))
    }
    try:
        identifiers = OrganizationIdentifiers.parse(**valid)
    except InvalidFinnishEuid:
        errors.setdefault((Euid.KEY,), []).append(_invalid_finnish_euid_message())
        return
    except IdentifierMismatch:
        errors.setdefault((Euid.KEY,), []).append(
            toolkit._("The Finnish EUID does not match the Y-tunnus.")
        )
        return
    except InvalidIdentifier:
        return

    required = toolkit.asbool(toolkit.config.get(IDENTIFIER_REQUIRED_OPTION))
    if required and len(valid) == len(OrganizationIdentifiers.KEYS):
        try:
            identifiers.require_any()
        except MissingIdentifier:
            errors.setdefault((Ytunnus.KEY,), []).append(
                toolkit._("An organisation needs a Y-tunnus, an EUID or an EUDI.")
            )
