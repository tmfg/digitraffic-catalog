"""Domain tests of `ContactPointEntries`; no CKAN, no database."""

import pytest

from ckanext.digitraffic_core.organization_contacts.contact_point_entries import ContactPointEntries


def test_only_links_are_read_in_entry_order():
    entries = ContactPointEntries.of(
        [{"organization_contact": "b"}, {"fn": "Matti", "has_email": "matti@example.com"}, "x", {"organization_contact": "a"}]
    )

    assert entries.contact_ids == ("b", "a")


@pytest.mark.parametrize("raw", [None, "", "not json", '{"organization_contact": "a"}', "[1, 2]"])
def test_an_unreadable_stored_value_has_no_entries(raw):
    assert ContactPointEntries.from_json(raw) == ContactPointEntries()


def test_keeping_some_links_round_trips_through_json():
    entries = ContactPointEntries.from_extras({"contact_point": '[{"organization_contact": "a"}, {"organization_contact": "b"}]'})

    kept = entries.keeping({"b"})

    assert ContactPointEntries.from_json(kept.to_json()) == ContactPointEntries(("b",))
