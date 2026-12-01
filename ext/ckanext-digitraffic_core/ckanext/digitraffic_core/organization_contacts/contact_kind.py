"""Whether an organisation contact is a company contact or a person."""

from __future__ import annotations

from enum import Enum
from typing import Any

from ckanext.digitraffic_core.organization_contacts.exceptions import InvalidOrganizationContact

_VCARD = "http://www.w3.org/2006/vcard/ns#"


class ContactKind(Enum):
    """
    The kind of an organisation contact: a company contact (customer service, open-data mailbox)
    or a person (e.g. a consultant). Its value is the stored one; `vcard_type` is its vCard class.
    """

    ORGANIZATION = "organization"
    INDIVIDUAL = "individual"

    @property
    def vcard_type(self) -> str:
        return _VCARD + self.value.capitalize()

    @classmethod
    def of_vcard_type(cls, vcard_type: Any) -> ContactKind:
        """
        The kind of a vCard class IRI. A missing type is a company contact (the dataset form's
        default); any other class, or a value that is not a string, raises
        `InvalidOrganizationContact` on `kind`.
        """
        if vcard_type is not None and not isinstance(vcard_type, str):
            raise InvalidOrganizationContact({"kind": "invalid"})
        given = (vcard_type or "").strip()
        if not given:
            return cls.ORGANIZATION
        for kind in cls:
            if kind.vcard_type == given:
                return kind
        raise InvalidOrganizationContact({"kind": "invalid"})
