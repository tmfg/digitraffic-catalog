"""The format rules of an organisation contact's fields: those of CKAN's e-mail and URL validators
and of this extension's phone validator, restated without importing CKAN."""

from __future__ import annotations

import re
import string
from typing import Any, Optional
from urllib.parse import urlparse

import phonenumbers

# The pattern of CKAN's email_validator (from the HTML spec's e-mail state), restated here so that
# the domain package does not import CKAN.
_EMAIL = re.compile(
    r"^(?!\.)(?!.*\.$)(?!.*?\.\.)"
    r"[a-zA-Z0-9.!#$%&'*+\/=?^_`{|}~-]+@[a-zA-Z0-9]"
    r"(?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(?:\.[a-zA-Z0-9]"
    r"(?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$"
)
# Whitespace, control characters and the characters rdflib refuses in a URIRef; Turtle export fails on them.
_URL_FORBIDDEN_CHARACTERS = re.compile(r'[\s\x00-\x1f\x7f<>"{}|\\^`]')
_HOSTNAME_CHARACTERS = set(string.ascii_letters + string.digits + "-.")


def is_email(value: str) -> bool:
    return bool(_EMAIL.match(value))


def is_web_url(value: Any) -> bool:
    """
    An http(s) URL with a plain host name and an optional numeric port, as CKAN's url_validator.
    Non-string values, which the JSON API accepts, and values with whitespace or characters that
    cannot be written in a URI are not URLs.
    """
    if not isinstance(value, str) or _URL_FORBIDDEN_CHARACTERS.search(value):
        return False
    try:
        pieces = urlparse(value)
    except ValueError:
        return False
    if pieces.scheme not in ("http", "https") or not pieces.netloc:
        return False
    hostname, _, port = pieces.netloc.partition(":")
    return (
        bool(hostname)
        and set(hostname) <= _HOSTNAME_CHARACTERS
        and (not port or port.isdigit())
    )


def international_phone_number(value: str) -> Optional[str]:
    """
    The number in the international format, or `None` when it is not a valid number.
    """
    try:
        number = phonenumbers.parse(value)
    except phonenumbers.NumberParseException:
        return None
    if not phonenumbers.is_valid_number(number):
        return None
    return phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
