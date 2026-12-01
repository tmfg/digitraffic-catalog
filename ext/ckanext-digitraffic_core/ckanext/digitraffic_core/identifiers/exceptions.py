"""Rejections of organisation identifiers; each subclass names the rule that failed.

The messages are for logs and developers; the adapters show the user a translated message chosen by
the exception class and its `problem`."""

from typing import Literal

Problem = Literal["invalid", "format", "check_digit", "blank"]


class InvalidIdentifier(ValueError):
    """A value that is not a valid organisation identifier."""

    def __init__(self, message: str, problem: Problem = "invalid"):
        super().__init__(message)
        self.problem = problem


class IdentifierMismatch(InvalidIdentifier):
    """Identifiers that contradict each other: a Finnish EUID of another company than the Y-tunnus."""


class MissingIdentifier(InvalidIdentifier):
    """An organisation without a Y-tunnus, an EUID or an EUDI."""


class IdentifierChangeNotAllowed(InvalidIdentifier):
    """A submission that would set or change an identifier where only the stored one may be kept."""


class InvalidFinnishEuid(InvalidIdentifier):
    """An EUID of the Finnish trade register whose registration number is not a valid Y-tunnus in the stored form."""
