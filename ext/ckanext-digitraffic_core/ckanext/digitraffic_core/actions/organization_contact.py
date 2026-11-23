"""CKAN actions managing an organisation's contacts."""

import logging
from typing import Any, Iterable

import ckan.plugins.toolkit as toolkit
from ckan import model
from ckan.common import _
from ckan.lib import search
from ckan.types import Context, DataDict
from ckanext.digitraffic_core.organization_contacts.exceptions import (
    DuplicateOrganizationContact,
    InvalidOrganizationContact,
    OrganizationContactInUse,
    UnknownOrganizationContact,
)
from ckanext.digitraffic_core.organization_contacts.organization_contact import (
    DatasetRef,
    OrganizationContact,
)
from ckanext.digitraffic_core.orm_model.organization_contact_repository import (
    OrganizationContactRepository,
)
from ckanext.digitraffic_core.validators.dataset_validators import country_validator

log = logging.getLogger(__name__)

# The form and API keys (the dataset contact point's vCard keys) of the domain fields.
FORM_KEYS = dict(OrganizationContact.VCARD_KEYS)
_HIDDEN_VCARD_KEYS = ("organization_contact", "contact_point_type")


def reindex_datasets(dataset_names: Iterable[str]) -> list[str]:
    """
    Re-index the given datasets so that search and the DCAT catalogue show the current contact.

    A dataset that fails is logged and the others are still re-indexed; returns the failed ones.
    """
    failed = []
    for name in dataset_names:
        try:
            search.rebuild(name)
        except Exception:
            log.exception("Re-index of a dataset linking an organisation contact failed: dataset=%s", name)
            failed.append(name)
    return failed


def contact_dict(contact: OrganizationContact) -> dict[str, Any]:
    """
    A contact with the form and API keys, as the actions return it.
    """
    vcard = contact.as_vcard()
    return {"id": contact.id} | {key: value for key, value in vcard.items() if key not in _HIDDEN_VCARD_KEYS}


def refusal_message(linking_datasets: list[DatasetRef]) -> str:
    """
    The message refusing to delete a contact that the given datasets link.
    """
    names = [
        _("{name} (deleted — a sysadmin can purge it from the trash)").format(name=dataset.name)
        if dataset.state == "deleted"
        else dataset.name
        for dataset in linking_datasets
    ]
    return _("The contact cannot be deleted while datasets link it: {datasets}").format(datasets=", ".join(names))


def _repository(context: Context) -> OrganizationContactRepository:
    return OrganizationContactRepository(context.get("session") or model.Session)


def _organization_id(data_dict: DataDict) -> str:
    organization_id = data_dict.get("organization_id")
    organization = model.Group.get(organization_id) if organization_id else None
    if organization is None or not organization.is_organization:
        raise toolkit.ObjectNotFound(_("Organization not found"))
    return organization.id


def _invalid_message(error: InvalidOrganizationContact) -> str:
    # The messages never repeat the value: CKAN logs API validation errors.
    if error.problem == "missing":
        return _("Missing value")
    if error.field == "email":
        return _("The e-mail address is not in a valid format")
    if error.field == "telephone":
        return _(
            "Phone number is not in a valid format. Make sure it starts with a valid country code. e.g. +358"
        )
    if error.field == "url":
        return "{}. {}".format(_("Please provide a valid URL"), _("Make sure the URL starts with http:// or https://"))
    return _("Invalid value")


def _contact_from(context: Context, data_dict: DataDict, contact_id, organization_id: str) -> OrganizationContact:
    values = {name: data_dict.get(key) for name, key in FORM_KEYS.items()}
    if values["country"]:
        try:
            country_validator(values["country"], context)
        except toolkit.Invalid as error:
            raise toolkit.ValidationError({FORM_KEYS["country"]: [error.error]})
    try:
        return OrganizationContact(contact_id, organization_id, **values)
    except InvalidOrganizationContact as error:
        key = FORM_KEYS[error.field]
        raise toolkit.ValidationError({key: [_invalid_message(error)]})


def _duplicate_error() -> toolkit.ValidationError:
    message = _("The organization already has a contact with this name and e-mail")
    return toolkit.ValidationError({FORM_KEYS["name"]: [message], FORM_KEYS["email"]: [message]})


def _commit(context: Context) -> None:
    if not context.get("defer_commit"):
        model.repo.commit()


def _stored_contact(repository: OrganizationContactRepository, data_dict: DataDict) -> OrganizationContact:
    try:
        return repository.contact(data_dict.get("id") or "")
    except UnknownOrganizationContact:
        raise toolkit.ObjectNotFound(_("Contact not found"))


@toolkit.side_effect_free
def organization_contact_list(context: Context, data_dict: DataDict) -> list[dict]:
    """
    The contacts of `organization_id`, ordered by name, with the dataset contact-point keys
    (`fn`, `has_email`, …) and `id`.
    """
    organization_id = _organization_id(data_dict)
    toolkit.check_access("organization_contact_list", context, {"organization_id": organization_id})
    contacts = _repository(context).contacts_of_organizations([organization_id])[organization_id]
    return [contact_dict(contact) for contact in contacts]


def organization_contact_create(context: Context, data_dict: DataDict) -> dict:
    """
    Add a contact to `organization_id`; returns it like `organization_contact_list` does.
    """
    organization_id = _organization_id(data_dict)
    toolkit.check_access("organization_contact_create", context, {"organization_id": organization_id})
    contact = _contact_from(context, data_dict, None, organization_id)
    try:
        stored = _repository(context).add(contact)
    except DuplicateOrganizationContact:
        raise _duplicate_error()
    _commit(context)
    log.info("Organisation contact created: organization_id=%s organization_contact_id=%s", organization_id, stored.id)
    return contact_dict(stored)


def organization_contact_update(context: Context, data_dict: DataDict) -> dict:
    """
    Replace the values of contact `id` and re-index every dataset that links it.
    """
    repository = _repository(context)
    current = _stored_contact(repository, data_dict)
    toolkit.check_access("organization_contact_update", context, {"id": current.id})
    contact = _contact_from(context, data_dict, current.id, current.organization_id)
    try:
        stored = repository.update(contact)
    except DuplicateOrganizationContact:
        raise _duplicate_error()
    _commit(context)
    linking = repository.datasets_linking(stored.id or "")
    failed = reindex_datasets(dataset.name for dataset in linking)
    log.log(
        logging.ERROR if failed else logging.INFO,
        "Organisation contact updated: organization_id=%s organization_contact_id=%s reindexed_datasets=%s reindex_failures=%s",
        stored.organization_id,
        stored.id,
        len(linking) - len(failed),
        len(failed),
    )
    return contact_dict(stored)


def organization_contact_delete(context: Context, data_dict: DataDict) -> None:
    """
    Remove contact `id`; refused while any dataset still in the database links it.
    """
    repository = _repository(context)
    contact = _stored_contact(repository, data_dict)
    toolkit.check_access("organization_contact_delete", context, {"id": contact.id})
    linking = repository.datasets_linking(contact.id or "")
    try:
        contact.ensure_removable(linking)
    except OrganizationContactInUse as refused:
        log.info(
            "Organisation contact delete refused: organization_contact_id=%s linking_datasets=%s",
            contact.id,
            len(refused.linking_datasets),
        )
        raise toolkit.ValidationError({"organization_contact": [refusal_message(refused.linking_datasets)]})
    repository.delete(contact)
    _commit(context)
    log.info("Organisation contact deleted: organization_id=%s organization_contact_id=%s", contact.organization_id, contact.id)
