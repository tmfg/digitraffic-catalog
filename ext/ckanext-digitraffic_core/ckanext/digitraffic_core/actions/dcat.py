"""The RDF catalog (catalog.ttl) and a dataset's RDF publish only datasets whose metadata passes the
dataset form validation; see `profiles.metadata_validity`."""

from __future__ import annotations

import ckan.plugins.toolkit as toolkit
from ckan.types import Action, Context, DataDict
from ckanext.digitraffic_core.profiles.metadata_validity import (
    METADATA_VALID_FIELD,
    is_dataset_metadata_valid,
)


def _valid_datasets_only(data_dict: DataDict) -> DataDict:
    valid = f"+{METADATA_VALID_FIELD}:true"
    fq = data_dict.get("fq")
    return {**data_dict, "fq": f"{valid} +({fq})" if fq else valid}


@toolkit.chained_action
@toolkit.side_effect_free
def dcat_catalog_show(original_action: Action, context: Context, data_dict: DataDict):
    return original_action(context, _valid_datasets_only(data_dict))


@toolkit.chained_action
@toolkit.side_effect_free
def dcat_catalog_search(original_action: Action, context: Context, data_dict: DataDict):
    return original_action(context, _valid_datasets_only(data_dict))


@toolkit.chained_action
def dcat_dataset_show(original_action: Action, context: Context, data_dict: DataDict):
    toolkit.check_access("dcat_dataset_show", context, data_dict)
    if not is_dataset_metadata_valid(data_dict.get("id")):
        raise toolkit.ObjectNotFound("The dataset's metadata is incomplete")
    return original_action(context, data_dict)
