"""CKAN actions managing an organisation's contacts."""

import logging
from typing import Any, Iterable, Optional

import ckan.plugins.toolkit as toolkit
from ckan import model
from ckan.common import _
from ckan.lib import search
from ckan.types import Context, DataDict
from ckanext.digitraffic_core.organization_contacts.contact_kind import ContactKind
from ckanext.digitraffic_core.organization_contacts.exceptions import (
    DuplicateOrganizationContact,
    InvalidOrganizationContact,
    UnknownOrganizationContact,
)
from ckanext.digitraffic_core.organization_contacts.organization_contact import OrganizationContact
from ckanext.digitraffic_core.orm_model.dataset_contact_point_dao import (
    DatasetContactPointDao,
    DatasetRef,
)
from ckanext.digitraffic_core.orm_model.organization_contact_repository import (
    OrganizationContactRepository,
)
from ckanext.digitraffic_core.validators.dataset_validators import country_validator

log = logging.getLogger(__name__)

# The form and API keys (the dataset contact point's vCard keys) of the domain fields.
FORM_KEYS = dict(OrganizationContact.VCARD_KEYS)
KIND_KEY = "contact_point_type"
AFFILIATION_KEY = FORM_KEYS["affiliation_id"]
_HIDDEN_VCARD_KEYS = ("organization_contact",)


def reindex_datasets(dataset_names: Iterable[str]) -> list[str]:
    """
    Re-index the given datasets so that search and the DCAT catalogue show the current contact.

    A dataset that fails is logged and the others are still re-indexed; returns the failed ones.
    Commits the session (CKAN's `search.rebuild` does), so call it only after the update is
    committed.
    """
    failed = []
    for name in dataset_names:
        try:
            # CKAN 2.12 offers no re-index through the toolkit, so this uses the CKAN-internal
            # rebuild. Replace it with toolkit.get_action("package_reindex") and an `ignore_auth`
            # context once a CKAN release ships that action: it checks package_update, which the
            # contact's editor need not have on every linking dataset (a deleted one, say).
            search.rebuild(name)
        except Exception:
            log.exception("Re-index of a dataset linking an organisation contact failed: dataset=%s", name)
            failed.append(name)
    return failed


def contact_dict(contact: OrganizationContact, affiliation_titles: dict[str, str]) -> dict[str, Any]:
    """
    A contact with the form and API keys, as the actions return it. A person's affiliation is
    given with its title (`affiliation_titles`, keyed by organisation id); one that is no longer
    an active organisation is left out.
    """
    vcard = contact.as_vcard(affiliation_titles.get(contact.affiliation_id or ""))
    return {"id": contact.id} | {key: value for key, value in vcard.items() if key not in _HIDDEN_VCARD_KEYS}


def _contact_dicts(repository: OrganizationContactRepository, contacts: list[OrganizationContact]) -> list[dict]:
    titles = repository.affiliation_titles(contacts)
    return [contact_dict(contact, titles) for contact in contacts]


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
    return OrganizationContactRepository(context["session"])


def _organization_id(context: Context, data_dict: DataDict) -> str:
    """
    The id of the active organisation named by `organization_id` (an id or a name).

    Only resolves it: whether the user may touch its contacts is each action's own `check_access`.
    """
    organization_id = data_dict.get("organization_id")
    if not isinstance(organization_id, str) or not organization_id:
        raise toolkit.ObjectNotFound(_("Organization not found"))
    organization = toolkit.get_action("organization_show")(
        toolkit.fresh_context(context),
        {
            "id": organization_id,
            "include_dataset_count": False,
            "include_extras": False,
            "include_users": False,
            "include_groups": False,
            "include_followers": False,
        },
    )
    if organization.get("state") != "active":
        raise toolkit.ObjectNotFound(_("Organization not found"))
    return organization["id"]


def _invalid_message(field: str, problem: str) -> str:
    # The messages never repeat the value: CKAN logs API validation errors.
    if problem == "missing":
        return _("Missing value")
    if field == "email":
        return _("The e-mail address is not in a valid format")
    if field == "telephone":
        return _(
            "Phone number is not in a valid format. Make sure it starts with a valid country code. e.g. +358"
        )
    return "{}. {}".format(_("Please provide a valid URL"), _("Make sure the URL starts with http:// or https://"))


def _affiliation_id(value: Any) -> Optional[str]:
    """
    The id of the active organisation named by `value` (an id or a name); `None` for no value.
    Raises `toolkit.Invalid` for anything else.
    """
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    organization = model.Group.get(value.strip()) if isinstance(value, str) else None
    if organization is None or not organization.is_organization or organization.state != "active":
        raise toolkit.Invalid(_("Organization not found"))
    return organization.id


def _contact_from(context: Context, data_dict: DataDict, contact_id, organization_id: str) -> OrganizationContact:
    values = {name: data_dict.get(key) for name, key in FORM_KEYS.items() if key != AFFILIATION_KEY}
    errors: dict[str, list[str]] = {}
    kind = ContactKind.ORGANIZATION
    try:
        kind = ContactKind.of_vcard_type(data_dict.get(KIND_KEY))
    except InvalidOrganizationContact:
        errors[KIND_KEY] = [_("Choose whether the contact is an organisation or a person")]
    affiliation_id = None
    if kind is ContactKind.INDIVIDUAL:
        try:
            affiliation_id = _affiliation_id(data_dict.get(AFFILIATION_KEY))
        except toolkit.Invalid as error:
            errors[AFFILIATION_KEY] = [error.error]
    if values["country"]:
        try:
            country_validator(values["country"], context)
        except toolkit.Invalid as error:
            errors[FORM_KEYS["country"]] = [error.error]
    try:
        contact = OrganizationContact(contact_id, organization_id, **values, affiliation_id=affiliation_id, kind=kind)
    except InvalidOrganizationContact as error:
        errors.update(
            {FORM_KEYS[field]: [_invalid_message(field, problem)] for field, problem in error.problems.items()}
        )
    if errors:
        raise toolkit.ValidationError(errors)
    return contact


def _refuse_duplicate(context: Context) -> toolkit.ValidationError:
    # The refused write aborted the database transaction, so all of it is rolled back, as CKAN's
    # own actions roll back before raising a ValidationError.
    context["session"].rollback()
    message = _("The organisation already has a contact with this name and e-mail")
    return toolkit.ValidationError({FORM_KEYS["name"]: [message], FORM_KEYS["email"]: [message]})


def _commit(context: Context) -> None:
    if not context.get("defer_commit"):
        model.repo.commit()


def _stored_contact(repository: OrganizationContactRepository, data_dict: DataDict) -> OrganizationContact:
    contact_id = data_dict.get("id")
    if not isinstance(contact_id, str) or not contact_id:
        raise toolkit.ObjectNotFound(_("Contact not found"))
    try:
        return repository.contact(contact_id)
    except UnknownOrganizationContact:
        raise toolkit.ObjectNotFound(_("Contact not found"))


@toolkit.side_effect_free
def organization_contact_list(context: Context, data_dict: DataDict) -> list[dict]:
    """
    The contacts of `organization_id`, ordered by name, with the dataset contact-point keys
    (`fn`, `has_email`, …) and `id`.
    """
    organization_id = _organization_id(context, data_dict)
    toolkit.check_access("organization_contact_list", context, {"organization_id": organization_id})
    repository = _repository(context)
    return _contact_dicts(repository, repository.contacts_of(organization_id))


def organization_contact_create(context: Context, data_dict: DataDict) -> dict:
    """
    Add a contact to `organization_id`; returns it like `organization_contact_list` does.
    """
    organization_id = _organization_id(context, data_dict)
    toolkit.check_access("organization_contact_create", context, {"organization_id": organization_id})
    contact = _contact_from(context, data_dict, None, organization_id)
    repository = _repository(context)
    try:
        stored = repository.add(contact)
    except DuplicateOrganizationContact:
        raise _refuse_duplicate(context)
    _commit(context)
    log.info("Organisation contact created: organization_id=%s organization_contact_id=%s", organization_id, stored.id)
    return _contact_dicts(repository, [stored])[0]


def organization_contact_update(context: Context, data_dict: DataDict) -> dict:
    """
    Replace the values of contact `id` and re-index every dataset that links it.

    With `defer_commit` nothing is committed or re-indexed: the caller commits, then re-indexes
    the datasets linking the contact (`DatasetContactPointDao.datasets_linking`).
    """
    repository = _repository(context)
    current = _stored_contact(repository, data_dict)
    toolkit.check_access("organization_contact_update", context, {"id": current.id})
    contact = _contact_from(context, data_dict, current.id, current.organization_id)
    try:
        stored = repository.update(contact)
    except DuplicateOrganizationContact:
        raise _refuse_duplicate(context)
    if context.get("defer_commit"):
        log.info(
            "Organisation contact updated, commit and re-index left to the caller: organization_id=%s organization_contact_id=%s",
            stored.organization_id,
            stored.id,
        )
        return _contact_dicts(repository, [stored])[0]
    _commit(context)
    linking = DatasetContactPointDao(context["session"]).datasets_linking(stored.id or "")
    failed = reindex_datasets(dataset.name for dataset in linking)
    log.log(
        logging.ERROR if failed else logging.INFO,
        "Organisation contact updated: organization_id=%s organization_contact_id=%s reindexed_datasets=%s reindex_failures=%s",
        stored.organization_id,
        stored.id,
        len(linking) - len(failed),
        len(failed),
    )
    return _contact_dicts(repository, [stored])[0]


def organization_contact_delete(context: Context, data_dict: DataDict) -> None:
    """
    Remove contact `id`; refused while any dataset still in the database links it.
    """
    repository = _repository(context)
    contact = _stored_contact(repository, data_dict)
    toolkit.check_access("organization_contact_delete", context, {"id": contact.id})
    # Without the lock a dataset save that has validated its link to this contact, but not yet
    # committed, would be missed by the linking check below.
    try:
        repository.lock(contact)
    except UnknownOrganizationContact:
        raise toolkit.ObjectNotFound(_("Contact not found"))
    linking = DatasetContactPointDao(context["session"]).datasets_linking(contact.id or "")
    if linking:
        log.info(
            "Organisation contact delete refused: organization_contact_id=%s linking_datasets=%s",
            contact.id,
            len(linking),
        )
        raise toolkit.ValidationError({"organization_contact": [refusal_message(linking)]})
    repository.delete(contact)
    _commit(context)
    log.info("Organisation contact deleted: organization_id=%s organization_contact_id=%s", contact.organization_id, contact.id)
