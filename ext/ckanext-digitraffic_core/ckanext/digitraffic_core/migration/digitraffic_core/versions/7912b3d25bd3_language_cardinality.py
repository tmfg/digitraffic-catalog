"""Language: Migrate from single (0..1) to repeating (0..n)

dct:language has cardinality 0..n in mobilityDCAT-AP v1.1.0. The CKAN field
changes from a single select to a multi select.

CKAN 2.12+ stores package extras in the JSONB `extras` column of the package
table. Multi select values are stored the same way as `transport_mode`:
as a JSON-encoded list in a string.

Storage format change:
  OLD: package.extras["language"] = "http://publications.europa.eu/resource/authority/language/FIN"
  NEW: package.extras["language"] = '["http://publications.europa.eu/resource/authority/language/FIN"]'

Solr search index is NOT rebuilt here (migrations run without the full CKAN
context). Local environments seeing the old format in the API can run:

  ckan search-index rebuild

Revision ID: 7912b3d25bd3
Revises: a910c240f3a9
Create Date: 2026-12-01 12:04:02.838600

"""
import logging

from alembic import op
from sqlalchemy import text
from sqlalchemy.exc import DatabaseError


# revision identifiers, used by Alembic.
revision = '7912b3d25bd3'
down_revision = 'a910c240f3a9'
branch_labels = None
depends_on = None

log = logging.getLogger(__name__)


def upgrade():
    """Wrap scalar language values into a JSON-encoded list."""
    bind = op.get_bind()

    # Values that already start with '[' are lists and are left untouched.
    # An empty value means "not set" and is removed.
    migrate_query = text("""
        UPDATE package
        SET extras = CASE
            WHEN extras->>'language' = ''
            THEN extras - 'language'
            ELSE extras || jsonb_build_object(
                'language',
                jsonb_build_array(extras->>'language')::text
            )
        END
        WHERE extras->>'language' IS NOT NULL
        AND extras->>'language' NOT LIKE '[%';
    """)

    try:
        result = bind.execute(migrate_query)
        log.info(
            f"Language migration complete: "
            f"updated {result.rowcount} packages"
        )
    except DatabaseError as e:
        log.error(f"Database error during migration: {e}")
        raise


def downgrade():
    """
    Reduce language to its first value.

    Packages with several values lose all but the first, because the old
    schema supports only one.
    """
    bind = op.get_bind()

    unwrap_query = text("""
        UPDATE package
        SET extras = CASE
            WHEN jsonb_array_length((extras->>'language')::jsonb) > 0
            THEN extras || jsonb_build_object(
                'language',
                (extras->>'language')::jsonb->>0
            )
            ELSE extras - 'language'
        END
        WHERE extras->>'language' LIKE '[%';
    """)

    try:
        result = bind.execute(unwrap_query)
        log.info(
            f"Language downgrade complete: "
            f"reverted {result.rowcount} packages to a single value"
        )
    except DatabaseError as e:
        log.error(f"Database error during downgrade: {e}")
        raise
