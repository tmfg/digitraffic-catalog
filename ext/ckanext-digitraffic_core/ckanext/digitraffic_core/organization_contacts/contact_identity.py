"""The identity that decides whether two organisation contacts are the same contact."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ContactIdentity:
    """
    The normalised name and e-mail of a contact; equal identities mean the same contact.

    Build it with `of()`. Its string form is the stored `identity_key`.
    """

    name_key: str
    email_key: str

    @classmethod
    def of(cls, name: str, email: str) -> ContactIdentity:
        """
        Normalise a name (trimmed, inner whitespace collapsed, case-folded) and an e-mail
        (trimmed, lower-cased).
        """
        return cls(" ".join(name.split()).casefold(), email.strip().lower())

    def __str__(self) -> str:
        # A newline cannot occur in either key: the name's whitespace is collapsed and an e-mail
        # address has none.
        return f"{self.name_key}\n{self.email_key}"
