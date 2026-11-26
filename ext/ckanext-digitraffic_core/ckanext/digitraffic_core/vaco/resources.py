from typing import Any, Optional

from ckan import model
from ckan.plugins import toolkit

DATEX2_RESOURCES = "ckanext.digitraffic_core.vaco.datex2_resources"
DATEX2_BUSINESS_ID = "ckanext.digitraffic_core.vaco.datex2_business_id"
MOBILITY_DATA_STANDARD_FORMATS = {
    "https://w3id.org/mobilitydcat-ap/mobility-data-standard/gtfs": "gtfs",
    "https://w3id.org/mobilitydcat-ap/mobility-data-standard/netex": "netex",
    "https://w3id.org/mobilitydcat-ap/mobility-data-standard/gbfs": "gbfs",
}
GTFS_FILE_TYPE = "http://publications.europa.eu/resource/authority/file-type/GTFS"


def vaco_format(resource: dict[str, Any]) -> Optional[str]:
    """The format VACO validates the resource's feed as, or `None` when the resource is not sent."""
    # Only the DATEX II resources listed in the setting are sent, not every DATEX II resource
    if resource.get("id") in toolkit.config.get(DATEX2_RESOURCES, []):
        return "datex2"
    standard_format = MOBILITY_DATA_STANDARD_FORMATS.get(
        resource.get("mobility_data_standard")
    )
    if standard_format:
        return standard_format
    # The file-type vocabulary has GTFS but no NeTEx or GBFS
    if resource.get("format_iri") == GTFS_FILE_TYPE or resource.get("format") == "GTFS":
        return "gtfs"
    return None


def feed_url(resource: dict[str, Any]) -> str:
    return resource.get("download_url") or resource["url"]


def public_dataset_ids() -> list[str]:
    """The ids of every public dataset that is not deleted."""
    return [
        package_id
        for (package_id,) in model.Session.query(model.Package.id)
        .filter(
            model.Package.state == "active",
            model.Package.private.is_(False),
            model.Package.type == "dataset",
        )
        .order_by(model.Package.name)
    ]
