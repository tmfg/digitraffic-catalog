"""An organisation contact."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any, ClassVar, Optional

from ckanext.digitraffic_core.organization_contacts.contact_identity import ContactIdentity
from ckanext.digitraffic_core.organization_contacts.contact_kind import ContactKind
from ckanext.digitraffic_core.organization_contacts.exceptions import InvalidOrganizationContact, Problem
from ckanext.digitraffic_core.organization_contacts.formats import (
    international_phone_number,
    is_email,
    is_web_url,
)


def _given(value: Any) -> Optional[str]:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


@dataclass(frozen=True)
class OrganizationContact:
    """
    A contact an organisation keeps: a company contact, such as customer service or an open-data
    mailbox, or a person, such as a consultant (`kind`).

    A name and an e-mail are required; e-mail, phone and URL must be in a valid format. Values
    are trimmed and a blank value counts as not given; a phone number is kept in the
    international format. A person may have an affiliation, the id of the organisation they
    belong to; a company contact has none, so one given for it is dropped. `id` is `None` until
    the contact is stored. Raises `InvalidOrganizationContact` listing every missing or
    malformed field.
    """

    OPTIONAL_FIELDS: ClassVar[tuple[str, ...]] = (
        "telephone",
        "url",
        "street_address",
        "locality",
        "postal_code",
        "region",
        "country",
        "affiliation_id",
    )
    # Every field but the contact's own ids and its kind: the values that are trimmed here and
    # stored in the table's columns of the same names.
    VALUE_FIELDS: ClassVar[tuple[str, ...]] = ("name", "email") + OPTIONAL_FIELDS
    # The dataset contact point's vCard key of each value field.
    VCARD_KEYS: ClassVar[dict[str, str]] = {
        "name": "fn",
        "email": "has_email",
        "telephone": "has_telephone",
        "url": "has_url",
        "street_address": "street_address",
        "locality": "locality",
        "postal_code": "postal_code",
        "region": "region",
        "country": "country_name",
        "affiliation_id": "affiliation",
    }

    id: Optional[str]
    organization_id: str
    name: str
    email: str
    telephone: Optional[str] = None
    url: Optional[str] = None
    street_address: Optional[str] = None
    locality: Optional[str] = None
    postal_code: Optional[str] = None
    region: Optional[str] = None
    country: Optional[str] = None
    affiliation_id: Optional[str] = None
    kind: ContactKind = ContactKind.ORGANIZATION

    def __post_init__(self) -> None:
        if not isinstance(self.kind, ContactKind):
            raise TypeError(f"kind must be a ContactKind, not {type(self.kind).__name__}")
        for name in self.VALUE_FIELDS:
            # A frozen dataclass refuses plain assignment, even in __post_init__.
            object.__setattr__(self, name, _given(getattr(self, name)))
        if self.kind is not ContactKind.INDIVIDUAL:
            object.__setattr__(self, "affiliation_id", None)
        problems: dict[str, Problem] = {}
        if self.name is None:
            problems["name"] = "missing"
        if self.email is None:
            problems["email"] = "missing"
        elif not is_email(self.email):
            problems["email"] = "invalid"
        if self.telephone is not None:
            telephone = international_phone_number(self.telephone)
            if telephone is None:
                problems["telephone"] = "invalid"
            object.__setattr__(self, "telephone", telephone)
        if self.url is not None and not is_web_url(self.url):
            problems["url"] = "invalid"
        if problems:
            raise InvalidOrganizationContact(problems)

    def identity(self) -> ContactIdentity:
        """
        The identity that decides whether this is the same contact as another.
        """
        return ContactIdentity.of(self.name, self.email)

    def belongs_to(self, organization_id: str) -> bool:
        return self.organization_id == organization_id

    def filled_from(self, other: OrganizationContact) -> OrganizationContact:
        """
        This contact with its empty optional fields taken from `other`; nothing set is overwritten
        and the kind stays this contact's.
        """
        gaps = {
            name: getattr(other, name)
            for name in self.OPTIONAL_FIELDS
            if getattr(self, name) is None and getattr(other, name) is not None
        }
        return replace(self, **gaps) if gaps else self

    def conflicting_fields(self, other: OrganizationContact) -> list[str]:
        """
        The kind, when it differs, and the optional fields that both contacts give with different
        values.
        """
        return (["kind"] if self.kind is not other.kind else []) + [
            name
            for name in self.OPTIONAL_FIELDS
            if getattr(self, name) is not None
            and getattr(other, name) is not None
            and getattr(self, name) != getattr(other, name)
        ]

    def as_vcard(self, affiliation_title: Optional[str] = None) -> dict[str, str]:
        """
        The contact as a dataset contact point dict (vCard keys), with its id as
        `organization_contact`; empty fields are left out. A person's affiliation is given as
        `affiliation` (the organisation's id) and `affiliation_title` only with the title, which
        the caller looks up: without one (e.g. the organisation was deleted) it is left out.
        """
        vcard = {"organization_contact": self.id, "contact_point_type": self.kind.vcard_type}
        vcard.update(
            {
                key: getattr(self, name)
                for name, key in self.VCARD_KEYS.items()
                if name != "affiliation_id" and getattr(self, name) is not None
            }
        )
        if self.affiliation_id is not None and affiliation_title:
            vcard[self.VCARD_KEYS["affiliation_id"]] = self.affiliation_id
            vcard["affiliation_title"] = affiliation_title
        return {key: value for key, value in vcard.items() if value is not None}

    def as_choice_label(self, affiliation_title: Optional[str] = None) -> str:
        """
        The label of the contact in the picker: "name <email>", or "name, affiliation <email>"
        for a person whose affiliation's title is given.
        """
        if self.affiliation_id is not None and affiliation_title:
            return f"{self.name}, {affiliation_title} <{self.email}>"
        return f"{self.name} <{self.email}>"
