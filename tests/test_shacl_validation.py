# MIT License — Copyright (c) 2026 Pau Colomé
"""End-to-end SHACL validation tests across F01-F03 (CQ06, CQ08, CQ10, CQ11, CQ12, CQ19)."""

import pyshacl
from rdflib import Graph, Namespace, RDF, URIRef

from conftest import EX, SC

SH = Namespace("http://www.w3.org/ns/shacl#")


def _validate(data_graph: Graph, shapes_graph: Graph) -> tuple[bool, set[tuple[URIRef, URIRef]]]:
    conforms, results_graph, _ = pyshacl.validate(data_graph, shacl_graph=shapes_graph)
    violations = {
        (
            results_graph.value(result, SH.focusNode),
            results_graph.value(result, SH.sourceShape),
        )
        for result in results_graph.subjects(RDF.type, SH.ValidationResult)
    }
    return conforms, violations


def test_f01_fob_spot_compliant(inferred_f01: Graph, shacl_shapes: Graph) -> None:
    """F01 must pass with 0 violations (early NOR and post-laycan loading excluded)."""
    conforms, violations = _validate(inferred_f01, shacl_shapes)
    assert conforms is True
    assert violations == set()
