# -*- coding: utf-8 -*-
"""Part 746: what it adds to the answers of the control list, and how two readings of it compare.

changes         how the answers differ from those of the list and the chart alone (regulation.list_only_key).
                An answer that was "required" may never change, and "not required" may never become "required"
                unnoticed, so both are counted.
two_readings    data/part746.json against data/part746_second_reading.json, for part 746 taken alone
"""
import re
import sys
from collections import Counter

from regulation import answers, code_of, items_of, list_only_key, load, report, whole


def alone(T, keys):
    """The answers of part 746 alone: its own requirements, the rows with the reason UN, and the notes it leaves open."""
    rows = [r for r in T["rows"] if r.get("part746") or code_of(r) == "UN" or re.match(r"C-\w+-(F[0169])+$", r["id"])]
    countries, A = answers({**T, "rows": rows})
    return countries, {e: A.get(e) or {it: "n" * len(countries) for it in items_of(T["items"][e]["paragraphs"])} for e in keys}


def main():
    K, L, T, S = load("answer_key.json"), list_only_key(), whole(), load("part746_second_reading.json")
    change, by = Counter(), {}
    for e, x in K["truth"].items():
        for it, v in x.items():
            for c, a, b in zip(K["countries"], L["truth"][e][it], v):
                if a != b:
                    change[a + b] += 1
                    by.setdefault(c, Counter())[a + b] += 1
    countries, A = alone(T, K["truth"])
    pos, two, differ = [countries.index(c) for c in S["countries"]], Counter(), Counter()
    for e, x in A.items():
        for it, v in x.items():
            two["pairs"] += len(v)
            two["other destinations where the first reading is not n"] += sum(v[i] != "n" for i in range(len(v)) if i not in pos)
            for c, i, b in zip(S["countries"], pos, S["answers"][e][it]):
                two["same" if v[i] == b else "different"] += 1
                if v[i] != b:
                    differ[f"{c}: {v[i]} here, {b} in the second reading"] += 1
    tally = lambda k: dict(sorted(Counter("".join("".join(v.values()) for v in k["truth"].values())).items()))
    return report("part746", {
        "answers_of_the_list_alone": tally(L), "answers_with_part_746": tally(K),
        "changes": dict(sorted(change.items())), "destinations_with_an_answer_that_became_required": {c: n["uy"] for c, n in sorted(by.items()) if n["uy"]},
        "destinations_with_an_answer_that_became_not_required": sum(bool(n["un"]) for n in by.values()),
        "still_undetermined": {c: sum(v[K["countries"].index(c)] == "u" for x in K["truth"].values() for v in x.values()) for c in ("Iran", "Iraq", "Ukraine", "Russia", "Belarus", "Cuba", "Korea, North", "Syria")},
        "two_readings": {"destinations_with_a_requirement": len(pos), **two, "differences": dict(sorted(differ.items()))}})


if __name__ == "__main__":
    sys.exit(main())
