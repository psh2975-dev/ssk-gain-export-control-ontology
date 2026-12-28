# -*- coding: utf-8 -*-
"""Compare the answers of the control list and the Country Chart with the sources that were used to check them.

The sources below read the list and the chart, not part 746, so they are compared with the answers of the
list and the chart alone (regulation.list_only_key). part746.py compares the two readings of part 746.

two_readings     Two programs read the regulation separately (readers/first_reader.py and
                 readers/second_reader.py). Every place where they differed was settled against the
                 text, and the result is the key. "before" shows how often the two readings differed;
                 "key_against_second_reading" shows what is left. The key was corrected with the help
                 of the second reading, so the small number that is left is not an independent
                 confirmation.
readers          Two people who had not seen the key answered 40 questions about the control list and
                 classified 12 entries of the Entity List from the text of the regulation. The 40
                 questions were drawn from the pairs that the public tools did not confirm.
referred         Destinations that the Country Chart sends to another section. Neither reading took all of
                 these references into account, and neither did the first tool or the two people. The
                 answer "not required" must not stand where such a reference reaches the item.
item_references  Items that their own entry sends to section 744.17 or to another agency. The answer
                 "not required" must not stand there either.
late_corrections The two groups of corrections that came last, taken back one after the other: how many
                 pairs they changed from "not required" to undetermined, and what the first two readings and
                 the first tool had there.
public_tools     Two public tools that answer license questions. Neither was used to make the key.
"""
import re
import sys
from collections import Counter

from graph import SCOPE
from regulation import answers, below, code_of, correct, covers, list_only_key, load, report


def referred(K, T, notes):
    """Pairs that a reference of the chart reaches, and those of them that the key gives as not required."""
    pos, rows, out = {c: i for i, c in enumerate(K["countries"])}, {}, {}
    for r in T["rows"]:
        rows.setdefault(r["eccn"], []).append(r)
    for n in notes:
        hit = [(e, it, v) for e, items in K["truth"].items() for it, v in items.items()
               if "reasons" not in n or any(covers(p, it) != "n" for r in rows.get(e, []) if code_of(r) in n["reasons"] for p in r["parts"])]
        for c in n["countries"]:
            t = Counter(v[pos[c]] for _, _, v in hit)
            out[c] = {"items": len(hit), "required": t["y"], "undetermined": t["u"], "not_required": t["n"]}
    return out


def item_references(K, T, refs):
    """Items that an entry sends to part 744 or to another agency, with the answers for the destinations concerned."""
    out = {}
    for r in refs:
        if r["never_not_required_for"]:
            at = [i for i, c in enumerate(K["countries"]) if r["never_not_required_for"] == "all" or c in T["country_groups"][r["never_not_required_for"]]]
            items = [v for it, v in K["truth"][r["eccn"]].items() if r["items"] is None or any(below(it, x) for x in r["items"])]
            t = Counter(v[i] for v in items for i in at)
            out[f"{r['eccn']} to {r['to']}"] = {"items": len(items), "destinations": len(at), "required": t["y"], "undetermined": t["u"], "not_required": t["n"]}
    return out


def late_corrections(K, P, S):
    """What the corrections of country_notes and item_references changed in the key, counted by taking them back."""
    def key(notes, late):
        C = load("corrections.json")
        if not notes:
            C["country_notes"] = []
        if not late:
            C["add_rows"] = [r for r in C["add_rows"] if not r.get("late")]
            for r in C["rows"]:
                if "parts_at_first" in r:
                    r["parts"] = r["parts_at_first"]
        return answers(correct(load("control_list.json"), C))[1]

    first, start, noted = answers(load("control_list.json"))[1], key(False, False), key(True, False)
    pos = [S["countries"].index(c) for c in K["countries"]]
    out = {"eccns_changed_or_added_before": sum(first.get(e) != v for e, v in start.items()),
           "eccns_with_another_answer_in_the_second_reading_before": sorted(pairs_that_differ(start, K["countries"], S))}
    for name, old, new in (("country_notes", start, noted), ("item_references", noted, K["truth"])):
        n, eccns = Counter(), set()
        for e, items in new.items():
            for it, v in items.items():
                for i, (a, b) in enumerate(zip(old[e][it], v)):
                    if a != b:
                        assert a + b == "nu", (e, it, a, b)
                        eccns.add(e)
                        n["pairs"] += 1
                        n["not_required_in_the_first_reading"] += first.get(e, {}).get(it, "?" * len(v))[i] == "n"
                        n["not_required_in_the_second_reading"] += S["answers"].get(e, {}).get(it, "?" * len(S["countries"]))[pos[i]] == "n"
                        n["not_required_in_the_first_tool"] += P["tool_1"]["answers"][e][it][i] == "n"
        out[name] = {"eccns": len(eccns), **n}
    return out


def pairs_that_differ(truth, countries, S, only=None):
    """ECCN -> number of pairs with another answer in the second reading, for the items both name."""
    pos, out = [S["countries"].index(c) for c in countries], {}
    for e, items in truth.items():
        for it, v in items.items():
            other = S["answers"].get(e, {}).get(it)
            if other is not None and (n := sum(a != other[i] for a, i, c in zip(v, pos, countries) if only is None or c in only)):
                out[e] = out.get(e, 0) + n
    return out


def two_readings(K, S, notes):
    countries, first = answers(load("control_list.json"))
    first = {e: v for e, v in first.items() if e in K["truth"]}
    both = [e for e in first if e in S["answers"]]
    items = {e for e in both if set(first[e]) != set(S["answers"][e])}
    differ = pairs_that_differ({e: first[e] for e in both}, countries, S)
    sent = {c for n in notes for c in n["countries"]}
    left = pairs_that_differ(K["truth"], K["countries"], S, set(K["countries"]) - sent)
    late = pairs_that_differ(K["truth"], K["countries"], S, sent)
    changed = {e for e, v in K["truth"].items() if first.get(e) != v}
    return {"before": {"eccns_of_the_key": len(K["truth"]), "missing_in_the_first_reading": sorted(set(K["truth"]) - set(first)),
                       "missing_in_the_second_reading": sorted(set(K["truth"]) - set(S["answers"])), "eccns_in_both": len(both),
                       "eccns_with_other_items": len(items),
                       "items_in_one_reading_only": sum(len(set(first[e]) ^ set(S["answers"][e])) for e in both), "eccns_with_another_answer": len(differ), "pairs_with_another_answer": sum(differ.values()),
                       "eccns_with_other_items_or_another_answer": len(items | set(differ))},
            "eccns_of_the_first_reading_changed_or_added_in_the_key": len(changed),
            "key_against_second_reading": {"eccns_with_another_answer": sorted(left), "pairs_with_another_answer": left,
                                           "destinations_sent_to_another_section": {"eccns": len(late), "pairs": sum(late.values())},
                                           "items_named_only_in_the_key": [[e, it] for e, v in K["truth"].items() for it in v if it not in S["answers"].get(e, {})]}}


def readers(K, L, R):
    a, b, scope = R["control_list"], R["entity_list"], {r["id"]: SCOPE.get(r["scope"], r["scope"]) for r in L}
    key = [K["truth"][r["eccn"]][r["item"]][K["countries"].index(r["country"])] for r in a]
    assert key == [r["key_now"] for r in a] and all(r["key"] == scope[r["entry"]] for r in b)
    return {"control_list_rows": len(a), "readers_agree_with_each_other": sum(r["reader_1"] == r["reader_2"] for r in a),
            "equal_to_the_key_when_read": sum(r["reader_1"] == r["key_when_read"] for r in a), "equal_to_the_key_now": sum(r["reader_1"] == k for r, k in zip(a, key)),
            "entity_list_rows": len(b), "entity_list_equal_to_the_key": sum(r["reader_1"] == r["reader_2"] == scope[r["entry"]] for r in b)}


def tool(K, P, name):
    t, n, differs, answered = P[name], Counter(), set(), set()
    drop, skip = set(t["left_out_eccns"]), set(t["left_out_countries"])
    for e, items in K["truth"].items():
        if e in drop:
            continue
        n["eccns"] += 1
        for it, v in items.items():
            for c, a, b in zip(K["countries"], v, t["answers"][e][it]):
                if a == "u" or c in skip:
                    continue
                n["determined_pairs"] += 1
                if b not in "yn":
                    n["no_definite_answer"] += 1
                    continue
                answered.add(e)
                n["same_as_the_key"] += a == b
                n["other_than_the_key"] += a != b
                if a != b:
                    differs.add(e)
    return {**n, "share_without_a_definite_answer": round(n["no_definite_answer"] / n["determined_pairs"], 4), "eccns_answered": len(answered),
            "eccns_with_another_answer": sorted(differs), "share_of_eccns_with_another_answer": round(len(differs) / n["eccns"], 4)}


def confirmed(K, P):
    """Pairs of the key that at least one tool, or both, answer in the same way."""
    n, by = Counter(), Counter()
    for e, items in K["truth"].items():
        ok = all_ = 0
        for it, v in items.items():
            for c, a, *b in zip(K["countries"], v, P["tool_1"]["answers"][e][it], P["tool_2"]["answers"][e][it]):
                if a == "u":
                    continue
                hit = [a == x and e not in P[t]["left_out_eccns"] and c not in P[t]["left_out_countries"] for x, t in zip(b, ("tool_1", "tool_2"))]
                n["determined"] += 1
                n["one"] += any(hit)
                n["key " + a] += 1
                n["one " + a] += any(hit)
                n["both"] += all(hit)
                all_ += 1
                ok += any(hit)
        by["no determined pair" if not all_ else "all pairs" if ok == all_ else "some pairs" if ok else "no pair"] += 1
    return {"determined_pairs": n["determined"], "confirmed_by_at_least_one": round(n["one"] / n["determined"], 4), "confirmed_by_both": round(n["both"] / n["determined"], 4),
            "confirmed_where_the_key_says_required": round(n["one y"] / n["key y"], 4), "confirmed_where_the_key_says_not_required": round(n["one n"] / n["key n"], 4),
            "eccns_confirmed": dict(sorted(by.items()))}


if __name__ == "__main__":
    K, P = list_only_key(), load("public_tools.json")
    L, notes = load("entity_list.json"), load("corrections.json")["country_notes"]
    sent = referred(K, load("control_list.json"), notes)
    assert not any(v["not_required"] for v in sent.values()), sent
    own = item_references(K, load("control_list.json"), load("corrections.json")["item_references"])
    assert not any(v["not_required"] for v in own.values()), own
    # No reference of the chart may be missing: the four rows that name a section, and the footnotes said to be handled by a note.
    said = {w for v in load("corrections.json")["chart_footnotes"].values() for w in re.findall(r"country_notes (F\d+)", v["handled"])}
    assert set(load("control_list.json")["chart_other"]) <= set(sent) and said == {n["id"] for n in notes} - {"F0"}
    sys.exit(report("independent_checks", {
        "two_readings": two_readings(K, load("second_reading.json"), notes),
        "referred": sent,
        "item_references": own,
        "late_corrections": late_corrections(K, P, load("second_reading.json")),
        "second_reading_of_the_entity_list": {"entries": len(L), "different_scope": [r["id"] for r in L if r["scope"] != r["scope_in_second_reading"]]},
        "readers": readers(K, L, load("reader_sample.json")),
        "public_tools": {t: tool(K, P, t) for t in ("tool_1", "tool_2")} | {"together": confirmed(K, P)}}))
