"""Quality description: Migrate from single (0..1) to repeating (0..n)

dqv:hasQualityAnnotation has cardinality 0..n in mobilityDCAT-AP v1.1.0. The
CKAN field quality_description changes from a single URL input to a repeating
input.

CKAN 2.12+ stores package extras in the JSONB `extras` column of the package
table. Repeating values are stored as a JSON-encoded list in a string.

Storage format change:
  OLD: package.extras["quality_description"] = "https://example.com/quality"
  NEW: package.extras["quality_description"] = '["https://example.com/quality"]'

Solr search index is NOT rebuilt here (migrations run without the full CKAN
context). Local environments seeing the old format in the API can run:

  ckan search-index rebuild

Revision ID: ce029de73fd5
Revises: 16f8f8d30f35
Create Date: 2026-12-03 11:13:02.259605

"""
import logging

from alembic import op
from sqlalchemy import text
from sqlalchemy.exc import DatabaseError


# revision identifiers, used by Alembic.
revision = 'ce029de73fd5'
down_revision = '16f8f8d30f35'
branch_labels = None
depends_on = None

log = logging.getLogger(__name__)


def upgrade():
    """Wrap scalar quality_description values into a JSON-encoded list."""
    bind = op.get_bind()

    # Values that already start with '[' are lists and are left untouched.
    # An empty value means "not set" and is removed.
    migrate_query = text("""
        UPDATE package
        SET extras = CASE
            WHEN extras->>'quality_description' = ''
            THEN extras - 'quality_description'
            ELSE extras || jsonb_build_object(
                'quality_description',
                jsonb_build_array(extras->>'quality_description')::text
            )
        END
        WHERE extras->>'quality_description' IS NOT NULL
        AND extras->>'quality_description' NOT LIKE '[%';
    """)

    try:
        result = bind.execute(migrate_query)
        log.info(
            f"Quality description migration complete: "
            f"updated {result.rowcount} packages"
        )
    except DatabaseError as e:
        log.error(f"Database error during migration: {e}")
        raise


def downgrade():
    """
    Reduce quality_description to its first value.

    Packages with several values lose all but the first, because the old
    schema supports only one.
    """
    bind = op.get_bind()

    unwrap_query = text("""
        UPDATE package
        SET extras = CASE
            WHEN jsonb_array_length((extras->>'quality_description')::jsonb) > 0
            THEN extras || jsonb_build_object(
                'quality_description',
                (extras->>'quality_description')::jsonb->>0
            )
            ELSE extras - 'quality_description'
        END
        WHERE extras->>'quality_description' LIKE '[%';
    """)

    try:
        result = bind.execute(unwrap_query)
        log.info(
            f"Quality description downgrade complete: "
            f"reverted {result.rowcount} packages to a single value"
        )
    except DatabaseError as e:
        log.error(f"Database error during downgrade: {e}")
        raise
