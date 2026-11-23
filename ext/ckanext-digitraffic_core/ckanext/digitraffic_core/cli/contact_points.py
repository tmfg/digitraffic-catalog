"""`ckan digitraffic-core contact-points relink`: the one-off move of LDK's existing dataset contact
points into organisation contacts (not the FINAP migration)."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

import click
from ckan import model
from ckan.lib import search
from ckanext.digitraffic_core.organization_contacts.exceptions import (
    InvalidOrganizationContact,
    PersonalContactPoint,
)
from ckanext.digitraffic_core.organization_contacts.organization_contact import OrganizationContact
from ckanext.digitraffic_core.orm_model.organization_contact_repository import (
    LINK_KEY,
    LegacyDataset,
    OrganizationContactRepository,
    is_link,
    legacy_contact_point,
)

log = logging.getLogger(__name__)


@dataclass
class RelinkingSummary:
    """
    What one relinking run did: counts, and one line per entry or dataset that needs attention.

    Lines name datasets, organisations and fields, never contact values.
    """

    datasets_scanned: int = 0
    datasets_relinked: int = 0
    datasets_without_organization: int = 0
    datasets_failed: int = 0
    reindex_failures: int = 0
    contacts_created: int = 0
    contacts_reused: int = 0
    conflicts: int = 0
    named_persons_left: int = 0
    invalid_entries: int = 0
    lines: list[str] = field(default_factory=list)

    @property
    def failed(self) -> bool:
        return self.datasets_failed > 0 or self.reindex_failures > 0

    def add(self, other: RelinkingSummary) -> None:
        """
        Count in the outcome of one dataset.
        """
        for name, value in vars(other).items():
            if name == "lines":
                self.lines.extend(value)
            else:
                setattr(self, name, getattr(self, name) + value)

    def as_text(self) -> str:
        """
        The summary as printed by the command.
        """
        counts = [
            f"Datasets with inline contact points: {self.datasets_scanned}",
            f"Datasets relinked: {self.datasets_relinked}",
            f"Datasets without an organization (skipped): {self.datasets_without_organization}",
            f"Datasets failed (left unchanged): {self.datasets_failed}",
            f"Re-index failures: {self.reindex_failures}",
            f"Organization contacts created: {self.contacts_created}",
            f"Organization contacts reused: {self.contacts_reused}",
            f"Conflicting duplicates (first value kept): {self.conflicts}",
            f"Named persons left for manual handling: {self.named_persons_left}",
            f"Invalid entries left for manual handling: {self.invalid_entries}",
        ]
        return "\n".join(counts + self.lines)


class ContactPointRelinking:
    """
    Moves inline dataset contact points into the owning organisation's contacts, deduplicated by
    identity, and links the datasets to them.

    Named-person and invalid entries are left as they are. Each dataset runs in a savepoint: one
    that fails is rolled back, listed and the run goes on. A real run commits and re-indexes each
    dataset as it goes; with `dry_run` everything runs in one transaction that is rolled back, so
    the counts are those of a real run.
    """

    def __init__(self, repository: OrganizationContactRepository, dry_run: bool):
        self._repository = repository
        self._dry_run = dry_run

    def run(self) -> RelinkingSummary:
        """
        Relink every dataset still in the database and tell what was done.
        """
        summary = RelinkingSummary()
        for dataset in list(self._repository.datasets_with_legacy_contact_points()):
            summary.datasets_scanned += 1
            outcome = RelinkingSummary()
            try:
                with model.Session.begin_nested():
                    relinked = self._relink(dataset, outcome)
            except Exception as error:
                log.exception("Relinking contact points failed: dataset_id=%s", dataset.id)
                summary.datasets_failed += 1
                summary.lines.append(f"Failed, left unchanged: dataset={dataset.name} error={type(error).__name__}")
                continue
            summary.add(outcome)
            if not relinked:
                continue
            summary.datasets_relinked += 1
            if not self._dry_run:
                model.repo.commit()
                self._reindex(dataset, summary)
        if self._dry_run:
            model.Session.rollback()
        log.log(
            logging.ERROR if summary.failed else logging.INFO,
            "Contact points relinked: dry_run=%s datasets_scanned=%s datasets_relinked=%s datasets_failed=%s "
            "reindex_failures=%s datasets_without_organization=%s contacts_created=%s contacts_reused=%s "
            "conflicts=%s named_persons_left=%s invalid_entries=%s",
            self._dry_run,
            summary.datasets_scanned,
            summary.datasets_relinked,
            summary.datasets_failed,
            summary.reindex_failures,
            summary.datasets_without_organization,
            summary.contacts_created,
            summary.contacts_reused,
            summary.conflicts,
            summary.named_persons_left,
            summary.invalid_entries,
        )
        return summary

    @staticmethod
    def _reindex(dataset: LegacyDataset, summary: RelinkingSummary) -> None:
        try:
            search.rebuild(dataset.id)
        except Exception as error:
            log.exception("Re-index after relinking contact points failed: dataset_id=%s", dataset.id)
            summary.reindex_failures += 1
            summary.lines.append(f"Relinked but not re-indexed: dataset={dataset.name} error={type(error).__name__}")

    def _relink(self, dataset: LegacyDataset, summary: RelinkingSummary) -> bool:
        if not dataset.owner_org:
            summary.datasets_without_organization += 1
            summary.lines.append(f"Skipped, no organization: dataset={dataset.name}")
            return False
        organization = model.Group.get(dataset.owner_org)
        where = f"dataset={dataset.name} organization={organization.name if organization else dataset.owner_org}"
        entries: list[dict[str, Any]] = []
        linked: set[str] = set()
        changed = False
        for entry in dataset.entries:
            if is_link(entry):
                stored_id = entry[LINK_KEY]
            else:
                stored = self._contact_for(entry, dataset.owner_org, where, summary)
                if stored is None:
                    entries.append(entry)
                    continue
                stored_id = stored.id
                changed = True
            if stored_id not in linked:
                linked.add(stored_id)
                entries.append({LINK_KEY: stored_id})
        if changed:
            self._repository.rewrite_contact_point(dataset.id, entries)
        return changed

    def _contact_for(
        self, entry: dict[str, Any], organization_id: str, where: str, summary: RelinkingSummary
    ) -> OrganizationContact | None:
        try:
            candidate = legacy_contact_point(entry).organization_contact(organization_id)
        except PersonalContactPoint:
            summary.named_persons_left += 1
            summary.lines.append(f"Named person left for manual handling: {where}")
            return None
        except InvalidOrganizationContact as error:
            summary.invalid_entries += 1
            summary.lines.append(f"Invalid entry left for manual handling: {where} field={error.field}")
            return None
        existing = self._repository.contact_with_identity(organization_id, candidate.identity())
        if existing is None:
            summary.contacts_created += 1
            return self._repository.add(candidate)
        summary.contacts_reused += 1
        conflicts = existing.conflicting_fields(candidate)
        if conflicts:
            summary.conflicts += 1
            summary.lines.append(f"Conflicting duplicate, first value kept: {where} fields={','.join(conflicts)}")
        merged = existing.filled_from(candidate)
        return existing if merged == existing else self._repository.update(merged)


@click.group("digitraffic-core", short_help="Digitraffic core commands")
def digitraffic_core():
    pass


@digitraffic_core.group("contact-points", short_help="Dataset contact points")
def contact_points():
    pass


@contact_points.command("relink", short_help="Move inline contact points to organisation contacts")
@click.option("--dry-run", is_flag=True, help="Report what would be done; keep nothing")
def relink(dry_run: bool):
    """
    Move the inline contact points of every dataset into its organisation's contacts and link
    the dataset to them. Named persons and invalid entries are listed and left as they are.
    """
    summary = ContactPointRelinking(OrganizationContactRepository(model.Session), dry_run).run()
    click.echo(summary.as_text())
    if summary.failed:
        raise click.exceptions.Exit(1)


def get_commands() -> list[click.Command]:
    return [digitraffic_core]
