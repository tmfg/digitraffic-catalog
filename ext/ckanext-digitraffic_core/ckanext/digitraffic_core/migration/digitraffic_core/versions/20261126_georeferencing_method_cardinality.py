"""Georeferencing method: Migrate from single (0..1) to repeating (0..n)

mobilitydcatap:georeferencingMethod has cardinality 0..n in mobilityDCAT-AP
v1.1.0. The CKAN field changes from a single select to a multi select.

CKAN 2.12+ stores package extras in the JSONB `extras` column of the package
table. Multi select values are stored the same way as `transport_mode`:
as a JSON-encoded list in a string.

Storage format change:
  OLD: package.extras["georeferencing_method"] = "https://w3id.org/.../geocoordinates"
  NEW: package.extras["georeferencing_method"] = '["https://w3id.org/.../geocoordinates"]'

Solr search index is NOT rebuilt here (migrations run without the full CKAN
context). Local environments seeing the old format in the API can run:

  ckan search-index rebuild

Revision ID: 20261126_georef_method
Revises: 20261123_assessment
Create Date: 2026-11-26 14:00:00.000000

"""

import logging

from alembic import op
from sqlalchemy import text
from sqlalchemy.exc import DatabaseError

# revision identifiers, used by Alembic.
revision = "20261126_georef_method"
down_revision = "20261123_assessment"
branch_labels = None
depends_on = None

log = logging.getLogger(__name__)


def upgrade():
    """Wrap scalar georeferencing_method values into a JSON-encoded list."""
    bind = op.get_bind()

    # Values that already start with '[' are lists and are left untouched
    wrap_query = text("""
        UPDATE package
        SET extras = extras || jsonb_build_object(
            'georeferencing_method',
            jsonb_build_array(extras->>'georeferencing_method')::text
        )
        WHERE extras->>'georeferencing_method' IS NOT NULL
        AND extras->>'georeferencing_method' <> ''
        AND extras->>'georeferencing_method' NOT LIKE '[%';
    """)

    # An empty value means "not set"
    remove_empty_query = text("""
        UPDATE package
        SET extras = extras - 'georeferencing_method'
        WHERE extras->>'georeferencing_method' = '';
    """)

    try:
        bind.execute(remove_empty_query)
        result = bind.execute(wrap_query)
        log.info(
            f"Georeferencing method migration complete: "
            f"wrapped {result.rowcount} packages into a list"
        )
    except DatabaseError as e:
        log.error(f"Database error during migration: {e}")
        raise


def downgrade():
    """
    Reduce georeferencing_method to its first value.

    Packages with several values lose all but the first, because the old
    schema supports only one.
    """
    bind = op.get_bind()

    unwrap_query = text("""
        UPDATE package
        SET extras = CASE
            WHEN jsonb_array_length((extras->>'georeferencing_method')::jsonb) > 0
            THEN extras || jsonb_build_object(
                'georeferencing_method',
                (extras->>'georeferencing_method')::jsonb->>0
            )
            ELSE extras - 'georeferencing_method'
        END
        WHERE extras->>'georeferencing_method' LIKE '[%';
    """)

    try:
        result = bind.execute(unwrap_query)
        log.info(
            f"Georeferencing method downgrade complete: "
            f"reverted {result.rowcount} packages to a single value"
        )
    except DatabaseError as e:
        log.error(f"Database error during downgrade: {e}")
        raise
