# -*- coding: utf-8 -*-
"""One query over license requirements, listed parties, ownership, supply and trade.

The control list entries and the Country Chart are read from the regulation. The companies, the
supply relations and the trade values are fictitious, and so is the pairing of items with HS codes.
The destination is read from the supply relation (gvc:hasSupplyDestination), so the person asking gives
no value. A listed owner is reported but not counted as a requirement.
The rule that extends the requirements of a listed party to companies it owns by 50 percent or more
(15 CFR 744.11(a)(1)) was stayed until 9 November 2026 in the edition read here, and the stay was
later extended to 10 January 2027 (Federal Register document 2026-22793). Check whether it is in
force before using this answer.
"""
import sys

from rdflib import RDF, Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, XSD

from graph import B, BRIDGE, CORE, GVC, INTL, PREFIXES, complete, control_list_graph, iri, listing_graph, s, shape_results
from regulation import ROOT, load, reading, report

V = Namespace("urn:example:fictitious:")
ITEMS = {"3B001.a.1": "848620", "3B991.a": "848690"}
DESTINATIONS = ["Vietnam", "Germany"]
CUSTOMERS = ["CustomerListed", "CustomerOwned", "CustomerOther"]
# Expected before the query was run. 3B001.a.1 uses NS column 2 and AT column 1; 3B991.a uses AT
# column 1. In the 2026-08-28 chart Vietnam is marked in NS column 2 but not in AT column 1, and
# Germany in neither.
CHART = {("3B001.a.1", "Vietnam"): ["NS"], ("3B001.a.1", "Germany"): [], ("3B991.a", "Vietnam"): [], ("3B991.a", "Germany"): []}

QUERY = PREFIXES + """
SELECT ?customer ?item ?dest ?reasons ?open ?scope ?owner ?value WHERE {
  ?edge a gvc:SupplyEdge ; gvc:hasSupplyDestination ?dest ; gvc:hasSupplier ?supplier ; gvc:hasCustomer ?customer ;
        bridge:hasSuppliedControlledItem ?item ; gvc:hasSuppliedProduct ?product .
  OPTIONAL { SELECT ?item ?dest (GROUP_CONCAT(DISTINCT STR(?reason); separator=" ") AS ?reasons) WHERE {
    ?supply bridge:hasSuppliedControlledItem ?item ; gvc:hasSupplyDestination ?dest .
    ?item intl:isParagraphOf ?eccn . ?r bridge:restricts ?eccn ; intl:appliesForReason|intl:reasonLabel ?reason .
    { ?r intl:scopeType "entire_entry" } UNION
    { ?r intl:scopeType "sub_items" ; intl:appliesToParagraph ?p . ?item intl:isSubparagraphOf* ?p }
    { ?r intl:usesCountryChartColumn/intl:requiresLicenseFor ?dest } UNION { ?r intl:appliesToDestination ?dest }
  } GROUP BY ?item ?dest }
  OPTIONAL { SELECT ?item ?dest (COUNT(DISTINCT ?r) AS ?open) WHERE {
    ?supply bridge:hasSuppliedControlledItem ?item ; gvc:hasSupplyDestination ?dest .
    ?item intl:isParagraphOf ?eccn . ?r bridge:restricts ?eccn .
    { ?r intl:scopeType "other" . { ?r intl:usesCountryChartColumn/intl:requiresLicenseFor ?dest } UNION { ?r intl:appliesToDestination ?dest } } UNION
    { FILTER( NOT EXISTS { ?r intl:usesCountryChartColumn ?c } && NOT EXISTS { ?r intl:appliesToDestination ?d } ) }
  } GROUP BY ?item ?dest }
  OPTIONAL { ?l intl:listsOrganization|intl:listsPerson ?customer ; intl:imposesLicenseRequirement/intl:coveredItemScope ?scope }
  OPTIONAL { ?owner intl:owns ?customer . ?m intl:listsOrganization|intl:listsPerson ?owner }
  OPTIONAL { ?f gvc:tradesProduct ?product ; gvc:isDestinedForCountry ?dest ; gvc:tradeValueUSD ?value }
} ORDER BY ?customer ?item ?dest"""


def data(T):
    g = complete(control_list_graph(T, sorted({i.split(".")[0] for i in ITEMS})), T)
    us = iri("country", "United States")
    for p, o in ((RDF.type, CORE.Country), (CORE.isoAlpha3, s("USA")), (CORE.canonicalId, s("USA")), (CORE.label, s("United States"))):
        g.add((us, p, o))
    # The wording of a real entry is reused for the fictitious organizations.
    row = next(L for L in load("entity_list.json") if L["scope"] == "all_items")
    for t in listing_graph([dict(row, id=n) for n in ("CustomerListed", "OwnerListed")]):
        g.add(t)
    org = {n: iri("organization", n) for n in ("CustomerListed", "OwnerListed")} | {n: V[n] for n in ("Supplier", "CustomerOwned", "CustomerOther")}
    for n, o in org.items():
        g.add((o, RDF.type, GVC.Company if n != "OwnerListed" else CORE.Organization))
        g.add((o, CORE.label, s(n)))
    g.add((org["OwnerListed"], INTL.owns, org["CustomerOwned"]))
    for k, (item, hs) in enumerate(ITEMS.items()):
        g.add((V[hs], RDF.type, CORE.Product))
        g.add((V[hs], CORE.hsCode, s(hs)))
        g.add((V[hs], INTL.hsVersion, Literal("HS2022")))
        g.add((iri("eccn", item.split(".")[0]), INTL.isApproximatedByHSCode, V[hs]))
        for c in CUSTOMERS:
            for d in DESTINATIONS:
                x = V[f"edge-{c}-{hs}-{d}"]
                for p, o in ((RDF.type, GVC.SupplyEdge), (GVC.hasSupplier, org["Supplier"]), (GVC.hasCustomer, org[c]), (GVC.hasSupplyDestination, iri("country", d)),
                             (GVC.hasSuppliedProduct, V[hs]), (BRIDGE.hasSuppliedControlledItem, iri("paragraph", item))):
                    g.add((x, p, o))
        for j, d in enumerate(DESTINATIONS):
            f = V[f"flow-{hs}-{d}"]
            for p, o in ((RDF.type, GVC.TradeFlow), (GVC.tradesProduct, V[hs]), (GVC.originatesFromCountry, us),
                         (GVC.isDestinedForCountry, iri("country", d)), (GVC.tradeValueUSD, Literal(str(1000 * (1 + 2 * k + j)), datatype=XSD.decimal))):
                g.add((f, p, o))
    return g


def ask(g):
    name = lambda x: str(x).replace("%20", " ").rpartition("/")[2].rpartition(":")[2]
    out = []
    for r in g.query(QUERY):
        out.append({"customer": name(r.customer), "item": name(r.item), "destination": name(r.dest),
                    "reasons_on_the_control_list": sorted(name(x) for x in str(r.reasons).split()) if r.reasons else [],
                    "entry_requires_a_license": r.scope is not None and str(r.scope) != "other", "owner_is_listed": r.owner is not None,
                    "requirements_left_open": int(r.open) if r.open is not None else 0, "trade_value_fictitious": int(r.value)})
    return out


def main():
    g = data(reading())
    got = ask(g)
    expected = [{"reasons_on_the_control_list": CHART[r["item"], r["destination"]], "entry_requires_a_license": r["customer"] == "CustomerListed",
                 "owner_is_listed": r["customer"] == "CustomerOwned"} for r in got]
    ont = Graph().parse(ROOT / "ontology" / "ontology.ttl")
    used = {p for _, p, _ in g if str(p).startswith(B)} | {o for o in g.objects(None, RDF.type) if str(o).startswith(B)}
    return report("cross_domain_example", {
        "cases": len(got), "as_expected": len(got) == len(CUSTOMERS) * len(ITEMS) * len(DESTINATIONS) and all(e.items() <= r.items() for e, r in zip(expected, got)),
        "terms_used": len(used), "undeclared_terms": sorted(str(t) for t in used if (t, RDF.type, None) not in ont),
        "deprecated_terms": sorted(str(t) for t in used if (URIRef(t), OWL.deprecated, None) in ont),
        "shape_results": shape_results(g), "answers": got})


if __name__ == "__main__":
    sys.exit(main())
