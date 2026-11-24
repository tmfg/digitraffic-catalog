"""The stored shape of a dataset's contact points: the `contact_point` extra, a JSON list of links."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Collection, Mapping, Optional

from ckanext.digitraffic_core.organization_contacts.contact_point_links import ContactPointLinks

CONTACT_POINT_KEY = "contact_point"
LINK_KEY = "organization_contact"


def _is_link(entry: Any) -> bool:
    return isinstance(entry, dict) and isinstance(entry.get(LINK_KEY), str) and bool(entry[LINK_KEY])


@dataclass(frozen=True)
class ContactPointEntries:
    """
    A dataset's contact-point entries, each a link `{"organization_contact": <contact id>}`, in
    entry order.

    Reading is lenient: an unreadable value or an entry that is not a link counts as no entry.
    """

    contact_ids: tuple[str, ...] = ()

    @classmethod
    def of(cls, entries: Any) -> ContactPointEntries:
        """
        The links among a list of entries, as scheming's dataset dict holds them.
        """
        if not isinstance(entries, list):
            return cls()
        return cls(tuple(entry[LINK_KEY] for entry in entries if _is_link(entry)))

    @classmethod
    def from_json(cls, raw: Any) -> ContactPointEntries:
        """
        The links of a stored `contact_point` value.
        """
        if not raw:
            return cls()
        try:
            return cls.of(json.loads(raw))
        except (TypeError, ValueError):
            return cls()

    @classmethod
    def from_extras(cls, extras: Optional[Mapping[str, Any]]) -> ContactPointEntries:
        """
        The links of a package's extras.
        """
        return cls.from_json((extras or {}).get(CONTACT_POINT_KEY))

    def links(self) -> ContactPointLinks:
        return ContactPointLinks(self.contact_ids)

    def links_to(self, contact_id: str) -> bool:
        return contact_id in self.contact_ids

    def keeping(self, contact_ids: Collection[str]) -> ContactPointEntries:
        """
        Only the links to the given contacts, in entry order.
        """
        return ContactPointEntries(tuple(contact_id for contact_id in self.contact_ids if contact_id in contact_ids))

    def as_list(self) -> list[dict[str, str]]:
        return [{LINK_KEY: contact_id} for contact_id in self.contact_ids]

    def to_json(self) -> str:
        return json.dumps(self.as_list())

    def __len__(self) -> int:
        return len(self.contact_ids)
