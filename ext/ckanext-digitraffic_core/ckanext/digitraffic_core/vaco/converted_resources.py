from ckan import model
from ckan.plugins import toolkit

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
