import json

import ckan.tests.factories as factories
import pytest
from ckan import model
from ckan.logic import ValidationError
from ckan.tests import factories, helpers
from ckan.tests.factories import Organization
from ckanext.digitraffic_core.model.frequency import Frequency
from ckanext.digitraffic_core.model.georeferencing_method import GeoreferencingMethod
from ckanext.digitraffic_core.model.intended_information_service import (
    IntendedInformationService,
)
from ckanext.digitraffic_core.model.language import Language
from ckanext.digitraffic_core.model.location import Location
from ckanext.digitraffic_core.model.network_coverage import NetworkCoverage
from ckanext.digitraffic_core.model.theme import Theme
from ckanext.digitraffic_core.model.transport_mode import TransportMode
from ckanext.digitraffic_core.tests.organization_contacts.contact_test_util import (
    contact_of,
    dataset_fields,
    inline_entry,
    links,
    organization_contact,
)

LINK_A_CONTACT = object()

MOBILITY_THEME = "https://w3id.org/mobilitydcat-ap/mobility-theme/"
PARKING_AND_REST_AREAS = MOBILITY_THEME + "parking-service-and-rest-area-information"
BIKE_PARKING_LOCATIONS = MOBILITY_THEME + "bike-parking-locations"
TRUCK_PARKING_AVAILABILITY = MOBILITY_THEME + "truck-parking-availability"
REST_AREA_AVAILABILITY = MOBILITY_THEME + "service-and-rest-area-availability"
REAL_TIME_TRAFFIC_DATA = MOBILITY_THEME + "real-time-traffic-data"
EXPECTED_DELAYS = MOBILITY_THEME + "expected-delays"
OTHER_THEME = MOBILITY_THEME + "other"
TRUCK_PARKING_INFORMATION = "https://eur-lex.europa.eu/eli/reg_del/2013/885/oj"
REAL_TIME_TRAFFIC_INFORMATION = "https://eur-lex.europa.eu/eli/reg_del/2022/670/oj"
MULTIMODAL_TRAVEL_INFORMATION = "https://eur-lex.europa.eu/eli/reg_del/2024/490/oj"


def create_dataset(org: Organization, contact_point=LINK_A_CONTACT, **kwargs):
    """
    A dataset of `org`; by default it links one of the organisation's contacts.
    """
    if contact_point is LINK_A_CONTACT:
        contact_point = links(contact_of(org))
    return factories.Dataset(**dataset_fields(org, contact_point, **kwargs))


@pytest.mark.usefixtures("clean_db", "clean_index", "with_plugins")
class TestDatasetValidators:

    def vocabulary_test(self, field_name, valid_value, invalid_value, match_message):
        """
        :param field_name: The name of the field being validated.
        :param valid_value: A valid value for the field.
        :param invalid_value: An invalid value for the field.
        :param match_message: The error message to match for invalid values.
        """
        organization = factories.Organization()
        dataset = create_dataset(organization)

        dataset[field_name] = valid_value
        helpers.call_action("package_update", **dataset)

        assert (
            helpers.call_action("package_show", id=dataset["id"])[field_name]
            == valid_value
        )

        dataset[field_name] = invalid_value
        with pytest.raises(ValidationError, match=match_message):
            helpers.call_action("package_update", **dataset)

    def test_frequency_validator(self):
        self.vocabulary_test(
            field_name="frequency",
            valid_value=list(Frequency.get_iris())[0],
            invalid_value="weekly",
            match_message="does not belong to",
        )

    def test_spatial_reference_validator(self):
        self.vocabulary_test(
            field_name="conforms_to",
            valid_value=[
                "https://www.opengis.net/def/crs/EPSG/0/4326",
                "https://www.opengis.net/def/crs/EPSG/0/3067",
            ],
            invalid_value="gps",
            match_message="Provide a valid EPSG number between 2000 and 69036405",
        )

    def test_spatial_reference_validator_accepts_epsg_numbers(self):
        dataset = create_dataset(factories.Organization())
        dataset["conforms_to"] = ["4326", " 3067 ", ""]

        helpers.call_action("package_update", **dataset)

        assert helpers.call_action("package_show", id=dataset["id"])["conforms_to"] == [
            "https://www.opengis.net/def/crs/EPSG/0/4326",
            "https://www.opengis.net/def/crs/EPSG/0/3067",
        ]

    def test_quality_description_validator(self):
        self.vocabulary_test(
            field_name="quality_description",
            valid_value=[
                "https://example.com/quality/a",
                "https://example.com/quality/b",
            ],
            invalid_value=["https://example.com/quality/a", "not a url"],
            match_message="Please provide a valid URL",
        )

    @pytest.mark.parametrize("entry", ["https://example.com/quality report", "https://example.com/a\tb", "https://example.com/<a>", "https://:443/file"])
    def test_quality_description_validator_rejects_invalid_urls(self, entry):
        self.vocabulary_test(
            field_name="quality_description",
            valid_value=["https://example.com/quality/a"],
            invalid_value=[entry],
            match_message="Please provide a valid URL",
        )

    @pytest.mark.parametrize("entry", [123, 0, False, None, []])
    def test_quality_description_validator_rejects_non_string_entries(self, entry):
        self.vocabulary_test(
            field_name="quality_description",
            valid_value=["https://example.com/quality/a"],
            invalid_value=[entry],
            match_message="Please provide a valid URL",
        )

    def test_quality_description_validator_drops_blank_entries(self):
        dataset = create_dataset(factories.Organization())
        dataset["quality_description"] = [" https://example.com/quality/a ", ""]

        helpers.call_action("package_update", **dataset)

        assert helpers.call_action("package_show", id=dataset["id"])[
            "quality_description"
        ] == ["https://example.com/quality/a"]

    def test_location_validator(self):
        self.vocabulary_test(
            field_name="spatial",
            valid_value=[list(Location.get_iris())[0]],
            invalid_value="suomi",
            match_message="does not belong to",
        )

    def test_transport_mode_validator(self):
        self.vocabulary_test(
            field_name="transport_mode",
            valid_value=[list(TransportMode.get_iris())[0]],
            invalid_value="car",
            match_message="does not belong to",
        )

    def test_theme_validator(self):
        self.vocabulary_test(
            field_name="theme",
            valid_value=sorted(Theme.get_iris())[:2],
            invalid_value="transport",
            match_message="does not belong to",
        )

    @pytest.mark.parametrize("invalid_entries", [[""], ["  "], [[]], [["http://publications.europa.eu/resource/authority/data-theme/TRAN"]], [123]])
    def test_theme_validator_rejects_blank_and_non_string_entries(self, invalid_entries):
        self.vocabulary_test(
            field_name="theme",
            valid_value=sorted(Theme.get_iris())[:1],
            invalid_value=invalid_entries,
            match_message="does not belong to",
        )

    def test_language_validator(self):
        self.vocabulary_test(
            field_name="language",
            valid_value=sorted(Language.get_iris())[:2],
            invalid_value="gothic",
            match_message="does not belong to",
        )

    def test_georeferencing_method_validator(self):
        self.vocabulary_test(
            field_name="georeferencing_method",
            valid_value=sorted(GeoreferencingMethod.get_iris())[:2],
            invalid_value="gps",
            match_message="does not belong to",
        )

    def test_network_coverage_validator(self):
        self.vocabulary_test(
            field_name="network_coverage",
            valid_value=sorted(NetworkCoverage.get_iris())[:2],
            invalid_value="roads",
            match_message="does not belong to",
        )

    def test_intended_information_service_validator(self):
        self.vocabulary_test(
            field_name="intended_information_service",
            valid_value=sorted(IntendedInformationService.get_iris())[:2],
            invalid_value="trip planner",
            match_message="does not belong to",
        )

    def test_rights_holder_organization(self):
        user = factories.User()
        other_user = factories.User()
        sysadmin = factories.Sysadmin()
        organization = factories.Organization(
            users=[
                {"name": user["name"], "capacity": "editor"},
                {"name": other_user["name"], "capacity": "editor"},
            ]
        )
        member_organization = factories.Organization(
            users=[{"name": user["name"], "capacity": "member"}]
        )
        other_organization = factories.Organization(
            users=[{"name": other_user["name"], "capacity": "editor"}]
        )
        dataset = create_dataset(organization)

        def update(user_name, rights_holders):
            return helpers.call_action(
                "package_update",
                context={"user": user_name, "ignore_auth": False},
                **(dataset | {"rights_holder": rights_holders}),
            )

        with pytest.raises(ValidationError, match="organization"):
            update(user["name"], [{"organization": ""}])

        with pytest.raises(ValidationError, match="Organization does not exist"):
            update(user["name"], [{"organization": "no-such-organization"}])

        with pytest.raises(ValidationError, match="cannot add this organization"):
            update(user["name"], [{"organization": other_organization["id"]}])

        # Same as for the dataset's own organisation, the member role is not enough
        with pytest.raises(ValidationError, match="cannot add this organization"):
            update(user["name"], [{"organization": member_organization["id"]}])

        updated_dataset = update(user["name"], [{"organization": organization["id"]}])
        assert updated_dataset["rights_holder"] == [
            {"organization": organization["id"]}
        ]

        updated_dataset = update(
            sysadmin["name"], [{"organization": member_organization["id"]}]
        )
        assert updated_dataset["rights_holder"] == [
            {"organization": member_organization["id"]}
        ]

        # A rights holder added by someone else stays when the user edits the dataset
        update(other_user["name"], [{"organization": other_organization["id"]}])
        updated_dataset = update(
            user["name"], [{"organization": other_organization["id"]}]
        )
        assert updated_dataset["rights_holder"] == [
            {"organization": other_organization["id"]}
        ]

        # A stored organisation that has since been deleted is no longer accepted
        helpers.call_action("organization_delete", id=other_organization["id"])
        with pytest.raises(ValidationError, match="Organization does not exist"):
            update(user["name"], [{"organization": other_organization["id"]}])

    def test_dataset_without_contact_point_is_not_created(self):
        organization = factories.Organization()

        with pytest.raises(
            ValidationError, match="At least one contact point is required"
        ):
            create_dataset(organization, contact_point=[])

        with pytest.raises(
            ValidationError, match="At least one contact point is required"
        ):
            # None leaves the field out of the request
            create_dataset(organization, contact_point=None)

    def test_contact_point_cannot_be_removed(self):
        organization = factories.Organization()
        dataset = create_dataset(organization)

        dataset["contact_point"] = []
        with pytest.raises(
            ValidationError, match="At least one contact point is required"
        ):
            helpers.call_action("package_update", **dataset)

        del dataset["contact_point"]
        with pytest.raises(
            ValidationError, match="At least one contact point is required"
        ):
            helpers.call_action("package_update", **dataset)

    def test_add_and_remove_reference(self):
        organization = factories.Organization()

        dataset_1 = create_dataset(organization)
        dataset_2 = create_dataset(organization)

        # create reference from dataset_1 to dataset_2 and commit changes
        dataset_1["related_resource"] = [dataset_2["id"]]
        helpers.call_action("package_update", **dataset_1)

        updated_dataset_1 = helpers.call_action("package_show", id=dataset_1["id"])
        updated_dataset_2 = helpers.call_action("package_show", id=dataset_2["id"])

        assert updated_dataset_1.get("related_resource") == [dataset_2["id"]]
        assert dataset_1["id"] in updated_dataset_2["is_referenced_by"]

        # remove the reference from dataset_1 (field "related_resource") - this should result in reference also being removed from dataset_2 (field "is_referenced_by")
        dataset_1["related_resource"] = []
        helpers.call_action("package_update", **dataset_1)

        updated_dataset_1 = helpers.call_action("package_show", id=dataset_1["id"])
        updated_dataset_2 = helpers.call_action("package_show", id=dataset_2["id"])

        assert not updated_dataset_1.get("related_resource")
        assert not dataset_1["id"] in updated_dataset_2.get("is_referenced_by")

    def test_add_and_change_reference(self):
        organization = factories.Organization()

        dataset_1 = create_dataset(organization)
        dataset_2 = create_dataset(organization)
        dataset_3 = create_dataset(organization)

        # create reference from dataset_1 to dataset_2 and commit changes
        dataset_1["related_resource"] = [dataset_2["id"]]
        helpers.call_action("package_update", **dataset_1)

        updated_dataset_1 = helpers.call_action("package_show", id=dataset_1["id"])
        updated_dataset_2 = helpers.call_action("package_show", id=dataset_2["id"])

        assert updated_dataset_1.get("related_resource") == [dataset_2["id"]]
        assert dataset_1["id"] in updated_dataset_2.get("is_referenced_by")

        # refer from dataset_1 to dataset_3 instead of dataset_2
        dataset_1["related_resource"] = [dataset_3["id"]]
        helpers.call_action("package_update", **dataset_1)

        updated_dataset_1 = helpers.call_action("package_show", id=dataset_1["id"])
        updated_dataset_2 = helpers.call_action("package_show", id=dataset_2["id"])
        updated_dataset_3 = helpers.call_action("package_show", id=dataset_3["id"])

        assert updated_dataset_1.get("related_resource") == [dataset_3["id"]]
        assert not dataset_1["id"] in updated_dataset_2.get("is_referenced_by")
        assert dataset_1["id"] in updated_dataset_3.get("is_referenced_by")

    def test_multiple_references(self):
        organization = factories.Organization()

        dataset_1 = create_dataset(organization)
        dataset_2 = create_dataset(organization)
        dataset_3 = create_dataset(organization)

        # create reference from dataset_1 and dataset_2 to dataset_3
        dataset_1["related_resource"] = [dataset_3["id"]]
        dataset_2["related_resource"] = [dataset_3["id"]]
        helpers.call_action("package_update", **dataset_1)
        helpers.call_action("package_update", **dataset_2)

        updated_dataset_1 = helpers.call_action("package_show", id=dataset_1["id"])
        updated_dataset_2 = helpers.call_action("package_show", id=dataset_2["id"])
        updated_dataset_3 = helpers.call_action("package_show", id=dataset_3["id"])

        assert updated_dataset_1.get("related_resource") == [dataset_3["id"]]
        assert updated_dataset_2.get("related_resource") == [dataset_3["id"]]
        assert len(updated_dataset_3.get("is_referenced_by")) == 2
        assert dataset_1["id"] in updated_dataset_3.get("is_referenced_by")
        assert dataset_2["id"] in updated_dataset_3.get("is_referenced_by")

    def test_multiple_related_resources_and_removal(self):
        organization = factories.Organization()

        dataset_1 = create_dataset(organization)
        dataset_2 = create_dataset(organization)
        dataset_3 = create_dataset(organization)

        # Set dataset_1 to reference both dataset_2 and dataset_3
        dataset_1["related_resource"] = [dataset_2["id"], dataset_3["id"]]
        helpers.call_action("package_update", **dataset_1)

        updated_dataset_1 = helpers.call_action("package_show", id=dataset_1["id"])
        updated_dataset_2 = helpers.call_action("package_show", id=dataset_2["id"])
        updated_dataset_3 = helpers.call_action("package_show", id=dataset_3["id"])

        # Check that related_resource is set correctly
        assert set(updated_dataset_1.get("related_resource", [])) == {
            dataset_2["id"],
            dataset_3["id"],
        }
        # Check that is_referenced_by is set correctly
        assert dataset_1["id"] in updated_dataset_2.get("is_referenced_by", [])
        assert dataset_1["id"] in updated_dataset_3.get("is_referenced_by", [])

        # Remove dataset_2 from related_resource
        dataset_1["related_resource"] = [dataset_3["id"]]
        helpers.call_action("package_update", **dataset_1)

        updated_dataset_1 = helpers.call_action("package_show", id=dataset_1["id"])
        updated_dataset_2 = helpers.call_action("package_show", id=dataset_2["id"])
        updated_dataset_3 = helpers.call_action("package_show", id=dataset_3["id"])

        # Check that related_resource is updated
        assert updated_dataset_1.get("related_resource") == [dataset_3["id"]]
        # dataset_2 should no longer have is_referenced_by
        assert dataset_1["id"] not in updated_dataset_2.get("is_referenced_by", [])
        # dataset_3 should still have is_referenced_by
        assert dataset_1["id"] in updated_dataset_3.get("is_referenced_by", [])

    def test_is_referenced_by_sent_by_a_client_is_not_stored(self):
        organization = factories.Organization()
        dataset_1 = create_dataset(organization)
        dataset_2 = create_dataset(organization)
        dataset_1["related_resource"] = [dataset_2["id"]]
        helpers.call_action("package_update", **dataset_1)

        created = create_dataset(organization, is_referenced_by=[dataset_1["id"]])
        helpers.call_action("package_patch", id=dataset_2["id"], is_referenced_by=[created["id"]])

        assert not helpers.call_action("package_show", id=created["id"]).get("is_referenced_by")
        assert helpers.call_action("package_show", id=dataset_2["id"])["is_referenced_by"] == [dataset_1["id"]]

    def test_another_organisations_claimed_reference_does_not_stop_a_save(self):
        editor_a, editor_b = factories.User(), factories.User()
        organization_a = factories.Organization(users=[{"name": editor_a["name"], "capacity": "editor"}])
        organization_b = factories.Organization(users=[{"name": editor_b["name"], "capacity": "editor"}])
        dataset_a = create_dataset(organization_a)
        dataset_b = create_dataset(organization_b)

        helpers.call_action(
            "package_patch",
            {"user": editor_a["name"], "ignore_auth": False},
            id=dataset_a["id"],
            is_referenced_by=[dataset_b["id"]],
        )
        helpers.call_action(
            "package_patch",
            {"user": editor_b["name"], "ignore_auth": False},
            id=dataset_b["id"],
            version="2",
        )

        assert helpers.call_action("package_show", id=dataset_b["id"])["version"] == "2"
        assert not helpers.call_action("package_show", id=dataset_a["id"]).get("is_referenced_by")

    @pytest.mark.parametrize("related_resource", [[123], [["nested"]]])
    def test_related_resource_that_is_not_a_string_is_refused(self, related_resource):
        organization = factories.Organization()
        dataset = create_dataset(organization)

        dataset["related_resource"] = related_resource
        with pytest.raises(ValidationError, match="does not exist or is not a valid dataset"):
            helpers.call_action("package_update", **dataset)

    @pytest.mark.parametrize("link", [123, ["c-1"], {"id": "c-1"}])
    def test_contact_point_link_that_is_not_a_string_is_refused(self, link):
        organization = factories.Organization()
        dataset = create_dataset(organization)

        dataset["contact_point"] = [{"organization_contact": link}]
        with pytest.raises(ValidationError, match="no longer exists"):
            helpers.call_action("package_update", **dataset)

    def test_applicable_legislation_comes_from_the_subcategory_when_one_is_chosen(self):
        organization = factories.Organization()
        dataset = create_dataset(
            organization, mobility_theme=PARKING_AND_REST_AREAS, mobility_theme_sub=BIKE_PARKING_LOCATIONS
        )

        shown = helpers.call_action("package_show", id=dataset["id"])
        assert shown["applicable_legislation"] == [MULTIMODAL_TRAVEL_INFORMATION]

    def test_applicable_legislation_without_a_subcategory_comes_from_the_category(self):
        organization = factories.Organization()
        dataset = create_dataset(organization, mobility_theme=PARKING_AND_REST_AREAS)

        shown = helpers.call_action("package_show", id=dataset["id"])
        assert shown["applicable_legislation"] == [
            TRUCK_PARKING_INFORMATION,
            REAL_TIME_TRAFFIC_INFORMATION,
            MULTIMODAL_TRAVEL_INFORMATION,
        ]

    def test_subcategory_without_legislation_in_the_vocabulary_gives_none(self):
        organization = factories.Organization()
        dataset = create_dataset(
            organization, mobility_theme=PARKING_AND_REST_AREAS, mobility_theme_sub=REST_AREA_AVAILABILITY
        )

        shown = helpers.call_action("package_show", id=dataset["id"])
        assert "applicable_legislation" not in shown

    def test_applicable_legislation_sent_by_a_client_is_replaced(self):
        organization = factories.Organization()
        dataset = create_dataset(
            organization,
            mobility_theme=PARKING_AND_REST_AREAS,
            mobility_theme_sub=BIKE_PARKING_LOCATIONS,
            applicable_legislation=["MMTIS"],
        )

        shown = helpers.call_action("package_show", id=dataset["id"])
        assert shown["applicable_legislation"] == [MULTIMODAL_TRAVEL_INFORMATION]

    def test_applicable_legislation_is_removed_when_no_legislation_applies(self):
        organization = factories.Organization()
        dataset = create_dataset(
            organization, mobility_theme=PARKING_AND_REST_AREAS, mobility_theme_sub=BIKE_PARKING_LOCATIONS
        )

        helpers.call_action("package_patch", id=dataset["id"], mobility_theme=OTHER_THEME, mobility_theme_sub="")

        shown = helpers.call_action("package_show", id=dataset["id"])
        assert "applicable_legislation" not in shown

    def test_several_categories_and_subcategories_are_stored(self):
        organization = factories.Organization()
        dataset = create_dataset(
            organization,
            mobility_theme=[PARKING_AND_REST_AREAS, REAL_TIME_TRAFFIC_DATA],
            mobility_theme_sub=[BIKE_PARKING_LOCATIONS, EXPECTED_DELAYS],
        )

        shown = helpers.call_action("package_show", id=dataset["id"])
        assert shown["mobility_theme"] == [PARKING_AND_REST_AREAS, REAL_TIME_TRAFFIC_DATA]
        assert shown["mobility_theme_sub"] == [BIKE_PARKING_LOCATIONS, EXPECTED_DELAYS]

    def test_subcategory_of_a_category_not_chosen_is_refused(self):
        organization = factories.Organization()
        dataset = create_dataset(organization, mobility_theme=[PARKING_AND_REST_AREAS])

        dataset["mobility_theme_sub"] = [BIKE_PARKING_LOCATIONS, EXPECTED_DELAYS]
        with pytest.raises(ValidationError, match="Invalid value of mobility theme sub category"):
            helpers.call_action("package_update", **dataset)

    @pytest.mark.parametrize("invalid_entries", [[""], [[PARKING_AND_REST_AREAS]], [123]])
    def test_category_validator_refuses_blank_and_non_string_entries(self, invalid_entries):
        self.vocabulary_test(
            field_name="mobility_theme",
            valid_value=[PARKING_AND_REST_AREAS],
            invalid_value=invalid_entries,
            match_message="does not belong to",
        )

    def test_applicable_legislation_combines_the_categories(self):
        organization = factories.Organization()
        dataset = create_dataset(
            organization,
            mobility_theme=[PARKING_AND_REST_AREAS, REAL_TIME_TRAFFIC_DATA],
            mobility_theme_sub=[BIKE_PARKING_LOCATIONS, TRUCK_PARKING_AVAILABILITY],
        )

        # The parking category gives the regulations of its two subcategories, the real-time
        # traffic data category, with no subcategory chosen, its own
        shown = helpers.call_action("package_show", id=dataset["id"])
        assert shown["applicable_legislation"] == [
            TRUCK_PARKING_INFORMATION,
            REAL_TIME_TRAFFIC_INFORMATION,
            MULTIMODAL_TRAVEL_INFORMATION,
        ]


@pytest.mark.usefixtures("clean_db", "clean_index", "with_plugins")
class TestContactPointLinks:
    """
    A dataset contact point is a link to a contact of the dataset's own organisation.
    """

    def test_dataset_linking_its_organisations_contact_shows_the_contact(self):
        # given
        organization = factories.Organization()
        contact = organization_contact(organization, fn="Asiakaspalvelu", has_email="info@example.com")

        # when
        dataset = create_dataset(organization, contact_point=links(contact))

        # then
        assert helpers.call_action("package_show", id=dataset["id"])["contact_point"] == [
            {
                "organization_contact": contact["id"],
                "contact_point_type": "http://www.w3.org/2006/vcard/ns#Organization",
                "fn": "Asiakaspalvelu",
                "has_email": "info@example.com",
            }
        ]

    def test_contact_of_another_organisation_is_refused(self):
        # given
        organization, other = factories.Organization(), factories.Organization()
        foreign = organization_contact(other)

        # when / then
        with pytest.raises(ValidationError, match="does not belong to the dataset's organisation"):
            create_dataset(organization, contact_point=links(foreign))

    def test_unknown_contact_is_refused(self):
        # given
        organization = factories.Organization()

        # when / then
        with pytest.raises(ValidationError, match="does not belong to the dataset's organisation"):
            create_dataset(organization, contact_point=[{"organization_contact": "no-such-contact"}])

    def test_same_contact_twice_is_refused(self):
        # given
        organization = factories.Organization()
        contact = organization_contact(organization)

        # when / then
        with pytest.raises(ValidationError, match="already selected") as raised:
            create_dataset(organization, contact_point=links(contact, contact))
        assert len(raised.value.error_dict["contact_point"]) == 2

    def test_moving_a_dataset_through_the_api_removes_the_old_organisations_contacts(self):
        # given
        organization, other = factories.Organization(), factories.Organization()
        contact = organization_contact(organization)
        dataset = create_dataset(organization, contact_point=links(contact))

        # when: CKAN's own action, which does not validate the dataset
        helpers.call_action("package_owner_org_update", id=dataset["id"], organization_id=other["id"])

        # then: the link is gone, a contact of the new organisation must be picked, and the old
        # organisation's contact no longer counts the dataset as linking it
        shown = helpers.call_action("package_show", id=dataset["id"])
        assert not shown.get("contact_point")
        with pytest.raises(ValidationError, match="At least one contact point is required"):
            helpers.call_action("package_update", **shown)
        helpers.call_action("organization_contact_delete", id=contact["id"])

    def test_changing_the_organisation_needs_a_new_pick(self):
        # given
        organization, other = factories.Organization(), factories.Organization()
        dataset = create_dataset(organization)
        organization_contact(other)

        # when / then
        with pytest.raises(ValidationError, match="does not belong to the dataset's organisation"):
            helpers.call_action("package_update", **(dataset | {"owner_org": other["id"]}))

    def test_hand_typed_contact_point_is_refused(self):
        # given
        organization = factories.Organization()

        # when / then
        with pytest.raises(ValidationError, match="Missing value"):
            create_dataset(organization, contact_point=[inline_entry()])

    def test_shown_dataset_saves_back_and_only_the_link_is_stored(self):
        # given
        editor = factories.User()
        organization = factories.Organization(users=[{"name": editor["name"], "capacity": "editor"}])
        dataset = create_dataset(organization)
        context = {"user": editor["name"], "ignore_auth": False}
        shown = helpers.call_action("package_show", context=dict(context), id=dataset["id"])

        # when
        helpers.call_action("package_update", context=dict(context), **shown)

        # then: the stored extra holds the link only, no resolved vCard values
        stored = json.loads(model.Package.get(dataset["id"]).extras["contact_point"])
        assert stored == [{"organization_contact": shown["contact_point"][0]["organization_contact"]}]

    def test_patching_another_field_keeps_the_links(self):
        # given
        organization = factories.Organization()
        dataset = create_dataset(organization)
        linked = helpers.call_action("package_show", id=dataset["id"])["contact_point"]

        # when
        helpers.call_action("package_patch", id=dataset["id"], version="2")

        # then
        assert helpers.call_action("package_show", id=dataset["id"])["contact_point"] == linked

    def test_draft_dataset_links_a_contact(self):
        # given
        organization = factories.Organization()
        contact = organization_contact(organization)

        # when
        dataset = create_dataset(organization, contact_point=links(contact), state="draft")

        # then
        assert helpers.call_action("package_show", id=dataset["id"])["contact_point"][0]["organization_contact"] == contact["id"]
