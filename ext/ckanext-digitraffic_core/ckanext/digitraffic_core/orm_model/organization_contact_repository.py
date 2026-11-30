"""The repository of organisation contacts."""

from __future__ import annotations

from typing import Iterable

import sqlalchemy as sa
from ckan import model
from ckan.types import AlchemySession
from ckanext.digitraffic_core.organization_contacts.exceptions import (
    DuplicateOrganizationContact,
    UnknownOrganizationContact,
)
from ckanext.digitraffic_core.organization_contacts.organization_contact import OrganizationContact
from ckanext.digitraffic_core.orm_model.organization_contact import OrganizationContactRow
from sqlalchemy.exc import IntegrityError


class OrganizationContactRepository:
    """
    SQLAlchemy over the `organization_contact` table; the domain's collection of contacts.

    The unique constraint on `(organization_id, identity_key)` is translated into
    `DuplicateOrganizationContact`. Writes are flushed, never committed: the caller owns the
    transaction, and after a refused write it must roll the whole transaction back.
    """

    def __init__(self, session: AlchemySession):
        self._session = session

    def contact(self, contact_id: str) -> OrganizationContact:
        """
        The stored contact; raises `UnknownOrganizationContact` when there is none.
        """
        return self._contact_of(self._row(contact_id))

    def contacts_by_id(self, contact_ids: Iterable[str]) -> dict[str, OrganizationContact]:
        """
        The stored contacts among `contact_ids`, keyed by id, in one query.
        """
        return self._contacts_by_id(contact_ids, lock=False)

    def contacts_to_link(self, contact_ids: Iterable[str]) -> dict[str, OrganizationContact]:
        """
        Like `contacts_by_id`, for a dataset about to link them: the rows stay locked against
        deletion until the transaction ends, so a concurrent `lock` (before a delete) waits for the
        dataset's save. Edits of the contacts are not blocked (FOR KEY SHARE).
        """
        return self._contacts_by_id(contact_ids, lock=True)

    def lock(self, contact: OrganizationContact) -> None:
        """
        Lock the stored contact until the transaction ends (FOR UPDATE), before checking that no
        dataset links it and deleting it: waits for datasets being saved with a link to it, so that
        their links are visible to the check. Raises `UnknownOrganizationContact` when it is gone.
        """
        if contact.id is None:
            raise ValueError("Only a stored contact can be locked")
        locked = self._session.execute(
            sa.select(OrganizationContactRow.id).where(OrganizationContactRow.id == contact.id).with_for_update()
        ).scalar_one_or_none()
        if locked is None:
            raise UnknownOrganizationContact(contact.id)

    def contacts_of(self, organization_id: str) -> list[OrganizationContact]:
        """
        The organisation's contacts ordered by name.
        """
        rows = (
            self._session.query(OrganizationContactRow)
            .filter(OrganizationContactRow.organization_id == organization_id)
            .order_by(sa.func.lower(OrganizationContactRow.name), OrganizationContactRow.email)
        )
        return [self._contact_of(row) for row in rows]

    def affiliation_titles(self, contacts: Iterable[OrganizationContact]) -> dict[str, str]:
        """
        The titles of the contacts' affiliations, keyed by organisation id, in one query. An
        affiliation that is no longer an active organisation is left out.
        """
        ids = {contact.affiliation_id for contact in contacts if contact.affiliation_id is not None}
        if not ids:
            return {}
        rows = self._session.execute(
            sa.select(model.Group.id, model.Group.title).where(
                model.Group.id.in_(ids), model.Group.is_organization.is_(True), model.Group.state == "active"
            )
        )
        return {organization_id: title or "" for organization_id, title in rows}

    def add(self, contact: OrganizationContact) -> OrganizationContact:
        """
        Store a new contact; returns it with the id the database gave it.
        """
        row = OrganizationContactRow(organization_id=contact.organization_id)
        self._copy_values(contact, row)
        self._session.add(row)
        self._flush_refusing_duplicates()
        return self._contact_of(row)

    def update(self, contact: OrganizationContact) -> OrganizationContact:
        if contact.id is None:
            raise ValueError("Only a stored contact can be updated")
        row = self._row(contact.id)
        self._copy_values(contact, row)
        self._flush_refusing_duplicates()
        return self._contact_of(row)

    def delete(self, contact: OrganizationContact) -> None:
        if contact.id is None:
            raise ValueError("Only a stored contact can be deleted")
        self._session.delete(self._row(contact.id))
        self._session.flush()

    def _contacts_by_id(self, contact_ids: Iterable[str], lock: bool) -> dict[str, OrganizationContact]:
        ids = list(dict.fromkeys(contact_ids))
        if not ids:
            return {}
        rows = self._session.query(OrganizationContactRow).filter(OrganizationContactRow.id.in_(ids))
        if lock:
            rows = rows.with_for_update(read=True, key_share=True)
        return {row.id: self._contact_of(row) for row in rows}

    def _row(self, contact_id: str) -> OrganizationContactRow:
        row = self._session.get(OrganizationContactRow, contact_id)
        if row is None:
            raise UnknownOrganizationContact(contact_id)
        return row

    def _flush_refusing_duplicates(self) -> None:
        # Flushing now, not at commit, lets the duplicate surface here as a domain error.
        try:
            self._session.flush()
        except IntegrityError as error:
            if "organization_contact_organization_id_identity_key_key" in str(error.orig):
                raise DuplicateOrganizationContact() from error
            raise

    @staticmethod
    def _copy_values(contact: OrganizationContact, row: OrganizationContactRow) -> None:
        for name in OrganizationContact.VALUE_FIELDS:
            setattr(row, name, getattr(contact, name))
        row.kind = contact.kind
        row.identity_key = str(contact.identity())

    @staticmethod
    def _contact_of(row: OrganizationContactRow) -> OrganizationContact:
        return OrganizationContact(
            row.id,
            row.organization_id,
            **{name: getattr(row, name) for name in OrganizationContact.VALUE_FIELDS},
            kind=row.kind,
        )
