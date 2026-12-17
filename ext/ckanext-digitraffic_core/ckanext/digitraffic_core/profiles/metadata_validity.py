"""Whether a dataset's metadata may be published as mobilityDCAT-AP RDF.

A dataset is published as RDF only when it passes the same validation as saving the dataset form.
Datasets written straight into the database skipped that validation and can lack information the
RDF needs."""

from __future__ import annotations

import copy
import logging
from typing import Any, cast

import ckan.plugins.toolkit as toolkit
from ckan import model
from ckan.lib.plugins import lookup_package_plugin, plugin_validate
from ckan.types import Context
from ckanext.scheming.helpers import (
    scheming_field_by_name,
    scheming_get_dataset_schema,
    scheming_language_text,
)

log = logging.getLogger(__name__)

# Search index field. The RDF catalog (catalog.ttl) lists only datasets where it is "true".
METADATA_VALID_FIELD = "metadata_valid"


def metadata_errors(dataset_dict: dict[str, Any]) -> dict[str, Any]:
    """
    The dataset form's validation errors for a dataset as `package_show` returns it with
    `ignore_auth`. The validation requires each contact point's id, and `package_show` keeps the
    ids only with `ignore_auth` or for users who may edit the dataset; see
    `search.contact_point_publication`.
    """
    plugin = lookup_package_plugin(dataset_dict.get("type"))
    context = cast(
        Context,
        {"model": model, "session": model.Session, "ignore_auth": True, "user": ""},
    )
    _, errors = plugin_validate(
        plugin,
        context,
        copy.deepcopy(dataset_dict),
        plugin.update_package_schema(),
        "package_update",
    )
    _add_missing_format_iri_errors(dataset_dict.get("resources") or [], errors)
    return errors


def _add_missing_format_iri_errors(resources: list[dict[str, Any]], errors: dict[str, Any]) -> None:
    """
    Validation fills in a distribution's format IRI from its format label, but only on the
    validated copy; the RDF is built from the stored distribution. A distribution stored without
    the IRI is reported under its format. Saving the distribution with some field changed stores
    the IRI; CKAN skips validation when nothing changed.
    """
    missing = [index for index, resource in enumerate(resources) if not resource.get("format_iri")]
    if not missing:
        return
    resource_errors = list(errors.get("resources") or [])
    resource_errors += [{} for _ in range(len(resources) - len(resource_errors))]
    for index in missing:
        resource_errors[index].setdefault("format", []).append("The format IRI is not stored")
    errors["resources"] = resource_errors


def _dataset_from_database(dataset_id: str) -> dict[str, Any]:
    return toolkit.get_action("package_show")(
        cast(Context, {"ignore_auth": True, "use_cache": False}), {"id": dataset_id}
    )


def is_dataset_metadata_valid(dataset_id: str) -> bool:
    """Whether the stored metadata of the dataset may be published as RDF."""
    return not metadata_errors(_dataset_from_database(dataset_id))


def _field_label(fields: list[dict[str, Any]], key: str) -> str:
    """The form label of the field an error key names, in the current language."""
    field = scheming_field_by_name(fields, key)
    if field:
        return scheming_language_text(field.get("label")) or key
    # A missing language of a multilingual field, such as `notes_translated-en`.
    name, _, language = key.rpartition("-")
    field = scheming_field_by_name(fields, name)
    if field:
        return f"{scheming_language_text(field.get('label')) or name} ({language})"
    return key


def dataset_metadata_problems(dataset_id: str) -> dict[str, Any]:
    """
    What keeps the dataset's metadata from being published, as form labels in the current
    language. `dataset` lists the dataset's own fields that fail validation. `resources` lists
    each resource with failing fields: its id, its name and the labels of those fields. Both
    lists are empty when the metadata may be published.
    """
    dataset = _dataset_from_database(dataset_id)
    errors = metadata_errors(dataset)
    schema = scheming_get_dataset_schema(dataset.get("type")) or {}
    dataset_fields: list[str] = []
    resources: list[dict[str, Any]] = []
    for key, value in errors.items():
        if key != "resources":
            label = _field_label(schema.get("dataset_fields", []), key)
            if label not in dataset_fields:
                dataset_fields.append(label)
            continue
        for resource, resource_errors in zip(dataset.get("resources") or [], value):
            if not resource_errors:
                continue
            resources.append(
                {
                    "id": resource.get("id"),
                    "name": scheming_language_text(resource.get("name_translated"))
                    or resource.get("name")
                    or resource.get("url"),
                    "fields": [
                        _field_label(schema.get("resource_fields", []), resource_key)
                        for resource_key in resource_errors
                    ],
                }
            )
    return {"dataset": dataset_fields, "resources": resources}


def has_valid_metadata(dataset_dict: dict[str, Any]) -> bool:
    """Whether a dataset being indexed passes validation. Logs why when it does not."""
    try:
        errors = metadata_errors(dataset_dict)
    except Exception:
        log.exception(
            "Validating the metadata of a dataset failed: dataset_id=%s",
            dataset_dict.get("id"),
        )
        return False
    if errors:
        log.info(
            "Dataset metadata is incomplete, so the dataset is left out of the RDF catalog: "
            "dataset_id=%s fields=%s",
            dataset_dict.get("id"),
            sorted(errors),
        )
        return False
    return True
