"""Rights type: Migrate from single (1) to repeating (1..n)

dct:type of dct:RightsStatement (the distribution's conditions for access and
usage) has cardinality 1..n. The CKAN resource field `rights_type` changes from
a single select to a multi select.

Resource extras are stored as JSON in the text column `extras` of the
resource table. Repeating values are stored the same way as for datasets:
as a JSON-encoded list in a string.

Storage format change:
  OLD: resource.extras["rights_type"] = "https://w3id.org/mobilitydcat-ap/conditions-for-access-and-usage/free-of-charge"
  NEW: resource.extras["rights_type"] = '["https://w3id.org/mobilitydcat-ap/conditions-for-access-and-usage/free-of-charge"]'

Solr search index is NOT rebuilt here (migrations run without the full CKAN
context). Local environments seeing the old format in the API can run:

  ckan search-index rebuild

Revision ID: 16f8f8d30f35
Revises: c4e7a1b92d35
Create Date: 2026-12-03 11:55:00.000000

"""
import logging

from alembic import op
from sqlalchemy import text
from sqlalchemy.exc import DatabaseError


# revision identifiers, used by Alembic.
revision = '16f8f8d30f35'
down_revision = 'c4e7a1b92d35'
branch_labels = None
depends_on = None

log = logging.getLogger(__name__)


def upgrade():
    """Wrap scalar rights_type values into a JSON-encoded list."""
    bind = op.get_bind()

    # Values that already start with '[' are lists and are left untouched.
    # An empty value means "not set" and is removed.
    # The CASE guards the jsonb cast against rows without JSON extras.
    migrate_query = text("""
        UPDATE resource
        SET extras = (
            CASE
                WHEN extras::jsonb->>'rights_type' = ''
                THEN extras::jsonb - 'rights_type'
                ELSE extras::jsonb || jsonb_build_object(
                    'rights_type',
                    jsonb_build_array(extras::jsonb->>'rights_type')::text
                )
            END
        )::text
        WHERE CASE
            WHEN extras LIKE '{%'
            THEN extras::jsonb->>'rights_type' NOT LIKE '[%'
            ELSE false
        END;
    """)

    try:
        result = bind.execute(migrate_query)
        log.info(
            f"Rights type migration complete: "
            f"updated {result.rowcount} resources"
        )
    except DatabaseError as e:
        log.error(f"Database error during migration: {e}")
        raise


def downgrade():
    """
    Reduce rights_type to its first value.

    Resources with several values lose all but the first, because the old
    schema supports only one.
    """
    bind = op.get_bind()

    unwrap_query = text("""
        UPDATE resource
        SET extras = (
            CASE
                WHEN jsonb_array_length((extras::jsonb->>'rights_type')::jsonb) > 0
                THEN extras::jsonb || jsonb_build_object(
                    'rights_type',
                    (extras::jsonb->>'rights_type')::jsonb->>0
                )
                ELSE extras::jsonb - 'rights_type'
            END
        )::text
        WHERE CASE
            WHEN extras LIKE '{%'
            THEN extras::jsonb->>'rights_type' LIKE '[%'
            ELSE false
        END;
    """)

    try:
        result = bind.execute(unwrap_query)
        log.info(
            f"Rights type downgrade complete: "
            f"reverted {result.rowcount} resources to a single value"
        )
    except DatabaseError as e:
        log.error(f"Database error during downgrade: {e}")
        raise
