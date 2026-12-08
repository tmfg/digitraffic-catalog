"""Applicable legislation: fill in from the mobility theme

dcatap:applicableLegislation of a dataset is now worked out on save from its
data content category (mobility_theme) and subcategory (mobility_theme_sub):
the regulations that the mobility theme vocabulary links to the subcategory
when one is chosen, otherwise those of the category. This migration fills in
existing datasets the same way.

The regulations of each theme are read from the schema shipped with this code,
because the CKAN app, and so ckanext-scheming, is not loaded in migrations.

Storage format change:
  OLD: package.extras["applicable_legislation"] = "MMTIS" (free text, mostly not set)
  NEW: package.extras["applicable_legislation"] = '["https://eur-lex.europa.eu/eli/reg_del/2024/490/oj"]'
       or no key when no legislation applies

Solr search index is NOT rebuilt here (migrations run without the full CKAN
context). Local environments seeing the old format in the API can run:

  ckan search-index rebuild

Revision ID: f54f9de5a9f3
Revises: 038866ee315f
Create Date: 2026-12-07 12:52:59.642278

"""
import json
import logging
import os

import yaml
from alembic import op
from sqlalchemy import text
from sqlalchemy.exc import DatabaseError


# revision identifiers, used by Alembic.
revision = 'f54f9de5a9f3'
down_revision = '038866ee315f'
branch_labels = None
depends_on = None

log = logging.getLogger(__name__)

SCHEMA_PATH = os.path.join(
    os.path.dirname(__file__), "..", "..", "..", "schemas", "mobility_dcat.yaml"
)


def _legislation_by_theme() -> dict[str, list[str]]:
    with open(SCHEMA_PATH, "r") as file:
        schema = yaml.safe_load(file)
    return {
        choice["value"]: choice["applicable_legislation"]
        for field in schema["dataset_fields"]
        if field["field_name"] in ("mobility_theme", "mobility_theme_sub")
        for choice in field.get("choices", [])
        if choice.get("applicable_legislation")
    }


def upgrade():
    fill_in_applicable_legislation(op.get_bind())


def fill_in_applicable_legislation(bind):
    legislation_by_theme = _legislation_by_theme()

    datasets = bind.execute(text("""
        SELECT id, extras->>'mobility_theme', extras->>'mobility_theme_sub'
        FROM package
        WHERE type = 'dataset'
    """)).fetchall()

    with_legislation = []
    without_legislation = []
    for dataset_id, mobility_theme, mobility_theme_sub in datasets:
        legislation = legislation_by_theme.get(
            mobility_theme_sub if mobility_theme_sub else mobility_theme, []
        )
        if legislation:
            with_legislation.append(
                {"id": dataset_id, "legislation": json.dumps(legislation)}
            )
        else:
            without_legislation.append({"id": dataset_id})

    try:
        if with_legislation:
            bind.execute(
                text("""
                    UPDATE package
                    SET extras = COALESCE(extras, '{}'::jsonb) || jsonb_build_object(
                        'applicable_legislation', CAST(:legislation AS text)
                    )
                    WHERE id = :id
                """),
                with_legislation,
            )
        if without_legislation:
            bind.execute(
                text("""
                    UPDATE package
                    SET extras = extras - 'applicable_legislation'
                    WHERE id = :id
                """),
                without_legislation,
            )
        log.info(
            f"Applicable legislation migration complete: "
            f"{len(with_legislation)} datasets with legislation, "
            f"{len(without_legislation)} without"
        )
    except DatabaseError as e:
        log.error(f"Database error during migration: {e}")
        raise


def downgrade():
    """
    Remove the worked-out legislation.

    The old free-text values cannot be restored; they were not written by the
    catalog itself.
    """
    bind = op.get_bind()

    try:
        result = bind.execute(text("""
            UPDATE package
            SET extras = extras - 'applicable_legislation'
            WHERE extras->>'applicable_legislation' IS NOT NULL
        """))
        log.info(
            f"Applicable legislation downgrade complete: "
            f"removed from {result.rowcount} packages"
        )
    except DatabaseError as e:
        log.error(f"Database error during downgrade: {e}")
        raise
