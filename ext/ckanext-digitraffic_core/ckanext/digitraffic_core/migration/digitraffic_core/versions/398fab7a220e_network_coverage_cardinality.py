"""Network coverage: Migrate from single (0..1) to repeating (0..n)

mobilitydcatap:networkCoverage has cardinality 0..n in mobilityDCAT-AP
v1.1.0. The CKAN field changes from a single select to a multi select.

CKAN 2.12+ stores package extras in the JSONB `extras` column of the package
table. Multi select values are stored the same way as `transport_mode`:
as a JSON-encoded list in a string.

Storage format change:
  OLD: package.extras["network_coverage"] = "https://w3id.org/.../motorways"
  NEW: package.extras["network_coverage"] = '["https://w3id.org/.../motorways"]'

Solr search index is NOT rebuilt here (migrations run without the full CKAN
context). Local environments seeing the old format in the API can run:

  ckan search-index rebuild

Revision ID: 398fab7a220e
Revises: 20261126_georef_method
Create Date: 2026-11-30 12:43:09.499524

"""

import logging

from alembic import op
from sqlalchemy import text
from sqlalchemy.exc import DatabaseError

# revision identifiers, used by Alembic.
revision = '398fab7a220e'
down_revision = '20261126_georef_method'
branch_labels = None
depends_on = None

log = logging.getLogger(__name__)


def upgrade():
    """Wrap scalar network_coverage values into a JSON-encoded list."""
    bind = op.get_bind()

    # Values that already start with '[' are lists and are left untouched.
    # An empty value means "not set" and is removed.
    migrate_query = text("""
        UPDATE package
        SET extras = CASE
            WHEN extras->>'network_coverage' = ''
            THEN extras - 'network_coverage'
            ELSE extras || jsonb_build_object(
                'network_coverage',
                jsonb_build_array(extras->>'network_coverage')::text
            )
        END
        WHERE extras->>'network_coverage' IS NOT NULL
        AND extras->>'network_coverage' NOT LIKE '[%';
    """)

    try:
        result = bind.execute(migrate_query)
        log.info(
            f"Network coverage migration complete: "
            f"updated {result.rowcount} packages"
        )
    except DatabaseError as e:
        log.error(f"Database error during migration: {e}")
        raise


def downgrade():
    """
    Reduce network_coverage to its first value.

    Packages with several values lose all but the first, because the old
    schema supports only one.
    """
    bind = op.get_bind()

    unwrap_query = text("""
        UPDATE package
        SET extras = CASE
            WHEN jsonb_array_length((extras->>'network_coverage')::jsonb) > 0
            THEN extras || jsonb_build_object(
                'network_coverage',
                (extras->>'network_coverage')::jsonb->>0
            )
            ELSE extras - 'network_coverage'
        END
        WHERE extras->>'network_coverage' LIKE '[%';
    """)

    try:
        result = bind.execute(unwrap_query)
        log.info(
            f"Network coverage downgrade complete: "
            f"reverted {result.rowcount} packages to a single value"
        )
    except DatabaseError as e:
        log.error(f"Database error during downgrade: {e}")
        raise
