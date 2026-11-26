"""Shared set-up for tests that need organisation contacts and datasets linking them."""

import json
from typing import Any, Optional

from ckan import model
from ckan.tests import factories, helpers
from ckanext.digitraffic_core.model.frequency import Frequency
from ckanext.digitraffic_core.model.location import Location
from ckanext.digitraffic_core.model.mobility_theme import MOBILITY_THEME_TREE

ORGANIZATION_TYPE = "http://www.w3.org/2006/vcard/ns#Organization"
INDIVIDUAL_TYPE = "http://www.w3.org/2006/vcard/ns#Individual"
FINLAND = "http://publications.europa.eu/resource/authority/country/FIN"


def organization_contact(organization: dict, **fields: Any) -> dict:
    """
    Create a contact of `organization` through `organization_contact_create`, ignoring auth.
    """
    values = {"organization_id": organization["id"], "fn": "Asiakaspalvelu", "has_email": "info@example.com"}
    values.update(fields)
    return helpers.call_action("organization_contact_create", **values)


def links(*contacts: dict) -> list[dict]:
    """
    The `contact_point` value linking the given contacts.
    """
    return [{"organization_contact": contact["id"]} for contact in contacts]


def dataset_fields(organization: dict, contact_point: Optional[list[dict]], **kwargs: Any) -> dict:
    """
    The required fields of a dataset of `organization`, with the given contact points.
    """
    mobility_theme = str(
        [theme for theme, sub_themes in MOBILITY_THEME_TREE.items() if len(sub_themes) > 0][0]
    )
    fields = {
        "owner_org": organization["id"],
        "notes_translated": {"en": "English description", "fi": "Suomenkielinen kuvaus", "sv": "Svensk beskrivning"},
        "title_translated": {"en": "English title", "fi": "Suomenkielinen nimi", "sv": "Svensk titel"},
        "frequency": list(Frequency.get_iris())[0],
        "mobility_theme": mobility_theme,
        "spatial": [list(Location.get_iris())[0]],
    }
    if contact_point is not None:
        fields["contact_point"] = contact_point
    fields.update(kwargs)
    return fields


def linked_dataset(organization: dict, *contacts: dict, **kwargs: Any) -> dict:
    """
    A dataset of `organization` linking `contacts`; with none given, it links `contact_of(organization)`.
    """
    if not contacts:
        contacts = (contact_of(organization),)
    return factories.Dataset(**dataset_fields(organization, links(*contacts), **kwargs))


def contact_of(organization: dict) -> dict:
    """
    The organisation's first contact, created when it has none.
    """
    existing = helpers.call_action("organization_contact_list", organization_id=organization["id"])
    return existing[0] if existing else organization_contact(organization)


def store_contact_point(dataset_id: str, entries: list[dict]) -> None:
    """
    Write a dataset's `contact_point` extra as given, past validation, and commit.
    """
    package = model.Session.get(model.Package, dataset_id)
    package.extras = {**package.extras, "contact_point": json.dumps(entries)}
    model.Session.commit()


def inline_entry(**fields: Any) -> dict:
    """
    A hand-typed vCard contact point of a company, as the dataset form stored them before
    contact points became links, overridable per field.
    """
    entry = {"contact_point_type": ORGANIZATION_TYPE, "fn": "Asiakaspalvelu", "has_email": "info@example.com"}
    entry.update(fields)
    return {key: value for key, value in entry.items() if value is not None}


def stored_contact_point(dataset_id: str) -> list[dict]:
    """
    A dataset's stored contact-point entries as an editor's `package_show` returns them.
    """
    return helpers.call_action("package_show", id=dataset_id)["contact_point"]


def reindex(dataset_id: str) -> None:
    from ckan.lib.search import rebuild

    rebuild(dataset_id)
