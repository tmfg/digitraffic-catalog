"""Mobility theme: Migrate from single (1..1 and 0..1) to repeating (1..n and 0..n)

mobilitydcatap:mobilityTheme has cardinality 1..n in mobilityDCAT-AP 3.0.0. The
data content category (mobility_theme) and subcategory (mobility_theme_sub)
fields change from single selects to multi selects. Multi select values are
stored the same way as `transport_mode`: as a JSON-encoded list in a string.

Storage format change:
  OLD: package.extras["mobility_theme"] = "https://w3id.org/mobilitydcat-ap/mobility-theme/real-time-traffic-data"
  NEW: package.extras["mobility_theme"] = '["https://w3id.org/mobilitydcat-ap/mobility-theme/real-time-traffic-data"]'
  mobility_theme_sub changes the same way; an empty subcategory is removed.

Applicable legislation is not changed: a dataset keeps its one category and
subcategory, so the legislation worked out from them stays the same.

Solr search index is NOT rebuilt here (migrations run without the full CKAN
context). Local environments seeing the old format in the API can run:

  ckan search-index rebuild

Revision ID: f6dd21517de1
Revises: f54f9de5a9f3
Create Date: 2026-12-10 08:02:15.095302

"""
import importlib
import logging

from alembic import op
from sqlalchemy import text
from sqlalchemy.exc import DatabaseError


# revision identifiers, used by Alembic.
revision = 'f6dd21517de1'
down_revision = 'f54f9de5a9f3'
branch_labels = None
depends_on = None

log = logging.getLogger(__name__)

FIELDS = ("mobility_theme", "mobility_theme_sub")


def upgrade():
    wrap_themes_in_lists(op.get_bind())


def wrap_themes_in_lists(bind):
    """Wrap single category and subcategory values into JSON-encoded lists."""
    # Values that already start with '[' are lists and are left untouched.
    # An empty value means "not set" and is removed.
    try:
        for field in FIELDS:
            result = bind.execute(
                text("""
                    UPDATE package
                    SET extras = CASE
                        WHEN extras->>:field = ''
                        THEN extras - CAST(:field AS text)
                        ELSE extras || jsonb_build_object(
                            CAST(:field AS text),
                            jsonb_build_array(extras->>:field)::text
                        )
                    END
                    WHERE extras->>:field IS NOT NULL
                    AND extras->>:field NOT LIKE '[%'
                """),
                {"field": field},
            )
            log.info(
                f"Mobility theme migration complete for {field}: "
                f"updated {result.rowcount} packages"
            )
    except DatabaseError as e:
        log.error(f"Database error during migration: {e}")
        raise


def downgrade():
    keep_first_themes(op.get_bind())


def keep_first_themes(bind):
    """
    Reduce the categories and subcategories to one value each.

    The old schema allows one category and one subcategory of that category. The first
    category is kept. A subcategory is kept only when the dataset has a single category,
    because only then is it known to belong to the kept category. The applicable legislation
    is then worked out again from the kept themes, with the previous revision's rule.
    """
    try:
        # Subcategories first: the number of categories is needed before they are reduced
        subcategories = bind.execute(text("""
            UPDATE package
            SET extras = CASE
                WHEN extras->>'mobility_theme' NOT LIKE '[%'
                THEN extras - 'mobility_theme_sub'
                WHEN jsonb_array_length((extras->>'mobility_theme')::jsonb) = 1
                    AND jsonb_array_length((extras->>'mobility_theme_sub')::jsonb) > 0
                THEN extras || jsonb_build_object(
                    'mobility_theme_sub',
                    (extras->>'mobility_theme_sub')::jsonb->>0
                )
                ELSE extras - 'mobility_theme_sub'
            END
            WHERE extras->>'mobility_theme_sub' LIKE '[%'
        """))
        categories = bind.execute(text("""
            UPDATE package
            SET extras = CASE
                WHEN jsonb_array_length((extras->>'mobility_theme')::jsonb) > 0
                THEN extras || jsonb_build_object(
                    'mobility_theme',
                    (extras->>'mobility_theme')::jsonb->>0
                )
                ELSE extras - 'mobility_theme'
            END
            WHERE extras->>'mobility_theme' LIKE '[%'
        """))
        log.info(
            f"Mobility theme downgrade complete: reverted {categories.rowcount} "
            f"categories and {subcategories.rowcount} subcategories to a single value"
        )
    except DatabaseError as e:
        log.error(f"Database error during downgrade: {e}")
        raise

    importlib.import_module(
        "ckanext.digitraffic_core.migration.digitraffic_core.versions"
        ".f54f9de5a9f3_applicable_legislation_from_mobility_"
    ).fill_in_applicable_legislation(bind)
