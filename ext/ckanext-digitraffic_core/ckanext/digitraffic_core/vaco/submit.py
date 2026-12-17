import logging
from dataclasses import dataclass
from enum import Enum
from datetime import datetime, timezone
from typing import Any, Optional

import requests
from ckan import model
from ckan.plugins import toolkit
from ckanext.digitraffic_core.identifiers.ytunnus import Ytunnus
from ckanext.digitraffic_core.orm_model.organization_contact_repository import (
    OrganizationContactRepository,
)
from ckanext.digitraffic_core.orm_model.vaco_context_repository import (
    VacoContextRepository,
)
from ckanext.digitraffic_core.orm_model.vaco_entry import VacoEntry
from ckanext.digitraffic_core.vaco.client import VacoApiError, VacoClient
from ckanext.digitraffic_core.vaco.resources import (
    DATEX2_BUSINESS_ID,
    feed_url,
    public_dataset_ids,
    vaco_format,
)

log = logging.getLogger(__name__)
VALIDATION_RULES = {
    "gtfs": "gtfs.canonical",
    "netex": "netex.entur",
    "gbfs": "gbfs.entur",
}
# codespace is currently a required parameter for NeTEx->GTFS conversions,
# but in the future it should be assigned by VACO
CONVERSIONS = {
    "gtfs": {"name": "gtfs2netex.fintraffic"},
    "netex": {"name": "netex2gtfs.entur", "config": {"codespace": "FTG"}},
}
CONVERSION_RULES = {format: rule["name"] for format, rule in CONVERSIONS.items()}
SEND_FAILED = "send_failed"
FORMAT_NAMES = {"gtfs": "GTFS", "netex": "NeTEx", "gbfs": "GBFS", "datex2": "DATEX II"}


class SubmitOutcome(Enum):
    """What happened to one resource in a submit."""

    SENT = "sent"
    FAILED = "failed"
    # Not sent: the organisation has no Y-tunnus
    NO_YTUNNUS = "no_ytunnus"
    # Not sent: the resource's format is not sent to VACO
    FORMAT_NOT_SENT = "format_not_sent"


@dataclass(frozen=True)
class SubmitResult:
    sent: int
    failed: int
    skipped: int


def build_payload(
    package: dict[str, Any],
    resource: dict[str, Any],
    format: str,
    business_id: str,
    operator_name: str,
    context: str,
    contact_email: Optional[str] = None,
) -> dict[str, Any]:
    dataset_label = _id_with_name(package["id"], package.get("title_translated"))
    resource_label = _id_with_name(resource["id"], resource.get("name_translated"))

    payload = {
        "url": feed_url(resource),
        "format": format,
        "name": f"{dataset_label} / {resource_label} / {FORMAT_NAMES[format]}",
        "businessId": business_id,
        "context": context,
        # VACO adds a company it does not know yet only when the caller is FINAP.
        "metadata": {"caller": "FINAP", "operator-name": operator_name},
        "notifications": _contact_emails(package),
    }
    # VACO has no validation for some formats yet, such as DATEX II; it still accepts the request
    if format in VALIDATION_RULES:
        payload["validations"] = [{"name": VALIDATION_RULES[format]}]
    # VACO keeps this as the company's contact address only if the company has none yet
    if contact_email:
        payload["metadata"]["contact-email"] = contact_email
    # A distribution made by converting is validated, but not converted back again
    if format in CONVERSIONS and not resource.get("converted_from"):
        payload["conversions"] = [CONVERSIONS[format]]
    return payload


def _id_with_name(id: str, names: Optional[dict[str, str]]) -> str:
    name = (names or {}).get("en")
    return f"{id} ({name})" if name else id


def _contact_emails(package: dict[str, Any]) -> list[str]:
    emails: list[str] = []
    for contact_point in package.get("contact_point") or []:
        email = (contact_point.get("has_email") or "").strip()
        if email and email not in emails:
            emails.append(email)
    return emails


def submit_all(client: VacoClient) -> SubmitResult:
    """Send a validation request to VACO for every public GTFS, NeTEx and GBFS resource."""
    context = _site_context()
    sent = failed = skipped = 0
    package_ids = public_dataset_ids()
    log.info(
        "Sending the GTFS, NeTEx and GBFS resources of %d public datasets to VACO",
        len(package_ids),
    )
    for package_id in package_ids:
        package = toolkit.get_action("package_show")(dict(context), {"id": package_id})
        for resource in package["resources"]:
            outcome = submit_resource(client, package, resource)
            if outcome == SubmitOutcome.SENT:
                sent += 1
            elif outcome == SubmitOutcome.FAILED:
                failed += 1
            elif outcome == SubmitOutcome.NO_YTUNNUS:
                skipped += 1
    return SubmitResult(sent, failed, skipped)


class SubmitRefused(Exception):
    pass


def submit_one(client: VacoClient, resource_id: str) -> SubmitOutcome:
    """Sends one resource to VACO the same way the nightly run does, and returns whether it was
    sent or failed. Raises SubmitRefused when the nightly run would not send it."""
    context = _site_context()
    try:
        resource = toolkit.get_action("resource_show")(dict(context), {"id": resource_id})
    except toolkit.ObjectNotFound:
        raise SubmitRefused(f"Resource {resource_id} not found or deleted")
    package = toolkit.get_action("package_show")(
        dict(context), {"id": resource["package_id"]}
    )
    if package.get("private") or package.get("state") != "active":
        raise SubmitRefused(
            f"The dataset {package['id']} of resource {resource_id} is not public"
        )
    outcome = submit_resource(client, package, resource)
    if outcome == SubmitOutcome.FORMAT_NOT_SENT:
        raise SubmitRefused(
            f"Resource {resource_id} is not GTFS, NeTEx, GBFS or a listed DATEX II resource"
        )
    if outcome == SubmitOutcome.NO_YTUNNUS:
        raise SubmitRefused(
            f"The organization {package['owner_org']} of resource {resource_id} has no Y-tunnus"
        )
    return outcome


def submit_resource(
    client: VacoClient, package: dict[str, Any], resource: dict[str, Any]
) -> SubmitOutcome:
    """Sends one resource of `package` to VACO, and returns what happened to it."""
    format = vaco_format(resource)
    if format is None:
        return SubmitOutcome.FORMAT_NOT_SENT
    organization = model.Group.get(package["owner_org"])
    business_id = (organization.extras or {}).get(Ytunnus.KEY) if organization else None
    if format == "datex2":
        business_id = toolkit.config.get(DATEX2_BUSINESS_ID) or business_id
    if not business_id:
        # VACO needs a Y-tunnus to know which company the feed belongs to
        log.warning(
            "Not sending resource %s to VACO: organization %s has no Y-tunnus",
            resource["id"],
            package["owner_org"],
        )
        return SubmitOutcome.NO_YTUNNUS
    # Stored on the first send, so the context stays the same whatever happens to the resource dict
    context = VacoContextRepository(model.Session).assign_context(resource["id"])
    payload = build_payload(
        package,
        resource,
        format,
        business_id,
        organization.title if organization else "",
        context,
        _organization_email(organization.id),
    )
    if _submit(client, package, resource, payload):
        return SubmitOutcome.SENT
    return SubmitOutcome.FAILED


def _organization_email(organization_id: str) -> Optional[str]:
    """The email of the organisation's first contact, in the order its Contacts page lists them,
    or None when it has no contacts."""
    contacts = OrganizationContactRepository(model.Session).contacts_of(organization_id)
    return contacts[0].email if contacts else None


def _site_context() -> dict[str, Any]:
    site_user = toolkit.get_action("get_site_user")({"ignore_auth": True}, {})
    return {"user": site_user["name"], "ignore_auth": True}


def _submit(
    client: VacoClient,
    package: dict[str, Any],
    resource: dict[str, Any],
    payload: dict[str, Any],
) -> bool:
    submitted_at = datetime.now(timezone.utc)
    log.debug(
        "Sending resource %s of dataset %s (%s, context %s) to %s",
        resource["id"],
        package["name"],
        payload["format"],
        payload["context"],
        client.queue_url,
    )
    try:
        response = client.queue_create(payload)
        data = response.get("data") or {}
        if not data.get("publicId"):
            raise VacoApiError("VACO response has no publicId")
    except (requests.RequestException, VacoApiError) as e:
        log.exception("Sending resource %s to VACO failed", resource["id"])
        validation = VacoEntry(
            resource["id"],
            package["id"],
            submitted_at,
            status=SEND_FAILED,
            complete=True,
            error=str(e),
        )
        accepted = False
    else:
        links = response.get("links") or {}
        magic_link = ((links.get("refs") or {}).get("magic") or {}).get("href")
        log.debug(
            "Sent resource %s to VACO as entry %s, status is %s, results at %s",
            resource["id"],
            data["publicId"],
            data.get("status"),
            magic_link,
        )
        validation = VacoEntry(
            resource["id"],
            package["id"],
            submitted_at,
            entry_public_id=data["publicId"],
            status=data.get("status"),
            magic_link=magic_link,
        )
        accepted = True
    model.Session.add(validation)
    model.Session.commit()
    return accepted
