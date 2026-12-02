import logging
from datetime import datetime, timezone
from typing import Any, Optional

from ckan import model
from ckan.lib import plugins as lib_plugins
from ckan.plugins import toolkit
from ckanext.digitraffic_core.vaco.converted_files import ResourceInDataset, file_key
from ckanext.digitraffic_core.vaco.resources import vaco_format
from ckanext.digitraffic_core.vaco.submit import CONVERSION_RULES
from sqlalchemy import text

log = logging.getLogger(__name__)


def lock_dataset(dataset_ref: Any) -> Optional[tuple[str, bool]]:
    """Locks the dataset's row until the current database transaction ends, and returns its
    state and whether it is private, as committed by then. None when there is no such dataset.

    Used to stop a converted file from being published for a dataset that has just been made
    private. After downloading the file from VACO, the poll job takes this lock, checks that the
    dataset is still public, uploads the file and saves the converted distribution, and only
    then releases the lock. A dataset save (package_update) takes the same lock first, so it
    either runs before the poll job's check, which then sees the dataset as private and
    publishes nothing, or waits until the distribution is saved and then removes it."""
    if not isinstance(dataset_ref, str):
        return None
    # Plain SQL: SQLAlchemy could return the values of an object it had already loaded
    row = model.Session.execute(
        text(
            "SELECT state, private FROM package WHERE id = :ref OR name = :ref FOR UPDATE"
        ),
        {"ref": dataset_ref},
    ).first()
    return (row.state, bool(row.private)) if row else None

STANDARD = "https://w3id.org/mobilitydcat-ap/mobility-data-standard/"
CONVERTED = {
    "gtfs2netex.fintraffic": {
        "name": "NeTEx",
        "format": "XML",
        "mobility_data_standard": STANDARD + "netex",
    },
    "netex2gtfs.entur": {
        "name": "GTFS",
        "format": "GTFS",
        "mobility_data_standard": STANDARD + "gtfs",
    },
}
# The terms of use are the same as the source's, because the converted file is the same data
COPIED_FIELDS = ("rights_type", "license_id", "license_text")
# Every converted file is fetched from the catalog's own address over HTTPS
DELIVERY_FIELDS = {
    "communication_method": "https://w3id.org/mobilitydcat-ap/communication-method/pull",
    "application_layer_protocol": (
        "https://w3id.org/mobilitydcat-ap/application-layer-protocol/http-https"
    ),
}


def conversion_standard(original: dict[str, Any]) -> Optional[str]:
    """The mobility data standard of the conversion made from `original`, or None when it is not
    converted, for example because it is neither GTFS nor NeTEx."""
    rule = CONVERSION_RULES.get(vaco_format(original))
    return CONVERTED[rule]["mobility_data_standard"] if rule else None


def is_still_converted_by(source_resource_id: str, conversion: str) -> bool:
    """Whether the source resource, as it is now, is still converted by `conversion`. Its format
    may have changed after it was sent to VACO."""
    source = toolkit.get_action("resource_show")(
        _site_context(), {"id": source_resource_id}
    )
    return (
        conversion_standard(source) == CONVERTED[conversion]["mobility_data_standard"]
    )


def upsert_converted_resource(
    source_resource_id: str,
    conversion: str,
    url: str,
    file_changed: bool,
) -> str:
    """Adds the converted distribution to the source distribution's dataset, or updates the one
    added earlier. Returns its id.

    `file_changed` tells whether the converted file differs from the previous one; it then gets a
    new `last_modified` time, so that harvesters see the change. Otherwise the distribution is
    updated only when one of its fields is out of date.
    """
    context = _site_context()
    source = toolkit.get_action("resource_show")(
        dict(context), {"id": source_resource_id}
    )
    package = toolkit.get_action("package_show")(
        dict(context), {"id": source["package_id"]}
    )
    fields = _fields(source, conversion, url)
    existing = next(
        (
            resource
            for resource in package.get("resources", [])
            if resource.get("converted_from") == source_resource_id
        ),
        None,
    )
    now = datetime.now(timezone.utc).isoformat()

    if existing is None:
        created = toolkit.get_action("resource_create")(
            dict(context),
            {
                "package_id": source["package_id"],
                **{key: value for key, value in fields.items() if value},
                "last_modified": now,
            },
        )
        log.info(
            "Resource %s converted from resource %s in dataset %s: added",
            created["id"],
            source_resource_id,
            source["package_id"],
            extra=log_fields("added", source["id"], source["package_id"]),
        )
        return created["id"]

    changes = {
        key: value
        for key, value in fields.items()
        if (existing.get(key) or "") != value
    }
    if file_changed:
        changes["last_modified"] = now
    if changes:
        # Not resource_patch: it reads the dataset without the use_cache setting, so from a
        # possibly out-of-date search index, and saves that copy over the database
        toolkit.get_action("resource_update")(
            dict(context), {**existing, **changes}
        )
    log.info(
        "Resource %s converted from resource %s in dataset %s: %s",
        existing["id"],
        source_resource_id,
        source["package_id"],
        f"updated {', '.join(sorted(changes))}" if changes else "unchanged",
        extra=log_fields(
            "updated" if changes else "unchanged", source["id"], source["package_id"]
        ),
    )
    return existing["id"]


def log_fields(outcome: str, resource_id: str, dataset_id: str) -> dict[str, str]:
    """Fields the deployed log formatter writes on their own, for searching in OpenSearch.
    `resource_id` is the resource the file was converted from."""
    return {
        "conversion_outcome": outcome,
        "resource_id": resource_id,
        "dataset_id": dataset_id,
    }


def _fields(source: dict[str, Any], conversion: str, url: str) -> dict[str, Any]:
    converted = CONVERTED[conversion]
    name = converted["name"]
    source_names = source.get("name_translated") or {}

    def source_name(language: str) -> str:
        return (
            source_names.get(language)
            or source_names.get("en")
            or source_names.get("fi")
            or source["id"]
        )

    return {
        "url": url,
        "format": converted["format"],
        "mobility_data_standard": converted["mobility_data_standard"],
        "name_translated": {
            "fi": f"{name} – muunnettu tiedosto",
            "sv": f"{name} – konverterad fil",
            "en": f"{name} – converted file",
        },
        "description_translated": {
            "fi": f"Muunnettu automaattisesti jakelusta {source_name('fi')}.",
            "sv": f"Automatiskt konverterad från distributionen {source_name('sv')}.",
            "en": f"Converted automatically from the resource {source_name('en')}.",
        },
        **DELIVERY_FIELDS,
        "converted_from": source["id"],
        **{key: source.get(key) or "" for key in COPIED_FIELDS},
    }


def _site_context() -> dict[str, Any]:
    """Reads datasets from the database, not the search index: resource_create and
    resource_update save the dataset they read, so an out-of-date index copy would undo recent
    changes, such as making the dataset private."""
    site_user = toolkit.get_action("get_site_user")({"ignore_auth": True}, {})
    return {"user": site_user["name"], "ignore_auth": True, "use_cache": False}


def dataset_errors(source_resource_id: str) -> dict[str, Any]:
    """The reasons the source distribution's dataset cannot be saved as it is, for example a
    missing English title. Adding a distribution saves the whole dataset, so it fails for the
    same reasons.

    Nothing is saved: package_update is not called. The stored dataset is only run through the
    same validation package_update runs, and the errors are returned."""
    source = toolkit.get_action("resource_show")(
        _site_context(), {"id": source_resource_id}
    )
    return dataset_errors_by_id(source["package_id"])


def dataset_errors_by_id(dataset_id: str) -> dict[str, Any]:
    """Like dataset_errors, for the dataset with the id `dataset_id`."""
    context = _site_context()
    package = toolkit.get_action("package_show")(
        dict(context, for_update=True), {"id": dataset_id}
    )
    package_model = model.Package.get(package["id"])
    package_plugin = lib_plugins.lookup_package_plugin(package_model.type)
    _, errors = lib_plugins.plugin_validate(
        package_plugin,
        dict(context, package=package_model, model=model, session=model.Session),
        package,
        package_plugin.update_package_schema(),
        "package_update",
    )
    return errors


def converted_file_key(source_resource_id: str, conversion: str) -> str:
    """Where today's conversion of the source resource is stored in the bucket."""
    resource = model.Resource.get(source_resource_id)
    if resource is None:
        raise toolkit.ObjectNotFound(f"Resource {source_resource_id} not found")
    return file_key(
        ResourceInDataset(resource.package_id, source_resource_id),
        datetime.now(timezone.utc).date(),
        CONVERTED[conversion]["name"].lower(),
    )


def file_url(key: str) -> str:
    """The address the catalog's CloudFront serves a stored file from."""
    return f"{toolkit.config.get('ckan.site_url').rstrip('/')}/{key}"


def converted_resource_url(source_resource_id: str) -> Optional[str]:
    """The address of the conversion made earlier from the source resource, or None when it has
    none."""
    source = model.Resource.get(source_resource_id)
    if source is None:
        return None
    return next(
        (
            resource.url
            for resource in source.package.resources
            if (resource.extras or {}).get("converted_from") == source_resource_id
        ),
        None,
    )
