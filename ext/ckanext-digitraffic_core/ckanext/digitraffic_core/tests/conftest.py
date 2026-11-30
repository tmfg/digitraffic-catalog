import os

import pytest
from ckan import model
from ckan.tests import helpers

import ckanext.digitraffic_core

_ALEMBIC_INI = os.path.join(
    os.path.dirname(ckanext.digitraffic_core.__file__), "migration", "digitraffic_core", "alembic.ini"
)


def _migrate_digitraffic_core() -> None:
    """
    Apply this plugin's migrations, as `ckan db upgrade -p digitraffic_core` does, without needing
    the plugin to be loaded yet.
    """
    original = model.repo._alembic_ini
    model.repo._alembic_ini = _ALEMBIC_INI
    try:
        model.repo.upgrade_db("head")
    finally:
        model.repo._alembic_ini = original


# ckan's clean_db fixture only resets the db before the tests. CKAN's reset rebuilds the core
# tables only, so this plugin's migrations (organization_contact, digitraffic_user_info) are applied
# again after it.
@pytest.fixture
def clean_db():
    helpers.reset_db()
    _migrate_digitraffic_core()
    yield
    helpers.reset_db()
