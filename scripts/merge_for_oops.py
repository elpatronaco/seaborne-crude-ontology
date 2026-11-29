#!/usr/bin/env python3
# MIT License — Copyright (c) 2026 Pau Colomé
"""Merge ontology/*.ttl into one RDF/XML file for OOPS!.

Usage: .venv/bin/python scripts/merge_for_oops.py [out_dir]   (default: build/oops)
Writes merged.rdf (webapp/CLI input) and oops-request.xml (REST input).
"""

from pathlib import Path
import sys

from rdflib import Graph, OWL

ROOT = Path(__file__).resolve().parent.parent
out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build" / "oops"
out.mkdir(parents=True, exist_ok=True)

g = Graph()
for f in sorted((ROOT / "ontology").glob("*.ttl")):
    g.parse(f, format="turtle")

# oops cannot resolve w3id imports
g.remove((None, OWL.imports, None))

g.serialize(out / "merged.rdf", format="xml")
body = (out / "merged.rdf").read_text(encoding="utf-8")
(out / "oops-request.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?><OOPSRequest><OntologyUrl></OntologyUrl>'
    f"<OntologyContent><![CDATA[{body}]]></OntologyContent>"
    "<Pitfalls>2,3,4,5,7,8,10,11,12,13,19,20,21,22,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41</Pitfalls>"
    "</OOPSRequest>",
    encoding="utf-8",
)
print(f"{len(g)} triples -> {out}/merged.rdf, {out}/oops-request.xml")
