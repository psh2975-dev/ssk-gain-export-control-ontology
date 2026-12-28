# -*- coding: utf-8 -*-
"""How many answers become wrong when a requirement is recorded more coarsely.

entry_level   one answer for the whole ECCN and country, whatever the item. The answer that is
              right for more items is taken; on a tie, the one that leaves fewer errors together
              with chart_only, so the count is the smallest possible.
chart_only    the destination is recorded only through the columns of the Country Chart. The requirements
              of part 746 and the references of the chart are kept, because they do not depend on how
              the destinations of an entry are written.
combined      both at once.
Pairs whose answer cannot be determined are left out.
"""
import sys
from collections import Counter

from regulation import answers, load, report, whole

KINDS = ("entry_level", "chart_only", "combined")


def share(a, b):
    return {"n": a, "of": b, "share": round(a / b, 4)}


def measure(K, keep=lambda e: True):
    total, wrong_eccns, per_eccn = Counter(), {k: 0 for k in KINDS}, {k: [] for k in KINDS}
    codes = [e for e in K["truth"] if keep(e)]
    for e in codes:
        items, n = list(K["truth"][e]), Counter()
        for i in range(len(K["countries"])):
            t = {it: K["truth"][e][it][i] for it in items}
            Y, N = {x for x in items if t[x] == "y"}, {x for x in items if t[x] == "n"}
            n["determined"] += len(Y) + len(N)
            chart = {x for x in Y if K["chart_only"][e][x][i] == "n"}
            candidates = [N, Y] if len(Y) == len(N) else [N] if len(Y) > len(N) else [Y]
            entry = min(candidates, key=lambda w: len(w | chart))
            n["entry_level"] += len(entry)
            n["chart_only"] += len(chart)
            n["combined"] += len(entry | chart)
        for k in KINDS:
            wrong_eccns[k] += bool(n[k])
            if n["determined"]:
                per_eccn[k].append(n[k] / n["determined"])
        total.update(n)
    return {"eccns": len(codes), "determined_pairs": total["determined"],
            "eccns_with_a_wrong_answer": {k: share(wrong_eccns[k], len(codes)) for k in KINDS},
            "wrong_pairs": {k: share(total[k], total["determined"]) for k in KINDS},
            "mean_share_of_wrong_pairs_per_eccn": {k: round(sum(v) / len(v), 4) for k, v in per_eccn.items()}}


if __name__ == "__main__":
    K = load("answer_key.json")
    sys.exit(report("coarse_encodings", {"chart_only_follows_from_the_tables": answers(whole(), chart_only=True) == (K["countries"], K["chart_only"]), "all_commodities": measure(K), "electronics_category_3": measure(K, lambda e: e[0] == "3")}))
