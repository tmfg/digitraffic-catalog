"""Who may see and manage an organisation's contacts."""

import ckan.authz as authz
from ckan import model
from ckan.common import _
from ckan.types import AuthResult, Context, DataDict
from ckanext.digitraffic_core.organization_contacts.exceptions import UnknownOrganizationContact
from ckanext.digitraffic_core.orm_model.organization_contact_repository import (
    OrganizationContactRepository,
)


def _allowed(organization_id, user, permission: str, refusal: str) -> AuthResult:
    if organization_id and authz.has_user_permission_for_group_or_org(organization_id, user, permission):
        return {"success": True}
    return {"success": False, "msg": refusal}


def _organization_of_contact(context: Context, data_dict: DataDict):
    repository = OrganizationContactRepository(context.get("session") or model.Session)
    try:
        return repository.contact(data_dict.get("id", "")).organization_id
    except UnknownOrganizationContact:
        return None


def organization_contact_list(context: Context, data_dict: DataDict) -> AuthResult:
    """
    Sysadmins and the users who may create datasets in the organisation.
    """
    return _allowed(
        data_dict.get("organization_id"),
        context.get("user"),
        "create_dataset",
        _("Not authorized to see the contacts of this organization"),
    )


def organization_contact_create(context: Context, data_dict: DataDict) -> AuthResult:
    """
    Whoever may update the organisation: its admins and sysadmins.
    """
    return _allowed(
        data_dict.get("organization_id"),
        context.get("user"),
        "update",
        _("Not authorized to manage the contacts of this organization"),
    )


def organization_contact_update(context: Context, data_dict: DataDict) -> AuthResult:
    """
    Whoever may update the contact's organisation.
    """
    return _allowed(
        _organization_of_contact(context, data_dict),
        context.get("user"),
        "update",
        _("Not authorized to manage the contacts of this organization"),
    )


def organization_contact_delete(context: Context, data_dict: DataDict) -> AuthResult:
    """
    Whoever may update the contact's organisation.
    """
    return organization_contact_update(context, data_dict)
