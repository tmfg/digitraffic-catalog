"""Rejections of organisation contacts and contact-point links; each class names the rule that failed.

The exceptions carry field names or ids, never wording: the adapters turn them into translated
messages."""

from __future__ import annotations

from typing import Literal

Problem = Literal["missing", "invalid"]


class OrganizationContactError(ValueError):
    """
    Base class of the organisation contact rules.
    """


class InvalidOrganizationContact(OrganizationContactError):
    """
    Contact fields that are missing or not in a valid format, each with its problem.
    """

    def __init__(self, problems: dict[str, Problem]):
        super().__init__(", ".join(f"{field}: {problem}" for field, problem in problems.items()))
        self.problems = problems

    @property
    def field(self) -> str:
        """
        The first invalid field.
        """
        return next(iter(self.problems))

    @property
    def problem(self) -> Problem:
        return self.problems[self.field]


class DuplicateOrganizationContact(OrganizationContactError):
    """
    A second contact with the same identity (normalised name and e-mail) in one organisation.
    """


class UnknownOrganizationContact(OrganizationContactError):
    """
    A contact id that does not exist, or that is not a contact of the organisation in question.
    """

    def __init__(self, contact_id: str):
        super().__init__(contact_id)
        self.contact_id = contact_id


class RepeatedContactPointLink(OrganizationContactError):
    """
    The same organisation contact linked twice by one dataset.
    """

    def __init__(self, contact_id: str):
        super().__init__(contact_id)
        self.contact_id = contact_id
