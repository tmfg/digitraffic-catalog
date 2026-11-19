from typing import Callable, Optional

import ckan.plugins.toolkit as toolkit
from ckan import model
from ckan.common import _
from ckan.types import AuthResult, Context, DataDict


def is_converted(resource_id: Optional[str]) -> bool:
    """Whether the VACO poll job made the distribution from another one."""
    resource = model.Resource.get(resource_id) if resource_id else None
    return bool(resource and (resource.extras or {}).get("converted_from"))


def _refused() -> AuthResult:
    return {
        "success": False,
        "msg": _("This resource is created automatically and cannot be edited."),
    }


@toolkit.chained_auth_function
def resource_update(
    next_auth: Callable, context: Context, data_dict: DataDict
) -> AuthResult:
    if is_converted(data_dict.get("id")):
        return _refused()
    return next_auth(context, data_dict)


@toolkit.chained_auth_function
def resource_delete(
    next_auth: Callable, context: Context, data_dict: DataDict
) -> AuthResult:
    if is_converted(data_dict.get("id")):
        return _refused()
    return next_auth(context, data_dict)


@toolkit.chained_auth_function
def resource_view_create(
    next_auth: Callable, context: Context, data_dict: DataDict
) -> AuthResult:
    if is_converted(data_dict.get("resource_id")):
        return _refused()
    return next_auth(context, data_dict)


def _view_resource_id(data_dict: DataDict) -> Optional[str]:
    view = model.ResourceView.get(data_dict.get("id")) if data_dict.get("id") else None
    return view.resource_id if view else None


@toolkit.chained_auth_function
def resource_view_update(
    next_auth: Callable, context: Context, data_dict: DataDict
) -> AuthResult:
    if is_converted(_view_resource_id(data_dict)):
        return _refused()
    return next_auth(context, data_dict)


@toolkit.chained_auth_function
def resource_view_delete(
    next_auth: Callable, context: Context, data_dict: DataDict
) -> AuthResult:
    if is_converted(_view_resource_id(data_dict)):
        return _refused()
    return next_auth(context, data_dict)
