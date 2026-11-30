from dataclasses import dataclass
from typing import Callable
from ckan import authz, model
from ckan.types import ActionResult, Context, DataDict, Schema
import ckan.plugins.toolkit as toolkit
import uuid
import logging
from ckanext.digitraffic_core.actions.dataset import handle_related_resource_upsert
from ckanext.digitraffic_core.actions.package_transaction import PackageTransaction
from ckanext.digitraffic_core.vaco.converted_resources import (
    conversion_standard,
    log_fields,
)



log = logging.getLogger(__name__)

_CREATE_KEY_VALUE = str(uuid.uuid4())


def _with_converted_resources(context: Context, data_dict: DataDict) -> list:
    """
    The resources to store in a dataset save, with the VACO-converted resources protected.

    A dataset save (package_update, and package_revise which calls it) replaces the dataset's
    whole list of resources, and CKAN checks only that the user may update the dataset, not the
    per-resource permissions. An editor could otherwise delete a converted resource by leaving it
    out of the list, or change it by sending a changed copy. So unless the save is made by a
    sysadmin or the VACO poll job, each converted resource is stored as it already is: its stored
    version replaces the one in the list, or is added if the list leaves it out.
    """
    resources = data_dict["resources"]
    if context.get("ignore_auth") or authz.is_sysadmin(context.get("user")):
        return resources
    package_id = data_dict.get("id")
    if not package_id:
        return resources
    try:
        stored = toolkit.get_action("package_show")(
            {"ignore_auth": True, "use_cache": False}, {"id": package_id}
        )
    except toolkit.ObjectNotFound:
        return resources
    converted = {
        resource["id"]: resource
        for resource in stored.get("resources", [])
        if resource.get("converted_from")
    }
    if not converted:
        return resources
    kept = [converted.pop(resource.get("id"), resource) for resource in resources or []]
    return kept + list(converted.values())


@dataclass(frozen=True)
class _DroppedConversion:
    conversion_id: str
    original_id: str
    reason: str


def _drop_outdated_conversions(
    package_id: str, resources: list
) -> tuple[list, list[_DroppedConversion]]:
    """
    Removes from `resources`, the dataset's new list of resources about to be saved, every
    conversion the VACO poll job made whose original is no longer in that list, or is no longer
    converted to the conversion's standard: its format changed to one that is not converted, or
    between GTFS and NeTEx. Returns the remaining list and the conversions removed.

    CKAN deletes or edits a resource by saving its dataset with the changed list, so this deletes
    the conversions in the same save. After a switch between GTFS and NeTEx, the next conversion
    adds a new one.
    """
    package = model.Package.get(package_id) if package_id else None
    if package is None:
        return resources, []
    new_list_by_id = {resource.get("id"): resource for resource in resources}

    dropped = []
    for stored_resource in package.resources:
        original_id = stored_resource.extras.get("converted_from")
        if not original_id:
            continue
        original = new_list_by_id.get(original_id)
        converted_standard = stored_resource.extras.get("mobility_data_standard")
        if original is None:
            reason = "its original was deleted"
        elif conversion_standard(original) != converted_standard:
            reason = "its original's format changed"
        else:
            continue
        dropped.append(_DroppedConversion(stored_resource.id, original_id, reason))

    dropped_ids = {conversion.conversion_id for conversion in dropped}
    return [
        resource for resource in resources if resource.get("id") not in dropped_ids
    ], dropped


def _log_deleted_conversions(package_id: str, dropped: list[_DroppedConversion]) -> None:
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
    if (context.get("create_in_process") != _CREATE_KEY_VALUE and
        "name" in data_dict):
        del data_dict["name"]
    dropped: list[_DroppedConversion] = []
    if "resources" in data_dict:
        resources = _with_converted_resources(context, data_dict)
        data_dict["resources"], dropped = _drop_outdated_conversions(
            data_dict.get("id"), resources
        )
    transaction = PackageTransaction(context)
    try:
        package_id = transaction.call(original_action, data_dict)
        saved_data = toolkit.get_action("package_show")(
            {"user": context.get("user"), "ignore_auth": True, "use_cache": False}, {"id": package_id}
        )
        handle_related_resource_upsert(package_id, saved_data.get("related_resource", []), context)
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
    if (context.get("create_in_process") != _CREATE_KEY_VALUE and
        "name" in data_dict):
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
    context["create_in_process"] = _CREATE_KEY_VALUE
    transaction = PackageTransaction(context)
    try:
        package_id = transaction.call(original_action, data_dict)
        toolkit.get_action('package_patch')(context, {
            "id": package_id,
            "name": package_id
        })
        return transaction.complete(package_id)
    except Exception as e:
        log.error("Error during package creation: %s", e)
        transaction.abort()
        raise e
    finally:
        del context["create_in_process"]
