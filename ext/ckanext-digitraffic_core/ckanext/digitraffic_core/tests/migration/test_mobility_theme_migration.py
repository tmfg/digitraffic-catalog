"""Migration f6dd21517de1 changes the mobility theme fields from single values to lists."""

import importlib
import json

import pytest
from ckan import model
from ckan.tests import factories
from ckanext.digitraffic_core.tests.organization_contacts.contact_test_util import (
    linked_dataset,
)

migration = importlib.import_module(
    "ckanext.digitraffic_core.migration.digitraffic_core.versions.f6dd21517de1_mobility_theme_cardinality"
)

MOBILITY_THEME = "https://w3id.org/mobilitydcat-ap/mobility-theme/"
PARKING = MOBILITY_THEME + "parking-service-and-rest-area-information"
REAL_TIME_TRAFFIC_DATA = MOBILITY_THEME + "real-time-traffic-data"
BIKE_PARKING = MOBILITY_THEME + "bike-parking-locations"
CAR_PARKING = MOBILITY_THEME + "car-parking-availability"
TRUCK_PARKING = MOBILITY_THEME + "truck-parking-availability"
TRUCK_PARKING_INFORMATION = "https://eur-lex.europa.eu/eli/reg_del/2013/885/oj"
REAL_TIME_TRAFFIC_INFORMATION = "https://eur-lex.europa.eu/eli/reg_del/2022/670/oj"
MULTIMODAL_TRAVEL_INFORMATION = "https://eur-lex.europa.eu/eli/reg_del/2024/490/oj"


def store_extras(dataset_id: str, **extras: str) -> None:
    package = model.Session.get(model.Package, dataset_id)
    package.extras = {**package.extras, **extras}
    model.Session.commit()


def stored(dataset_id: str, key: str):
    model.Session.expire_all()
    return model.Package.get(dataset_id).extras.get(key)


def run(step) -> None:
    step(model.Session.connection())
    model.Session.commit()


@pytest.mark.usefixtures("clean_db", "clean_index", "with_plugins")
class TestMobilityThemeMigration:
    def test_single_values_become_lists_and_an_empty_subcategory_is_removed(self):
        organization = factories.Organization()
        with_subcategory = linked_dataset(organization)
        without_subcategory = linked_dataset(organization)
        store_extras(with_subcategory["id"], mobility_theme=PARKING, mobility_theme_sub=BIKE_PARKING)
        store_extras(without_subcategory["id"], mobility_theme=PARKING, mobility_theme_sub="")

        run(migration.wrap_themes_in_lists)

        assert json.loads(stored(with_subcategory["id"], "mobility_theme")) == [PARKING]
        assert json.loads(stored(with_subcategory["id"], "mobility_theme_sub")) == [BIKE_PARKING]
        assert json.loads(stored(without_subcategory["id"], "mobility_theme")) == [PARKING]
        assert stored(without_subcategory["id"], "mobility_theme_sub") is None

    def test_downgrade_keeps_a_subcategory_only_for_a_single_category(self):
        organization = factories.Organization()
        one_category = linked_dataset(organization)
        two_categories = linked_dataset(organization)
        store_extras(
            one_category["id"],
            mobility_theme=json.dumps([PARKING]),
            mobility_theme_sub=json.dumps([BIKE_PARKING, CAR_PARKING]),
        )
        store_extras(
            two_categories["id"],
            mobility_theme=json.dumps([REAL_TIME_TRAFFIC_DATA, PARKING]),
            mobility_theme_sub=json.dumps([BIKE_PARKING]),
        )

        run(migration.keep_first_themes)

        assert stored(one_category["id"], "mobility_theme") == PARKING
        assert stored(one_category["id"], "mobility_theme_sub") == BIKE_PARKING
        assert stored(two_categories["id"], "mobility_theme") == REAL_TIME_TRAFFIC_DATA
        assert stored(two_categories["id"], "mobility_theme_sub") is None

    def test_downgrade_works_out_the_legislation_of_the_kept_themes(self):
        organization = factories.Organization()
        dataset = linked_dataset(organization)
        store_extras(
            dataset["id"],
            mobility_theme=json.dumps([PARKING, REAL_TIME_TRAFFIC_DATA]),
            mobility_theme_sub=json.dumps([BIKE_PARKING]),
            applicable_legislation=json.dumps([REAL_TIME_TRAFFIC_INFORMATION, MULTIMODAL_TRAVEL_INFORMATION]),
        )

        run(migration.keep_first_themes)

        assert json.loads(stored(dataset["id"], "applicable_legislation")) == [
            TRUCK_PARKING_INFORMATION,
            REAL_TIME_TRAFFIC_INFORMATION,
            MULTIMODAL_TRAVEL_INFORMATION,
        ]

    def test_downgrade_works_out_the_legislation_of_the_kept_subcategory(self):
        organization = factories.Organization()
        dataset = linked_dataset(organization)
        store_extras(
            dataset["id"],
            mobility_theme=json.dumps([PARKING]),
            mobility_theme_sub=json.dumps([BIKE_PARKING, TRUCK_PARKING]),
            applicable_legislation=json.dumps([TRUCK_PARKING_INFORMATION, MULTIMODAL_TRAVEL_INFORMATION]),
        )

        run(migration.keep_first_themes)

        assert stored(dataset["id"], "mobility_theme_sub") == BIKE_PARKING
        assert json.loads(stored(dataset["id"], "applicable_legislation")) == [MULTIMODAL_TRAVEL_INFORMATION]
