# -*- coding: utf-8 -*-
"""Write the reading of the regulation with the terms of the ontology, and ask it with SPARQL.

How the text is written down
  - One row of a requirement table is one intl:LicenseRequirement. A row that mixes items with
    and without a further condition becomes two.
  - "Except" is stated by listing the items that remain (intl:appliesToParagraph).
  - A condition that item numbers cannot express gives intl:scopeType "other". Such a row alone
    never decides that a license is required.
  - A row whose destination could not be resolved to countries carries neither a column nor a
    country, which the ontology defines as undetermined.
  - The requirements of part 746 that follow from the item and the country are written in the same way,
    one for each entry and section (data/part746.json).
  - The destinations that the Country Chart sends to another section, and that part 746 does not settle,
    get a requirement of their own with intl:scopeType "other". It names them and quotes the chart.
  - A requirement for which the regulation states no reason code takes the reason of its column. If it
    has no column either, it carries the wording only (intl:reasonLabel).

python evaluation/graph.py list.ttl [ECCN ...] writes the graph of the whole list, or of some entries.
"""
from __future__ import annotations

from urllib.parse import quote

from rdflib import RDF, RDFS, Graph, Literal, Namespace, URIRef
from rdflib.namespace import XSD

from regulation import ROOT, below, code_of, load, reading

B = "https://w3id.org/ssk-gain/ontology/"
CORE, INTL, GVC, BRIDGE = (Namespace(f"{B}{m}#") for m in ("core", "intl", "gvc", "bridge"))
X = Namespace("https://example.org/data/")
PREFIXES = f"PREFIX core: <{CORE}> PREFIX intl: <{INTL}> PREFIX gvc: <{GVC}> PREFIX bridge: <{BRIDGE}> PREFIX xsd: <{XSD}>\n"
SCOPE = {"all_items": "all_subject_items", "ccl_items": "ccl_items", "open": "other"}


def iri(kind, name):
    return X[kind + "/" + quote(str(name), safe="")]


def s(v):
    """A plain string. rdflib keeps "x" and "x"^^xsd:string apart although RDF 1.1 does not, so a
    query that asks for "x" would find nothing if the data carried the datatype."""
    return Literal(v)


def remaining(paras, include, exclude):
    """The highest items that remain once the excluded ones are taken out."""
    kids = {}
    for p, v in paras.items():
        kids.setdefault(v["parent"] or "", []).append(p)
    out = []

    def walk(p):
        if any(below(p, x) for x in exclude):
            return
        if any(below(x, p) for x in exclude):
            for k in kids.get(p, []):
                walk(k)
        else:
            out.append(p)
    for p in include or kids.get("", []):
        walk(p)
    return out


def reason(r):
    """The reason code of a row, or its wording if it has none."""
    code = code_of(r)
    return code, None if code else r["scope_text"]


def control_list_graph(T, eccns):
    """The Country Chart and the license requirements of the given ECCNs."""
    g = Graph()
    for c in list(T["chart"]) + list(T["chart_other"]):
        g.add((iri("country", c), RDF.type, CORE.Country))
    for c, cols in T["chart"].items():
        for k in cols:
            g.add((iri("column", k), RDF.type, INTL.CountryChartColumn))
            g.add((iri("column", k), INTL.isColumnOfReason, iri("reason", k[:2])))
            g.add((iri("column", k), INTL.requiresLicenseFor, iri("country", c)))
    rows = {}
    for r in T["rows"]:
        rows.setdefault(r["eccn"], []).append(r)
    for e in eccns:
        E, paras = iri("eccn", e), T["items"][e]["paragraphs"]
        g.add((E, RDF.type, INTL.ECCN))
        g.add((E, INTL.eccn, s(e)))
        for p, v in paras.items():
            n = iri("paragraph", e + "." + p)
            g.add((n, RDF.type, INTL.ECCNParagraph))
            g.add((n, INTL.isParagraphOf, E))
            g.add((n, INTL.paragraphId, s(p)))
            if v["parent"]:
                g.add((n, INTL.isSubparagraphOf, iri("paragraph", e + "." + v["parent"])))
        for r in rows.get(e, []):
            for i, part in enumerate(r["parts"]):
                n = iri("requirement", f"{r['id']}-{i + 1}")
                g.add((n, RDF.type, INTL.LicenseRequirement))
                g.add((n, BRIDGE.restricts, E))
                code, label = reason(r)
                if code:
                    g.add((n, INTL.appliesForReason, iri("reason", code)))
                    g.add((iri("reason", code), RDF.type, INTL.ReasonForControl))
                else:
                    g.add((n, INTL.reasonLabel, s(label)))
                g.add((n, INTL.scopeText, s(r["scope_text"])))
                g.add((n, INTL.destinationText, s(r["destination_text"])))
                if r.get("part746"):
                    g.add((n, CORE.source, s(f"15 CFR {r['part746']} (2026-08-28)")))
                sub = bool(part["include"] or part["exclude"])
                g.add((n, INTL.scopeType, s("other" if part["condition"] else "sub_items" if sub else "entire_entry")))
                for p in remaining(paras, part["include"], part["exclude"]) if sub else []:
                    if p in paras:
                        g.add((n, INTL.appliesToParagraph, iri("paragraph", e + "." + p)))
                for k in r["columns"]:
                    g.add((n, INTL.usesCountryChartColumn, iri("column", k)))
                for c in r["countries"]:
                    g.add((n, INTL.appliesToDestination, iri("country", c)))
    return g


def complete(g, T):
    """Add the descriptive values the shapes require: codes, headings, the wording of each item and the edition read."""
    for name, code in load("country_codes.json").items():
        c = iri("country", name)
        for p, o in ((CORE.isoAlpha3, code), (CORE.canonicalId, code), (CORE.label, name)):
            g.add((c, p, s(o)))
    # No country is marked in the anti-terrorism columns, so they appear only through the rows that use them.
    for c in set(g.objects(None, INTL.usesCountryChartColumn)):
        g.add((c, RDF.type, INTL.CountryChartColumn))
        g.add((c, INTL.isColumnOfReason, iri("reason", str(c).rpartition("/")[2][:2])))
    for c in list(g.subjects(RDF.type, INTL.CountryChartColumn)):
        g.add((c, INTL.columnId, s(str(c).rpartition("/")[2])))
        g.add((c, CORE.source, s("15 CFR 738 Supplement No. 1 (2026-08-28)")))
        g.add((g.value(c, INTL.isColumnOfReason), RDF.type, INTL.ReasonForControl))
    for r in set(g.subjects(RDF.type, INTL.LicenseRequirement)) - set(g.subjects(CORE.source, None)):
        g.add((r, CORE.source, s("15 CFR 774 Supplement No. 1, with the footnotes of 15 CFR 738 Supplement No. 1 (2026-08-28)")))
    for r in list(g.subjects(RDF.type, INTL.ReasonForControl)):
        g.add((r, INTL.reasonCode, s(str(r).rpartition("/")[2])))
    for e in list(g.subjects(RDF.type, INTL.ECCN)):
        code = str(g.value(e, INTL.eccn))
        g.add((e, INTL.eccnHeading, s(T["items"][code]["title"])))
        g.add((e, INTL.designationWording, s(T["items"][code]["title"])))
        for p, v in T["items"][code]["paragraphs"].items():
            if v["text"]:
                g.add((iri("paragraph", code + "." + p), INTL.designationWording, s(v["text"])))
    return g


def listing_graph(rows):
    """Entries of the Entity List with the license requirement stated in each entry.
    An entry with an empty requirement cell carries no requirement."""
    g, m = Graph(), iri("measure", "EAR-744")
    g.add((m, RDF.type, INTL.ExportControl))
    for L in rows:
        n, q, o = iri("listing", L["id"]), iri("listing-requirement", L["id"]), iri("organization", L["id"])
        g.add((o, RDF.type, CORE.Organization))
        g.add((o, CORE.label, s("Organization of entry " + L["id"])))
        g.add((n, RDF.type, INTL.SanctionListing))
        g.add((n, INTL.listsOrganization, o))
        g.add((n, INTL.isBasedOnMeasure, m))
        g.add((n, CORE.source, s("15 CFR 744 Supplement No. 4 (2026-08-28)")))
        if L["scope"] != "blank":
            g.add((n, INTL.imposesLicenseRequirement, q))
            g.add((q, RDF.type, INTL.ListingLicenseRequirement))
            g.add((q, INTL.coveredItemScope, Literal(SCOPE[L["scope"]])))
            g.add((q, INTL.requirementText, s(L["requirement_text"])))
    return g


# ---------------------------------------------------------------- questions
# Which requirements cover the item: yes, no, or undetermined.
Q_COVER = PREFIXES + """
SELECT ?r ?cover WHERE {
  ?r bridge:restricts ?eccn . OPTIONAL { ?r intl:scopeType ?given } BIND(COALESCE(?given, "other") AS ?type)
  BIND( IF(EXISTS { ?r intl:appliesToParagraph ?q . ?item intl:isSubparagraphOf* ?q }, "in",
        IF(EXISTS { ?r intl:appliesToParagraph ?q2 . ?q2 intl:isSubparagraphOf+ ?item }, "above",
        IF(EXISTS { ?r intl:appliesToParagraph ?q3 }, "out", "none"))) AS ?place )
  BIND( IF(?type = "entire_entry", "yes",
        IF(?type = "sub_items", IF(?place = "in", "yes", IF(?place = "out" && ?item != ?eccn, "no", "undetermined")),
        IF(?place = "out" && ?item != ?eccn, "no", "undetermined"))) AS ?cover )
}"""
# Which requirements apply to the destination.
Q_DESTINATION = PREFIXES + """
SELECT ?r ?dest WHERE {
  ?r bridge:restricts ?eccn .
  BIND( IF(EXISTS { ?r intl:usesCountryChartColumn/intl:requiresLicenseFor ?country } || EXISTS { ?r intl:appliesToDestination ?country }, "yes",
        IF(EXISTS { ?r intl:usesCountryChartColumn ?col }, IF(EXISTS { ?any intl:requiresLicenseFor ?country }, "no", "undetermined"),
        IF(EXISTS { ?r intl:appliesToDestination ?other }, "no", "undetermined"))) AS ?dest )
}"""
# What the entry of a listed organization or person requires.
Q_LISTING = PREFIXES + """
SELECT ?l ?scope WHERE {
  ?l a intl:SanctionListing ; intl:listsOrganization|intl:listsPerson ?party ; intl:imposesLicenseRequirement ?q . ?q intl:coveredItemScope ?scope }"""


def item_iri(eccn, item):
    return iri("paragraph", f"{eccn}.{item}") if item else iri("eccn", eccn)


# The values are written into the text because rdflib does not bind outer variables inside EXISTS beforehand.
def ask_cover(g, eccn, item):
    q = Q_COVER.replace("?eccn", iri("eccn", eccn).n3()).replace("?item", item_iri(eccn, item).n3())
    return {str(r.r): str(r.cover) for r in g.query(q)}


def ask_destination(g, country, eccn=None):
    q = Q_DESTINATION.replace("?country", iri("country", country).n3())
    if eccn:
        q = q.replace("?eccn", iri("eccn", eccn).n3())
    return {str(r.r): str(r.dest) for r in g.query(q)}


def ask_listing(g, listing_id):
    q = Q_LISTING.replace("?party", iri("organization", listing_id).n3())
    return ["u" if str(r.scope) == "other" else "y" for r in g.query(q)]


def join(cover, dest):
    """Combine the two verdicts for each requirement and give one letter for the pair."""
    states = {"n" if "no" in (v, dest[r]) else "y" if v == dest[r] == "yes" else "u" for r, v in cover.items()}
    return "y" if "y" in states else "u" if "u" in states else "n"


def ask_pair(g, eccn, item, country):
    return join(ask_cover(g, eccn, item), ask_destination(g, country, eccn))


# ---------------------------------------------------------------- shapes
def shape_results(g):
    """Validate a graph with the SHACL shapes and count the results by severity and message."""
    from collections import Counter

    from pyshacl import validate
    d = Graph()
    for t in g:
        d.add(t)
    for t in Graph().parse(ROOT / "ontology" / "ontology.ttl").triples((None, RDFS.subClassOf, None)):
        if isinstance(t[2], URIRef):
            d.add(t)
    sh = Namespace("http://www.w3.org/ns/shacl#")
    _, rep, _ = validate(d, shacl_graph=Graph().parse(ROOT / "ontology" / "shapes.ttl"), advanced=True)
    out = Counter()
    for r in rep.subjects(RDF.type, sh.ValidationResult):
        msgs = sorted(str(m) for m in rep.objects(r, sh.resultMessage) if getattr(m, "language", None) in (None, "en"))
        out[str(rep.value(r, sh.resultSeverity)).rpartition("#")[2] + " | " + (msgs[0] if msgs else "")] += 1
    return dict(sorted(out.items()))


if __name__ == "__main__":
    import sys
    T, known = reading(), sorted(load("answer_key.json")["truth"])
    if unknown := sorted(set(sys.argv[2:]) - set(known)):
        sys.exit(f"No requirement is stated here for {', '.join(unknown)}. This does not mean that no license is needed: "
                 "the entry may refer to another agency, or may not be in product groups A, B and C. Nothing was written.")
    g = complete(control_list_graph(T, sys.argv[2:] or known), T)
    for name, space in (("core", CORE), ("intl", INTL), ("gvc", GVC), ("bridge", BRIDGE)):
        g.bind(name, space)
    g.serialize(sys.argv[1], format="turtle", encoding="utf-8")
    print(len(g), "triples written to", sys.argv[1])
