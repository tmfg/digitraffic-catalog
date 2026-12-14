"""Migration f54f9de5a9f3 fills in the applicable legislation of existing datasets from their mobility theme."""

import importlib
import json

import pytest
from ckan import model
from ckan.tests import factories
from ckanext.digitraffic_core.tests.organization_contacts.contact_test_util import (
    linked_dataset,
)

migration = importlib.import_module(
    "ckanext.digitraffic_core.migration.digitraffic_core.versions.f54f9de5a9f3_applicable_legislation_from_mobility_"
)

MOBILITY_THEME = "https://w3id.org/mobilitydcat-ap/mobility-theme/"


def store_extras(dataset_id: str, **extras: str) -> None:
    package = model.Session.get(model.Package, dataset_id)
    package.extras = {**package.extras, **extras}
    model.Session.commit()


def stored_legislation(dataset_id: str):
    model.Session.expire_all()
    value = model.Package.get(dataset_id).extras.get("applicable_legislation")
    return None if value is None else json.loads(value)


@pytest.mark.usefixtures("clean_db", "clean_index", "with_plugins")
class TestApplicableLegislationMigration:
    def test_legislation_is_filled_in_from_the_subcategory_or_else_the_category(self):
        organization = factories.Organization()
        bike_parking = linked_dataset(organization)
        parking_without_subcategory = linked_dataset(organization)
        store_extras(
            bike_parking["id"],
            mobility_theme=MOBILITY_THEME + "parking-service-and-rest-area-information",
            mobility_theme_sub=MOBILITY_THEME + "bike-parking-locations",
            applicable_legislation="MMTIS",
        )
        store_extras(
            parking_without_subcategory["id"],
            mobility_theme=MOBILITY_THEME + "parking-service-and-rest-area-information",
            mobility_theme_sub="",
        )

        migration.fill_in_applicable_legislation(model.Session.connection())
        model.Session.commit()

        assert stored_legislation(bike_parking["id"]) == [
            "https://eur-lex.europa.eu/eli/reg_del/2024/490/oj"
        ]
        assert stored_legislation(parking_without_subcategory["id"]) == [
            "https://eur-lex.europa.eu/eli/reg_del/2013/885/oj",
            "https://eur-lex.europa.eu/eli/reg_del/2022/670/oj",
            "https://eur-lex.europa.eu/eli/reg_del/2024/490/oj",
        ]

    def test_old_value_is_removed_when_no_legislation_applies(self):
        organization = factories.Organization()
        dataset = linked_dataset(organization)
        store_extras(
            dataset["id"],
            mobility_theme=MOBILITY_THEME + "other",
            mobility_theme_sub="",
            applicable_legislation="MMTIS",
        )

        migration.fill_in_applicable_legislation(model.Session.connection())
        model.Session.commit()

        assert stored_legislation(dataset["id"]) is None
