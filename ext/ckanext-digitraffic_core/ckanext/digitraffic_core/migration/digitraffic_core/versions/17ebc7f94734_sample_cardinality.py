"""Sample: Migrate from single (0..1) to repeating (0..n)

adms:sample of dcat:Distribution has cardinality 0..n. The CKAN resource field
`sample` changes from a single URL input to a repeating input.

Resource extras are stored as JSON in the text column `extras` of the
resource table. Repeating values are stored as a JSON-encoded list in a string.

Storage format change:
  OLD: resource.extras["sample"] = "https://example.com/sample.csv"
  NEW: resource.extras["sample"] = '["https://example.com/sample.csv"]'

Solr search index is NOT rebuilt here (migrations run without the full CKAN
context). Local environments seeing the old format in the API can run:

  ckan search-index rebuild

Revision ID: 17ebc7f94734
Revises: ce029de73fd5
Create Date: 2026-12-03 12:40:55.767390

"""
import logging

from alembic import op
from sqlalchemy import text
from sqlalchemy.exc import DatabaseError


# revision identifiers, used by Alembic.
revision = '17ebc7f94734'
down_revision = 'ce029de73fd5'
branch_labels = None
depends_on = None

log = logging.getLogger(__name__)


def upgrade():
    """Wrap scalar sample values into a JSON-encoded list."""
    bind = op.get_bind()

    # Values that already start with '[' are lists and are left untouched.
    # An empty value means "not set" and is removed.
    # The CASE guards the jsonb cast against rows without JSON extras.
    migrate_query = text("""
        UPDATE resource
        SET extras = (
            CASE
                WHEN extras::jsonb->>'sample' = ''
                THEN extras::jsonb - 'sample'
                ELSE extras::jsonb || jsonb_build_object(
                    'sample',
                    jsonb_build_array(extras::jsonb->>'sample')::text
                )
            END
        )::text
        WHERE CASE
            WHEN extras LIKE '{%'
            THEN extras::jsonb->>'sample' NOT LIKE '[%'
            ELSE false
        END;
    """)

    try:
        result = bind.execute(migrate_query)
        log.info(
            f"Sample migration complete: "
            f"updated {result.rowcount} resources"
        )
    except DatabaseError as e:
        log.error(f"Database error during migration: {e}")
        raise


def downgrade():
    """
    Reduce sample to its first value.

    Resources with several values lose all but the first, because the old
    schema supports only one.
    """
    bind = op.get_bind()

    unwrap_query = text("""
        UPDATE resource
        SET extras = (
            CASE
                WHEN jsonb_array_length((extras::jsonb->>'sample')::jsonb) > 0
                THEN extras::jsonb || jsonb_build_object(
                    'sample',
                    (extras::jsonb->>'sample')::jsonb->>0
                )
                ELSE extras::jsonb - 'sample'
            END
        )::text
        WHERE CASE
            WHEN extras LIKE '{%'
            THEN extras::jsonb->>'sample' LIKE '[%'
            ELSE false
        END;
    """)

    try:
        result = bind.execute(unwrap_query)
        log.info(
            f"Sample downgrade complete: "
            f"reverted {result.rowcount} resources to a single value"
        )
    except DatabaseError as e:
        log.error(f"Database error during downgrade: {e}")
        raise
