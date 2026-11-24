import json
from typing import Any, Optional

from ckan.types import AlchemySession, Context, DataDict
from ckan.plugins.toolkit import get_action
from ckan.model.package import Package

# Set by the reference bookkeeping to the id of the dataset whose `is_referenced_by` it writes.
_REFERENCE_UPDATE_KEY = "digitraffic_core_reference_update"
_ABSENT = object()


def stored_package(session: AlchemySession, dataset_ref: Any) -> Optional[Package]:
    """
    The stored dataset named by `dataset_ref` (an id or a name), or `None`.
    """
    if not isinstance(dataset_ref, str) or not dataset_ref:
        return None
    return session.get(Package, dataset_ref) or session.query(Package).filter(Package.name == dataset_ref).first()


def stored_ids(package: Optional[Package], key: str) -> list[str]:
    """
    The dataset ids stored in the package's `key` extra; none for an unreadable value.
    """
    raw = (package.extras or {}).get(key) if package is not None else None
    try:
        values = json.loads(raw) if raw else []
    except (TypeError, ValueError):
        return []
    return [value for value in values if isinstance(value, str)] if isinstance(values, list) else []


def keep_stored_is_referenced_by(context: Context, data_dict: DataDict, package: Optional[Package]) -> None:
    """
    `is_referenced_by` is written only by the reference bookkeeping; a value from anyone else is
    replaced with the stored one.
    """
    if package is not None and context.get(_REFERENCE_UPDATE_KEY) == package.id:
        return
    stored = stored_ids(package, "is_referenced_by")
    if stored:
        data_dict["is_referenced_by"] = stored
    else:
        data_dict.pop("is_referenced_by", None)

def _existing_is_referenced_by(session: AlchemySession, related_resource_id: str) -> AlchemySession.query:
    is_referenced_by_row = (session.query(Package)
    .with_entities(Package.extras["is_referenced_by"].astext)
    .filter(Package.id == related_resource_id)
    .first())
    if not is_referenced_by_row or is_referenced_by_row[0] is None:
        return None
    return json.loads(is_referenced_by_row[0])

def _update_is_referenced_by(context: Context, related_resource_id: str, new_is_referenced_by: list[str]):
    """
    Update the is_referenced_by for the referred dataset.

    Using package_update action to update the is_referenced_by field as it updates caches, does validation and more
    """
    referred_dataset = get_action("package_show")(
        context,
        {"id": related_resource_id},
    )
    referred_dataset["is_referenced_by"] = new_is_referenced_by
    previous = context.get(_REFERENCE_UPDATE_KEY, _ABSENT)
    context[_REFERENCE_UPDATE_KEY] = referred_dataset["id"]
    try:
        get_action("package_update")(context, referred_dataset)
    finally:
        if previous is _ABSENT:
            context.pop(_REFERENCE_UPDATE_KEY, None)
        else:
            context[_REFERENCE_UPDATE_KEY] = previous

def add_reference_to_referred_dataset(context: Context, dataset_id: str, related_resource_id: str, session: AlchemySession):
    """
    Add a reference to the referred dataset.
    """
    existing_is_referenced_by = _existing_is_referenced_by(session, related_resource_id)
    if existing_is_referenced_by:
        referenced_by = existing_is_referenced_by
    else:
        referenced_by = []
    referenced_by.append(dataset_id)
    _update_is_referenced_by(context, related_resource_id, referenced_by)

def remove_reference_from_referred_dataset(context: Context, dataset_id: str, related_resource_id: str, session: AlchemySession):
    """
    Remove a reference from the referred dataset.
    """
    existing_is_referenced_by = _existing_is_referenced_by(session, related_resource_id)
    if existing_is_referenced_by:
        if dataset_id in existing_is_referenced_by:
            _update_is_referenced_by(context, related_resource_id, [ref for ref in existing_is_referenced_by if ref != dataset_id])

def handle_related_resource_upsert(
    dataset_id: str, related_resources: list[str], previous_related_resources: set[str], context: Context
):
    """
    Handle the related resources state in the database.

    When some dataset references other datasets, by using the related_resource field,
    we also need to update the is_referenced_by field of the referred datasets. What changed is
    worked out from the dataset's own `related_resource` before the save, never from other
    datasets' `is_referenced_by`.
    """
    session = context["session"]

    old_related_resources = previous_related_resources
    new_related_resources = set(related_resources)
    related_resources_to_add = new_related_resources - old_related_resources
    related_resources_to_remove = old_related_resources - new_related_resources

    for related_resource in related_resources_to_add:
        add_reference_to_referred_dataset(context, dataset_id, related_resource, session)

    for related_resource in related_resources_to_remove:
        remove_reference_from_referred_dataset(context, dataset_id, related_resource, session)
