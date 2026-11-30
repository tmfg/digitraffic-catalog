"""Resolving dataset contact-point links into vCard dicts on every read, and hiding the contact id
from readers who may not edit the dataset.

CKAN's package_show serves the search index's cached `validated_data_dict` and runs
`after_dataset_show` on it, and the indexer runs the same hook before indexing. So links are
re-resolved from the id every time, and the id is kept for internal callers (`ignore_auth`, which
the indexer sets) and for those who may update the dataset (the edit form needs it). Hiding the id
is privacy-by-default, not security: every contact action needs authorisation."""

from __future__ import annotations

import json
import logging
from typing import Any, Optional

import ckan.plugins.toolkit as toolkit
from ckan import model
from ckan.types import Context
from ckanext.digitraffic_core.organization_contacts.contact_point_entries import (
    CONTACT_POINT_KEY,
    LINK_KEY,
    ContactPointEntries,
)
from ckanext.digitraffic_core.organization_contacts.organization_contact import OrganizationContact
from ckanext.digitraffic_core.orm_model.organization_contact_repository import (
    OrganizationContactRepository,
)

log = logging.getLogger(__name__)

CUSTOM = "custom"
DEFAULT = "default"

# Every read of a dataset with a dangling link would warn again; warn once per link and process.
_MISSING_REPORTED: set[tuple[str, str]] = set()
_MISSING_REPORTED_MAX = 1000


def _warn_once_about_missing_contact(dataset_id: str, contact_id: str) -> None:
    if (dataset_id, contact_id) in _MISSING_REPORTED:
        return
    if len(_MISSING_REPORTED) >= _MISSING_REPORTED_MAX:
        _MISSING_REPORTED.clear()
    _MISSING_REPORTED.add((dataset_id, contact_id))
    log.warning(
        "Dataset contact point links a missing organisation contact or one of another organisation: "
        "dataset_id=%s organization_contact_id=%s",
        dataset_id,
        contact_id,
    )


def entries_of(dataset_dict: dict[str, Any]) -> tuple[Optional[str], ContactPointEntries]:
    """
    The dataset's contact-point entries and the shape they came in: the scheming (custom) shape
    has a top-level list, the default schema keeps the stored JSON in an `extras` item.
    """
    entries = dataset_dict.get(CONTACT_POINT_KEY)
    if isinstance(entries, list):
        return CUSTOM, ContactPointEntries.of(entries)
    for extra in dataset_dict.get("extras") or []:
        if isinstance(extra, dict) and extra.get("key") == CONTACT_POINT_KEY:
            return DEFAULT, ContactPointEntries.from_json(extra.get("value"))
    return None, ContactPointEntries()


def resolve(
    dataset_dict: dict[str, Any],
    entries: ContactPointEntries,
    found: dict[str, OrganizationContact],
    affiliation_titles: dict[str, str],
) -> list[dict[str, Any]]:
    """
    Each link as its contact's current vCard (with the id, and a person's affiliation with its
    current title). A link is shown only when its contact exists and belongs to the dataset's
    organisation: a link left behind after the dataset moved, or to a missing contact, is left
    out and logged.
    """
    own = set(entries.links().belonging_to(found, dataset_dict.get("owner_org")))
    resolved = []
    for contact_id in entries.contact_ids:
        if contact_id not in own:
            _warn_once_about_missing_contact(dataset_dict.get("id", ""), contact_id)
            continue
        contact = found[contact_id]
        resolved.append(contact.as_vcard(affiliation_titles.get(contact.affiliation_id or "")))
    return resolved


def without_ids(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{key: value for key, value in entry.items() if key != LINK_KEY} for entry in entries]


def put(dataset_dict: dict[str, Any], shape: str, entries: list[dict[str, Any]]) -> None:
    if shape == CUSTOM:
        dataset_dict[CONTACT_POINT_KEY] = entries
        return
    for extra in dataset_dict.get("extras") or []:
        if isinstance(extra, dict) and extra.get("key") == CONTACT_POINT_KEY:
            extra["value"] = json.dumps(entries)


def _may_see_ids(context: Context, dataset_dict: dict[str, Any]) -> bool:
    if context.get("ignore_auth"):
        return True
    try:
        toolkit.check_access(
            "package_update",
            {"user": context.get("user"), "auth_user_obj": context.get("auth_user_obj")},
            {"id": dataset_dict.get("id")},
        )
    except (toolkit.NotAuthorized, toolkit.ObjectNotFound):
        return False
    return True


def _repository() -> OrganizationContactRepository:
    """
    The repository on CKAN's scoped session: a hook's context is CKAN's to give, and
    `after_dataset_search` gets none.
    """
    return OrganizationContactRepository(model.Session)


def publish_dataset(context: Context, dataset_dict: dict[str, Any]) -> dict[str, Any]:
    """
    `after_dataset_show`: resolve the dataset's links; keep the ids only for those who may edit.
    """
    shape, entries = entries_of(dataset_dict)
    if shape is None:
        return dataset_dict
    repository = _repository()
    found = repository.contacts_by_id(entries.contact_ids)
    resolved = resolve(dataset_dict, entries, found, repository.affiliation_titles(found.values()))
    put(dataset_dict, shape, resolved if _may_see_ids(context, dataset_dict) else without_ids(resolved))
    return dataset_dict


_RAW_DICT_FIELDS = ("validated_data_dict", "data_dict")


def _raw_dicts(result: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    """
    The dataset dicts a search caller asked for as JSON strings through `fl`.
    """
    raw = []
    for key in _RAW_DICT_FIELDS:
        if isinstance(result.get(key), str):
            try:
                parsed = json.loads(result[key])
            except ValueError:
                continue
            if isinstance(parsed, dict):
                raw.append((key, parsed))
    return raw


def publish_search_results(search_results: dict[str, Any]) -> dict[str, Any]:
    """
    `after_dataset_search`: resolve every result's links with one query and drop the ids, since
    search results are not edited. Dataset dicts asked for as JSON strings through `fl` are
    rewritten the same way.
    """
    results = [result for result in search_results.get("results") or [] if isinstance(result, dict)]
    raw = [(result, key, parsed) for result in results for key, parsed in _raw_dicts(result)]
    dicts = results + [parsed for _, _, parsed in raw]
    shaped = [(dataset_dict, *entries_of(dataset_dict)) for dataset_dict in dicts]
    repository = _repository()
    found = repository.contacts_by_id(
        contact_id for _, shape, entries in shaped if shape is not None for contact_id in entries.contact_ids
    )
    titles = repository.affiliation_titles(found.values())
    for dataset_dict, shape, entries in shaped:
        if shape is not None:
            put(dataset_dict, shape, without_ids(resolve(dataset_dict, entries, found, titles)))
    for result, key, parsed in raw:
        result[key] = json.dumps(parsed)
    return search_results
