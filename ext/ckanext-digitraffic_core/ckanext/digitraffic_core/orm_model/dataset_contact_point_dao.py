"""Data access to the datasets' stored `contact_point` extras, which CKAN's package model owns."""

from __future__ import annotations

import json
from dataclasses import dataclass

from ckan import model
from ckan.types import AlchemySession
from ckanext.digitraffic_core.organization_contacts.contact_point_entries import (
    CONTACT_POINT_KEY,
    ContactPointEntries,
)


@dataclass(frozen=True)
class DatasetRef:
    """
    A dataset that links an organisation contact: its name and its state.
    """

    name: str
    state: str


class DatasetContactPointDao:
    """
    Reads and writes the `contact_point` extra of CKAN packages directly, without package
    validation. Writes are flushed, never committed: the caller owns the transaction.
    """

    def __init__(self, session: AlchemySession):
        self._session = session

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
            if ContactPointEntries.from_extras(package.extras).links_to(contact_id)
        ]

    def rewrite_contact_point(self, dataset_id: str, entries: ContactPointEntries) -> None:
        """
        Replace a dataset's stored contact-point entries, bypassing package validation.
        """
        package = self._session.get(model.Package, dataset_id)
        if package is None:
            raise ValueError(f"No dataset {dataset_id}")
        package.extras = {**(package.extras or {}), CONTACT_POINT_KEY: entries.to_json()}
        self._session.flush()
