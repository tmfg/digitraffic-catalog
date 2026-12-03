from __future__ import annotations

from typing import List

from rdflib import DCTERMS, RDF
from ckanext.digitraffic_core.model.class_instance import ClassInstance
from ckanext.digitraffic_core.model.rights_type import RightsType


class RightsStatement(ClassInstance):
    rights_type: List[RightsType]

    def __init__(self, iri: str | None, rights_type: List[str]):
        super().__init__(iri, DCTERMS.RightsStatement)
        self.rights_type = [RightsType(entry) for entry in rights_type]

    def predicate_objects(self):
        return [
            (RDF.type, self.type),
            *[(DCTERMS.type, rights_type) for rights_type in self.rights_type],
        ]
