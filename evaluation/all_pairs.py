# -*- coding: utf-8 -*-
"""Ask the graph every item and country pair and compare the answers with the answer key.

The graph is the one that control_list_shapes.py validates. It is built from the same tables as the
key, so this shows that nothing is lost when the requirements are written with the terms of the
ontology. Whether the regulation was read correctly is another question; see independent_checks.py.
"""
import os
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from graph import ask_cover, ask_destination, complete, control_list_graph, join
from regulation import answers, load, reading, report

_T = {}


def tables():
    if not _T:
        _T.update(reading())
    return _T


def destinations(countries):
    g = complete(control_list_graph(tables(), sorted(load("answer_key.json")["truth"])), tables())
    return {c: ask_destination(g, c) for c in countries}


def coverage(eccns):
    truth = load("answer_key.json")["truth"]
    out = {}
    for e in eccns:
        g = complete(control_list_graph(tables(), [e]), tables())
        out[e] = {it: ask_cover(g, e, it) for it in truth[e]}
    return out


def main():
    K = load("answer_key.json")
    countries, truth = K["countries"], K["truth"]
    computed = answers(tables())
    n = max(2, (os.cpu_count() or 4) // 2)
    codes = sorted(truth, key=lambda e: -len(truth[e]))
    with ProcessPoolExecutor(n) as ex:
        d = [ex.submit(destinations, countries[i::n]) for i in range(n)]
        c = [ex.submit(coverage, codes[i::n]) for i in range(n)]
        dest, cover = {}, {}
        for f in d:
            dest.update(f.result())
        for f in c:
            cover.update(f.result())
    differ = [[e, it, c, truth[e][it][i]] for e in truth for it in truth[e] for i, c in enumerate(countries)
              if join(cover[e][it], dest[c]) != truth[e][it][i]]
    pairs = sum(len(v) for v in truth.values()) * len(countries)
    return report("all_pairs", {
        "eccns": len(truth), "items": sum(len(v) for v in truth.values()), "countries": len(countries), "pairs": pairs,
        "answers_in_key": dict(sorted(Counter("".join("".join(v.values()) for v in truth.values())).items())),
        "key_follows_from_the_tables": computed == (countries, truth),
        "graph_answer_equals_key": pairs - len(differ), "different": differ[:20]})


if __name__ == "__main__":
    sys.exit(main())
