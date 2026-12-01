"""The organisation contacts one dataset links as its contact points."""

from __future__ import annotations

from typing import Iterator, Mapping, Optional, Sequence

from ckanext.digitraffic_core.organization_contacts.exceptions import (
    RepeatedContactPointLink,
    UnknownOrganizationContact,
)
from ckanext.digitraffic_core.organization_contacts.organization_contact import OrganizationContact


class ContactPointLinks:
    """
    The ids of the organisation contacts a dataset links, in entry order.
    """

    def __init__(self, contact_ids: Sequence[str]):
        self._contact_ids = tuple(contact_ids)

    def check_against(self, found: Mapping[str, OrganizationContact], owner_org: str) -> None:
        """
        Every link must be a found contact of the dataset's owning organisation, and none may
        appear twice.

        Raises `UnknownOrganizationContact` for a link that is not found or belongs to another
        organisation, and `RepeatedContactPointLink` for the second link to the same contact.
        """
        seen: set[str] = set()
        for contact_id in self._contact_ids:
            contact = found.get(contact_id)
            if contact is None or not contact.belongs_to(owner_org):
                raise UnknownOrganizationContact(contact_id)
            if contact_id in seen:
                raise RepeatedContactPointLink(contact_id)
            seen.add(contact_id)

    def belonging_to(self, found: Mapping[str, OrganizationContact], organization_id: Optional[str]) -> ContactPointLinks:
        """
        The links that are found contacts of the given organisation, in entry order; the others
        no longer count when a dataset has moved to another organisation.
        """
        return ContactPointLinks(
            [
                contact_id
                for contact_id in self._contact_ids
                if contact_id in found and organization_id is not None and found[contact_id].belongs_to(organization_id)
            ]
        )

    def __iter__(self) -> Iterator[str]:
        return iter(self._contact_ids)

    def __len__(self) -> int:
        return len(self._contact_ids)
