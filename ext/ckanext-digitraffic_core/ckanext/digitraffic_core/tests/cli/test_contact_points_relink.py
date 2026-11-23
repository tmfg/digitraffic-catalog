"""`ckan digitraffic-core contact-points relink`: LDK's inline dataset contact points become links to
organisation contacts, deduplicated per organisation (D7, D10, D11, D17)."""

import json
from unittest import mock

import pytest
from ckan import model
from ckan.cli.cli import ckan
from ckan.tests import factories, helpers

from ckanext.digitraffic_core.cli.contact_points import ContactPointRelinking
from ckanext.digitraffic_core.orm_model.organization_contact_repository import (
    OrganizationContactRepository,
)
from ckanext.digitraffic_core.tests.organization_contacts.contact_test_util import (
    FINLAND,
    INDIVIDUAL_TYPE,
    legacy_entry,
    linked_dataset,
    organization_contact,
    reindex,
    store_legacy_contact_points,
)

PLACEHOLDER = {"fn": "Placeholder", "has_email": "placeholder@example.com"}


def legacy_dataset(organization: dict, entries: list[dict], **kwargs) -> dict:
    """
    A dataset whose stored contact points are `entries` in the old inline shape.
    """
    placeholder = next(
        (c for c in contacts_of(organization) if c["has_email"] == PLACEHOLDER["has_email"]), None
    ) or organization_contact(organization, **PLACEHOLDER)
    dataset = linked_dataset(organization, placeholder, **kwargs)
    store_legacy_contact_points(dataset["id"], entries)
    reindex(dataset["id"])
    return dataset


def contacts_of(organization: dict) -> list[dict]:
    return helpers.call_action("organization_contact_list", organization_id=organization["id"])


def migrated_contacts(organization: dict) -> list[dict]:
    return [c for c in contacts_of(organization) if c["has_email"] != PLACEHOLDER["has_email"]]


def stored_entries(dataset_id: str) -> list[dict]:
    model.Session.expire_all()
    return json.loads(model.Package.get(dataset_id).extras["contact_point"])


def relink(dry_run: bool = False):
    summary = ContactPointRelinking(OrganizationContactRepository(model.Session), dry_run).run()
    model.Session.expire_all()
    return summary


@pytest.mark.usefixtures("clean_db", "clean_index", "with_plugins")
class TestContactPointRelinking:
    def test_company_entry_becomes_a_linked_contact_with_the_same_values(self):
        # given
        organization = factories.Organization()
        entry = legacy_entry(has_telephone="+358 40 1234567", locality="Helsinki", country_name=FINLAND)
        dataset = legacy_dataset(organization, [entry])
        shown_before = helpers.call_action("package_show", id=dataset["id"])["contact_point"]

        # when
        relink()

        # then
        [contact] = migrated_contacts(organization)
        assert stored_entries(dataset["id"]) == [{"organization_contact": contact["id"]}]
        shown_after = helpers.call_action("package_show", id=dataset["id"])["contact_point"]
        assert [{k: v for k, v in e.items() if k != "organization_contact"} for e in shown_after] == shown_before

    def test_duplicates_in_one_organisation_become_one_contact(self):
        # given
        organization = factories.Organization()
        one = legacy_dataset(organization, [legacy_entry(fn="Asiakaspalvelu", has_email="info@example.com")])
        other = legacy_dataset(organization, [legacy_entry(fn="  ASIAKASPALVELU ", has_email="Info@Example.com")])

        # when
        relink()

        # then
        [contact] = migrated_contacts(organization)
        assert stored_entries(one["id"]) == stored_entries(other["id"]) == [{"organization_contact": contact["id"]}]

    def test_same_contact_in_two_organisations_stays_two_contacts(self):
        # given
        one, other = factories.Organization(), factories.Organization()
        legacy_dataset(one, [legacy_entry()])
        legacy_dataset(other, [legacy_entry()])

        # when
        relink()

        # then
        assert len(migrated_contacts(one)) == len(migrated_contacts(other)) == 1

    def test_duplicates_fill_each_others_empty_fields(self):
        # given
        organization = factories.Organization()
        legacy_dataset(organization, [legacy_entry(has_telephone="+358 40 1234567")])
        legacy_dataset(organization, [legacy_entry(locality="Helsinki")])

        # when
        relink()

        # then
        [contact] = migrated_contacts(organization)
        assert (contact["has_telephone"], contact["locality"]) == ("+358 40 1234567", "Helsinki")

    def test_conflicting_duplicates_keep_the_first_value_and_are_listed_without_values(self):
        # given
        organization = factories.Organization()
        legacy_dataset(organization, [legacy_entry(locality="Helsinki")])
        second = legacy_dataset(organization, [legacy_entry(locality="Tampere")])

        # when
        summary = relink()

        # then
        [contact] = migrated_contacts(organization)
        assert contact["locality"] == "Helsinki"
        assert summary.conflicts == 1
        text = summary.as_text()
        assert second["name"] in text and "locality" in text and organization["name"] in text
        assert "Tampere" not in text and "info@example.com" not in text

    def test_contact_already_in_the_table_is_reused(self):
        # given
        organization = factories.Organization()
        existing = organization_contact(organization, fn="Asiakaspalvelu", has_email="info@example.com")
        dataset = legacy_dataset(organization, [legacy_entry(fn="asiakaspalvelu", has_email="INFO@example.com")])

        # when
        summary = relink()

        # then
        assert [c["id"] for c in migrated_contacts(organization)] == [existing["id"]]
        assert stored_entries(dataset["id"]) == [{"organization_contact": existing["id"]}]
        assert (summary.contacts_created, summary.contacts_reused) == (0, 1)

    def test_named_person_is_left_in_place_and_listed(self):
        # given
        organization = factories.Organization()
        person = legacy_entry(contact_point_type=INDIVIDUAL_TYPE, fn="Matti Meikäläinen", has_email="matti@example.com")
        dataset = legacy_dataset(organization, [person, legacy_entry()])

        # when
        summary = relink()

        # then
        [contact] = migrated_contacts(organization)
        assert stored_entries(dataset["id"]) == [person, {"organization_contact": contact["id"]}]
        assert summary.named_persons_left == 1
        assert dataset["name"] in summary.as_text()
        assert "matti@example.com" not in summary.as_text()

    def test_invalid_entry_is_left_in_place_and_listed(self):
        # given
        organization = factories.Organization()
        invalid = legacy_entry(has_email=None)
        dataset = legacy_dataset(organization, [invalid])

        # when
        summary = relink()

        # then
        assert stored_entries(dataset["id"]) == [invalid]
        assert summary.invalid_entries == 1
        assert dataset["name"] in summary.as_text()

    def test_two_entries_of_one_contact_are_linked_once(self):
        # given
        organization = factories.Organization()
        dataset = legacy_dataset(organization, [legacy_entry(), legacy_entry(fn="ASIAKASPALVELU")])

        # when
        relink()

        # then
        [contact] = migrated_contacts(organization)
        assert stored_entries(dataset["id"]) == [{"organization_contact": contact["id"]}]

    def test_entry_order_is_kept(self):
        # given
        organization = factories.Organization()
        person = legacy_entry(contact_point_type=INDIVIDUAL_TYPE, fn="Matti", has_email="matti@example.com")
        first = legacy_entry(fn="Ensimmäinen", has_email="first@example.com")
        last = legacy_entry(fn="Viimeinen", has_email="last@example.com")
        dataset = legacy_dataset(organization, [first, person, last])

        # when
        relink()

        # then
        ids = {c["has_email"]: c["id"] for c in migrated_contacts(organization)}
        assert stored_entries(dataset["id"]) == [
            {"organization_contact": ids["first@example.com"]},
            person,
            {"organization_contact": ids["last@example.com"]},
        ]

    @pytest.mark.parametrize("state", ["private", "draft", "deleted"])
    def test_datasets_in_every_state_are_relinked(self, state):
        # given
        organization = factories.Organization()
        kwargs = {"private": True} if state == "private" else {"state": "draft"} if state == "draft" else {}
        dataset = legacy_dataset(organization, [legacy_entry()], **kwargs)
        if state == "deleted":
            helpers.call_action("package_delete", id=dataset["id"])

        # when
        relink()

        # then
        [contact] = migrated_contacts(organization)
        assert stored_entries(dataset["id"]) == [{"organization_contact": contact["id"]}]

    def test_second_run_changes_nothing(self):
        # given
        organization = factories.Organization()
        person = legacy_entry(contact_point_type=INDIVIDUAL_TYPE, fn="Matti", has_email="matti@example.com")
        dataset = legacy_dataset(organization, [legacy_entry(), person])
        relink()
        entries_after_first = stored_entries(dataset["id"])

        # when
        summary = relink()

        # then
        assert stored_entries(dataset["id"]) == entries_after_first
        assert len(migrated_contacts(organization)) == 1
        assert (summary.datasets_relinked, summary.contacts_created, summary.contacts_reused) == (0, 0, 0)
        assert summary.named_persons_left == 1

    def test_dry_run_counts_like_a_real_run_and_keeps_nothing(self):
        # given
        organization = factories.Organization()
        one = legacy_dataset(organization, [legacy_entry()])
        legacy_dataset(organization, [legacy_entry(fn="asiakaspalvelu")])
        entries_before = stored_entries(one["id"])

        # when
        dry = relink(dry_run=True)

        # then
        assert stored_entries(one["id"]) == entries_before
        assert migrated_contacts(organization) == []
        real = relink()
        assert (dry.datasets_relinked, dry.contacts_created, dry.contacts_reused) == (
            real.datasets_relinked,
            real.contacts_created,
            real.contacts_reused,
        ) == (2, 1, 1)

    def test_relinked_datasets_are_reindexed_and_keep_their_modification_time(self):
        # given
        organization = factories.Organization()
        dataset = legacy_dataset(organization, [legacy_entry(fn="Vanha", has_email="old@example.com")])
        modified_before = model.Package.get(dataset["id"]).metadata_modified

        # when
        relink()
        [contact] = migrated_contacts(organization)
        helpers.call_action(
            "organization_contact_update", id=contact["id"], fn="Uusi", has_email="new@example.com"
        )

        # then
        found = helpers.call_action("package_search", fq=f'id:"{dataset["id"]}"')["results"][0]
        assert found["contact_point"][0]["has_email"] == "new@example.com"
        assert model.Package.get(dataset["id"]).metadata_modified == modified_before

    def test_linked_only_dataset_is_not_counted(self):
        # given
        organization = factories.Organization()
        linked_dataset(organization)

        # when
        summary = relink()

        # then
        assert (summary.datasets_scanned, summary.datasets_relinked) == (0, 0)

    def test_summary_counts(self):
        # given
        organization = factories.Organization()
        person = legacy_entry(contact_point_type=INDIVIDUAL_TYPE, fn="Matti", has_email="matti@example.com")
        legacy_dataset(organization, [legacy_entry(locality="Helsinki"), person])
        legacy_dataset(organization, [legacy_entry(locality="Tampere"), legacy_entry(fn="Data", has_email="data@example.com")])
        legacy_dataset(organization, [legacy_entry(has_email=None)])

        # when
        summary = relink()

        # then
        assert summary.datasets_scanned == 3
        assert summary.datasets_relinked == 2
        assert (summary.contacts_created, summary.contacts_reused) == (2, 1)
        assert (summary.conflicts, summary.named_persons_left, summary.invalid_entries) == (1, 1, 1)

    def test_a_failing_dataset_is_left_unchanged_and_the_others_are_relinked(self, cli):
        # given
        organization = factories.Organization()
        failing = legacy_dataset(organization, [legacy_entry(fn="Rikki", has_email="broken@example.com")])
        working = legacy_dataset(organization, [legacy_entry()])
        entries_before = stored_entries(failing["id"])
        original = OrganizationContactRepository.rewrite_contact_point

        def rewrite(repository, dataset_id, entries):
            if dataset_id == failing["id"]:
                raise RuntimeError("simulated failure")
            return original(repository, dataset_id, entries)

        # when
        with mock.patch.object(OrganizationContactRepository, "rewrite_contact_point", rewrite):
            result = cli.invoke(ckan, ["digitraffic-core", "contact-points", "relink"])

        # then
        assert result.exit_code == 1
        assert "Datasets failed (left unchanged): 1" in result.output
        assert failing["name"] in result.output
        assert stored_entries(failing["id"]) == entries_before
        assert [c["has_email"] for c in migrated_contacts(organization)] == ["info@example.com"]
        assert stored_entries(working["id"]) == [{"organization_contact": migrated_contacts(organization)[0]["id"]}]

    def test_command_prints_the_summary(self, cli):
        # given
        organization = factories.Organization()
        legacy_dataset(organization, [legacy_entry()])

        # when
        result = cli.invoke(ckan, ["digitraffic-core", "contact-points", "relink", "--dry-run"])

        # then
        assert result.exit_code == 0, result.output
        assert "created" in result.output.lower()
        assert migrated_contacts(organization) == []
