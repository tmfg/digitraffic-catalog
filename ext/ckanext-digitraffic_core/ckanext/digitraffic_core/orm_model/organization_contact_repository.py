"""Persistence of organisation contacts, and the dataset lookups their rules need."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Iterable, Iterator, Optional

import sqlalchemy as sa
from ckan import model
from ckan.types import AlchemySession
from ckanext.digitraffic_core.organization_contacts.contact_identity import ContactIdentity
from ckanext.digitraffic_core.organization_contacts.exceptions import (
    DuplicateOrganizationContact,
    UnknownOrganizationContact,
)
from ckanext.digitraffic_core.organization_contacts.legacy_contact_point import LegacyContactPoint
from ckanext.digitraffic_core.organization_contacts.organization_contact import (
    DatasetRef,
    OrganizationContact,
)
from ckanext.digitraffic_core.orm_model.organization_contact import OrganizationContactRow
from sqlalchemy.exc import IntegrityError

CONTACT_POINT_KEY = "contact_point"
LINK_KEY = "organization_contact"
_VALUE_FIELDS = (
    "name",
    "email",
    "telephone",
    "url",
    "street_address",
    "locality",
    "postal_code",
    "region",
    "country",
)


@dataclass(frozen=True)
class LegacyDataset:
    """
    A dataset read for the relinking command: who it is and its stored contact-point entries.
    """

    id: str
    name: str
    state: str
    owner_org: Optional[str]
    entries: list[dict[str, Any]] = field(default_factory=list)

    @property
    def legacy_entries(self) -> list[dict[str, Any]]:
        """
        The entries that are not links to an organisation contact.
        """
        return [entry for entry in self.entries if not is_link(entry)]


def is_link(entry: Any) -> bool:
    """
    Whether a stored contact-point entry is a link to an organisation contact.
    """
    return isinstance(entry, dict) and bool(entry.get(LINK_KEY))


def legacy_contact_point(entry: dict[str, Any]) -> LegacyContactPoint:
    """
    An inline contact-point entry as stored by the LDK form before T25 (vCard keys).
    """
    return LegacyContactPoint(
        kind=entry.get("contact_point_type"),
        name=entry.get("fn"),
        email=entry.get("has_email"),
        telephone=entry.get("has_telephone"),
        url=entry.get("has_url"),
        street_address=entry.get("street_address"),
        locality=entry.get("locality"),
        postal_code=entry.get("postal_code"),
        region=entry.get("region"),
        country=entry.get("country_name"),
        organization_name=entry.get("organization_name"),
    )


def stored_entries(extras: Optional[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    The contact-point entries of a package's extras; an unreadable value counts as none.
    """
    raw = (extras or {}).get(CONTACT_POINT_KEY)
    if not raw:
        return []
    try:
        entries = json.loads(raw)
    except (TypeError, ValueError):
        return []
    return [entry for entry in entries if isinstance(entry, dict)] if isinstance(entries, list) else []


class OrganizationContactRepository:
    """
    SQLAlchemy over the `organization_contact` table and the datasets' `contact_point` extras.

    Builds domain objects with their constructors. The unique constraint on
    `(organization_id, identity_key)` is translated into `DuplicateOrganizationContact`. Writes
    are flushed, never committed: the caller owns the transaction.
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
        ids = list(dict.fromkeys(contact_ids))
        if not ids:
            return {}
        rows = self._session.query(OrganizationContactRow).filter(OrganizationContactRow.id.in_(ids))
        return {row.id: self._contact_of(row) for row in rows}

    def contacts_of_organizations(
        self, organization_ids: Iterable[str]
    ) -> dict[str, list[OrganizationContact]]:
        """
        Each organisation's contacts ordered by name; an organisation without any maps to `[]`.
        """
        grouped: dict[str, list[OrganizationContact]] = {
            organization_id: [] for organization_id in organization_ids
        }
        if not grouped:
            return grouped
        rows = (
            self._session.query(OrganizationContactRow)
            .filter(OrganizationContactRow.organization_id.in_(list(grouped)))
            .order_by(sa.func.lower(OrganizationContactRow.name), OrganizationContactRow.email)
        )
        for row in rows:
            grouped[row.organization_id].append(self._contact_of(row))
        return grouped

    def contact_with_identity(
        self, organization_id: str, identity: ContactIdentity
    ) -> Optional[OrganizationContact]:
        """
        The organisation's contact with this identity, or `None`.
        """
        row = (
            self._session.query(OrganizationContactRow)
            .filter(
                OrganizationContactRow.organization_id == organization_id,
                OrganizationContactRow.identity_key == str(identity),
            )
            .one_or_none()
        )
        return None if row is None else self._contact_of(row)

    def add(self, contact: OrganizationContact) -> OrganizationContact:
        """
        Store a new contact; returns it with the id the database gave it.
        """
        row = OrganizationContactRow(organization_id=contact.organization_id)
        self._copy_values(contact, row)
        self._flush_refusing_duplicates(lambda: self._session.add(row))
        return self._contact_of(row)

    def update(self, contact: OrganizationContact) -> OrganizationContact:
        """
        Store new values for an existing contact.
        """
        if contact.id is None:
            raise ValueError("Only a stored contact can be updated")
        row = self._row(contact.id)
        self._flush_refusing_duplicates(lambda: self._copy_values(contact, row))
        return self._contact_of(row)

    def delete(self, contact: OrganizationContact) -> None:
        """
        Remove a stored contact.
        """
        if contact.id is None:
            raise ValueError("Only a stored contact can be deleted")
        self._session.delete(self._row(contact.id))
        self._session.flush()

    def datasets_linking(self, contact_id: str) -> list[DatasetRef]:
        """
        Every dataset still in the database that links the contact, whatever its state.
        """
        candidates = self._session.query(model.Package).filter(
            model.Package.extras[CONTACT_POINT_KEY].astext.contains(json.dumps(contact_id), autoescape=True)
        )
        return [
            DatasetRef(package.name, package.state)
            for package in candidates.order_by(model.Package.name)
            if any(entry.get(LINK_KEY) == contact_id for entry in stored_entries(package.extras))
        ]

    def datasets_with_legacy_contact_points(self) -> Iterator[LegacyDataset]:
        """
        Every dataset still in the database with at least one inline (not linked) contact point,
        oldest first.
        """
        packages = (
            self._session.query(model.Package)
            .filter(model.Package.extras.has_key(CONTACT_POINT_KEY))
            .order_by(model.Package.metadata_created, model.Package.id)
        )
        for package in packages:
            dataset = LegacyDataset(
                package.id, package.name, package.state, package.owner_org, stored_entries(package.extras)
            )
            if dataset.legacy_entries:
                yield dataset

    def rewrite_contact_point(self, dataset_id: str, entries: list[dict[str, Any]]) -> None:
        """
        Replace a dataset's stored contact-point entries, bypassing package validation.
        """
        package = model.Package.get(dataset_id)
        if package is None:
            raise ValueError(f"No dataset {dataset_id}")
        package.extras = {**(package.extras or {}), CONTACT_POINT_KEY: json.dumps(entries)}
        self._session.flush()

    def _row(self, contact_id: str) -> OrganizationContactRow:
        row = self._session.get(OrganizationContactRow, contact_id)
        if row is None:
            raise UnknownOrganizationContact(contact_id)
        return row

    def _flush_refusing_duplicates(self, change) -> None:
        try:
            with self._session.begin_nested():
                change()
                self._session.flush()
        except IntegrityError as error:
            if "organization_contact_organization_id_identity_key_key" in str(error.orig):
                raise DuplicateOrganizationContact() from error
            raise

    @staticmethod
    def _copy_values(contact: OrganizationContact, row: OrganizationContactRow) -> None:
        for name in _VALUE_FIELDS:
            setattr(row, name, getattr(contact, name))
        row.identity_key = str(contact.identity())

    @staticmethod
    def _contact_of(row: OrganizationContactRow) -> OrganizationContact:
        return OrganizationContact(
            row.id,
            row.organization_id,
            **{name: getattr(row, name) for name in _VALUE_FIELDS},
        )
