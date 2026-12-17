import re
from typing import Optional

from flask import Flask, Response, abort, request

# Optional locale prefix, e.g. /fi or /en_GB
_LOCALE = r"(?:/[a-z]{2,3}(?:_[A-Z]{2})?)?"

# Group pages (including activity and changes pages), the dataset's and the user's
# group tabs and the dashboard's group list.
_GROUP_PAGE_PATHS = re.compile(
    rf"^{_LOCALE}(?:/group(?:/.*)?|/dataset/groups/.*|/user/[^/]+/groups|/dashboard/groups)/?$"
)

# Any API action about groups, e.g. group_list, group_show, follow_group
_GROUP_ACTION_PATHS = re.compile(
    r"^/api(?:/\d+)?/action/(?:[a-z0-9]+_)*group(?:_[a-z0-9_]+)?/?$"
)


def _remove_group_routes() -> Optional[Response]:
    path = request.path
    if _GROUP_ACTION_PATHS.match(path):
        return Response(
            '{"success": false, "error": {"__type": "Not Found Error", '
            '"message": "Not found"}}',
            status=404,
            mimetype="application/json",
        )
    if _GROUP_PAGE_PATHS.match(path):
        abort(404)
    return None


def add_group_routes_removal_middleware(app: Flask) -> None:
    """Make all public group pages and group API actions respond with 404 Not Found."""
    app.before_request(_remove_group_routes)
