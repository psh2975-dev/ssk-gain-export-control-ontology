# -*- coding: utf-8 -*-
"""Check the ontology files, and keep docs/terms.md and docs/renamed_terms.md equal to them.

  - The four modules together say the same as ontology.ttl.
  - Every term has an English label and an English definition.
  - Every term that was renamed after release 0.1.13 is deprecated and points to its new name.
  - The OWL 2 RL closure of the ontology with the example of queries/ puts nothing in two disjoint
    classes. A contradiction added on purpose is found.
"""
import sys

from rdflib import RDF, RDFS, BNode, Graph, URIRef
from rdflib.collection import Collection
from rdflib.compare import to_canonical_graph
from rdflib.namespace import OWL, SH

from graph import B, CORE
from regulation import ROOT, report

FOLDER, HEADER = ROOT / "ontology", URIRef(B.rstrip("/"))
KINDS = {OWL.Class: "class", OWL.ObjectProperty: "object property", OWL.DatatypeProperty: "datatype property"}


def short(x, g):
    if isinstance(x, BNode):
        return " or ".join(short(y, g) for y in Collection(g, g.value(x, OWL.unionOf)))
    return str(x).replace(B, "").replace("#", ":").replace("http://www.w3.org/2001/XMLSchema:", "xsd:").replace("http://www.w3.org/2002/07/owl:", "owl:")


def english(g, s, p):
    return sorted(str(o) for o in g.objects(s, p) if getattr(o, "language", None) == "en")


def terms(g):
    """(name, kind, IRI) of every term, first the ones in use and then the deprecated ones."""
    all_terms = sorted((short(s, g), k, s) for t, k in KINDS.items() for s in set(g.subjects(RDF.type, t)) if str(s).startswith(B))
    old = [t for t in all_terms if (t[2], OWL.deprecated, None) in g]
    return [t for t in all_terms if t not in old], old


def without_header(g):
    out = Graph()
    for t in to_canonical_graph(g):
        if (t[0], RDF.type, OWL.Ontology) not in g and t[0] != HEADER:
            out.add(t)
    return set(out)


def lists(g, live, old):
    """The two documents."""
    a = ["# Terms", "", f"{len(live)} terms in use. The definitions are those of the ontology files.", ""]
    for m in ("core", "intl", "gvc", "bridge"):
        a += [f"## {m}", ""]
        for name, kind, s in live:
            if not name.startswith(m + ":"):
                continue
            side = [f"{w}: {', '.join(sorted(short(x, g) for x in g.objects(s, p)))}" for w, p in (("subclass of", RDFS.subClassOf), ("subject", RDFS.domain), ("object", RDFS.range)) if (s, p, None) in g]
            a += [f"**{name}** ({'; '.join([kind] + side)})  ", " ".join(english(g, s, RDFS.comment)), ""]
    b = ["# Renamed terms", "", f"{len(old)} properties of release 0.1.13 have a new name. The old names are kept as deprecated equivalents (`owl:equivalentProperty`). A program that applies OWL reasoning reads data with the old names as they are; without it, replace the old names by the new ones first, because the queries and shapes use the new names only.", "", "| Old name | New name |", "|:--|:--|"]
    b += [f"| {n} | {', '.join(short(x, g) for x in g.objects(s, OWL.equivalentProperty))} |" for n, _, s in old]
    return {"terms.md": "\n".join(a).rstrip() + "\n", "renamed_terms.md": "\n".join(b) + "\n"}


def clashes(g):
    """Individuals in two disjoint classes after the OWL 2 RL closure."""
    from owlrl import DeductiveClosure, OWLRL_Semantics
    DeductiveClosure(OWLRL_Semantics).expand(g)
    pairs = set(g.subject_objects(OWL.disjointWith))
    return sorted({str(x) for a, b in pairs for x in set(g.subjects(RDF.type, a)) & set(g.subjects(RDF.type, b))})


def main():
    g = Graph().parse(FOLDER / "ontology.ttl")
    parts = Graph()
    for m in ("core", "intl", "gvc", "bridge"):
        parts.parse(FOLDER / f"{m}.ttl")
    live, old = terms(g)
    shapes = Graph().parse(FOLDER / "shapes.ttl")
    docs, same = lists(g, live, old), {}
    for name, text in docs.items():
        path = ROOT / "docs" / name
        if "--write" in sys.argv:
            path.write_text(text, encoding="utf-8", newline="\n")
        same[name] = path.exists() and path.read_text(encoding="utf-8") == text
    world = Graph()
    for f in (FOLDER / "ontology.ttl", ROOT / "queries" / "example.ttl"):
        world.parse(f)
    injected = Graph()
    for t in world:
        injected.add(t)
    x = URIRef("https://example.org/cq/CountryA")
    injected.add((x, RDF.type, CORE.Event))
    return report("ontology_check", {
        "version": str(g.value(HEADER, OWL.versionInfo)), "terms": {k: sum(t[1] == k for t in live) for k in KINDS.values()} | {"in use": len(live)},
        "deprecated_names": len(old), "deprecated_names_with_one_new_name": sum(len([o for o in g.objects(s, OWL.equivalentProperty) if any(o == t[2] for t in live)]) == 1 for _, _, s in old),
        "without_english_label": [n for n, _, s in live if not english(g, s, RDFS.label)], "without_english_definition": [n for n, _, s in live if not english(g, s, RDFS.comment)],
        "shapes": len({s for s in shapes.subjects(RDF.type, SH.NodeShape) if isinstance(s, URIRef)}),
        "statements_only_in_the_merged_file": len(without_header(g) - without_header(parts)), "statements_only_in_the_modules": len(without_header(parts) - without_header(g)),
        "in_two_disjoint_classes": clashes(world), "added_contradiction_is_found": str(x) in clashes(injected), "documents_equal_the_ontology": same})


if __name__ == "__main__":
    sys.exit(main())
