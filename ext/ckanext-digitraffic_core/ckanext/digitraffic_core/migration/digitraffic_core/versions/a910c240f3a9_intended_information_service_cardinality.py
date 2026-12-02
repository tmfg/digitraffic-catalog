"""Intended information service: Migrate from single (0..1) to repeating (0..n)

mobilitydcatap:intendedInformationService has cardinality 0..n in
mobilityDCAT-AP v1.1.0. The CKAN field changes from a single select to a multi
select.

CKAN 2.12+ stores package extras in the JSONB `extras` column of the package
table. Multi select values are stored the same way as `transport_mode`:
as a JSON-encoded list in a string.

Storage format change:
  OLD: package.extras["intended_information_service"] = "https://w3id.org/.../location-search"
  NEW: package.extras["intended_information_service"] = '["https://w3id.org/.../location-search"]'

Solr search index is NOT rebuilt here (migrations run without the full CKAN
context). Local environments seeing the old format in the API can run:

  ckan search-index rebuild

Revision ID: a910c240f3a9
Revises: 398fab7a220e
Create Date: 2026-12-01 10:57:18.619957

"""
import logging

from alembic import op
from sqlalchemy import text
from sqlalchemy.exc import DatabaseError


# revision identifiers, used by Alembic.
revision = 'a910c240f3a9'
down_revision = '398fab7a220e'
branch_labels = None
depends_on = None

log = logging.getLogger(__name__)


def upgrade():
    """Wrap scalar intended_information_service values into a JSON-encoded list."""
    bind = op.get_bind()

    # Values that already start with '[' are lists and are left untouched.
    # An empty value means "not set" and is removed.
    migrate_query = text("""
        UPDATE package
        SET extras = CASE
            WHEN extras->>'intended_information_service' = ''
            THEN extras - 'intended_information_service'
            ELSE extras || jsonb_build_object(
                'intended_information_service',
                jsonb_build_array(extras->>'intended_information_service')::text
            )
        END
        WHERE extras->>'intended_information_service' IS NOT NULL
        AND extras->>'intended_information_service' NOT LIKE '[%';
    """)

    try:
        result = bind.execute(migrate_query)
        log.info(
            f"Intended information service migration complete: "
            f"updated {result.rowcount} packages"
        )
    except DatabaseError as e:
        log.error(f"Database error during migration: {e}")
        raise


def downgrade():
    """
    Reduce intended_information_service to its first value.

    Packages with several values lose all but the first, because the old
    schema supports only one.
    """
    bind = op.get_bind()

    unwrap_query = text("""
        UPDATE package
        SET extras = CASE
            WHEN jsonb_array_length((extras->>'intended_information_service')::jsonb) > 0
            THEN extras || jsonb_build_object(
                'intended_information_service',
                (extras->>'intended_information_service')::jsonb->>0
            )
            ELSE extras - 'intended_information_service'
        END
        WHERE extras->>'intended_information_service' LIKE '[%';
    """)

    try:
        result = bind.execute(unwrap_query)
        log.info(
            f"Intended information service downgrade complete: "
            f"reverted {result.rowcount} packages to a single value"
        )
    except DatabaseError as e:
        log.error(f"Database error during downgrade: {e}")
        raise
