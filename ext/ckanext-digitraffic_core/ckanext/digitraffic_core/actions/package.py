from typing import Callable
from ckan import model
from ckan.lib import search
from ckan.types import ActionResult, Context, DataDict, Schema
import ckan.plugins.toolkit as toolkit
import uuid
import logging
from ckanext.digitraffic_core.actions.dataset import (
    handle_related_resource_upsert,
    keep_stored_is_referenced_by,
    stored_ids,
    stored_package,
)
from ckanext.digitraffic_core.actions.package_transaction import PackageTransaction
from ckanext.digitraffic_core.organization_contacts.contact_point_entries import ContactPointEntries
from ckanext.digitraffic_core.orm_model.dataset_contact_point_dao import DatasetContactPointDao
from ckanext.digitraffic_core.orm_model.organization_contact_repository import (
    OrganizationContactRepository,
)



log = logging.getLogger(__name__)

_CREATE_KEY_VALUE = str(uuid.uuid4())
# The id of the dataset package_create has just inserted, while it renames it.
_CREATED_DATASET_KEY = "digitraffic_core_created_dataset"


def _contact_points_as_links(data_dict: DataDict) -> None:
    """
    Keep only the organisation-contact link of each contact point an API client sends (T25).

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


@toolkit.chained_action
def package_update(
    original_action: Callable, context: Context, data_dict: DataDict
) -> ActionResult.PackageUpdate:
    # prevent user from updating 'name' (in practice the url) of package
    if (context.get("create_in_process") != _CREATE_KEY_VALUE and
        "name" in data_dict):
        del data_dict["name"]
    _contact_points_as_links(data_dict)
    stored = stored_package(context["session"], data_dict.get("id"))
    keep_stored_is_referenced_by(context, data_dict, stored)
    # A dataset being created had no references; its stored ones are those it is created with.
    if stored is None or context.get(_CREATED_DATASET_KEY) == stored.id:
        previous_related_resources = set()
    else:
        previous_related_resources = set(stored_ids(stored, "related_resource"))
    transaction = PackageTransaction(context)
    try:
        package_id = transaction.call(original_action, data_dict)
        saved_data = toolkit.get_action("package_show")(
            {"user": context.get("user"), "ignore_auth": True, "use_cache": False}, {"id": package_id}
        )
        handle_related_resource_upsert(
            package_id, saved_data.get("related_resource", []), previous_related_resources, context
        )
        return transaction.complete(package_id)
    except Exception as e:
        log.error("Error during package update: %s", e)
        transaction.abort()
        raise e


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
def package_owner_org_update(
    original_action: Callable, context: Context, data_dict: DataDict
) -> ActionResult.PackageOwnerOrgUpdate:
    """
    Moving a dataset to another organisation removes its links to the old organisation's contacts
    (T25): the dataset's next save then requires a contact of its new organisation.

    `package_update` calls this action after saving validated links (with `defer_commit`); on its
    own (API) the action is not validated, so the links are cleaned here, committed and re-indexed.
    """
    result = original_action(context, data_dict)
    package = model.Package.get(data_dict.get("id", ""))
    if package is None:
        return result
    repository = OrganizationContactRepository(context["session"])
    entries = ContactPointEntries.from_extras(package.extras)
    own = set(entries.links().belonging_to(repository.contacts_by_id(entries.contact_ids), package.owner_org))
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
        context.pop(_CREATED_DATASET_KEY, None)
