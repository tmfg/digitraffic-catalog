import json
import pprint
from typing import Any, Optional, Union, cast

import ckan.model as model
from ckan.common import config, current_user
from ckan.lib.helpers import get_translated
from ckan.logic import NotAuthorized, NotFound, check_access, get_action
from ckan.plugins import toolkit
from ckan.types import Context
from ckanext.digitraffic_core.orm_model.organization_contact_repository import (
    OrganizationContactRepository,
)
from ckanext.digitraffic_core.profiles.metadata_validity import dataset_metadata_problems
from ckanext.digitraffic_core.vaco.display import vaco_validation
import sqlalchemy as sa


def print_field_and_data(field_name: str, data: dict):
    print("FIELD NAME AND DATA ------>")
    print(f"field_name: {field_name}")
    pprint.pprint(data)
    print("<----- FIELD NAME AND DATA")


def is_dataset_public(dataset_id: str) -> bool:
    dataset = model.Session.query(model.Package).filter_by(id=dataset_id).first()
    return isinstance(dataset, model.Package) and dataset.private is False


def get_datasets_as_form_choices():
    context = cast(
        Context,
        {
            "model": model,
            "session": model.Session,
            "user": current_user.name,
            "auth_user_obj": current_user,
        },
    )

    # returns datasets created by current user or belonging to organization the user also belongs to
    datasets = get_action("package_search")(
        context,
        {"q": "", "rows": 100},
    )

    choices = []
    for dataset in datasets["results"]:
        try:
            if check_access("package_update", context, {"id": dataset["id"]}):
                choices.append({"value": dataset["id"], "label": dataset["title"]})
        except (NotFound, NotAuthorized):
            continue
    return choices


def url_from_dataset_id(dataset_id: str) -> str:
    ckan_site_url = config.get("ckan.site_url", "").rstrip("/")
    return f"{ckan_site_url}/dataset/{dataset_id}"


def from_json(string: str) -> Any:
    if string and isinstance(string, str):
        return json.loads(string)
    return {}


# This is otherwise the same function as the one in the CKAN core,
# except that it will return 'title' in place of 'name' if translation is not found.
def dataset_display_name(
    package_or_package_dict: Union[dict[str, Any], model.Package],
) -> str:
    if isinstance(package_or_package_dict, dict):
        return (
            get_translated(package_or_package_dict, "title")
            or package_or_package_dict["title"]
        )
    else:
        return package_or_package_dict.title or package_or_package_dict.name


def get_organization_dataset_counts():
    context = cast(
        Context,
        {
            "model": model,
            "session": model.Session,
            "user": current_user.name,
            "auth_user_obj": current_user,
        },
    )
    orgs = get_action("organization_list")(context, {"all_fields": True})
    results = []
    for org in orgs:
        # get all public datasets for this org
        datasets = get_action("package_search")(
            context,
            {
                "fq": f'organization:{org["name"]} +private:false',
                "rows": 0,  # we only want the count
            },
        )
        results.append(
            {
                "name": org["name"],
                "title": org.get("title", org["name"]),
                "dataset_count": datasets["count"],
            }
        )

    return [
        org
        for org in sorted(
            results, key=lambda result: result["dataset_count"], reverse=True
        )
        if org["dataset_count"] > 0
    ]


def get_site_title():
    return "NAP"


_PRIVACY_POLICY_URL = "https://www.fintraffic.fi/fi/fintraffic/tietosuoja-ja-kayttoehdot"
PRIVACY_POLICY_URLS = {
    "fi": _PRIVACY_POLICY_URL,
    "en": _PRIVACY_POLICY_URL,
    "sv": _PRIVACY_POLICY_URL,
}


def privacy_policy_url() -> str:
    return PRIVACY_POLICY_URLS.get(toolkit.h.lang(), PRIVACY_POLICY_URLS["fi"])


def organization_contact_choices(owner_org: Optional[str]) -> dict[str, Any]:
    """
    The dataset form's contact picker: the contacts of the dataset's organisation and the
    contacts page of every organisation the user manages.

    Without an `owner_org` yet, the organisation is the one the form preselects: the first the
    user may create datasets in.
    """
    organizations = toolkit.h.organizations_available("create_dataset")
    available = {organization["id"]: organization["name"] for organization in organizations}
    organization_id = owner_org or next(iter(available), None)
    repository = OrganizationContactRepository(model.Session)
    contacts = repository.contacts_of(organization_id) if organization_id in available else []
    titles = repository.affiliation_titles(contacts)
    return {
        "organization_id": organization_id or "",
        "contacts": [
            {"id": contact.id, "label": contact.as_choice_label(titles.get(contact.affiliation_id or ""))}
            for contact in contacts
        ],
        "contacts_urls": {
            available_id: toolkit.url_for("organization_contacts.index", id=name)
            for available_id, name in available.items()
            if toolkit.h.check_access("organization_contact_create", {"organization_id": available_id})
        },
    }


def affiliation_choices() -> list[dict[str, str]]:
    """
    The organisations a person contact's affiliation may be: every active organisation, by title.
    """
    organizations = (
        model.Session.query(model.Group.id, model.Group.title, model.Group.name)
        .filter(model.Group.is_organization.is_(True), model.Group.state == "active")
        .order_by(sa.func.lower(model.Group.title), model.Group.name)
    )
    return [{"value": id, "label": title or name} for id, title, name in organizations]


helpers = {
    "print_field_and_data": print_field_and_data,
    "get_datasets_as_form_choices": get_datasets_as_form_choices,
    "url_from_dataset_id": url_from_dataset_id,
    "from_json": from_json,
    "is_dataset_public": is_dataset_public,
    "dataset_display_name": dataset_display_name,
    "get_organization_dataset_counts": get_organization_dataset_counts,
    "get_site_title": get_site_title,
    "privacy_policy_url": privacy_policy_url,
    "organization_contact_choices": organization_contact_choices,
    "affiliation_choices": affiliation_choices,
    "vaco_validation": vaco_validation,
    "dataset_metadata_problems": dataset_metadata_problems,
}
