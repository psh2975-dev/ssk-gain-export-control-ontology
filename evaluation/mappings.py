# -*- coding: utf-8 -*-
"""Count the correspondences with three earlier vocabularies and check the two files of mappings/ against each other.

Every current term of the ontology must have one line for each vocabulary in mappings.csv, and mappings.ttl
must state the same. What the counterparts mean was judged by two readers, not by this program; see mappings/README.md.
"""
import csv
import sys
from collections import Counter

from rdflib import Graph, URIRef
from rdflib.namespace import OWL, RDF, SKOS

from graph import B
from regulation import ROOT, report

SPACE = {"ftm": "https://schema.followthemoney.tech/#", "coy": "https://schema.coypu.org/global#", "gta": "https://schema.coypu.org/gta#",
         "vtf": "https://schema.coypu.org/vtf#", "cube": "https://schema.coypu.org/coy-cube#", "tarrifiq": "http://tarrifiq.local/ontology#"}
KIND = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)


def address(name):
    prefix, _, rest = name.partition(":")
    return URIRef(SPACE[prefix] + rest)


def main():
    ont, ttl = Graph().parse(ROOT / "ontology" / "ontology.ttl"), Graph().parse(ROOT / "mappings" / "mappings.ttl")
    current = {t for k in KIND for t in ont.subjects(RDF.type, k) if str(t).startswith(B) and (t, OWL.deprecated, None) not in ont}
    rows = list(csv.DictReader((ROOT / "mappings" / "mappings.csv").open(encoding="utf-8")))
    ours = lambda n: URIRef(B + n.replace(":", "#", 1))
    vocabularies = sorted({r["vocabulary"] for r in rows})
    said = {(ours(r["term"]), SKOS[r["relation"] + "Match"], address(t)) for r in rows if r["relation"] != "none" for t in r["counterpart"].split(" + ") if not t.startswith("topic")}
    best = {}
    for r in rows:
        best.setdefault(r["term"], []).append(r["relation"])
    without = lambda *k: sorted(t for t, v in best.items() if not set(k) & set(v))
    near, any_ = without("exact", "close"), without("exact", "close", "broad", "narrow", "related")
    return report("mappings", {
        "terms": len(current), "every_term_has_a_line_for_each_vocabulary": Counter((ours(r["term"]), r["vocabulary"]) for r in rows) == Counter((t, v) for t in current for v in vocabularies),
        "ttl_states_the_same_as_csv": set(ttl) == said, "statements": len(ttl), "not_imported_by_the_ontology": not any("mappings" in str(o) for o in ont.objects(None, OWL.imports)),
        "relations": {v: dict(sorted(Counter(r["relation"] for r in rows if r["vocabulary"] == v).items())) for v in vocabularies},
        "terms_with_an_exact_or_close_counterpart": len(best) - len(near), "terms_without_one": len(near), "terms_without_any_counterpart": len(any_),
        "without_any_counterpart": any_})


if __name__ == "__main__":
    sys.exit(main())
