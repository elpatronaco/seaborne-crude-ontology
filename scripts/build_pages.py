#!/usr/bin/env python3
# MIT License — Copyright (c) 2026 Pau Colomé
"""Build static GitHub Pages serializations for the Seaborne-Traded Crude Oil Ontology.

Generates Turtle (.ttl), RDF/XML (.rdf), and JSON-LD (.jsonld) outputs
at both the root and the versioned (<version>/) directory.

Usage: .venv/bin/python scripts/build_pages.py [--out DIR]
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from rdflib import Graph, Namespace, OWL, RDF
from rdflib.namespace import DCTERMS

REPO_ROOT = Path(__file__).resolve().parent.parent
ONTOLOGY_DIR = REPO_ROOT / "ontology"
VANN = Namespace("http://purl.org/vocab/vann/")
CANONICAL_IRI = "https://w3id.org/seaborne-crude"

MODULE_ORDER = [
    "seaborne-crude",
    "core-contract",
    "incoterms",
    "logistics",
    "quality",
    "alignments",
    "entities",
]


def _pick_lang_map(graph: Graph, subject, predicate) -> dict[str, str]:
    """Return {lang: literal_text} for a subject/predicate pair."""
    return {
        (getattr(obj, "language", None) or ""): str(obj)
        for obj in graph.objects(subject, predicate)
    }


def _extract_module_info(ttl_path: Path) -> tuple[Graph, dict[str, str]]:
    """Parse a module Turtle file and extract ontology metadata."""
    graph = Graph()
    graph.parse(ttl_path, format="turtle")

    ont_iri = next(graph.subjects(RDF.type, OWL.Ontology), None)
    titles = _pick_lang_map(graph, ont_iri, DCTERMS.title) if ont_iri else {}
    descs = _pick_lang_map(graph, ont_iri, DCTERMS.description) if ont_iri else {}

    def _first(pred, default: str = "") -> str:
        return str(next(graph.objects(ont_iri, pred), default)) if ont_iri else default

    return graph, {
        "name": ttl_path.stem,
        "iri": str(ont_iri or f"https://w3id.org/seaborne-crude/{ttl_path.stem}"),
        "version": _first(OWL.versionInfo, "0.1.0"),
        "version_iri": _first(OWL.versionIRI),
        "title_en": titles.get("en", titles.get("", ttl_path.stem)),
        "title_es": titles.get("es", ""),
        "desc_en": descs.get("en", descs.get("", "")),
        "desc_es": descs.get("es", ""),
        "creator": _first(DCTERMS.creator, "Pau Colomé Diaz"),
        "license_iri": _first(DCTERMS.license, "https://creativecommons.org/licenses/by/4.0/"),
        "prefix": _first(VANN.preferredNamespacePrefix, "sc"),
        "ns_uri": _first(VANN.preferredNamespaceUri, "https://w3id.org/seaborne-crude#"),
    }


def build_pages(out_dir: Path) -> None:
    """Build serializations into out_dir."""
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")

    parsed = []
    for name in MODULE_ORDER:
        ttl_path = ONTOLOGY_DIR / f"{name}.ttl"
        if not ttl_path.is_file():
            raise FileNotFoundError(f"Expected ontology module not found: {ttl_path}")
        parsed.append((ttl_path, *_extract_module_info(ttl_path)))

    version = parsed[0][2]["version"]
    version_dir = out_dir / version
    version_dir.mkdir(parents=True, exist_ok=True)

    for target_dir in (out_dir, version_dir):
        for ttl_path, graph, info in parsed:
            stem = info["name"]
            shutil.copy2(ttl_path, target_dir / f"{stem}.ttl")
            graph.serialize(destination=str(target_dir / f"{stem}.rdf"), format="xml")
            graph.serialize(destination=str(target_dir / f"{stem}.jsonld"), format="json-ld")

    print(f"Built {len(parsed)} modules (version {version}) -> {out_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build static GitHub Pages site for seaborne-crude-ontology.")
    parser.add_argument("--out", default="build/pages", help="Output directory (default: build/pages)")
    args = parser.parse_args()
    build_pages(REPO_ROOT / args.out)


if __name__ == "__main__":
    main()
