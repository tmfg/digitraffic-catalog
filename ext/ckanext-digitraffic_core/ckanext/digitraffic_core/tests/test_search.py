import json

import pytest
from ckanext.digitraffic_core.search.search import before_dataset_index


def index_texts(data, field):
    data_dict = {"validated_data_dict": json.dumps({"resources": [], **data})}
    return set(before_dataset_index(data_dict)[f"extras_{field}"].split("\n"))


class TestBeforeDatasetIndex:
    @pytest.mark.parametrize(
        "to_stored",
        [list, json.dumps],
        ids=["list", "json_encoded_list"],
    )
    def test_repeating_vocabulary_field_labels_are_indexed(self, to_stored):
        geocoordinates = "https://w3id.org/mobilitydcat-ap/georeferencing-method/geocoordinates"
        openlr = "https://w3id.org/mobilitydcat-ap/georeferencing-method/openlr"
        texts = index_texts(
            {"georeferencing_method": to_stored([geocoordinates, openlr])},
            "georeferencing_method",
        )

        assert {"Geocoordinates", "OpenLR"} <= texts
        assert "GML" not in texts

    def test_scalar_vocabulary_field_labels_are_indexed(self):
        swedish = "http://publications.europa.eu/resource/authority/language/SWE"

        texts = index_texts({"language": swedish}, "language")

        assert {"Swedish", "svenska"} <= texts

    def test_labels_of_every_mobility_theme_category_are_indexed(self):
        theme = "https://w3id.org/mobilitydcat-ap/mobility-theme/"
        texts = index_texts(
            {"mobility_theme": json.dumps([theme + "toll-information", theme + "real-time-traffic-data"])},
            "mobility_theme",
        )

        assert {"Toll information", "Real-time traffic data"} <= texts


class TestResourceIndex:
    @pytest.mark.parametrize(
        "to_stored",
        [list, json.dumps, lambda values: values[0]],
        ids=["list", "json_encoded_list", "scalar"],
    )
    def test_rights_type_labels_are_indexed(self, to_stored):
        base = "https://w3id.org/mobilitydcat-ap/conditions-for-access-and-usage/"
        resource = {
            "name_translated": {},
            "description_translated": {},
            "data_service_title_translated": {},
            "data_service_description_translated": {},
            "rights_type": to_stored([base + "fee-required"]),
        }
        data = {"resources": [resource]}

        indexed = before_dataset_index({"validated_data_dict": json.dumps(data)})

        assert "Fee required" in indexed["res_extras_rights_type"]
