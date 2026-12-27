# -*- coding: utf-8 -*-
"""First reading: turns the regulation (15 CFR 738, 740, 744 and 774) into the tables of data/.

  chart      country -> columns that require a license. Countries whose cells are merged and only
             point to another section are kept in chart_other with that text
  items      ECCN of product groups A, B and C -> its items (item above, text)
  rows       requirement rows: ECCN, reason, scope and destination as written, and the reading
             parts: [{include: items (empty = whole entry), exclude: items,
                      condition: a condition remains that item numbers cannot express}]
             columns, countries: the destinations. dest_open: destination text these tables cannot settle
  listings   Entity List rows: country, requirement as written, scope (all_items | ccl_items | open)
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import OrderedDict
from pathlib import Path

COLS = ["CB1", "CB2", "CB3", "NP1", "NP2", "NS1", "NS2", "MT1", "RS1", "RS2", "FC1", "CC1", "CC2", "CC3", "AT1", "AT2"]
SEC = chr(0xA7)
PID = r"(?:[a-z]{1,2})(?:\.(?:\d{1,2}|[a-z]))*"


def text(e):
    return " ".join("".join(e.itertext()).split()).replace(SEC * 2, "secs").replace(SEC, "sec")


def read_chart(path):
    chart, other = OrderedDict(), OrderedDict()
    for tr in ET.parse(path).getroot().iter("TR"):
        c = [text(x) for x in tr.iter("TD")]
        if not c:
            continue
        name = re.sub(r"[ \d]+$", "", c[0])
        if len(c) == 17:
            chart[name] = [k for k, v in zip(COLS, c[1:]) if v.startswith("X")]
        elif len(c) == 2 and "to determine whether a license is required" in c[1]:
            other[name] = c[1]
    return chart, other


NAME = {  # name in the Entity List or the Country Group table -> name in the Country Chart
    "china, people's republic of": "China", "china (prc)": "China", "south korea": "Korea, South", "north korea": "Korea, North", "turkey": "Türkiye",
    "south sudan": "South Sudan, Republic of", "south sudan, republic of": "South Sudan, Republic of", "congo, democratic republic of": "Congo (Democratic Republic of the)",
    "congo, democratic republic of the": "Congo (Democratic Republic of the)",
    "seychelles": "Seycheles", "bahamas": "Bahamas, The", "gambia": "Gambia, The",
}


def to_chart(name, lands):
    n = re.sub(r"[ \d]+$", "", name).strip()
    low = {x.lower(): x for x in lands}
    n2 = NAME.get(n.lower(), n)
    return low.get(n2.lower())


def read_groups(path, lands):
    G, miss = {}, []
    root = ET.parse(path).getroot()
    sup = [d for d in root.iter() if d.tag.startswith("DIV9") and re.search(r"No\. 1 to", d.get("N", ""))][0]
    for t in sup.iter("TABLE"):
        rows = [[text(x) for x in tr if x.tag in ("TH", "TD")] for tr in t.iter("TR")]
        head = [re.match(r"\[([A-E]) ?: ?(\d)\]", h) for h in rows[0]]
        for r in rows[1:]:
            if len(r) != len(rows[0]):
                continue
            land = to_chart(r[0], lands)
            if land is None:
                miss.append(r[0])
                continue
            for h, v in zip(head, r):
                if h and v.startswith("X"):
                    G.setdefault(h.group(1) + ":" + h.group(2), []).append(land)
    return G, miss


# ---------- Commerce Control List ----------
def parent(pid):
    return pid.rpartition(".")[0]


def before(pid):
    """The number just before at the same level: a.3 -> a.2, b.1.c -> b.1.b, empty for the first one."""
    up, _, last = pid.rpartition(".")
    if last in ("1", "a"):
        return ""
    return (up + "." if up else "") + (str(int(last) - 1) if last.isdigit() else chr(ord(last[-1]) - 1))


def read_items(nodes):
    """Item number -> text. Reserved items are left out. An item above that is skipped (z.1 before
    z.1.a) is added with an empty text. Text inside notes is left out, except where the source file
    places an item inside a note by mistake (6A002.a.3): such an item continues the numbering."""
    out, seen, noted = OrderedDict(), set(), set()
    for tag, x, in_note in nodes:
        if tag not in ("P", "FP", "FP-1"):
            continue
        x = re.sub(r"^Items: ?", "", x)
        m = re.match(rf"^\.?({PID})(\.?) +(\S.*)$", x)
        if not m or not (m.group(2) or "." in m.group(1)):
            continue
        pid, body = m.group(1), m.group(3)
        if in_note and not ("." in pid and (before(pid) in seen or parent(pid) in noted)):
            continue
        if pid in seen or re.match(r"^((through|to|and) \.?[a-z.\d]+ )?\[?reserved\b", body, re.I):
            seen.add(pid)
            continue
        up = parent(pid)
        if up == "z" and up not in out:  # entries that start at z.1 without a line for z (4A004, 5A992)
            out[up] = ""
        if up and up not in out:
            if parent(up) and parent(up) not in out or not parent(up):
                continue
            out[up] = ""
            seen.add(up)
        out[pid] = body
        seen.add(pid)
        if in_note:
            noted.add(pid)
    return out


def read_ccl(path):
    root = ET.parse(path).getroot()
    sup = [d for d in root.iter() if d.tag.startswith("DIV9")][0]
    notes = {id(d) for n in sup.iter("NOTE") for d in n.iter()}
    ent, cur, mode = OrderedDict(), None, None
    for e in sup.iter():
        if e.tag in ("FP-2", "FP-1", "FP", "P", "HD1", "HD2", "HD3"):
            x = text(e)
            m = re.match(r"^(\d[A-E]\d{3})\s", x)
            if m and e.tag == "FP-2":
                cur, mode = m.group(1), None
                ent.setdefault(cur, {"title": x, "raw": [], "nodes": []})
            elif cur is None:
                continue
            elif re.match(r"^(License Requirements|Reasons? for Control)", x):
                mode = "req"
            elif re.match(r"^(List Based License Exceptions|License Exceptions|Special Conditions)", x):
                mode = None
            elif re.match(r"^List of Items Controlled", x):
                mode = "list"
            elif re.match(r"^Items:", x):
                mode = "items"
            elif mode == "req" and re.match(r"^(Control\(s\): |Country Chart\. )?[A-Z]{2}( and [A-Z]{2})? appl(y|ies) ", x):
                # requirements written as text instead of a table row (CW and AT of 1C350)
                a, _, b = re.sub(r"^(Control\(s\): |Country Chart\. )", "", x).partition(". ")
                ent[cur]["raw"].append((a, b))
            if mode in ("list", "items") and e.tag != "FP-2":
                ent[cur]["nodes"].append((e.tag, x, id(e) in notes))
        elif e.tag == "TR" and cur and mode == "req":
            c = [text(x) for x in e.iter("TD")]
            if c and re.match(r"^[A-Z]{2}\b.*appl", c[0]):
                m = re.match(r"^(.*?entry) ([A-Z]{2} Column \d\.?)$", c[0])
                c = [m.group(1), m.group(2)] if m and not any(c[1:]) else c
                ent[cur]["raw"].append((c[0], c[1] if len(c) > 1 else ""))
    return ent


P = lambda inc=(), exc=(), cond=False: {"include": list(inc), "exclude": list(exc), "condition": cond}


def split_reasons(scope, dest):
    """Splits joined rows ('NP applies to entire entryAT applies to entire entry') and 'SL and AT apply'."""
    m = re.match(r"^([A-Z]{2}) and ([A-Z]{2}) apply (.*)$", scope)
    if m:
        return [(m.group(1) + " applies " + m.group(3), dest), (m.group(2) + " applies " + m.group(3), dest)]
    s = re.split(r"(?<=entry)(?=[A-Z]{2} applies)", scope)
    d = re.findall(r"[A-Z]{2} Column \d", dest)
    if len(s) == 2 and len(d) == 2:
        return list(zip(s, d))
    return [(scope, dest)]


FILL = (r"\b(entire ?entry|the|items?|controlled|under|by|in|to|paragraphs?|of|this|entry|and|or|only|that are)\b")


def refs(s, eccn):
    """The item numbers named in a text and the text that remains. 'f.2 to f.4' includes those between."""
    s = re.sub(rf"{eccn} ?(?=\.)", "", s)
    found = []

    def rng(m):
        a, b = m.group(1).lstrip("."), m.group(2).lstrip(".")
        pa, pb = parent(a), parent(b)
        la, lb = a.rpartition(".")[2], b.rpartition(".")[2]
        if pa != pb:
            return m.group(0)
        if la.isdigit() and lb.isdigit():
            seq = [str(i) for i in range(int(la), int(lb) + 1)]
        elif len(la) == len(lb) == 1 and la.isalpha() and lb.isalpha():
            seq = [chr(i) for i in range(ord(la), ord(lb) + 1)]
        else:
            return m.group(0)
        return " , ".join("." + (pa + "." if pa else "") + q for q in seq)
    one = r"(?<![A-Za-z0-9.])(\.?[a-z](?:\.(?:\d{1,2}|[a-z]))*)(?![A-Za-z0-9’'])"
    s = re.sub(one + r" to " + one, rng, s)

    def take(m):
        found.append(m.group(1).lstrip("."))
        return " "
    # an 'a' without a dot that is followed by a word is the article, not an item
    s = re.sub(r"(?<![A-Za-z0-9.])a(?= [A-Za-z]{2,})(?! (?:and|or|to|except|only|for|that|when|described)\b)", " ", s)
    rest = re.sub(one, take, s)
    return found, rest


def leftover(s):
    s = re.sub(FILL, " ", s, flags=re.I)
    return bool(re.search(r"[A-Za-z0-9]{2,}", s))


def parse_scope(scope, eccn):
    m = re.match(r"^([A-Z]{2})\s+(?:apply|applies)\s*(?:to|only)?\s*(?:only)?\s*(?:to)?:?\s*(.*)$", scope)
    if not m:
        return None, [P(cond=True)]
    reason, body = m.group(1), m.group(2).strip()
    for contains, parts in MANUAL.get((eccn, reason), []):
        if contains in scope:
            return reason, parts
    body = re.sub(r"\(refer to .*?\)$", "", body)
    exc, cond = [], False
    e = re.search(r"\(except ([^()]*)\)", body)
    while e:
        f, rest = refs(e.group(1), eccn)
        exc += f
        cond = cond or leftover(rest)
        body = body[:e.start()] + body[e.end():]
        e = re.search(r"\(except ([^()]*)\)", body)
    head, sep, tail = re.sub(r",?\s+except(?: for)?:?\s+", " EXCEPT ", body).partition(" EXCEPT ")
    if sep:
        f, rest = refs(tail, eccn)
        exc += f
        if leftover(rest) or not f:
            return reason, [P(refs(head, eccn)[0], [], True)]
    inc, rest = refs(head, eccn)
    whole = bool(re.search(r"entire ?entry", head, re.I))
    if not whole and not inc:
        cond = True
    if leftover(rest):
        cond = True
    return reason, [P([] if whole else inc, exc, cond)]


def parse_dest(d, groups, lands):
    """Destination text -> (columns, countries, does unsettled text remain)."""
    cols = [a + n for a, n in re.findall(r"\b([A-Z]{2}) Column (\d)", d)]
    if cols:
        return cols, [], bool(re.search(r"for license requirements", d))
    low, every = d.lower(), list(lands)
    if re.match(r"^(worldwide control|to or within any destination worldwide)", low):
        return [], every, False
    m = re.match(r"^a license is required for all destinations(, except canada)?[, ]", low)
    if m:
        return [], [x for x in every if not (m.group(1) and x == "Canada")], False
    if re.match(r"^china, russia,? or venezuela", low):
        return [], ["China", "Russia", "Venezuela"], False
    g = lambda *k: {x for i in k for x in groups[i]}
    if low.startswith("to or within macau or a destination specified in country group d:5"):
        return [], sorted(g("D:5") | {"Macau"}), False
    if low.startswith("to or within the united arab emirates or destinations specified in country groups d:1, d:4, and d:5"):
        return [], sorted((g("D:1", "D:4", "D:5") | {"United Arab Emirates"}) - g("A:5", "A:6")), False
    m = re.search(r"A license is required, for [A-Z]{2} reasons, to export or reexport items controlled by \d[A-E]\d{3} to a country in Country Group ([A-E]:\d) of", d)
    if m:
        return [], sorted(groups[m.group(1)]), False
    m = re.match(r"^A license is required for (?:items controlled by (?:paragraph \.c of )?this entry(?:, other than [^,]*,)?|export or reexport of these items) (?:for export or reexport )?to (.*?)(?: or transfer| and transfer| for |\.|$)", d)
    if m:
        ns = [to_chart(x.strip(), lands) for x in re.split(r"\bor\b|\band\b|,", m.group(1)) if x.strip()]
        if ns and all(ns):
            return [], ns, False
    return [], [], True


def dest_paragraph(d, eccn):
    """Two rows whose destination cell limits the items: 'paragraph .c', 'other than 2B999.h.2'."""
    m = re.search(r"controlled by paragraph \.([a-z]) of this entry", d)
    if m:
        return [m.group(1)], []
    m = re.search(rf"this entry, other than {eccn}\.({PID}),", d)
    return ([], [m.group(1)]) if m else ([], [])


def parse_listing(t):
    x = re.sub(r"\([^()]*(\([^()]*\)[^()]*)*\)", " ", t)
    x = re.sub(r"This license requirement may be overcome by License Exception GOV.*$", " ", x)
    x = re.sub(r"The license requirements under this entry also extend to .* wherever located worldwide", " ", x)
    x = re.sub(r"(, see|\. See|\(See|\. \(See) secs? 7\d\d.*$", " ", x)
    x = re.sub(r"\(See\b.*$", " ", x)
    x = re.sub(r"\bof the EAR\)", " ", x)
    x = " ".join(re.sub(r"[\d.,()]+", " ", x).split()).lower()
    if x in ("for all items subject to the ear", "all items subject to the ear"):
        return "all_items"
    if re.match(r"^for items on the ccl and ear ?items listed in supplement no to part of the ear$", x):
        return "ccl_items"
    return "open"


def read_listings(path, lands):
    root = ET.parse(path).getroot()
    sup = [d for d in root.iter() if d.tag.startswith("DIV9") and d.get("N", "").startswith("Supplement No. 4")][0]
    out, land = [], ""
    for tr in sup.iter("TR"):
        c = [text(x) for x in tr.iter("TD")]
        if len(c) != 5:
            continue
        land = c[0] or land
        out.append({"id": f"L{len(out) + 1:04d}", "country_heading": land, "country": to_chart(land.title() if land.isupper() else land, lands),
                    "requirement_text": c[2], "scope": parse_listing(c[2]) if c[2] else "blank"})
    return out


MANUAL = {}  # filled in build()


def manual():
    """Rows that mix items with and without a further condition, split by hand after reading the text."""
    return json.loads(Path(__file__).with_name("mixed_rows.json").read_text(encoding="utf-8"))


def build(D):
    chart, other = read_chart(D / "eCFR_15CFR738_2026-08-28.xml")
    lands = list(chart) + list(other)
    groups, miss = read_groups(D / "eCFR_15CFR740_2026-08-28.xml", lands)
    for m in manual():
        MANUAL.setdefault((m["eccn"], m["reason"]), []).append((m["contains"], [P(*x) for x in m["parts"]]))
    items, rows = OrderedDict(), []
    for k, v in read_ccl(D / "eCFR_15CFR774_2026-08-28.xml").items():
        if k[1] not in "ABC":
            continue
        it = read_items(v["nodes"])
        items[k] = {"title": v["title"], "paragraphs": {p: {"parent": parent(p) or None, "text": t} for p, t in it.items()}}
        for scope, dest in v["raw"]:
            for s, d in split_reasons(scope, dest):
                reason, parts = parse_scope(s, k)
                inc, exc = dest_paragraph(d, k)
                if inc or exc:
                    parts = [P(inc or p["include"], p["exclude"] + exc, p["condition"]) for p in parts]
                if d.strip() == "Column 1." and reason:
                    d = f"{reason} Column 1."
                cols, cs, op = parse_dest(d, groups, lands)
                rows.append({"id": f"R{len(rows) + 1:04d}", "eccn": k, "reason": reason, "scope_text": s, "destination_text": d, "parts": parts,
                             "columns": cols, "countries": cs, "dest_open": op})
    L = read_listings(D / "eCFR_15CFR744_2026-08-28.xml", lands)
    return {"edition": "2026-08-28", "chart": chart, "chart_other": other, "country_groups": groups, "group_names_not_in_chart": miss, "items": items, "rows": rows, "listings": L}


def selftest():
    ok = []
    t = lambda s, e="3B001": parse_scope(s, e)[1]
    ok.append(t("NS applies to entire entry") == [P()])
    ok.append(t("RS applies to entire entry, except 9A610.b and .y", "9A610") == [P([], ["b", "y"])])
    ok.append(t("NS applies to 3B001.a.1 to a.3, b, e, f.2 to f.4, g to j")[0]["include"] == ["a.1", "a.2", "a.3", "b", "e", "f.2", "f.3", "f.4", "g", "h", "i", "j"])
    ok.append(t("NS applies to 5A001.b (except .b.5), .c, .d, .f (except f.3), .g, and .j", "5A001") == [P(["b", "c", "d", "f", "g", "j"], ["b.5", "f.3"])])
    ok.append(t("NP applies to items that meet or exceed the parameters of 1B201", "1B001") == [P([], [], True)])
    ok.append(t("AT applies to paragraphs .a, .d, and .x", "0A505") == [P(["a", "d", "x"])])
    ok.append(t("MT applies to commodities in 1B115.a that meet or exceed the parameters of 1B117", "1B115") == [P(["a"], [], True)])
    ok.append(t("RS applies to 3A001.z.1.a, z.2.a", "3A001") == [P(["z.1.a", "z.2.a"])])
    ok.append(split_reasons("NP applies to entire entryAT applies to entire entry", "NP Column 1AT Column 1") == [("NP applies to entire entry", "NP Column 1"), ("AT applies to entire entry", "AT Column 1")])
    g = {"D:1": ["China"], "D:4": ["Iraq"], "D:5": ["Cuba"], "A:5": [], "A:6": ["Iraq"]}
    lands = ["China", "Russia", "Venezuela", "Iraq", "Pakistan", "Korea, North", "Cuba", "Macau", "Canada", "United Arab Emirates", "Iran"]
    p = lambda d: parse_dest(d, g, lands)
    ok.append(p("NS Column 1.") == (["NS1"], [], False))
    ok.append(p("See sec 746.1(b) for UN controls") == ([], [], True))
    ok.append(p("A license is required for items controlled by this entry for export or reexport to Iraq or Pakistan or transfer within Iraq or Pakistan for regional stability reasons.") == ([], ["Iraq", "Pakistan"], False))
    ok.append(p("A license is required for items controlled by this entry to Iran and North Korea. The Commerce")[1] == ["Iran", "Korea, North"])
    ok.append(p("To or within the United Arab Emirates or destinations specified in Country Groups D:1, D:4, and D:5 of supplement")[1] == ["China", "Cuba", "United Arab Emirates"])
    ok.append("Canada" not in p("A license is required for ALL destinations, except Canada, regardless of end use.")[1])
    ok.append(parse_dest("The Commerce Country Chart is not designed. A license is required, for AT reasons, to export or reexport items controlled by 1C350 to a country in Country Group E:1 of Supplement", {"E:1": ["Iran", "Cuba"]}, lands) == ([], ["Cuba", "Iran"], False))
    ok.append(parse_listing("For all items subject to the EAR. (See sec 744.11 of the EAR)") == "all_items")
    ok.append(parse_listing("For all items subject to the EAR when used in projects specified in sec 746.8(a)(4) of the EAR") == "open")
    ok.append(parse_listing("All items subject to the EAR except for: crude oil") == "open" and parse_listing("Presumption of denial") == "open")
    ok.append(parse_listing("For all items subject to the EAR, see secs 734.9(e) 1 and 744.11 of the EAR 2") == "all_items")
    it = read_items([("P", "a. Etch equipment.", False), ("P", "a.1. Dry", False), ("P", "b.1. orphan", False), ("P", "c. [Reserved]", False), ("P", "b. note", True), ("P", "a machine that", False)])
    ok.append(list(it) == ["a", "a.1"])
    it = read_items([("FP", "Items: a. X", False), ("P", "a.1. p", False), ("P", "a.2. q", False), ("P", "a.3. r", True), ("P", "a.3.a. s", True), ("P", "b.1. t", True), ("P", "e. through w. [Reserved]", False), ("P", "z. all", False), ("P", "z.1.a “M” u", False)])
    ok.append(list(it) == ["a", "a.1", "a.2", "a.3", "a.3.a", "z", "z.1", "z.1.a"])
    for i, x in enumerate(ok, 1):
        print("ok" if x else "FAILED", i) if not x else None
    return all(ok)
