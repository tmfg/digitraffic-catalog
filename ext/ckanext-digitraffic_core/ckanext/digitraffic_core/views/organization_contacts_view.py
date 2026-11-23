"""The organisation's Contacts pages: organisation admins and sysadmins list, add, edit and delete
the organisation contacts that datasets link (T25)."""

from __future__ import annotations

from typing import Any, Optional

import ckan.plugins.toolkit as toolkit
from ckan import model
from ckan.common import current_user, request
from ckan.types import Context
from ckanext.digitraffic_core.actions.organization_contact import FORM_KEYS
from ckanext.digitraffic_core.orm_model.organization_contact_repository import (
    OrganizationContactRepository,
)
from flask import Blueprint

organization_contacts = Blueprint("organization_contacts", __name__, url_prefix="/organization/contacts")

_FORM_KEYS = tuple(FORM_KEYS.values())


def _context() -> Context:
    return {"user": current_user.name if current_user else None, "auth_user_obj": current_user}


def _managed_organization(id: str) -> dict[str, Any]:
    """
    The organisation the pages are about; 404 when it does not exist, 403 for those who may not
    manage its contacts.
    """
    try:
        organization = toolkit.get_action("organization_show")(
            {"ignore_auth": True}, {"id": id, "include_datasets": False, "include_users": False}
        )
    except toolkit.ObjectNotFound:
        return toolkit.abort(404, toolkit._("Organization not found"))
    try:
        toolkit.check_access("organization_contact_create", _context(), {"organization_id": organization["id"]})
    except toolkit.NotAuthorized:
        return toolkit.abort(403, toolkit._("Not authorized to manage the contacts of this organization"))
    return organization


def _contacts(organization: dict[str, Any]) -> list[dict[str, Any]]:
    return toolkit.get_action("organization_contact_list")(_context(), {"organization_id": organization["id"]})


def _contact(organization: dict[str, Any], contact_id: str) -> dict[str, Any]:
    contact = next((contact for contact in _contacts(organization) if contact["id"] == contact_id), None)
    if contact is None:
        return toolkit.abort(404, toolkit._("Contact not found"))
    return contact


def _render(template: str, organization: dict[str, Any], **extra_vars: Any) -> str:
    return toolkit.render(
        template, extra_vars={"group_dict": organization, "group_type": "organization", **extra_vars}
    )


def _posted() -> dict[str, str]:
    return {key: request.form.get(key, "") for key in _FORM_KEYS}


def _list_page(organization: dict[str, Any]):
    return toolkit.redirect_to("organization_contacts.index", id=organization["name"])


def index(id: str):
    organization = _managed_organization(id)
    return _render("organization/contacts/index.html", organization, contacts=_contacts(organization))


def new(id: str):
    organization = _managed_organization(id)
    data: dict[str, Any] = {}
    errors: dict[str, Any] = {}
    if request.method == "POST":
        data = _posted()
        try:
            toolkit.get_action("organization_contact_create")(
                _context(), {"organization_id": organization["id"], **data}
            )
            return _list_page(organization)
        except toolkit.ValidationError as error:
            errors = error.error_dict
    return _render("organization/contacts/form.html", organization, data=data, errors=errors, contact=None)


def edit(id: str, contact_id: str):
    organization = _managed_organization(id)
    contact = _contact(organization, contact_id)
    data: dict[str, Any] = contact
    errors: dict[str, Any] = {}
    if request.method == "POST":
        data = _posted()
        try:
            toolkit.get_action("organization_contact_update")(_context(), {"id": contact_id, **data})
            return _list_page(organization)
        except toolkit.ValidationError as error:
            errors = error.error_dict
    return _render("organization/contacts/form.html", organization, data=data, errors=errors, contact=contact)


def delete(id: str, contact_id: str):
    organization = _managed_organization(id)
    contact = _contact(organization, contact_id)
    linking: Optional[list[dict[str, Any]]] = None
    if request.method == "POST":
        try:
            toolkit.get_action("organization_contact_delete")(_context(), {"id": contact_id})
            return _list_page(organization)
        except toolkit.ValidationError:
            linking = _linking_datasets(contact_id)
    return _render("organization/contacts/delete.html", organization, contact=contact, linking=linking)


def _linking_datasets(contact_id: str) -> list[dict[str, Any]]:
    """
    The datasets refusing the deletion, with a title for the page; they are all the
    organisation's own, which the admin may see.
    """
    refs = OrganizationContactRepository(model.Session).datasets_linking(contact_id)
    datasets = []
    for ref in refs:
        package = model.Package.get(ref.name)
        title = toolkit.h.dataset_display_name(package) if package is not None else ref.name
        datasets.append({"name": ref.name, "title": title, "deleted": ref.state == "deleted"})
    return datasets


organization_contacts.add_url_rule("/<id>", view_func=index, methods=["GET"])
organization_contacts.add_url_rule("/<id>/new", view_func=new, methods=["GET", "POST"])
organization_contacts.add_url_rule("/<id>/<contact_id>/edit", view_func=edit, methods=["GET", "POST"])
organization_contacts.add_url_rule("/<id>/<contact_id>/delete", view_func=delete, methods=["GET", "POST"])
