from rdflib import Namespace, URIRef
from rdflib.namespace import DefinedNamespace

DCATAP_NS_URL = "http://data.europa.eu/r5r/"


# INCOMPLETE
class DCATAP(DefinedNamespace):
    _NS = Namespace(DCATAP_NS_URL)

    # Properties
    applicableLegislation: URIRef
