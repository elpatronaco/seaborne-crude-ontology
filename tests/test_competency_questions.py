# MIT License — Copyright (c) 2026 Pau Colomé
"""End-to-end SPARQL competency question tests over HermiT-materialized F01-F03."""

from rdflib import Graph, URIRef

from conftest import QUERIES_DIR


def _run_cq(graph: Graph, filename: str) -> list[tuple[str | None, ...]]:
    query = (QUERIES_DIR / filename).read_text(encoding="utf-8")
    rows = []
    for row in graph.query(query):
        cleaned = tuple(
            str(cell).rsplit("#", 1)[-1]
            if isinstance(cell, URIRef)
            else (str(cell) if cell is not None else None)
            for cell in row
        )
        rows.append(cleaned)
    return rows


def test_cq01_sea_transit_risk(inferred_all_datasets: Graph) -> None:
    assert _run_cq(inferred_all_datasets, "cq01.rq") == [
        ("SC-2026-F01", "f01-sweet-crude-cargo", "FOB", "f01-buyer", "OnBoardAtLoadPort"),
        ("SC-2026-F02A", "f02a-cargo", "CFR", "f02a-buyer", "OnBoardAtLoadPort"),
        ("SC-2026-F02B", "f02b-cargo", "CIF", "f02b-buyer", "OnBoardAtLoadPort"),
        ("SC-2026-F03A", "f03a-cargo", "DAP", "f03a-seller", "ArrivalAtDestination"),
        ("SC-2026-F03B", "f03b-cargo", "DAP", "f03b-seller", "ArrivalAtDestination"),
    ]


def test_cq02_freight_and_insurance(inferred_all_datasets: Graph) -> None:
    assert _run_cq(inferred_all_datasets, "cq02.rq") == [
        ("SC-2026-F01", "FOB", "f01-buyer", None),
        ("SC-2026-F02A", "CFR", "f02a-seller", None),
        ("SC-2026-F02B", "CIF", "f02b-seller", "f02b-seller"),
        ("SC-2026-F03A", "DAP", "f03a-seller", None),
        ("SC-2026-F03B", "DAP", "f03b-seller", None),
    ]


def test_cq03_incoterms_edition_and_override(inferred_all_datasets: Graph) -> None:
    assert _run_cq(inferred_all_datasets, "cq03.rq") == [
        ("SC-2026-F01", "Incoterms2020", "Incoterms2020", "false"),
        ("SC-2026-F02A", "Incoterms2020", "Incoterms2010", "true"),
        ("SC-2026-F02B", "Incoterms2010", "Incoterms2010", "false"),
        ("SC-2026-F03A", "Incoterms2020", "Incoterms2020", "false"),
        ("SC-2026-F03B", "Incoterms2020", "Incoterms2020", "false"),
    ]


def test_cq04_recaps_and_gtcs(inferred_all_datasets: Graph) -> None:
    assert _run_cq(inferred_all_datasets, "cq04.rq") == [
        ("SC-2026-F01", "SpotContract", "f01-sweet-crude-recap", "f01-gtc"),
        ("SC-2026-F02A", "SpotContract", "f02a-recap", "f02a-gtc"),
        ("SC-2026-F02B", "SpotContract", "f02b-recap", "f02b-gtc"),
        ("SC-2026-F03A", "TermContract", "f03a-recap-1", "f03a-gtc"),
        ("SC-2026-F03A", "TermContract", "f03a-recap-2", "f03a-gtc"),
        ("SC-2026-F03B", "SpotContract", "f03b-recap", "f03b-gtc"),
    ]


def test_cq05_seller_freight_and_transit_risk(inferred_all_datasets: Graph) -> None:
    assert _run_cq(inferred_all_datasets, "cq05.rq") == [
        ("SC-2026-F03A", "DAP"),
        ("SC-2026-F03B", "DAP"),
    ]
