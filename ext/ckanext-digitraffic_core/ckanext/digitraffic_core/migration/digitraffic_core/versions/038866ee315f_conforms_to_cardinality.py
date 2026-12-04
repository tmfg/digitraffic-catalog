"""Conforms to: Migrate from single (0..1) to repeating (0..n)

dct:conformsTo (spatial reference system) has cardinality 0..n in
mobilityDCAT-AP v1.1.0. The CKAN field changes from a single input to a
repeating input.

CKAN 2.12+ stores package extras in the JSONB `extras` column of the package
table. Repeating values are stored the same way as `transport_mode`:
as a JSON-encoded list in a string.

Storage format change:
  OLD: package.extras["conforms_to"] = "https://www.opengis.net/def/crs/EPSG/0/4326"
  NEW: package.extras["conforms_to"] = '["https://www.opengis.net/def/crs/EPSG/0/4326"]'

Solr search index is NOT rebuilt here (migrations run without the full CKAN
context). Local environments seeing the old format in the API can run:

  ckan search-index rebuild

Revision ID: 038866ee315f
Revises: 7912b3d25bd3
Create Date: 2026-12-01 13:16:18.379683

"""
import logging

from alembic import op
from sqlalchemy import text
from sqlalchemy.exc import DatabaseError


# revision identifiers, used by Alembic.
revision = '038866ee315f'
down_revision = '7912b3d25bd3'
branch_labels = None
depends_on = None

log = logging.getLogger(__name__)


def upgrade():
    """Wrap scalar conforms_to values into a JSON-encoded list."""
    bind = op.get_bind()

    # Values that already start with '[' are lists and are left untouched.
    # An empty value means "not set" and is removed.
    migrate_query = text("""
        UPDATE package
        SET extras = CASE
            WHEN extras->>'conforms_to' = ''
            THEN extras - 'conforms_to'
            ELSE extras || jsonb_build_object(
                'conforms_to',
                jsonb_build_array(extras->>'conforms_to')::text
            )
        END
        WHERE extras->>'conforms_to' IS NOT NULL
        AND extras->>'conforms_to' NOT LIKE '[%';
    """)

    try:
        result = bind.execute(migrate_query)
        log.info(
            f"Conforms to migration complete: "
            f"updated {result.rowcount} packages"
        )
    except DatabaseError as e:
        log.error(f"Database error during migration: {e}")
        raise


def downgrade():
    """
    Reduce conforms_to to its first value.

    Packages with several values lose all but the first, because the old
    schema supports only one.
    """
    bind = op.get_bind()

    unwrap_query = text("""
        UPDATE package
        SET extras = CASE
            WHEN jsonb_array_length((extras->>'conforms_to')::jsonb) > 0
            THEN extras || jsonb_build_object(
                'conforms_to',
                (extras->>'conforms_to')::jsonb->>0
            )
            ELSE extras - 'conforms_to'
        END
        WHERE extras->>'conforms_to' LIKE '[%';
    """)

    try:
        result = bind.execute(unwrap_query)
        log.info(
            f"Conforms to downgrade complete: "
            f"reverted {result.rowcount} packages to a single value"
        )
    except DatabaseError as e:
        log.error(f"Database error during downgrade: {e}")
        raise
