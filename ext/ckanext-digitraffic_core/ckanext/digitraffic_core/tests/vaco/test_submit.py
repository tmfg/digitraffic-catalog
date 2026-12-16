import pytest
from ckan import model
from ckan.tests import factories, helpers
from ckanext.digitraffic_core.model.rights_type import RightsType
from ckanext.digitraffic_core.orm_model.vaco_context import VacoContext
from ckanext.digitraffic_core.orm_model.vaco_context_repository import (
    VacoContextRepository,
)
from ckanext.digitraffic_core.orm_model.vaco_entry import VacoEntry
from sqlalchemy.exc import IntegrityError
from ckanext.digitraffic_core.tests.organization_contacts.contact_test_util import (
    INDIVIDUAL_TYPE,
    links,
    organization_contact,
)
from ckanext.digitraffic_core.tests.vaco.conftest import FakeVacoClient
from ckanext.digitraffic_core.tests.validators.test_dataset_validators import create_dataset
from ckanext.digitraffic_core.vaco.resources import (
    DATEX2_BUSINESS_ID,
    DATEX2_RESOURCES,
)
from ckanext.digitraffic_core.vaco.submit import (
    SEND_FAILED,
    SubmitOutcome,
    SubmitRefused,
    submit_all,
    submit_one,
)

STANDARD = "https://w3id.org/mobilitydcat-ap/mobility-data-standard/"


def resource(url, standard, format, **fields):
    return {
        "url": url,
        "format": format,
        "mobility_data_standard": STANDARD + standard,
        "rights_type": list(RightsType.get_iris())[0],
        **fields,
    }


def entries_of(resource_id):
    return (
        model.Session.query(VacoEntry)
        .filter(VacoEntry.resource_id == resource_id)
        .order_by(VacoEntry.submitted_at)
        .all()
    )


def context_of(resource_id):
    return VacoContextRepository(model.Session).find_context(resource_id)


def store_context(resource_id, context):
    model.Session.add(VacoContext(resource_id=resource_id, context=context))
    model.Session.commit()


@pytest.mark.usefixtures("vaco_table", "clean_index", "with_plugins")
class TestSubmit:
    def test_sends_gtfs_netex_and_gbfs_resources(self):
        organization = factories.Organization(ytunnus="9000001-1")
        dataset = create_dataset(
            organization,
            resources=[
                resource(
                    "https://feed.example/gtfs.zip",
                    "gtfs",
                    "GTFS",
                    name_translated={"en": "Timetables", "fi": "Aikataulut"},
                ),
                resource("https://feed.example/netex.zip", "netex", "ZIP"),
                resource("https://feed.example/gbfs.json", "gbfs", "JSON"),
                resource("https://feed.example/data.csv", "other", "CSV"),
            ],
        )
        client = FakeVacoClient()

        result = submit_all(client)

        assert (result.sent, result.failed, result.skipped) == (3, 0, 0)
        gtfs, netex, gbfs, other = dataset["resources"]
        assert [context_of(r["id"]) for r in dataset["resources"]] == [
            gtfs["id"],
            netex["id"],
            gbfs["id"],
            None,
        ]
        metadata = {
            "caller": "FINAP",
            "operator-name": organization["title"],
            "contact-email": "info@example.com",
        }
        assert client.payloads == [
            {
                "url": "https://feed.example/gtfs.zip",
                "format": "gtfs",
                "name": f"{dataset['id']} (English title) / {gtfs['id']} (Timetables) / GTFS",
                "businessId": "9000001-1",
                "validations": [{"name": "gtfs.canonical"}],
                "context": gtfs["id"],
                "metadata": metadata,
                "notifications": ["info@example.com"],
                "conversions": [{"name": "gtfs2netex.fintraffic"}],
            },
            {
                "url": "https://feed.example/netex.zip",
                "format": "netex",
                "name": f"{dataset['id']} (English title) / {netex['id']} / NeTEx",
                "businessId": "9000001-1",
                "validations": [{"name": "netex.entur"}],
                "context": netex["id"],
                "metadata": metadata,
                "notifications": ["info@example.com"],
                "conversions": [
                    {"name": "netex2gtfs.entur", "config": {"codespace": "FTG"}}
                ],
            },
            {
                "url": "https://feed.example/gbfs.json",
                "format": "gbfs",
                "name": f"{dataset['id']} (English title) / {gbfs['id']} / GBFS",
                "businessId": "9000001-1",
                "validations": [{"name": "gbfs.entur"}],
                "context": gbfs["id"],
                "metadata": metadata,
                "notifications": ["info@example.com"],
            },
        ]
        [validation] = entries_of(gtfs["id"])
        assert validation.package_id == dataset["id"]
        assert validation.entry_public_id == "entry-1"
        assert validation.status == "received"
        assert validation.magic_link == "https://vaco.example/ui/entry-1"
        assert not validation.complete
        assert validation.error is None

    def test_sends_only_the_listed_datex2_resources_without_validations(
        self, ckan_config, monkeypatch
    ):
        organization = factories.Organization(ytunnus="9000001-1")
        dataset = create_dataset(
            organization,
            resources=[
                resource("https://feed.example/listed.xml", "datex-II", "XML"),
                resource("https://feed.example/other.xml", "datex-II", "XML"),
            ],
        )
        listed, _ = dataset["resources"]
        monkeypatch.setitem(ckan_config, DATEX2_RESOURCES, [listed["id"]])
        client = FakeVacoClient()

        submit_all(client)

        [payload] = client.payloads
        assert payload["url"] == "https://feed.example/listed.xml"
        assert payload["format"] == "datex2"
        assert payload["name"].endswith(" / DATEX II")
        assert "validations" not in payload
        assert "conversions" not in payload
        assert payload["businessId"] == "9000001-1"

    def test_sends_datex2_resources_with_the_configured_ytunnus(
        self, ckan_config, monkeypatch
    ):
        organization = factories.Organization(ytunnus="9000001-1")
        dataset = create_dataset(
            organization,
            resources=[
                resource("https://feed.example/datex.xml", "datex-II", "XML"),
                resource("https://feed.example/gtfs.zip", "gtfs", "GTFS"),
            ],
        )
        datex2, _ = dataset["resources"]
        monkeypatch.setitem(ckan_config, DATEX2_RESOURCES, [datex2["id"]])
        monkeypatch.setitem(ckan_config, DATEX2_BUSINESS_ID, "9999990-9")
        client = FakeVacoClient()

        submit_all(client)

        assert {p["format"]: p["businessId"] for p in client.payloads} == {
            "datex2": "9999990-9",
            "gtfs": "9000001-1",
        }

    def test_sends_every_contact_points_email_once_as_notifications(self):
        organization = factories.Organization(ytunnus="9000001-1")
        create_dataset(
            organization,
            contact_point=links(
                organization_contact(organization, fn="Asiakaspalvelu", has_email="first@example.com"),
                organization_contact(organization, fn="Avoin data", has_email="second@example.com"),
                organization_contact(organization, fn="Liikennedata", has_email="first@example.com"),
            ),
            resources=[resource("https://feed.example/gtfs.zip", "gtfs", "GTFS")],
        )
        client = FakeVacoClient()

        submit_all(client)

        assert client.payloads[0]["notifications"] == [
            "first@example.com",
            "second@example.com",
        ]

    def test_sends_the_organisations_first_contact_by_name_as_contact_email(self):
        organization = factories.Organization(ytunnus="9000001-1")
        linked = organization_contact(organization, fn="Liikennedata", has_email="data@example.com")
        organization_contact(
            organization,
            fn="avoin data",
            has_email="person@example.com",
            contact_point_type=INDIVIDUAL_TYPE,
        )
        create_dataset(
            organization,
            contact_point=links(linked),
            resources=[resource("https://feed.example/gtfs.zip", "gtfs", "GTFS")],
        )
        client = FakeVacoClient()

        submit_all(client)

        assert client.payloads[0]["metadata"]["contact-email"] == "person@example.com"

    def test_leaves_out_private_datasets(self):
        organization = factories.Organization(ytunnus="9000001-1")
        create_dataset(
            organization,
            private=True,
            resources=[resource("https://feed.example/gtfs.zip", "gtfs", "GTFS")],
        )
        client = FakeVacoClient()

        submit_all(client)

        assert client.payloads == []

    def test_one_resource_is_sent_as_in_the_nightly_run(self):
        organization = factories.Organization(ytunnus="9000001-1")
        dataset = create_dataset(
            organization,
            resources=[
                resource("https://feed.example/gtfs.zip", "gtfs", "GTFS"),
                resource("https://feed.example/netex.zip", "netex", "ZIP"),
            ],
        )
        gtfs, _ = dataset["resources"]
        nightly = FakeVacoClient()
        submit_all(nightly)
        single = FakeVacoClient()

        outcome = submit_one(single, gtfs["id"])

        assert outcome == SubmitOutcome.SENT
        assert single.payloads == [nightly.payloads[0]]
        assert len(entries_of(gtfs["id"])) == 2

    @pytest.mark.parametrize(
        "private, standard, ytunnus, reason",
        [
            (True, "gtfs", "9000001-1", "not public"),
            (False, "other", "9000001-1", "is not GTFS"),
            (False, "gtfs", None, "no Y-tunnus"),
        ],
    )
    def test_a_resource_the_nightly_run_would_not_send_is_refused(
        self, private, standard, ytunnus, reason
    ):
        organization = factories.Organization(ytunnus=ytunnus)
        dataset = create_dataset(
            organization,
            private=private,
            resources=[resource("https://feed.example/a.zip", standard, "ZIP")],
        )
        client = FakeVacoClient()

        with pytest.raises(SubmitRefused, match=reason):
            submit_one(client, dataset["resources"][0]["id"])

        assert client.payloads == []

    def test_an_unknown_resource_is_refused(self):
        with pytest.raises(SubmitRefused, match="not found"):
            submit_one(FakeVacoClient(), "no-such-resource")

    def test_skips_an_organization_without_ytunnus(self):
        organization = factories.Organization()
        dataset = create_dataset(
            organization,
            resources=[resource("https://feed.example/gtfs.zip", "gtfs", "GTFS")],
        )
        client = FakeVacoClient()

        result = submit_all(client)

        assert (result.sent, result.failed, result.skipped) == (0, 0, 1)
        assert client.payloads == []
        assert entries_of(dataset["resources"][0]["id"]) == []
        assert context_of(dataset["resources"][0]["id"]) is None

    def test_a_failed_send_is_recorded_and_the_rest_are_sent(self):
        organization = factories.Organization(ytunnus="9000001-1")
        dataset = create_dataset(
            organization,
            resources=[
                resource("https://feed.example/broken.zip", "gtfs", "GTFS"),
                resource("https://feed.example/gtfs.zip", "gtfs", "GTFS"),
            ],
        )
        client = FakeVacoClient(failing_url="https://feed.example/broken.zip")

        result = submit_all(client)

        assert (result.sent, result.failed) == (1, 1)
        broken, working = dataset["resources"]
        [failed] = entries_of(broken["id"])
        assert failed.entry_public_id is None
        assert failed.status == SEND_FAILED
        assert failed.complete
        assert "boom" in failed.error
        # The context is fixed from the first attempt on, also when it fails
        assert context_of(broken["id"]) == broken["id"]
        [sent] = entries_of(working["id"])
        assert sent.entry_public_id == "entry-2"

    def test_does_not_send_the_etag_vaco_stored_last_time(self):
        organization = factories.Organization(ytunnus="9000001-1")
        dataset = create_dataset(
            organization,
            resources=[resource("https://feed.example/gtfs.zip", "gtfs", "GTFS")],
        )
        resource_id = dataset["resources"][0]["id"]
        submit_all(FakeVacoClient())
        [first] = entries_of(resource_id)
        first.etag = '"feed-etag"'
        model.Session.commit()
        client = FakeVacoClient()

        submit_all(client)

        assert "etag" not in client.payloads[0]
        assert client.payloads[0]["context"] == resource_id

    def test_a_resource_is_sent_with_its_stored_context_also_after_a_form_save(self):
        organization = factories.Organization(ytunnus="9000001-1")
        dataset = create_dataset(
            organization,
            resources=[resource("https://feed.example/gtfs.zip", "gtfs", "GTFS")],
        )
        resource_id = dataset["resources"][0]["id"]
        store_context(resource_id, "172/3628/1325")
        submit_all(FakeVacoClient())
        # The resource form posts only its own fields; CKAN replaces the stored resource with them
        helpers.call_action(
            "resource_update",
            id=resource_id,
            **resource("https://feed.example/new.zip", "gtfs", "GTFS"),
        )
        client = FakeVacoClient()

        submit_one(client, resource_id)

        assert client.payloads[0]["url"] == "https://feed.example/new.zip"
        assert client.payloads[0]["context"] == "172/3628/1325"
        assert context_of(resource_id) == "172/3628/1325"

    def test_a_context_taken_by_another_resource_is_not_reused(self):
        organization = factories.Organization(ytunnus="9000001-1")
        dataset = create_dataset(
            organization,
            resources=[resource("https://feed.example/gtfs.zip", "gtfs", "GTFS")],
        )
        resource_id = dataset["resources"][0]["id"]
        store_context("another-resource", resource_id)
        client = FakeVacoClient()

        with pytest.raises(IntegrityError):
            submit_all(client)

        model.Session.rollback()
        assert client.payloads == []
        assert context_of(resource_id) is None
