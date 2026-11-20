import logging
from datetime import datetime, timezone
from typing import Any

from ckan import model
from ckan.lib import plugins as lib_plugins
from ckan.plugins import toolkit

log = logging.getLogger(__name__)

STANDARD = "https://w3id.org/mobilitydcat-ap/mobility-data-standard/"
# What each VACO conversion produces
CONVERTED = {
    "gtfs2netex.fintraffic": {
        "name": "NeTEx",
        "format": "ZIP",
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
        toolkit.get_action("resource_patch")(
            dict(context), {"id": existing["id"], **changes}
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
    return {
        "url": url,
        "format": converted["format"],
        "mobility_data_standard": converted["mobility_data_standard"],
        "name_translated": {
            "fi": f"{name} – muunnettu tiedosto",
            "sv": f"{name} – konverterad fil",
            "en": f"{name} – converted file",
        },
        "converted_from": source["id"],
        **{key: source.get(key) or "" for key in COPIED_FIELDS},
    }


def _site_context() -> dict[str, Any]:
    site_user = toolkit.get_action("get_site_user")({"ignore_auth": True}, {})
    return {"user": site_user["name"], "ignore_auth": True}


def dataset_errors(source_resource_id: str) -> dict[str, Any]:
    """The reasons the source distribution's dataset cannot be saved as it is, for example a
    missing English title. Adding a distribution saves the whole dataset, so it fails for the
    same reasons."""
    context = _site_context()
    source = toolkit.get_action("resource_show")(
        dict(context), {"id": source_resource_id}
    )
    package = toolkit.get_action("package_show")(
        dict(context, for_update=True, use_cache=False), {"id": source["package_id"]}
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


def converted_file_name(source_resource_id: str, conversion: str) -> str:
    """The name of the converted file: the organisation, dataset and source distribution, and the
    format the file is in."""
    resource = model.Resource.get(source_resource_id)
    if resource is None:
        raise toolkit.ObjectNotFound(f"Resource {source_resource_id} not found")
    package = resource.package
    organization = model.Group.get(package.owner_org) if package.owner_org else None
    organization_name = organization.name if organization else "no-organization"
    file_format = CONVERTED[conversion]["name"].lower()
    return f"{organization_name}_{package.id}_{source_resource_id}_{file_format}.zip"


def file_url(key: str) -> str:
    """The address the catalog's CloudFront serves a stored file from."""
    return f"{toolkit.config.get('ckan.site_url').rstrip('/')}/{key}"
