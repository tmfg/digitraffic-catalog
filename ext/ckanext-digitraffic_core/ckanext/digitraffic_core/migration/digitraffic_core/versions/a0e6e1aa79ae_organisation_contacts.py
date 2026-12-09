"""Organisation contacts

Creates the `organization_contact` table (and its enum type `organization_contact_kind`) and moves
every dataset's inline contact points into it, leaving the datasets with links to the contacts.

A contact's URL is stored as a valid URI: whitespace and other characters a URI cannot contain are
percent-encoded, and a URL that is still invalid afterwards is dropped from the contact (which is
kept), instead of deleting the whole contact.

Revision ID: a0e6e1aa79ae
Revises: 20261126_georef_method
Create Date: 2026-11-25 06:26:23.853560

"""
import datetime
import json
import logging
import re
from typing import Any, Optional

from alembic import op
import sqlalchemy as sa
from ckan.model.types import make_uuid
from sqlalchemy.dialects import postgresql
from ckanext.digitraffic_core.organization_contacts.contact_point_entries import (
    CONTACT_POINT_KEY,
    LINK_KEY,
    ContactPointEntries,
)
from ckanext.digitraffic_core.organization_contacts.contact_kind import ContactKind
from ckanext.digitraffic_core.organization_contacts.exceptions import InvalidOrganizationContact
from ckanext.digitraffic_core.organization_contacts.formats import is_web_url
from ckanext.digitraffic_core.organization_contacts.organization_contact import OrganizationContact


revision = 'a0e6e1aa79ae'
down_revision = '20261126_georef_method'
branch_labels = None
depends_on = None


ORGANIZATION_CONTACT_TABLE = "organization_contact"
KIND = postgresql.ENUM("organization", "individual", name="organization_contact_kind", create_type=False)
ORGANIZATION_NAME_KEY = "organization_name"
AFFILIATION_KEY = OrganizationContact.VCARD_KEYS["affiliation_id"]

log = logging.getLogger("alembic.digitraffic_core")

# Kept here, not imported, so that the migration keeps repairing what it was written for.
_UNSAFE_URL_CHARACTERS = re.compile(r'[\s\x00-\x1f\x7f<>"{}|\\^`]')

_CONTACTS = sa.table(
    ORGANIZATION_CONTACT_TABLE,
    sa.column("id"),
    sa.column("organization_id"),
    sa.column("kind", KIND),
    *(sa.column(name) for name in OrganizationContact.VALUE_FIELDS),
    sa.column("identity_key"),
    sa.column("created"),
    sa.column("modified"),
)


def upgrade():
    KIND.create(op.get_bind(), checkfirst=True)
    op.create_table(
        ORGANIZATION_CONTACT_TABLE,
        sa.Column("id", sa.UnicodeText, primary_key=True),
        sa.Column(
            "organization_id",
            sa.UnicodeText,
            sa.ForeignKey("group.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        ),
        sa.Column("kind", KIND, nullable=False, server_default="organization"),
        sa.Column("name", sa.UnicodeText, nullable=False),
        sa.Column("email", sa.UnicodeText, nullable=False),
        sa.Column("telephone", sa.UnicodeText),
        sa.Column("url", sa.UnicodeText),
        sa.Column("street_address", sa.UnicodeText),
        sa.Column("locality", sa.UnicodeText),
        sa.Column("postal_code", sa.UnicodeText),
        sa.Column("region", sa.UnicodeText),
        sa.Column("country", sa.UnicodeText),
        sa.Column(
            "affiliation_id",
            sa.UnicodeText,
            sa.ForeignKey("group.id", ondelete="SET NULL"),
            nullable=True,
            comment="A person's organisation (e.g. a consultancy); a company contact has none",
        ),
        sa.Column(
            "identity_key",
            sa.UnicodeText,
            nullable=False,
            comment="Normalised name and e-mail; the same contact twice in one organisation is refused",
        ),
        sa.Column("created", sa.DateTime, nullable=False),
        sa.Column("modified", sa.DateTime, nullable=False),
        sa.UniqueConstraint(
            "organization_id",
            "identity_key",
            name="organization_contact_organization_id_identity_key_key",
        ),
        sa.CheckConstraint(
            "kind = 'individual' OR affiliation_id IS NULL",
            name="organization_contact_affiliation_only_for_individual",
        ),
    )
    link_contact_points(op.get_bind())


def downgrade():
    inline_contact_points(op.get_bind())
    op.drop_table(ORGANIZATION_CONTACT_TABLE)
    KIND.drop(op.get_bind(), checkfirst=True)


def link_contact_points(connection: sa.engine.Connection) -> None:
    """
    Turn every dataset's inline contact points (vCard dicts typed in the dataset form) into
    contacts of the dataset's organisation and replace the entries with links to them.
    """
    organizations = set(connection.execute(sa.text("SELECT id FROM \"group\" WHERE is_organization")).scalars())
    affiliations = _organizations_by_title(connection)
    datasets = connection.execute(
        sa.text(
            "SELECT id, owner_org, extras ->> :key FROM package"
            " WHERE extras ->> :key IS NOT NULL ORDER BY metadata_created, id"
        ),
        {"key": CONTACT_POINT_KEY},
    ).all()
    contacts: dict[tuple[str, str], OrganizationContact] = {}
    links: dict[str, list[tuple[str, str]]] = {}
    deleted = 0
    conflicts = 0
    unmatched = 0
    for dataset_id, owner_org, stored in datasets:
        organization_id = owner_org if owner_org in organizations else None
        linked: list[tuple[str, str]] = []
        for entry in _stored_list(stored):
            contact = _organization_contact(entry, organization_id, affiliations)
            if contact is None:
                deleted += 1
                continue
            if contact.kind is ContactKind.INDIVIDUAL and contact.affiliation_id is None and _text(entry.get(ORGANIZATION_NAME_KEY)):
                unmatched += 1
            key = (contact.organization_id, str(contact.identity()))
            if key in contacts:
                conflicts += bool(contacts[key].conflicting_fields(contact))
                contacts[key] = contacts[key].filled_from(contact)
            else:
                contacts[key] = contact
            if key not in linked:
                linked.append(key)
        links[dataset_id] = linked

    now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    ids = {key: make_uuid() for key in contacts}
    if contacts:
        connection.execute(
            _CONTACTS.insert(),
            [
                {
                    "id": ids[key],
                    "organization_id": contact.organization_id,
                    "kind": contact.kind.value,
                    **{name: getattr(contact, name) for name in OrganizationContact.VALUE_FIELDS},
                    "identity_key": key[1],
                    "created": now,
                    "modified": now,
                }
                for key, contact in contacts.items()
            ],
        )
    for dataset_id, linked in links.items():
        _write_contact_point(connection, dataset_id, ContactPointEntries(tuple(ids[key] for key in linked)).as_list())
    log.info(
        "Dataset contact points moved to organisation contacts: datasets=%s contacts_created=%s "
        "conflicting_duplicates=%s entries_deleted=%s affiliations_unmatched=%s",
        len(datasets),
        len(contacts),
        conflicts,
        deleted,
        unmatched,
    )


def inline_contact_points(connection: sa.engine.Connection) -> None:
    """
    Replace every dataset's links with the linked contacts' values as inline vCard dicts again, a
    person's affiliation as the organisation's title. The entries deleted on upgrade (invalid
    ones) do not come back.
    """
    titles = dict(connection.execute(sa.text("SELECT id, title FROM \"group\" WHERE is_organization")).all())
    vcards = {
        row["id"]: _inline_vcard(
            OrganizationContact(
                row["id"],
                row["organization_id"],
                **{name: row[name] for name in OrganizationContact.VALUE_FIELDS},
                kind=ContactKind(row["kind"]),
            ),
            titles,
        )
        for row in connection.execute(sa.select(_CONTACTS)).mappings()
    }
    datasets = connection.execute(
        sa.text("SELECT id, extras ->> :key FROM package WHERE extras ->> :key IS NOT NULL"),
        {"key": CONTACT_POINT_KEY},
    ).all()
    for dataset_id, stored in datasets:
        entries = ContactPointEntries.from_json(stored)
        _write_contact_point(
            connection, dataset_id, [vcards[contact_id] for contact_id in entries.contact_ids if contact_id in vcards]
        )


def _stored_list(stored: Optional[str]) -> list[Any]:
    try:
        entries = json.loads(stored or "[]")
    except ValueError:
        return []
    return entries if isinstance(entries, list) else []


def _text(value: Any) -> str:
    return " ".join(value.split()).casefold() if isinstance(value, str) else ""


def _organizations_by_title(connection: sa.engine.Connection) -> dict[str, list[str]]:
    """
    The ids of the active organisations by normalised title (whitespace collapsed, case-folded).
    """
    by_title: dict[str, list[str]] = {}
    rows = connection.execute(sa.text("SELECT id, title FROM \"group\" WHERE is_organization AND state = 'active'"))
    for organization_id, title in rows:
        if _text(title):
            by_title.setdefault(_text(title), []).append(organization_id)
    return by_title


def _organization_contact(
    entry: Any, organization_id: Optional[str], affiliations: dict[str, list[str]]
) -> Optional[OrganizationContact]:
    """
    The (not yet stored) organisation contact an inline entry becomes, or `None` when it must be
    deleted.
    """
    if organization_id is None or not isinstance(entry, dict):
        return None
    values = {name: entry.get(key) for name, key in OrganizationContact.VCARD_KEYS.items() if key != AFFILIATION_KEY}
    values["url"] = _repaired_url(values["url"])
    matching = affiliations.get(_text(entry.get(ORGANIZATION_NAME_KEY)), [])
    try:
        return OrganizationContact(
            None,
            organization_id,
            **values,
            affiliation_id=matching[0] if len(matching) == 1 else None,
            kind=ContactKind.of_vcard_type(entry.get("contact_point_type")),
        )
    except InvalidOrganizationContact:
        return None


def _repaired_url(value: Any) -> Optional[str]:
    """
    The URL percent-encoded where it has characters a URI cannot contain, or `None` when it is
    blank or still not a valid web URL.
    """
    url = str(value).strip() if value is not None else ""
    if is_web_url(url):
        return url
    url = _UNSAFE_URL_CHARACTERS.sub(lambda match: "".join(f"%{byte:02X}" for byte in match.group().encode()), url)
    return url if is_web_url(url) else None


def _inline_vcard(contact: OrganizationContact, titles: dict[str, str]) -> dict[str, Any]:
    vcard = contact.as_vcard(titles.get(contact.affiliation_id or ""))
    title = vcard.pop("affiliation_title", None)
    vcard = {key: value for key, value in vcard.items() if key not in (LINK_KEY, AFFILIATION_KEY)}
    return vcard | ({ORGANIZATION_NAME_KEY: title} if title else {})


def _write_contact_point(connection: sa.engine.Connection, dataset_id: str, entries: list[dict[str, Any]]) -> None:
    if entries:
        connection.execute(
            sa.text("UPDATE package SET extras = extras || jsonb_build_object(:key, :value) WHERE id = :id"),
            {"key": CONTACT_POINT_KEY, "value": json.dumps(entries), "id": dataset_id},
        )
    else:
        connection.execute(
            sa.text("UPDATE package SET extras = extras - :key WHERE id = :id"),
            {"key": CONTACT_POINT_KEY, "id": dataset_id},
        )
