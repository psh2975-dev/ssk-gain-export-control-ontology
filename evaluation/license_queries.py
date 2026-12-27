# -*- coding: utf-8 -*-
"""Run the published license queries on the whole control list and compare every line with the tables.

license1.rq, license2.rq   reasons and chart columns of every item
license3.rq                every line (item, reason, destination, answer), and the answer that the lines of
                           an item give together, against data/answer_key.json
license4.rq                the named items that differ. Destinations that every requirement treats alike are
                           asked once

The items are all items of an entry, also those that have items below them, and the entry itself. Each
graph holds two entries, so a query that mixes entries is noticed. The lines that are expected are worked
out from the tables by regulation.py, without SPARQL.

queries/example.ttl shows that the queries give the answers worked out by hand on a small case;
this program shows that the same files also hold on the real list.

One requirement of 7A611 names only an item that the regulation reserves (7A611.y). The tables have no
such item, so the requirement names none in the graph, and the queries give it as undetermined for the
entry and its items. The lines that differ all come from it. The answers do not change, because other
requirements decide them.
"""
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

from graph import complete, control_list_graph, iri, item_iri, reason, remaining
from regulation import ROOT, both, covers, either, load, reaches, reading, report

WORD = {"y": "yes", "u": "undetermined"}
SAY = {"y": "required", "u": "undetermined"}


@lru_cache(None)
def given():
    return reading(), load("answer_key.json"), {n: (ROOT / f"queries/license{n}.rq").read_text(encoding="utf-8") for n in (1, 2, 3, 4)}


def lines(g, q):
    return {tuple(None if v is None else str(v) for v in r) for r in g.query(q)}


def expected(e, T, countries):
    """The lines that each query must give for one entry, and how its requirements treat each destination."""
    rows, paras = [r for r in T["rows"] if r["eccn"] == e], T["items"][e]["paragraphs"]
    where = {c: str(iri("country", c)) for c in countries}
    to = [{c: reaches(r, c, T) for c in countries} for r in rows]
    out, says = {n: set() for n in (1, 2, 3, 4)}, {}
    for it in [""] + list(paras):
        i = str(item_iri(e, it))
        for r, reach in zip(rows, to):
            code, label = reason(r)
            why = str(iri("reason", code)) if code else label
            for v in {covers(p, it) for p in r["parts"]} - {"n"}:
                out[1].add((i, why, WORD[v]))
                out[2] |= {(i, why, str(iri("column", k)), WORD[v]) for k in r["columns"]}
                if not r["columns"] and not r["countries"]:
                    out[3].add((i, why, None, SAY["u"]))
                else:
                    out[3] |= {(i, why, where[c], SAY[both(v, a)]) for c, a in reach.items() if a != "n"}
                for c, a in reach.items():
                    says.setdefault((it, c), set()).add(both(v, a))
    for r, reach in zip(rows, to):
        for p in r["parts"]:
            if p["condition"] or not (p["include"] or p["exclude"]):
                continue
            tops = [q for q in remaining(paras, p["include"], p["exclude"]) if q in paras]
            for c in (c for c, a in reach.items() if a == "y"):
                free = [q for q in paras if either(says.get((q, c), ())) == "n"]
                out[4] |= {(str(iri("eccn", e)), str(item_iri(e, a)), str(item_iri(e, b)), where[c]) for a in tops for b in free}
    return out, [tuple(x[c] for x in to) for c in countries]


def pair(two):
    T, K, Q = given()
    g, out = complete(control_list_graph(T, two), T), Counter()
    want, treat = {n: set() for n in Q}, [()] * len(K["countries"])
    for e in two:
        w, t = expected(e, T, K["countries"])
        for n in Q:
            want[n] |= w[n]
        treat = [a + (b,) for a, b in zip(treat, t)]
    got = {n: lines(g, Q[n]) for n in (1, 2, 3)}
    # license4: one destination of each group that every requirement treats alike
    first = {}
    for c, k in zip(K["countries"], treat):
        first.setdefault(k, str(iri("country", c)))
    ask = set(first.values())
    got[4] = set().union(*(lines(g, Q[4].replace("https://example.org/cq/CountryC", d)) for d in ask))
    want[4] = {x for x in want[4] if x[3] in ask}
    odd = set()
    for n in Q:
        differ = got[n] ^ want[n]
        out[f"license{n} lines"] += len(want[n])
        out[f"license{n} lines that differ"] += len(differ)
        odd |= {x[0].rpartition("/")[2].partition(".")[0] for x in differ}
    out["license4 destinations asked"] += len(ask)
    # license3: join the lines of an item into one answer for each destination and compare it with the key
    say = {}
    for item, _, dest, answer in got[3]:
        say.setdefault((item, dest), set()).add("y" if answer == "required" else "u")
    for e in two:
        for it, v in K["truth"][e].items():
            i = str(item_iri(e, it))
            for c, a in zip(K["countries"], v):
                b = either(say.get((i, str(iri("country", c))), set()) | say.get((i, None), set()))
                out["license3 pairs"] += 1
                out["license3 pairs that differ from the key"] += a != b
    return out, odd


if __name__ == "__main__":
    E = sorted(given()[1]["truth"], key=lambda e: -len(given()[0]["items"][e]["paragraphs"]))
    half = len(E) // 2
    pairs = [[a, b] for a, b in zip(E[:half], reversed(E[half:]))]
    assert sorted(sum(pairs, [])) == sorted(E)
    total, odd = Counter(), set()
    with ProcessPoolExecutor(6) as ex:
        for c, o in ex.map(pair, pairs, chunksize=2):
            total.update(c)
            odd |= o
    sys.exit(report("license_queries", {"entries": len(E), **dict(sorted(total.items())), "entries with lines that differ": sorted(odd)}))
