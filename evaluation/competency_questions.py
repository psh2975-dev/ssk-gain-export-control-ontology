# -*- coding: utf-8 -*-
"""Ask the competency questions of queries/ on a small fictitious case.

For each question: every term is declared and not deprecated, and the answer equals the one in
queries/expected.json, which was worked out by hand from queries/example.ttl. The case shows that
the terms can express the question and its answer. It says nothing about real records.
"""
import json
import re
import sys

from rdflib import RDF, Graph, URIRef
from rdflib.namespace import OWL

from graph import B, shape_results
from regulation import ROOT, report

FOLDER = ROOT / "queries"


def text(v):
    v = "" if v is None else str(v).replace("https://example.org/cq/", "")
    v = " | ".join(sorted(v.split(" | ")))   # GROUP_CONCAT gives no fixed order
    return str(round(float(v), 4)) if re.fullmatch(r"-?\d+(\.\d+)?(E.*)?", v) else v


def main():
    ont, data = Graph().parse(ROOT / "ontology" / "ontology.ttl"), Graph().parse(FOLDER / "example.ttl")
    expected = json.loads((FOLDER / "expected.json").read_text(encoding="utf-8"))
    files = sorted(FOLDER.glob("*.rq"))
    wrong, undeclared, deprecated, on_nothing = {}, set(), set(), []
    for f in files:
        q = f.read_text(encoding="utf-8")
        for m, n in re.findall(r"\b(core|intl|gvc|bridge):(\w+)", re.sub(r"(?m)^\s*#.*$|\"[^\"]*\"", "", q)):
            t = URIRef(f"{B}{m}#{n}")
            undeclared |= {f"{m}:{n}"} if (t, RDF.type, None) not in ont else set()
            deprecated |= {f"{m}:{n}"} if (t, OWL.deprecated, None) in ont else set()
        got = sorted([text(v) for v in r] for r in data.query(q))
        if got != sorted(expected.get(f.stem, [])) or not got:
            wrong[f.stem] = got
        if any(any(v is not None and text(v) not in ("", "0.0") for v in r) for r in Graph().query(q)):
            on_nothing.append(f.stem)
    if wrong:
        print(json.dumps(wrong, indent=1))
    return report("competency_questions", {
        "questions": len(files), "answered_as_expected": len(files) - len(wrong), "answers_on_an_empty_graph": on_nothing,
        "undeclared_terms": sorted(undeclared), "deprecated_terms": sorted(deprecated), "shape_results_of_the_example": shape_results(data)})


if __name__ == "__main__":
    sys.exit(main())
