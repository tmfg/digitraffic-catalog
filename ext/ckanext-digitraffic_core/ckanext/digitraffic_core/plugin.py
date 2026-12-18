# encoding: utf-8
import logging
from typing import Union

import ckan.plugins as plugins
import ckan.plugins.toolkit as toolkit
import ckanext.digitraffic_core.actions.dcat as dcat_actions
import ckanext.digitraffic_core.actions.digitraffic_user_info as dui_actions
import ckanext.digitraffic_core.actions.organization as organization_actions
import ckanext.digitraffic_core.actions.organization_contact as organization_contact_actions
import ckanext.digitraffic_core.actions.package as package_actions
import ckanext.digitraffic_core.actions.user as user_actions
import ckanext.digitraffic_core.auth.organization_contact as organization_contact_auth
import ckanext.digitraffic_core.auth.resource as resource_auth
import ckanext.digitraffic_core.auth.user as user_auth
from ckan.lib.plugins import DefaultTranslation
from ckanext.digitraffic_core.helpers.helpers import helpers
from ckanext.digitraffic_core.profiles.metadata_middleware import (
    add_encoding_middleware,
    add_url_validity_check_middleware,
)
from ckanext.digitraffic_core.search.search import before_dataset_index
import ckanext.digitraffic_core.search.contact_point_publication as contact_point_publication
from ckanext.digitraffic_core.vaco.cli import vaco
from ckanext.digitraffic_core.validators.common_validators import (
    url_error_message_formatting,
)
from ckanext.digitraffic_core.validators.dataset_validators import (
    applicable_legislation_from_mobility_theme,
    contact_point_required_validator,
    country_validator,
    dataset_reference_validator,
    frequency_validator,
    georeferencing_method_validator,
    intended_information_service_validator,
    is_referenced_by_validator,
    language_validator,
    location_validator,
    mobility_theme_sub_category_validator,
    mobility_theme_sub_validator,
    mobility_theme_validator,
    network_coverage_validator,
    organization_contact_validator,
    phone_number_validator,
    quality_description_validator,
    rights_holder_organization_validator,
    spatial_reference_validator,
    theme_validator,
    transport_mode_validator,
    value_to_list,
)
from ckanext.digitraffic_core.validators.organization_validators import (
    eudi_validator,
    euid_validator,
    ignore_blank_validator,
    organization_identifier_sysadmin_only_validator,
    organization_identifier_unique_validator,
    organization_identifiers_validator,
    ytunnus_validator,
)
from ckanext.digitraffic_core.validators.resource_validators import (
    application_layer_protocol_validator,
    character_encoding_validator,
    communication_method_validator,
    converted_from_validator,
    data_grammar_validator,
    mobility_data_standard_validator,
    rights_type_validator,
    sample_validator,
    set_format_iri,
    standard_license_validator,
)
from ckanext.digitraffic_core.views.digitraffic_edit_view import DigitrafficEditView
from ckanext.digitraffic_core.views.group_routes_middleware import (
    add_group_routes_removal_middleware,
)
from ckanext.digitraffic_core.views.organization_contacts_view import (
    organization_contacts as organization_contacts_blueprint,
)
from ckanext.digitraffic_core.views.removed_view import RemovedView
from flask import Blueprint


_REMOVED_FACETS = ("tags", "license_id", "groups")


@toolkit.blanket.config_declarations
class DigitrafficCorePlugin(plugins.SingletonPlugin, DefaultTranslation):
    """Digitraffic core plugin."""

    plugins.implements(plugins.ITranslation)
    plugins.implements(plugins.IValidators)
    plugins.implements(plugins.ITemplateHelpers)
    plugins.implements(plugins.IActions)
    plugins.implements(plugins.IAuthFunctions)
    plugins.implements(plugins.IBlueprint)
    plugins.implements(plugins.IPackageController, inherit=True)
    plugins.implements(plugins.IFacets, inherit=True)
    plugins.implements(plugins.IConfigurer)
    plugins.implements(plugins.IMiddleware)
    plugins.implements(plugins.IClick)

    def get_commands(self):
        return [vaco]

    def make_middleware(self, app, config):
        add_encoding_middleware(app)
        add_url_validity_check_middleware(app)
        add_group_routes_removal_middleware(app)
        return app

    def make_error_log_middleware(self, app, config):
        return app

    def get_validators(self):
        return {
            "value_to_list": value_to_list,
            "mobility_theme_sub_validator": mobility_theme_sub_validator,
            "mobility_theme_sub_category_validator": mobility_theme_sub_category_validator,
            "phone_number_validator": phone_number_validator,
            "spatial_reference_validator": spatial_reference_validator,
            "quality_description_validator": quality_description_validator,
            "dataset_reference_validator": dataset_reference_validator,
            "contact_point_required_validator": contact_point_required_validator,
            "organization_contact_validator": organization_contact_validator,
            "applicable_legislation_from_mobility_theme": applicable_legislation_from_mobility_theme,
            "mobility_theme_validator": mobility_theme_validator,
            "is_referenced_by_validator": is_referenced_by_validator,
            "set_format_iri": set_format_iri,
            "converted_from_validator": converted_from_validator,
            "frequency_validator": frequency_validator,
            "transport_mode_validator": transport_mode_validator,
            "intended_information_service_validator": intended_information_service_validator,
            "georeferencing_method_validator": georeferencing_method_validator,
            "language_validator": language_validator,
            "location_validator": location_validator,
            "theme_validator": theme_validator,
            "network_coverage_validator": network_coverage_validator,
            "data_grammar_validator": data_grammar_validator,
            "mobility_data_standard_validator": mobility_data_standard_validator,
            "rights_type_validator": rights_type_validator,
            "sample_validator": sample_validator,
            "communication_method_validator": communication_method_validator,
            "standard_license_validator": standard_license_validator,
            "application_layer_protocol_validator": application_layer_protocol_validator,
            "character_encoding_validator": character_encoding_validator,
            "country_validator": country_validator,
            "rights_holder_organization_validator": rights_holder_organization_validator,
            "url_error_message_formatting": url_error_message_formatting,
            "ignore_blank_validator": ignore_blank_validator,
            "ytunnus_validator": ytunnus_validator,
            "euid_validator": euid_validator,
            "eudi_validator": eudi_validator,
            "organization_identifier_unique_validator": organization_identifier_unique_validator,
            "organization_identifier_sysadmin_only_validator": organization_identifier_sysadmin_only_validator,
            "organization_identifiers_validator": organization_identifiers_validator,
        }

    def update_config(self, config):
        # Add this plugin's templates dir to CKAN's extra_template_paths, so
        # that CKAN will use this plugin's custom templates.
        toolkit.add_template_directory(config, "templates")
        # Add this plugin's public dir to CKAN's extra_public_paths, so
        # that CKAN will use this plugin's custom static files.
        toolkit.add_public_directory(config, "public")
        # Register this plugin's assets directory with CKAN.
        # Here, 'assets' is the path to the webassets directory
        # (relative to this plugin.py file), and 'digitraffic_core' is the name
        # that we'll use to refer to this assets directory from CKAN
        # templates.
        toolkit.add_resource("assets", "digitraffic_core")
        toolkit.add_resource("assets", "digitraffic_web_component")

    def dataset_facets(self, facets_dict, package_type):
        for facet in _REMOVED_FACETS:
            facets_dict.pop(facet, None)
        return facets_dict

    def organization_facets(self, facets_dict, organization_type, package_type):
        for facet in _REMOVED_FACETS:
            facets_dict.pop(facet, None)
        return facets_dict

    def before_dataset_index(self, data_dict):
        return before_dataset_index(data_dict)

    def after_dataset_show(self, context, pkg_dict):
        return contact_point_publication.publish_dataset(context, pkg_dict)

    def after_dataset_search(self, search_results, search_params):
        return contact_point_publication.publish_search_results(search_results)

    def get_actions(self):
        return {
            "user_show": dui_actions.user_show,
            "user_update": dui_actions.user_update,
            "package_create": package_actions.package_create,
            "package_update": package_actions.package_update,
            "package_patch": package_actions.package_patch,
            "package_owner_org_update": package_actions.package_owner_org_update,
            "organization_create": organization_actions.organization_create,
            "organization_update": organization_actions.organization_update,
            "user_create": user_actions.user_create,
            "user_update": user_actions.user_update,
            "organization_contact_list": organization_contact_actions.organization_contact_list,
            "organization_contact_create": organization_contact_actions.organization_contact_create,
            "organization_contact_update": organization_contact_actions.organization_contact_update,
            "organization_contact_delete": organization_contact_actions.organization_contact_delete,
            "dcat_catalog_show": dcat_actions.dcat_catalog_show,
            "dcat_catalog_search": dcat_actions.dcat_catalog_search,
            "dcat_dataset_show": dcat_actions.dcat_dataset_show,
        }

    def get_auth_functions(self):
        return {
            "user_show": user_auth.user_show,
            "user_update": user_auth.user_update,
            "user_list": user_auth.user_list,
            "member_list": user_auth.member_list,
            "organization_contact_list": organization_contact_auth.organization_contact_list,
            "organization_contact_create": organization_contact_auth.organization_contact_create,
            "organization_contact_update": organization_contact_auth.organization_contact_update,
            "organization_contact_delete": organization_contact_auth.organization_contact_delete,
            "resource_update": resource_auth.resource_update,
            "resource_delete": resource_auth.resource_delete,
            "resource_view_create": resource_auth.resource_view_create,
            "resource_view_update": resource_auth.resource_view_update,
            "resource_view_delete": resource_auth.resource_view_delete,
        }

    def get_helpers(self):
        return helpers

    def instructions_page(self):
        return toolkit.render("home/instructions.html")

    def guides_page(self):
        return toolkit.render("home/guides.html")

    def logged_out_page(self) -> str:
        return toolkit.redirect_to("home.index")

    def get_blueprint(self) -> Union[list[Blueprint], Blueprint]:
        _remove_routes_blueprint = Blueprint(
            "digitraffic_remove_routes", __name__, template_folder="templates"
        )
        _password_routes_blueprint = Blueprint(
            "digitraffic_password_routes", __name__, template_folder="templates"
        )
        _digitraffic_pages_blueprint = Blueprint(
            "digitraffic_pages", __name__, template_folder="templates"
        )
        _digitraffic_overrides_blueprint = Blueprint(
            "digitraffic_overrides", __name__, template_folder="templates"
        )
        # Override CKAN's default blueprint for /ckan-admin as defined in https://github.com/ckan/ckan/blob/d9a9f8a2cc8ed637cf26f244d3f46877000a4757/ckan/views/admin.py
        _removed_view = RemovedView.as_view("removed")
        _remove_routes_blueprint.add_url_rule(
            "/ckan-admin/config",
            view_func=_removed_view,
            methods=["GET"],
        )
        _remove_routes_blueprint.add_url_rule(
            "/ckan-admin/reset_config",
            view_func=_removed_view,
            methods=["GET"],
        )
        if not toolkit.asbool(toolkit.config.get("debug", False)):
            _remove_routes_blueprint.add_url_rule(
                "/testing/primer",
                view_func=_removed_view,
                methods=["GET"],
            )

        _edit_view = DigitrafficEditView.as_view("edit_user")

        _password_routes_blueprint.add_url_rule("/user/edit", view_func=_edit_view)
        _password_routes_blueprint.add_url_rule("/user/edit/<id>", view_func=_edit_view)

        _digitraffic_pages_blueprint.add_url_rule(
            "/help/instructions",
            view_func=self.instructions_page,
            methods=["GET"],
        )

        _digitraffic_pages_blueprint.add_url_rule(
            "/instructions",
            view_func=self.guides_page,
            methods=["GET"],
        )

        _digitraffic_overrides_blueprint.add_url_rule(
            "/user/logged_out_redirect", view_func=self.logged_out_page
        )

        return [
            _remove_routes_blueprint,
            _password_routes_blueprint,
            _digitraffic_pages_blueprint,
            _digitraffic_overrides_blueprint,
            organization_contacts_blueprint,
        ]
