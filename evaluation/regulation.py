# -*- coding: utf-8 -*-
"""The reading of the control list: corrections, items, and the answer that follows from the tables.

Answers are one letter per country: y (a license is required), n (not required),
u (cannot be determined from the item and the country).
The order of the countries is the order in data/answer_key.json.

The answers rest on the control list, the Country Chart and the requirements of part 746 that follow
from the item and the country (data/part746.json). list_only_key() gives the answers of the list and the
chart alone, which is what release 0.9.0 answered and what the checks of the reading were made on.

Edition read: 15 CFR parts 738, 740, 744, 746 and 774 as of 2026-08-28 (see data/sources.json).
"""
from __future__ import annotations

import json
import re
import sys
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA, RESULTS = ROOT / "data", ROOT / "results"
WHOLE = re.compile(r"\b(all|both) of the following\b", re.I)


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def report(name, result):
    """Compare a result with the stored one, or store it when --write is given. Returns the exit code."""
    text = json.dumps(result, ensure_ascii=False, indent=1) + "\n"
    path = RESULTS / f"{name}.json"
    if "--write" in sys.argv:
        RESULTS.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        print(f"{name}: written")
        return 0
    same = path.exists() and json.loads(path.read_text(encoding="utf-8")) == json.loads(text)
    if not same:
        print(text)
    print(f"{name}: {'same as' if same else 'DIFFERS FROM'} results/{name}.json")
    return 0 if same else 1


def below(a, b):
    """Item a is item b or lies under it."""
    return a == b or a.startswith(b + ".")


# ---------------------------------------------------------------- corrections
def correct(tables, corrections, part746=None):
    """Apply the corrections that were made against the text of the regulation, and add part 746 if given."""
    T = json.loads(json.dumps(tables))
    for c in corrections["add_entries"]:
        T["items"].setdefault(c["eccn"], {"title": c["quote"], "paragraphs": {}})
    for c in corrections["items"]:
        paras = T["items"][c["eccn"]]["paragraphs"]
        if c.get("whole"):
            paras.clear()
        for p in c.get("remove", []):
            for q in [q for q in paras if below(q, p)]:
                del paras[q]
        for p, t in c.get("add", {}).items():
            paras[p] = {"parent": p.rpartition(".")[0] or None, "text": t}
    by_id = {r["id"]: r for r in T["rows"]}
    for c in corrections["rows"]:
        r = by_id[c["id"]]
        assert r["eccn"] == c["eccn"], c
        r.update({k: c[k] for k in ("parts", "columns", "countries", "dest_open") if k in c})
    for c in corrections["countries"]:
        for i in c["ids"]:
            by_id[i]["countries"] += [x for x in c.get("add", []) if x not in by_id[i]["countries"]]
            by_id[i]["unclear"] = sorted(set(by_id[i].get("unclear", [])) | set(c.get("unclear", [])))
    known = set(T["chart"]) | set(T["chart_other"])
    for r in corrections["add_rows"]:
        r = {"columns": [], "countries": [], "dest_open": False, **r}
        if "all_but" in r:
            r["countries"] = [x for x in list(T["chart"]) + list(T["chart_other"]) if x not in r["all_but"]]
        T["rows"].append(r)
    notes, wide = corrections["country_notes"], []
    if part746:
        wide, notes = country_wide(T["rows"], part746), still_open(notes, part746["settles"])
        un = part746["united_nations"]
        for r in T["rows"]:
            if r["dest_open"] and code_of(r) == un["reason"]:
                r.update(countries=list(un["countries"]), dest_open=False)
    T["rows"] += referred(T["rows"], notes) + wide
    for r in T["rows"]:
        assert set(r["countries"]) | set(r.get("unclear", [])) <= known, r["id"]
    return T


def code_of(r):
    """The reason code of a row, or that of its column if the regulation states none."""
    return r["reason"] if r.get("reason", "none") != "none" else r["columns"][0][:2] if r["columns"] else None


def referred(rows, notes):
    """Requirements for the destinations that the Country Chart sends to another section.

    A note without reasons reaches every entry, a note with reasons the items that the entry controls
    for one of them. The answer is undetermined there unless another requirement decides. Notes that
    reach the same items of an entry are written as one requirement."""
    everything, out, given = {"include": [], "exclude": [], "condition": False}, [], OrderedDict()
    for r in rows:
        given.setdefault(r["eccn"], []).append(r)
    for e, R in given.items():
        groups = OrderedDict()
        for n in notes:
            parts = [p for r in R if code_of(r) in n["reasons"] for p in r["parts"]] if "reasons" in n else [everything]
            parts = [everything] if everything in parts else [p for i, p in enumerate(parts) if p not in parts[:i]]
            if parts:
                groups.setdefault(json.dumps(parts), []).append(n)
        for k, N in groups.items():
            out.append({"id": f"C-{e}-" + "".join(n["id"] for n in N), "eccn": e, "parts": json.loads(k), "columns": [], "countries": [], "dest_open": False,
                        "unclear": sorted(c for n in N for c in n["countries"]), "chart_note": True, "quote": " ".join(n["quote"] for n in N)})
    return out


def still_open(notes, settles):
    """The notes of the chart that part 746 does not settle."""
    left = [{**n, "countries": [c for c in n["countries"] if c not in settles.get(n["id"], [])]} for n in notes]
    return [n for n in left if n["countries"]]


def country_wide(rows, part746):
    """The requirements of part 746 that follow from the item and the country, one for each entry and section.

    They are written like the requirements of the list. chart_note marks them as stated outside its tables."""
    everything, out, given = {"include": [], "exclude": [], "condition": False}, [], OrderedDict()
    for r in rows:
        given.setdefault(r["eccn"], []).append(r)
    for q in part746["requirements"]:
        for e, R in given.items():
            if q["covers"] == "every_item":
                parts = [everything]
            elif q["covers"] == "reasons":
                # A row that names other destinations only leaves it open whether its items count here.
                other = lambda r: q["undetermined_if_other_destinations_named"] and r["countries"] and not r["columns"] and not r["dest_open"] and not set(q["countries"]) & set(r["countries"])
                parts = [{**p, "condition": p["condition"] or bool(other(r))} for r in R if code_of(r) in q["reasons"] for p in r["parts"]]
            else:
                parts = [p for r in R if set(r["columns"]) & set(q["columns"]) for p in r["parts"]]
                if e in q["entries"]:
                    parts.append({**everything, "include": q["entries"][e]})
            parts = [everything] if everything in parts else [p for i, p in enumerate(parts) if p not in parts[:i]]
            if parts:
                out.append({"id": f"P746-{q['id']}-{e}", "eccn": e, "reason": "none", "scope_text": q["quote"], "destination_text": f"15 CFR {q['section']}: " + ", ".join(q["countries"]),
                            "parts": parts, "columns": [], "countries": list(q["countries"]), "dest_open": False, "chart_note": True, "part746": q["section"]})
    return out


def split_unclear(T):
    """Write a row that is undetermined for some countries only as two rows the ontology can state.

    One row names the countries where the requirement is clear; the other applies a
    conditional requirement to the remaining ones. The answers are checked to be unchanged.
    """
    out = []
    for r in T["rows"]:
        r = {"reason": "none", "scope_text": r.get("quote", ""), "destination_text": r.get("quote", ""), **r}
        hold = set(r.pop("unclear", []))
        if not hold:
            out.append(r)
            continue
        assert not r["dest_open"], r["id"]
        sure = [c for c in T["chart"] if c not in hold and (set(r["columns"]) & set(T["chart"][c]) or c in r["countries"])]
        sure += [c for c in T["chart_other"] if c not in hold and c in r["countries"]]
        if r["columns"]:
            hold |= {c for c in T["chart_other"] if c not in r["countries"]}
        if sure:
            out.append({**r, "columns": [], "countries": sure})
        out.append({**r, "id": r["id"] + "-u", "columns": [], "countries": sorted(hold),
                    "parts": [{**p, "condition": True} for p in r["parts"]]})
    P = {**T, "rows": out}
    assert answers(P) == answers(T), "splitting the rows changed an answer"
    return P


# ---------------------------------------------------------------- items
def items_of(paras):
    """The units that are asked about: the lowest items, except that items listed under
    "all of the following" are conditions on one product and are folded into the item above."""
    parents = {v["parent"] for v in paras.values()}
    lowest = [p for p in paras if p not in parents]

    def lift(p):
        top, q = p, paras[p]["parent"]
        while q:
            if WHOLE.search(paras[q]["text"]):
                top = q
            q = paras[q]["parent"]
        return top
    return list(OrderedDict.fromkeys(lift(p) for p in lowest)) if lowest else [""]


# ---------------------------------------------------------------- answers
def either(states):
    s = set(states)
    return "y" if "y" in s else "u" if "u" in s else "n"


def both(a, b):
    return "n" if "n" in (a, b) else "y" if a == b == "y" else "u"


def covers(part, item):
    """Does one part of a requirement cover the item?"""
    inc, exc, cond = part["include"], part["exclude"], part["condition"]
    if item == "":
        return "u" if inc or exc or cond else "y"
    if any(below(item, x) for x in exc):
        return "n"
    if not inc or any(below(item, x) for x in inc):
        return "u" if cond or any(below(x, item) for x in exc) else "y"
    return "u" if any(below(x, item) for x in inc) else "n"


def reaches(r, country, T, chart_only=False):
    """Does the requirement apply to the destination?"""
    if country in r.get("unclear", ()):
        return "u"
    out = []
    if r["columns"]:
        out.append("u" if country in T["chart_other"] else "y" if set(r["columns"]) & set(T["chart"][country]) else "n")
    if chart_only and not r.get("chart_note"):
        return either(out)
    if r["countries"]:
        out.append("y" if country in r["countries"] else "n")
    if r["dest_open"]:
        out.append("u")
    return either(out)


def answers(T, chart_only=False):
    """Answers for every item and country. chart_only keeps only what the Country Chart states."""
    countries = list(T["chart"]) + list(T["chart_other"])
    rows = OrderedDict()
    for r in T["rows"]:
        rows.setdefault(r["eccn"], []).append(r)
    out = OrderedDict()
    for e, R in rows.items():
        if chart_only:
            R = [r for r in R if r["columns"] or r.get("chart_note")]
        D = [[reaches(r, c, T, chart_only) for c in countries] for r in R]
        out[e] = OrderedDict()
        for it in items_of(T["items"][e]["paragraphs"]):
            cov = [either(covers(p, it) for p in r["parts"]) for r in R]
            s = [either(both(cv, d[i]) for cv, d in zip(cov, D)) for i in range(len(countries))]
            if chart_only:
                s = ["u" if c in T["chart_other"] else v for c, v in zip(countries, s)]
            out[e][it] = "".join(s)
    return countries, out


def whole():
    """The corrected tables with part 746."""
    return correct(load("control_list.json"), load("corrections.json"), load("part746.json"))


def reading():
    """The same, in the form that is written to the graph."""
    return split_unclear(whole())


def list_only_key():
    """The answers of the control list and the Country Chart alone, in the form of data/answer_key.json."""
    T = correct(load("control_list.json"), load("corrections.json"))
    countries, truth = answers(T)
    return {"countries": countries, "truth": truth, "chart_only": answers(T, chart_only=True)[1]}
