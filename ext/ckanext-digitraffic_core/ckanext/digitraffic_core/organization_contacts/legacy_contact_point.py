"""A dataset contact point typed in before organisation contacts existed."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from ckanext.digitraffic_core.organization_contacts.exceptions import PersonalContactPoint
from ckanext.digitraffic_core.organization_contacts.organization_contact import OrganizationContact

VCARD_INDIVIDUAL = "http://www.w3.org/2006/vcard/ns#Individual"


@dataclass(frozen=True)
class LegacyContactPoint:
    """
    An old inline contact point as it was stored; `kind` is its vCard type IRI, or `None`.
    """

    kind: Optional[str]
    name: Optional[str]
    email: Optional[str]
    telephone: Optional[str] = None
    url: Optional[str] = None
    street_address: Optional[str] = None
    locality: Optional[str] = None
    postal_code: Optional[str] = None
    region: Optional[str] = None
    country: Optional[str] = None
    organization_name: Optional[str] = None

    def organization_contact(self, organization_id: str) -> OrganizationContact:
        """
        The not yet stored organisation contact this entry becomes.

        A named person (`vcard:Individual`) never becomes one: raises `PersonalContactPoint`. An
        entry without a type counts as a company contact. An invalid entry raises
        `InvalidOrganizationContact`.
        """
        if self.kind == VCARD_INDIVIDUAL:
            raise PersonalContactPoint()
        return OrganizationContact(
            None,
            organization_id,
            self.name,
            self.email,
            telephone=self.telephone,
            url=self.url,
            street_address=self.street_address,
            locality=self.locality,
            postal_code=self.postal_code,
            region=self.region,
            country=self.country,
        )
