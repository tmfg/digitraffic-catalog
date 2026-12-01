from rdflib.namespace import DefinedNamespace, Namespace

OA_NS_URL = Namespace("http://www.w3.org/ns/oa#")


class OA(DefinedNamespace):
    _NS = Namespace(OA_NS_URL)
