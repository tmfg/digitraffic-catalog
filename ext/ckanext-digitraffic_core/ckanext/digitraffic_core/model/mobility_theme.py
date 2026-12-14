import json

from ckanext.digitraffic_core.model.schema_vocabulary import SchemaVocabularyType
from ckanext.digitraffic_core.model.schema_choice_vocabulary import SchemaChoiceVocabulary
from rdflib import URIRef, Namespace

MOBILITY_THEME_TREE = {
    URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/air-and-space-travel"): {},
    URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/cycle-network-data"): {
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/network-closures-diversions"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/network-detailed-attributes"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/network-geometry-and-lane-character"
        ),
    },
    URIRef(
        "https://w3id.org/mobilitydcat-ap/mobility-theme/dynamic-traffic-signs-and-regulations"
    ): {
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/bridge-closures-and-access-conditions"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/direction-of-travel-on-reversible-lanes"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/dynamic-overtaking-bans-on-heavy-goods-vehicles"
        ),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/dynamic-speed-limits"),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/lane-closures-and-access-conditions"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/other-access-restrictions-and-traffic-regulations"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/other-temporary-traffic-management-measures-or-plans"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/road-closures-and-access-conditions"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/tunnel-closures-and-access-conditions"
        ),
    },
    URIRef(
        "https://w3id.org/mobilitydcat-ap/mobility-theme/filling-and-charging-stations"
    ): {
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/availability-of-charging-points-for-electric-vehicles"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/availability-of-filling-stations"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/location-and-conditions-of-charging-points"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/location-and-conditions-of-filling-stations"
        ),
    },
    URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/freight-and-logistics"): {
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/availability-of-delivery-areas"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/freight-delivery-regulations"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/location-of-delivery-areas"
        ),
    },
    URIRef(
        "https://w3id.org/mobilitydcat-ap/mobility-theme/general-information-for-trip-planning"
    ): {
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/address-identifiers"),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/parameters-needed-to-calculate-costs"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/parameters-needed-to-calculate-environmental-factors"
        ),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/points-of-interest"),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/topographic-places"),
    },
    URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/other"): {},
    URIRef(
        "https://w3id.org/mobilitydcat-ap/mobility-theme/parking-service-and-rest-area-information"
    ): {
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/bike-parking-locations"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/car-parking-availability"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/car-parking-locations-and-conditions"
        ),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/park-and-ride-stops"),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/service-and-rest-area-availability"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/service-and-rest-area-locations-and-conditions"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/truck-parking-availability"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/truck-parking-locations-and-conditions"
        ),
    },
    URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/pedestrian-network-data"): {
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/pedestrian-accessibility-facilities"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/pedestrian-network-geometry"
        ),
    },
    URIRef(
        "https://w3id.org/mobilitydcat-ap/mobility-theme/public-transport-non-scheduled-transport"
    ): {
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/accesibility-information-for-vehicles"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/environmental-standards-for-vehicles"
        ),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/fares"),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/locations-and-stations"
        ),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/provider-data"),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/reservation-and-purchase-options"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/service-areas-and-service-times"
        ),
    },
    URIRef(
        "https://w3id.org/mobilitydcat-ap/mobility-theme/public-transport-scheduled-transport"
    ): {
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/basic-commercial-conditions"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/basic-common-standard-fares"
        ),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/common-fare-products"),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/connection-links"),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/disruptions-delays-cancellations"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/environmental-standards-for-vehicles"
        ),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/hours-of-operation"),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/network-topology-and-routes-lines"
        ),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/operational-calendar"),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/passenger-classes"),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/planned-interchanges-between-scheduled-services"
        ),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/purchase-information"),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/real-time-estimated-departure-and-arrival-times"
        ),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/special-fare-products"),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-accessibility-and-paths-within-facility"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-geometry-and-map-layout"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-location-and-features"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-status-of-features"
        ),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/timetables-static"),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/transport-operators"),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/vehicle-details"),
    },
    URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/real-time-traffic-data"): {
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/current-travel-times"),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/expected-delays"),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/location-and-length-of-queues"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/predicted-travel-times"
        ),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/speed"),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/traffic-data-at-border-crossings-to-third-countries"
        ),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/traffic-volume"),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/waiting-time-at-border-crossings-to-non-eu-member-states"
        ),
    },
    URIRef(
        "https://w3id.org/mobilitydcat-ap/mobility-theme/road-events-and-conditions"
    ): {
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/accidents-and-incidents"
        ),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/poor-road-conditions"),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/road-weather-conditions"
        ),
    },
    URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/road-work-information"): {
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/long-term-road-works"),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/short-term-road-works"),
    },
    URIRef(
        "https://w3id.org/mobilitydcat-ap/mobility-theme/sharing-and-hiring-services"
    ): {
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/bike-hiring-availability"
        ),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/bike-hiring-stations"),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/bike-sharing-availability"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/bike-sharing-locations-and-stations"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/car-hiring-availability"
        ),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/car-hiring-stations"),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/car-sharing-availability"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/car-sharing-locations-and-stations"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/e-scooter-sharing-availability"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/e-scooter-sharing-locations-and-stations"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/environmental-standards-for-vehicles"
        ),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/payment-methods"),
    },
    URIRef(
        "https://w3id.org/mobilitydcat-ap/mobility-theme/static-road-network-data"
    ): {
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/geometry"),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/gradients"),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/junctions"),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/number-of-lanes"),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/road-classification"),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/road-width"),
    },
    URIRef(
        "https://w3id.org/mobilitydcat-ap/mobility-theme/static-traffic-signs-and-regulations"
    ): {
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/bridge-access-conditions"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/other-static-traffic-signs"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/other-traffic-regulations"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/permanent-access-restrictions"
        ),
        URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/speed-limits"),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/traffic-circulation-plans"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/tunnel-access-conditions"
        ),
    },
    URIRef("https://w3id.org/mobilitydcat-ap/mobility-theme/toll-information"): {
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/applicable-road-user-charges-and-payment-methods"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/identification-of-tolled-roads"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/location-of-tolling-stations"
        ),
        URIRef(
            "https://w3id.org/mobilitydcat-ap/mobility-theme/payment-methods-for-tolls"
        ),
    },
    URIRef(
        "https://w3id.org/mobilitydcat-ap/mobility-theme/waterways-and-water-bodies"
    ): {},
}


class MobilityTheme(SchemaChoiceVocabulary):
    namespace = Namespace("https://w3id.org/mobilitydcat-ap/mobility-theme/")
    schema_vocabulary_type = SchemaVocabularyType.DATASET
    field_name = "mobility_theme"

    def __init__(self, iri):
        super().__init__(iri)


class MobilityThemeSub(SchemaChoiceVocabulary):
    namespace = Namespace("https://w3id.org/mobilitydcat-ap/mobility-theme/")
    schema_vocabulary_type = SchemaVocabularyType.DATASET
    field_name = "mobility_theme_sub"

    def __init__(self, iri):
        super().__init__(iri)


def theme_iris(value) -> list[str]:
    """
    The theme addresses of a data content category or subcategory field value.

    The value is a list when sent by the form or the API, a JSON list in text form once
    validated or stored, and a single address when sent so by an API client.
    """
    if isinstance(value, str):
        if value.startswith("["):
            try:
                value = json.loads(value)
            except json.JSONDecodeError:
                return []
        else:
            value = [value]
    if not isinstance(value, list):
        return []
    return [iri for iri in value if isinstance(iri, str) and iri]


def is_valid_mobility_theme_sub(
    mobility_themes: list[MobilityTheme], mobility_theme_sub: MobilityThemeSub
) -> bool:
    """Whether the subcategory belongs to one of the categories."""
    return any(
        mobility_theme_sub.iri in MOBILITY_THEME_TREE[mobility_theme.iri]
        for mobility_theme in mobility_themes
    )


def _theme_legislation(vocabulary: type[SchemaChoiceVocabulary], iri) -> list[str]:
    if not isinstance(iri, str) or not vocabulary.is_known_iri(iri):
        return []
    return vocabulary(iri).choice.get("applicable_legislation", [])


def applicable_legislation_for(mobility_themes, mobility_theme_subs=None) -> list[str]:
    """
    The EU regulations that apply to a dataset of these data content categories and subcategories.

    The vocabulary lists the regulations of each theme in full: a category lists every
    regulation of its subcategories, and a subcategory only those that concern it. So each
    chosen category gives the regulations of its chosen subcategories, or its own when none
    of its subcategories is chosen. Unknown themes give none.
    """
    subcategories = theme_iris(mobility_theme_subs)
    legislation: set[str] = set()
    for category in theme_iris(mobility_themes):
        subcategories_of_category = [
            subcategory
            for subcategory in subcategories
            if URIRef(subcategory) in MOBILITY_THEME_TREE.get(URIRef(category), {})
        ]
        if subcategories_of_category:
            for subcategory in subcategories_of_category:
                legislation.update(_theme_legislation(MobilityThemeSub, subcategory))
        else:
            legislation.update(_theme_legislation(MobilityTheme, category))
    return sorted(legislation)
