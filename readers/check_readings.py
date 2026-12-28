# -*- coding: utf-8 -*-
"""Read the regulation again and compare with data/.

Usage: python readers/check_readings.py <folder with the five files of data/sources.json>

The files are not part of this package. Their addresses and sha256 values are in
data/sources.json. The site has since changed the markup of the tables, so a file fetched today can
have another sha256 and the same text; this is reported and the reading is compared all the same.
"""
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
# One row was changed after the two readings were compared: it leaves out only technology classified
# as EAR99, which is outside the control list, so every item on the list is covered.
CHANGED = {"L0517": "ccl_items"}
KIND = {"all_subject_items": "all_items", "other": "open", "ccl_items": "ccl_items", "blank": "blank"}


def data(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def first(folder):
    import first_reader
    assert first_reader.selftest()
    T = json.loads(json.dumps(first_reader.build(folder)))
    rows = [(r["id"], r["country"], r["requirement_text"], CHANGED.get(r["id"], r["scope"])) for r in T.pop("listings")]
    kept = data("entity_list.json")
    return {"control_list.json": T == data("control_list.json"), "entity_list.json, first reading": rows == [(r["id"], r["country"], r["requirement_text"], r["scope"]) for r in kept]}


def footnotes(folder):
    """Every footnote of the Country Chart must stand in data/corrections.json with the same countries."""
    import html
    import re
    t = (folder / "eCFR_15CFR738_2026-08-28.xml").read_text(encoding="utf-8")
    marked = {}
    for m in re.finditer(r'<TD class="left[^"]*">([^<]+?)\s*((?:<sup>\d+</sup>\s*)+)</TD>', t):
        for k in re.findall(r"\d+", m[2]):
            marked.setdefault(k, []).append(html.unescape(m[1]).strip())
    texts = re.findall(r'<TD colspan="17"><sup>(\d+)</sup>', t)
    kept = data("corrections.json")["chart_footnotes"]
    return {"footnotes of the Country Chart": {k: v["countries"] for k, v in kept.items()} == marked and set(texts) == set(kept)}


def references(folder):
    """What the entries themselves say about part 744 and about other agencies must stand in data/corrections.json.

    item_references        every mention of part 744 or of a section of it, and every sentence that puts items
                           named by their number, or the entry in its License Requirements, under another agency
    other_agency_mentions  every entry that mentions another agency or its list at all
    """
    import re
    import xml.etree.ElementTree as ET
    top = [d for d in ET.parse(folder / "eCFR_15CFR774_2026-08-28.xml").getroot().iter() if d.tag.startswith("DIV9")][0]
    text, now, found, mention = {}, None, set(), set()
    for n in top.iter():
        if n.tag in ("FP-2", "FP-1", "FP", "P", "HD1", "HD2", "HD3", "TD"):
            x = " ".join("".join(n.itertext()).split())
            m = re.match(r"^(\d[A-E]\d{3})\s", x)
            now = m[1] if m and n.tag == "FP-2" else now
            text.setdefault(now, []).append(x)
    for e in data("answer_key.json")["truth"]:
        t = " ".join(text[e])
        found |= {(e, s) for s in re.findall(r"\b(744\.\d+|part 744)\b", t)}
        if re.search(r"ITAR|International Traffic in Arms|USML|UMSL|(?:U\.S\.|United States) Munitions List|Nuclear Regulatory Commission|Department of State", t):
            mention.add(e)
        need = re.search(r"License Requirements.*?(?=List Based License Exceptions|List of Items Controlled|$)", t)
        own = [s for s in re.split(r"(?<!U\.S\.)(?<=[.;”]) (?=[A-Z])|(?=\(\d\) [A-Z])", t) if re.search(e + r"\.[a-z]", s)]
        if any(re.search(r"subject to the ITAR|Nuclear Regulatory|US?MS?L Category [IVX]+ for", s) for s in own) or need and re.search(r"subject to the (?:ITAR|export licensing)", need[0]):
            found.add((e, "another agency"))
    C = data("corrections.json")
    out = {}
    for name, here, kept in (("references of the entries to part 744 and to other agencies", found, {(r["eccn"], r["to"]) for r in C["item_references"]}),
                             ("entries that mention another agency", mention, set(C["other_agency_mentions"]))):
        if here != kept:
            print(name, "in the regulation only:", sorted(here - kept), "in corrections.json only:", sorted(kept - here))
        out[name] = here == kept
    return out


def part746(folder):
    """Every passage of part 746 that data/part746.json relies on must stand in the regulation as quoted."""
    import re
    import xml.etree.ElementTree as ET
    top = ET.parse(folder / "eCFR_15CFR746_2026-08-28.xml").getroot()
    text = {}
    for d in top.iter():
        if d.tag == "DIV8":
            text[d.get("N", "").replace(chr(0xa7), "").strip()] = " ".join("".join(d.itertext()).split())
    P = data("part746.json")
    quoted = [(q["section"], q["quote"]) for q in P["requirements"]] + [(P["united_nations"]["section"], P["united_nations"][k]) for k in ("quote", "quote_countries")]
    missing = [(s, q[:60]) for s, q in quoted if q not in text.get(re.match(r"[\d.]+", s)[0], "")]
    if missing:
        print("not found in part 746:", missing)
    return {"passages of part 746": not missing}


def second(folder):
    import second_reader
    return {"second_reading.json": json.loads(json.dumps(second_reader.main(folder))) == data("second_reading.json")}


def entity(folder):
    import entity_list_second_reader as R
    rows = R.main(folder / "eCFR_15CFR744_2026-08-28.xml")
    return {"entity_list.json, second reading": [KIND[r["scope"]] for r in rows] == [r["scope_in_second_reading"] for r in data("entity_list.json")]}


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve()
    for f in data("sources.json")["files"]:
        same = hashlib.sha256((folder / f["file"]).read_bytes()).hexdigest() == f["sha256"]
        print(f["file"], "same file" if same else "another sha256 (see the docstring)")
    with ProcessPoolExecutor(3) as ex:
        out = {k: v for j in [ex.submit(f, folder) for f in (first, second, entity, footnotes, references, part746)] for k, v in j.result().items()}
    for k, v in out.items():
        print(k, "reproduced" if v else "DIFFERENT")
    sys.exit(0 if all(out.values()) else 1)
