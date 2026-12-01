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
