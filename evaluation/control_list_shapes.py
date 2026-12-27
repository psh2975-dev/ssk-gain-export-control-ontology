# -*- coding: utf-8 -*-
"""Validate the graph of the whole control list (378 ECCNs of product groups A, B and C) with the SHACL shapes.

all_pairs.py and license_queries.py ask their questions of the same graph.
"""
import sys

from rdflib import RDF

from graph import CORE, INTL, complete, control_list_graph, shape_results
from regulation import load, reading, report


def build():
    T = reading()
    return complete(control_list_graph(T, sorted(load("answer_key.json")["truth"])), T)


def main():
    g = build()
    found = shape_results(g)
    count = {k: len(set(g.subjects(RDF.type, INTL[k]))) for k in ("ECCN", "ECCNParagraph", "LicenseRequirement", "CountryChartColumn", "ReasonForControl")}
    return report("control_list_shapes", {
        "individuals": count | {"Country": len(set(g.subjects(RDF.type, CORE.Country)))}, "triples": len(g),
        "violations": sum(n for k, n in found.items() if k.startswith("Violation")), "results": found})


if __name__ == "__main__":
    sys.exit(main())
