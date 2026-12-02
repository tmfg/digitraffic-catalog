import logging
import uuid
from dataclasses import dataclass
from typing import Callable, Optional

import ckan.plugins.toolkit as toolkit
from ckan import authz, model
from ckan.lib import search
from ckan.types import ActionResult, Context, DataDict, Schema
from ckanext.digitraffic_core.actions.dataset import (
    handle_related_resource_upsert,
    keep_stored_is_referenced_by,
    stored_ids,
    stored_package,
)
from ckanext.digitraffic_core.actions.package_transaction import PackageTransaction
from ckanext.digitraffic_core.organization_contacts.contact_point_entries import (
    ContactPointEntries,
)
from ckanext.digitraffic_core.orm_model.dataset_contact_point_dao import (
    DatasetContactPointDao,
)
from ckanext.digitraffic_core.orm_model.organization_contact_repository import (
    OrganizationContactRepository,
)
from ckanext.digitraffic_core.vaco.converted_resources import (
    conversion_standard,
    lock_dataset,
    log_fields,
)

log = logging.getLogger(__name__)

_CREATE_KEY_VALUE = str(uuid.uuid4())
# The id of the dataset package_create has just inserted, while it renames it.
_CREATED_DATASET_KEY = "digitraffic_core_created_dataset"


def _contact_points_as_links(data_dict: DataDict) -> None:
    """
    Keep only the organisation-contact link of each contact point an API client sends.

    `package_show` returns resolved vCard keys next to the link; a client posting that back must
    not store them. An entry without a link, such as a hand-typed contact, becomes an empty link
    so that it is reported as a missing value.
    """
    entries = data_dict.get("contact_point")
    if isinstance(entries, list):
        data_dict["contact_point"] = [
            {"organization_contact": entry.get("organization_contact") or ""}
            for entry in entries
            if isinstance(entry, dict)
        ]


def _keep_stored_conversions(
    context: Context, package_id: Optional[str], submitted_resources: list
) -> list:
    """
    The resources to save for a dataset: `submitted_resources`, the list sent in this save, with
    every distribution the VACO poll job converted put back as it is stored.

    Saving a dataset (package_update, and package_revise which calls it) replaces its whole list
    of resources, and CKAN checks only that the user may edit the dataset, not each resource. An
    editor could otherwise delete a converted distribution by leaving it out of the list, or
    change it by sending an edited copy. A sysadmin or the poll job (ignore_auth) may change
    them, so their list is saved as sent. So is the list of a dataset not stored yet, which has
    no converted distributions.
    """
    if context.get("ignore_auth") or authz.is_sysadmin(context.get("user")):
        return submitted_resources
    if not package_id:
        return submitted_resources
    try:
        stored_dataset = toolkit.get_action("package_show")(
            {"ignore_auth": True, "use_cache": False}, {"id": package_id}
        )
    except toolkit.ObjectNotFound:
        return submitted_resources
    stored_conversions = {
        resource["id"]: resource
        for resource in stored_dataset.get("resources", [])
        if resource.get("converted_from")
    }
    if not stored_conversions:
        return submitted_resources
    # The user cannot change a converted distribution: each one in their list, even if listed
    # twice, is saved as stored
    resources_to_save = [
        stored_conversions.get(resource.get("id"), resource)
        for resource in submitted_resources or []
    ]
    # Nor delete one by leaving it out of their list: it is added back
    submitted_ids = {resource.get("id") for resource in resources_to_save}
    return resources_to_save + [
        conversion
        for conversion_id, conversion in stored_conversions.items()
        if conversion_id not in submitted_ids
    ]


@dataclass(frozen=True)
class _DroppedConversion:
    conversion_id: str
    original_id: str
    reason: str


def _drop_outdated_conversions(
    package_id: Optional[str], resources_to_save: list, dataset_private: bool
) -> tuple[list, list[_DroppedConversion]]:
    """
    Removes from `resources_to_save`, the dataset's new list of resources, every conversion the
    VACO poll job made whose original is no longer in that list, or is no longer converted to
    the conversion's standard: its format changed to one that is not converted, or between GTFS
    and NeTEx. When the dataset is private after this save, every conversion is removed, because
    the converted files are served publicly. Returns the remaining list and the conversions
    removed.

    CKAN deletes or edits a resource by saving its dataset with the changed list, so this deletes
    the conversions in the same save. After a switch between GTFS and NeTEx, or once the dataset
    is public again, the next conversion adds a new one.
    """
    stored_package_model = model.Package.get(package_id) if package_id else None
    if stored_package_model is None:
        return resources_to_save, []
    to_save_by_id = {resource.get("id"): resource for resource in resources_to_save}

    dropped = []
    for stored_resource in stored_package_model.resources:
        original_id = stored_resource.extras.get("converted_from")
        if not original_id:
            continue
        original = to_save_by_id.get(original_id)
        converted_standard = stored_resource.extras.get("mobility_data_standard")
        if dataset_private:
            reason = "its dataset is private"
        elif original is None:
            reason = "its original was deleted"
        elif conversion_standard(original) != converted_standard:
            reason = "its original's format changed"
        else:
            continue
        dropped.append(_DroppedConversion(stored_resource.id, original_id, reason))

    dropped_ids = {conversion.conversion_id for conversion in dropped}
    return [
        resource
        for resource in resources_to_save
        if resource.get("id") not in dropped_ids
    ], dropped


def _has_conversions(stored_package_model: Optional[model.Package]) -> bool:
    return stored_package_model is not None and any(
        (resource.extras or {}).get("converted_from")
        for resource in stored_package_model.resources
    )


def _log_deleted_conversions(
    package_id: str, dropped: list[_DroppedConversion]
) -> None:
    for conversion in dropped:
        log.info(
            "Resource %s converted from resource %s in dataset %s: deleted, %s",
            conversion.conversion_id,
            conversion.original_id,
            package_id,
            conversion.reason,
            extra=log_fields("deleted", conversion.original_id, package_id),
        )


@toolkit.chained_action
def package_update(
    original_action: Callable, context: Context, data_dict: DataDict
) -> ActionResult.PackageUpdate:
    # prevent user from updating 'name' (in practice the url) of package
    if context.get("create_in_process") != _CREATE_KEY_VALUE and "name" in data_dict:
        del data_dict["name"]
    _contact_points_as_links(data_dict)
    # Before reading the stored dataset: the VACO poll job holds this lock while it publishes a
    # converted file, so a save that makes the dataset private sees, and removes, that conversion
    lock_dataset(data_dict.get("id"))
    stored = stored_package(data_dict.get("id"))
    keep_stored_is_referenced_by(context, data_dict, stored)
    # A dataset being created had no references; its stored ones are those it is created with.
    if stored is None or context.get(_CREATED_DATASET_KEY) == stored.id:
        previous_related_resources = set()
    else:
        previous_related_resources = set(stored_ids(stored, "related_resource"))
    dropped: list[_DroppedConversion] = []
    # When the saved data has no `private` field, CKAN keeps the dataset's stored visibility
    # (its schema ignores a missing value), so read it from the stored dataset
    dataset_private = (
        toolkit.asbool(data_dict["private"])
        if "private" in data_dict
        else bool(stored and stored.private)
    )
    if (
        "resources" not in data_dict
        and dataset_private
        and _has_conversions(stored)
    ):
        # The dataset's edit form saves without a resource list, and CKAN then leaves the stored
        # resources untouched. Put the stored list into this save, so that the conversions can be
        # removed from it below.
        data_dict["resources"] = toolkit.get_action("package_show")(
            {"ignore_auth": True, "use_cache": False}, {"id": stored.id}
        )["resources"]
    if "resources" in data_dict:
        resources_to_save = _keep_stored_conversions(
            context, data_dict.get("id"), data_dict["resources"]
        )
        data_dict["resources"], dropped = _drop_outdated_conversions(
            data_dict.get("id"), resources_to_save, dataset_private
        )
    transaction = PackageTransaction(context)
    try:
        package_id = transaction.call(original_action, data_dict)
        saved_data = toolkit.get_action("package_show")(
            {"user": context.get("user"), "ignore_auth": True, "use_cache": False},
            {"id": package_id},
        )
        handle_related_resource_upsert(
            package_id,
            saved_data.get("related_resource", []),
            previous_related_resources,
            context,
        )
        result = transaction.complete(package_id)
    except Exception as e:
        log.error("Error during package update: %s", e)
        transaction.abort()
        raise e
    _log_deleted_conversions(package_id, dropped)
    return result


@toolkit.chained_action
def package_patch(
    original_action: Callable, context: Context, data_dict: DataDict
) -> ActionResult.PackagePatch:
    # prevent user from updating 'name' (in practice the url) of package
    if context.get("create_in_process") != _CREATE_KEY_VALUE and "name" in data_dict:
        del data_dict["name"]
    transaction = PackageTransaction(context)
    try:
        package_id = transaction.call(original_action, data_dict)
        return transaction.complete(package_id)
    except Exception as e:
        log.error("Error during package patch: %s", e)
        transaction.abort()
        raise e


@toolkit.chained_action
def package_owner_org_update(
    original_action: Callable, context: Context, data_dict: DataDict
) -> ActionResult.PackageOwnerOrgUpdate:
    """
    Moving a dataset to another organisation removes its links to the old organisation's contacts:
    the dataset's next save then requires a contact of its new organisation.

    `package_update` calls this action after saving validated links (with `defer_commit`); on its
    own (API) the action is not validated, so the links are cleaned here, committed and re-indexed.
    """
    result = original_action(context, data_dict)
    package = model.Package.get(data_dict.get("id", ""))
    if package is None:
        return result
    repository = OrganizationContactRepository(context["session"])
    entries = ContactPointEntries.from_extras(package.extras)
    own = set(
        entries.links().belonging_to(
            repository.contacts_by_id(entries.contact_ids), package.owner_org
        )
    )
    kept = entries.keeping(own)
    if kept == entries:
        return result
    DatasetContactPointDao(context["session"]).rewrite_contact_point(package.id, kept)
    log.info(
        "Contact point links removed after the dataset moved: dataset_id=%s owner_org=%s removed_links=%s",
        package.id,
        package.owner_org,
        len(entries) - len(kept),
    )
    if not context.get("defer_commit"):
        model.repo.commit()
        search.rebuild(package.id)
    return result


@toolkit.chained_action
def package_create(
    original_action: Callable, context: Context, data_dict: DataDict
) -> ActionResult.PackageCreate:
    """
    This overrides the default package_create action to generate an UUID and use it as the value
    of both 'id' and 'name' (in practice the URL identifier of the dataset).
    First we validate the dataset using the validation function of the extension ckanext-scheming.
    If validation passes, assign id and call original package_create.

    Since we create the id and name ourselves, passing them on to the original action along
    with an invalid data_dict will lead to issues. That is why validation is required also here.
    If the dataset creation form is submitted with corrected data after receiving validation errors,
    _and id or name exists_, package_update will be called instead of package_create.
    In this case, the corresponding package will not be found since it will not have been saved
    in the database yet. This makes it impossible to submit the dataset after
    validation errors, so we validate here first.
    """
    tmp_name = str(uuid.uuid4())
    data_dict["name"] = tmp_name
    _contact_points_as_links(data_dict)
    keep_stored_is_referenced_by(context, data_dict, None)
    context["create_in_process"] = _CREATE_KEY_VALUE
    transaction = PackageTransaction(context)
    try:
        package_id = transaction.call(original_action, data_dict)
        context[_CREATED_DATASET_KEY] = package_id
        toolkit.get_action("package_patch")(
            context, {"id": package_id, "name": package_id}
        )
        return transaction.complete(package_id)
    except Exception as e:
        log.error("Error during package creation: %s", e)
        transaction.abort()
        raise e
    finally:
        del context["create_in_process"]
        context.pop(_CREATED_DATASET_KEY, None)
