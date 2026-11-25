"""Organisation contacts

Creates the `organization_contact` table and moves every dataset's inline contact points into it,
leaving the datasets with links to the contacts (T25).

Revision ID: a0e6e1aa79ae
Revises: f1fe0e480f69
Create Date: 2026-11-25 06:26:23.853560

"""
import datetime
import json
import logging
from typing import Any, Optional

from alembic import op
import sqlalchemy as sa
from ckan.model.types import make_uuid
from ckanext.digitraffic_core.organization_contacts.contact_point_entries import (
    CONTACT_POINT_KEY,
    LINK_KEY,
    ContactPointEntries,
)
from ckanext.digitraffic_core.organization_contacts.exceptions import InvalidOrganizationContact
from ckanext.digitraffic_core.organization_contacts.organization_contact import OrganizationContact


# revision identifiers, used by Alembic.
revision = 'a0e6e1aa79ae'
down_revision = 'f1fe0e480f69'
branch_labels = None
depends_on = None


ORGANIZATION_CONTACT_TABLE = "organization_contact"
VCARD_INDIVIDUAL = "http://www.w3.org/2006/vcard/ns#Individual"

# A child of `alembic`: env.py's fileConfig(alembic.ini) disables every other existing logger.
log = logging.getLogger("alembic.digitraffic_core")

_CONTACTS = sa.table(
    ORGANIZATION_CONTACT_TABLE,
    sa.column("id"),
    sa.column("organization_id"),
    *(sa.column(name) for name in OrganizationContact.VALUE_FIELDS),
    sa.column("identity_key"),
    sa.column("created"),
    sa.column("modified"),
)


def upgrade():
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
    )
    link_contact_points(op.get_bind())


def downgrade():
    inline_contact_points(op.get_bind())
    op.drop_table(ORGANIZATION_CONTACT_TABLE)


def link_contact_points(connection: sa.engine.Connection) -> None:
    """
    Turn every dataset's inline contact points (vCard dicts, as LDK's form stored them before
    T25) into contacts of the dataset's organisation and replace the entries with links to them.

    Datasets in every state are moved, oldest first. Entries with the same identity in one
    organisation become one contact: the first one's values are kept and its empty optional
    fields are filled from the later ones; differing values are counted as conflicts. A named person (vCard Individual), an entry that is
    not a valid contact and an entry of a dataset without an organisation are deleted; a dataset
    left without entries loses the extra. The package rows are rewritten in place, so
    `metadata_modified` is kept; the search index still has the old entries until it is rebuilt.
    """
    organizations = set(connection.execute(sa.text("SELECT id FROM \"group\" WHERE is_organization")).scalars())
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
    for dataset_id, owner_org, stored in datasets:
        organization_id = owner_org if owner_org in organizations else None
        linked: list[tuple[str, str]] = []
        for entry in _stored_list(stored):
            contact = _organization_contact(entry, organization_id)
            if contact is None:
                deleted += 1
                continue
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
        "conflicting_duplicates=%s entries_deleted=%s",
        len(datasets),
        len(contacts),
        conflicts,
        deleted,
    )


def inline_contact_points(connection: sa.engine.Connection) -> None:
    """
    Replace every dataset's links with the linked contacts' values as inline vCard dicts again.
    The entries deleted on upgrade (named persons, invalid ones) do not come back.
    """
    vcards = {
        row["id"]: {
            key: value
            for key, value in OrganizationContact(
                row["id"], row["organization_id"], **{name: row[name] for name in OrganizationContact.VALUE_FIELDS}
            )
            .as_vcard()
            .items()
            if key != LINK_KEY
        }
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


def _organization_contact(entry: Any, organization_id: Optional[str]) -> Optional[OrganizationContact]:
    """
    The (not yet stored) organisation contact an inline entry becomes, or `None` when it must be
    deleted.
    """
    if organization_id is None or not isinstance(entry, dict) or entry.get("contact_point_type") == VCARD_INDIVIDUAL:
        return None
    values = {name: entry.get(key) for name, key in OrganizationContact.VCARD_KEYS.items()}
    try:
        return OrganizationContact(None, organization_id, **values)
    except InvalidOrganizationContact:
        return None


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
