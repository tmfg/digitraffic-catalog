"""The organisation's Contacts pages: organisation admins and sysadmins list, add, edit and delete
the organisation contacts that datasets link."""

from __future__ import annotations

from typing import Any, Optional

import ckan.plugins.toolkit as toolkit
from ckan import model
from ckan.common import current_user, request
from ckan.types import Context
from ckanext.digitraffic_core.actions.organization_contact import FORM_KEYS, KIND_KEY
from ckanext.digitraffic_core.orm_model.dataset_contact_point_dao import DatasetContactPointDao
from flask import Blueprint
from flask.views import MethodView

organization_contacts = Blueprint("organization_contacts", __name__, url_prefix="/organization/contacts")

_FORM_KEYS = (KIND_KEY, *FORM_KEYS.values())


class _ContactsView(MethodView):
    """
    A page about one organisation's contacts. The organisation is resolved before the HTTP method
    runs: 404 when it does not exist, 403 for those who may not manage its contacts.
    """

    organization: dict[str, Any]

    def dispatch_request(self, id: str, **kwargs: Any):
        self.organization = self._managed_organization(id)
        return super().dispatch_request(**kwargs)

    @staticmethod
    def _context() -> Context:
        return {"user": current_user.name if current_user else None, "auth_user_obj": current_user}

    def _managed_organization(self, id: str) -> dict[str, Any]:
        try:
            organization = toolkit.get_action("organization_show")(
                {"ignore_auth": True}, {"id": id, "include_datasets": False, "include_users": False}
            )
        except toolkit.ObjectNotFound:
            return toolkit.abort(404, toolkit._("Organization not found"))
        try:
            toolkit.check_access(
                "organization_contact_create", self._context(), {"organization_id": organization["id"]}
            )
        except toolkit.NotAuthorized:
            return toolkit.abort(403, toolkit._("Not authorised to manage the contacts of this organisation"))
        return organization

    def _contacts(self) -> list[dict[str, Any]]:
        return toolkit.get_action("organization_contact_list")(
            self._context(), {"organization_id": self.organization["id"]}
        )

    def _contact(self, contact_id: str) -> dict[str, Any]:
        contact = next((contact for contact in self._contacts() if contact["id"] == contact_id), None)
        if contact is None:
            return toolkit.abort(404, toolkit._("Contact not found"))
        return contact

    def _render(self, template: str, **extra_vars: Any) -> str:
        return toolkit.render(
            template, extra_vars={"group_dict": self.organization, "group_type": "organization", **extra_vars}
        )

    def _form(self, data: dict[str, Any], errors: dict[str, Any], contact: Optional[dict]) -> str:
        return self._render("organization/contacts/form.html", data=data, errors=errors, contact=contact)

    @staticmethod
    def _posted() -> dict[str, str]:
        return {key: request.form.get(key, "") for key in _FORM_KEYS}

    def _list_page(self):
        return toolkit.redirect_to("organization_contacts.index", id=self.organization["name"])


class ContactsIndexView(_ContactsView):
    def get(self):
        return self._render("organization/contacts/index.html", contacts=self._contacts())


class NewContactView(_ContactsView):
    def get(self):
        return self._form({}, {}, None)

    def post(self):
        data = self._posted()
        try:
            toolkit.get_action("organization_contact_create")(
                self._context(), {"organization_id": self.organization["id"], **data}
            )
        except toolkit.ValidationError as error:
            return self._form(data, error.error_dict, None)
        return self._list_page()


class EditContactView(_ContactsView):
    def get(self, contact_id: str):
        contact = self._contact(contact_id)
        return self._form(contact, {}, contact)

    def post(self, contact_id: str):
        contact = self._contact(contact_id)
        data = self._posted()
        try:
            toolkit.get_action("organization_contact_update")(self._context(), {"id": contact_id, **data})
        except toolkit.ValidationError as error:
            return self._form(data, error.error_dict, contact)
        return self._list_page()


class DeleteContactView(_ContactsView):
    def get(self, contact_id: str):
        return self._render("organization/contacts/delete.html", contact=self._contact(contact_id), linking=None)

    def post(self, contact_id: str):
        contact = self._contact(contact_id)
        try:
            toolkit.get_action("organization_contact_delete")(self._context(), {"id": contact_id})
        except toolkit.ValidationError:
            return self._render(
                "organization/contacts/delete.html", contact=contact, linking=self._linking_datasets(contact_id)
            )
        return self._list_page()

    @staticmethod
    def _linking_datasets(contact_id: str) -> list[dict[str, Any]]:
        """
        The datasets refusing the deletion, with a title for the page; they are all the
        organisation's own, which the admin may see.
        """
        datasets = []
        for ref in DatasetContactPointDao(model.Session).datasets_linking(contact_id):
            package = model.Package.get(ref.name)
            title = toolkit.h.dataset_display_name(package) if package is not None else ref.name
            datasets.append({"name": ref.name, "title": title, "deleted": ref.state == "deleted"})
        return datasets


organization_contacts.add_url_rule("/<id>", view_func=ContactsIndexView.as_view("index"))
organization_contacts.add_url_rule("/<id>/new", view_func=NewContactView.as_view("new"))
organization_contacts.add_url_rule("/<id>/<contact_id>/edit", view_func=EditContactView.as_view("edit"))
organization_contacts.add_url_rule("/<id>/<contact_id>/delete", view_func=DeleteContactView.as_view("delete"))
