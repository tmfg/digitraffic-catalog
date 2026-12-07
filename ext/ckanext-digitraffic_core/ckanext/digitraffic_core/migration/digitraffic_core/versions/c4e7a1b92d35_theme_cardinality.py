"""Theme: Migrate from single (0..1) to repeating (0..n)

dcat:theme has cardinality 0..n in mobilityDCAT-AP v1.1.0. The CKAN field
changes from a single select to a multi select.

CKAN 2.12+ stores package extras in the JSONB `extras` column of the package
table. Repeating values are stored the same way as `transport_mode`:
as a JSON-encoded list in a string.

Storage format change:
  OLD: package.extras["theme"] = "http://publications.europa.eu/resource/authority/data-theme/TRAN"
  NEW: package.extras["theme"] = '["http://publications.europa.eu/resource/authority/data-theme/TRAN"]'

Solr search index is NOT rebuilt here (migrations run without the full CKAN
context). Local environments seeing the old format in the API can run:

  ckan search-index rebuild

Revision ID: c4e7a1b92d35
Revises: 038866ee315f
Create Date: 2026-12-02 14:50:00.000000

"""
import logging

from alembic import op
from sqlalchemy import text
from sqlalchemy.exc import DatabaseError


# revision identifiers, used by Alembic.
revision = 'c4e7a1b92d35'
down_revision = '038866ee315f'
branch_labels = None
depends_on = None

log = logging.getLogger(__name__)


def upgrade():
    """Wrap scalar theme values into a JSON-encoded list."""
    bind = op.get_bind()

    # Values that already start with '[' are lists and are left untouched.
    # An empty value means "not set" and is removed.
    migrate_query = text("""
        UPDATE package
        SET extras = CASE
            WHEN extras->>'theme' = ''
            THEN extras - 'theme'
            ELSE extras || jsonb_build_object(
                'theme',
                jsonb_build_array(extras->>'theme')::text
            )
        END
        WHERE extras->>'theme' IS NOT NULL
        AND extras->>'theme' NOT LIKE '[%';
    """)

    try:
        result = bind.execute(migrate_query)
        log.info(
            f"Theme migration complete: "
            f"updated {result.rowcount} packages"
        )
    except DatabaseError as e:
        log.error(f"Database error during migration: {e}")
        raise


def downgrade():
    """
    Reduce theme to its first value.

    Packages with several values lose all but the first, because the old
    schema supports only one.
    """
    bind = op.get_bind()

    unwrap_query = text("""
        UPDATE package
        SET extras = CASE
            WHEN jsonb_array_length((extras->>'theme')::jsonb) > 0
            THEN extras || jsonb_build_object(
                'theme',
                (extras->>'theme')::jsonb->>0
            )
            ELSE extras - 'theme'
        END
        WHERE extras->>'theme' LIKE '[%';
    """)

    try:
        result = bind.execute(unwrap_query)
        log.info(
            f"Theme downgrade complete: "
            f"reverted {result.rowcount} packages to a single value"
        )
    except DatabaseError as e:
        log.error(f"Database error during downgrade: {e}")
        raise
