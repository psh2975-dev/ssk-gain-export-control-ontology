# -*- coding: utf-8 -*-
"""How often the answer changes when the entry of a listed organization is asked together with the control list.

Every entry of the Entity List (15 CFR 744 Supplement No. 4) is paired with every item, for the
country of the entry. Destinations for which part 746 requires a license for the whole country are
left out of the main figure. That a listed party needs a license is what the regulation says; the
figure shows how much of the answer a control list alone leaves out.
"""
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from graph import ask_listing, ask_pair, control_list_graph, iri, listing_graph, Q_LISTING, shape_results
from regulation import load, reading, report

WHOLE_COUNTRY = {"Cuba": "746.2", "Korea, North": "746.4", "Iran": "746.7", "Russia": "746.8", "Belarus": "746.8", "Syria": "746.9"}


def together(a, b):
    return "y" if "y" in (a, b) else "u" if "u" in (a, b) else "n"


def differing(job):
    """Both regulations in one graph, asked at once."""
    test, rows = job
    K = load("answer_key.json")
    pos = {c: i for i, c in enumerate(K["countries"])}
    whole, out = control_list_graph(reading(), sorted({t[0] for t in test})), []
    for t in listing_graph(rows):
        whole.add(t)
    for e, it, L, b in test:
        got = ask_listing(whole, L["id"])
        if len(got) != 1 or together(ask_pair(whole, e, it, L["country"]), got[0]) != together(K["truth"][e][it][pos[L["country"]]], b):
            out.append([e, it, L["id"]])
    return out


def main():
    K, rows = load("answer_key.json"), load("entity_list.json")
    named = {c: q["section"].split("(")[0] for q in load("part746.json")["requirements"] if q["covers"] != "reasons" for c in q["countries"]}
    assert named == WHOLE_COUNTRY, named
    G = listing_graph(rows)
    state = {str(r.l): "u" if str(r.scope) == "other" else "y" for r in G.query(Q_LISTING)}
    use = [(L, state[str(iri("listing", L["id"]))]) for L in rows if L["country"] and L["scope"] != "blank"]
    pos = {c: i for i, c in enumerate(K["countries"])}
    lines = [v for e in K["truth"].values() for v in e.values()]
    ccl = {c: Counter(v[i] for v in lines) for c, i in pos.items()}

    def tally(pairs):
        t = Counter()
        for L, b in pairs:
            for a, n in ccl[L["country"]].items():
                t[a + b] += n
        n = sum(t.values())
        return {"entries": len(pairs), "pairs": n, "control_list_answer_then_entry_answer": dict(sorted(t.items())),
                "changed_from_not_required_to_required": round(t["ny"] / n, 4),
                "changed_from_undetermined_to_required": round(t["uy"] / n, 4)}
    main_rows = [p for p in use if p[0]["country"] not in WHOLE_COUNTRY]
    countries = sorted({L["country"] for L, _ in main_rows})
    unlisted = Counter()
    for c in countries:
        unlisted.update(ccl[c])
    # 400 pairs drawn with a fixed seed.
    items = [(e, it) for e in K["truth"] for it in K["truth"][e]]
    rnd = random.Random(20261226)
    test = [(*x, *rnd.choice(main_rows)) for x in rnd.sample(items, 400)]
    with ProcessPoolExecutor(5) as ex:
        shapes = ex.submit(shape_results, G)
        wrong = [x for part in ex.map(differing, [(test[i::4], rows) for i in range(4)]) for x in part]
        shapes = shapes.result()
    return report("listed_parties", {
        "entries_read": len(rows), "left_out": {"requirement_cell_empty": sum(L["scope"] == "blank" for L in rows),
                                                "country_not_resolved": sum(not L["country"] and L["scope"] != "blank" for L in rows)},
        "main": tally(main_rows), "with_whole_country_destinations": tally(use),
        "unlisted_party_in_the_same_countries": {"countries": len(countries), "share_of_pairs_requiring_a_license": round(unlisted["y"] / sum(unlisted.values()), 4)},
        "asked_in_one_graph": {"pairs": len(test), "different": wrong[:5]}, "triples_of_the_listing_graph": len(G),
        "shape_results_of_the_listing_graph": shapes})


if __name__ == "__main__":
    sys.exit(main())
