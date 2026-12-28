# -*- coding: utf-8 -*-
"""Show that each constraint of the shapes reports a faulty input.

data/shape_examples.json holds small faulty graphs. Each is validated, and the constraints that
report a result are compared with the expected ones. A constraint is named by shape, path and
kind, and by the start of its message where one shape holds several of the same kind. The parts of
an sh:or, sh:and, sh:not or sh:xone are not counted on their own. The conforming case is shown by
control_list_shapes.py and listed_parties.py.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

from rdflib import RDF, RDFS, BNode, Graph, Namespace, URIRef
from rdflib.collection import Collection

from graph import B
from regulation import ROOT, load, report

SH = Namespace("http://www.w3.org/ns/shacl#")
HEAD = "".join(f"@prefix {m}: <{B}{m}#> .\n" for m in ("core", "intl", "gvc", "bridge")) + "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n@prefix ex: <https://example.org/data/> .\n"
KINDS = {p: p[0].upper() + p[1:] for p in (
    "class", "datatype", "nodeKind", "minCount", "maxCount", "minExclusive", "minInclusive", "maxExclusive", "maxInclusive", "minLength", "maxLength", "pattern", "uniqueLang",
    "equals", "disjoint", "lessThan", "lessThanOrEquals", "not", "and", "or", "xone", "node", "closed", "hasValue", "in")}
KINDS["sparql"] = "SPARQL"


@lru_cache(None)
def shapes():
    return Graph().parse(ROOT / "ontology" / "shapes.ttl")


@lru_cache(None)
def hierarchy():
    return [t for t in Graph().parse(ROOT / "ontology" / "ontology.ttl").triples((None, RDFS.subClassOf, None)) if isinstance(t[2], URIRef)]


def path(p):
    if p is None:
        return ""
    if not isinstance(p, BNode):
        return str(p).replace(B, "").replace("#", ":").split("/ns/")[-1]
    if (either := shapes().value(p, SH.alternativePath)) is not None:
        return "[alternativePath " + "|".join(path(b) for b in Collection(shapes(), either)) + "]"
    return "[" + " ".join(sorted(f"{str(a).rpartition('#')[2]} {path(b)}" for a, b in shapes().predicate_objects(p))) + "]"


def message(x):
    """The start of the English message, which tells apart several SPARQL constraints of one shape."""
    return min(str(m) for m in shapes().objects(x, SH.message) if m.language == "en")[:60]


@lru_cache(None)
def index():
    """Named shape and path of every shape node, and the constraints that are declared."""
    sg, owner, declared = shapes(), {}, set()
    for s in sorted(x for x in sg.subjects(RDF.type, SH.NodeShape) if isinstance(x, URIRef)):
        todo = [s]
        while todo:
            n = todo.pop()
            if n in owner:
                continue
            owner[n] = (str(s).rpartition("#")[2], path(sg.value(n, SH.path)))
            if (n, SH.deactivated, None) not in sg:
                for k, v in KINDS.items():
                    values = list(sg.objects(n, SH[k]))
                    if k == "sparql" and len(values) > 1:
                        declared |= {(*owner[n], f"{v}: {message(x)}") for x in values}
                    elif k == "not" and len(values) > 1:
                        declared |= {(*owner[n], f"{v}: {path(sg.value(x, SH['class']))}") for x in values}
                    elif values:
                        declared.add((*owner[n], v))
            todo += list(sg.objects(n, SH.property))
    return owner, declared


def constraints():
    return index()[1]


def hits(g):
    from pyshacl import validate
    data, owner = Graph(), index()[0]
    for t in list(g) + hierarchy():
        data.add(t)
    _, rep, _ = validate(data, shacl_graph=shapes(), advanced=True)
    out = set()
    for r in rep.subjects(RDF.type, SH.ValidationResult):
        s = rep.value(r, SH.sourceShape)
        if s in owner:   # results inside sh:or and sh:not have no named shape of their own
            kind = str(rep.value(r, SH.sourceConstraintComponent)).rpartition("#")[2].replace("ConstraintComponent", "")
            if kind == "SPARQL" and len(list(shapes().objects(s, SH.sparql))) > 1:
                kind += ": " + message(rep.value(r, SH.sourceConstraint))
            elif kind == "Not" and len(nots := list(shapes().objects(s, SH["not"]))) > 1:
                for c in (shapes().value(x, SH["class"]) for x in nots):   # the report does not say which of them
                    if (rep.value(r, SH.focusNode), RDF.type, c) in data:
                        out.add((*owner[s], f"{kind}: {path(c)}"))
                continue
            out.add((*owner[s], kind))
    return sorted(out)


def check(x):
    return hits(Graph().parse(data=x["turtle"], format="turtle")) == [tuple(h) for h in x["expected"]]


if __name__ == "__main__":
    X = load("shape_examples.json")
    with ProcessPoolExecutor(6) as ex:
        ok = list(ex.map(check, X, chunksize=2))
    fired, declared = {tuple(h) for x in X for h in x["expected"]}, constraints()
    sys.exit(report("shape_examples", {
        "shapes": len({s[0] for s in index()[0].values()}), "constraints": len(declared), "faulty_examples": len(X), "examples_with_the_expected_results": sum(ok),
        "constraints_that_report_a_fault": len(fired & declared), "constraints_without_an_example": sorted(map(list, declared - fired))}))
