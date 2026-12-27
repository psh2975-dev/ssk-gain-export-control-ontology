"""Second, independent reading of Supplement No. 4 to 15 CFR Part 744 (Entity List).

Called by check_readings.py.

The scope of every distinct requirement text was assigned by reading the text.
There is no keyword rule: a text that is not in the tables below stops the run.
"""
import xml.etree.ElementTree as ET
from collections import Counter

SUPPLEMENT = "Supplement No. 4 to Part 744"
HEADER = ["Country", "Entity", "License requirement", "License review policy",
          "Federal Register citation"]

S = "\u00a7"        # section sign, never typed literally
SS = S + S
ALL = "For all items subject to the EAR"
ALL2 = "All items subject to the EAR"
GOV = ("This license requirement may be overcome by License Exception GOV under "
       + S + " 740.11(b)(2) and (e)")
WORLD = ("The license requirements under this entry also extend to any export, reexport "
         "and transfer (in-country) to the entity wherever located worldwide")
CIT_746_74421 = f"{SS} 734.9(g),3 746.8(a)(3), and 744.21(b) of the EAR"
CIT_746_74411 = f"{SS} 734.9(g),3 746.8(a)(3), and 744.11 of the EAR"

# Every item subject to the EAR; what follows is only a cross-reference, a footnote
# number, a typing slip in the citation, or a remark that extends the requirement.
ALL_SUBJECT_ITEMS = [
    ALL,
    ALL + ".",
    ALL2,
    "All Items Subject to the EAR",
    f"{ALL}. (See {S} 744.11 of the EAR)",
    f"{ALL}. (See {S} 744.11 of the EAR).",
    f"{ALL} (See {S} 744.11 of the EAR)",
    f"{ALL} (See {S} 744.11 of the EAR).",
    f"{ALL}. (See 744.11 of the EAR)",
    f"{ALL}. (See {S} 744.11of the EAR)",
    f"{ALL}. (See {S} 744.11)",
    f"{ALL}. (See {S} 744.11) of the EAR)",
    f"{ALL}. (See {SS} 744.11 of the EAR)",
    f"{ALL2}. (See {S} 744.11 of the EAR)",
    f"{ALL}. (See {S} 744.2 of the EAR)",
    f"{ALL}. (See {S} 746.8(a)(4) of the EAR)",
    f"{ALL}, see {SS} 734.9(e) 1 and 744.11 of the EAR 2",
    f"{ALL}. (See {CIT_746_74421})",
    f"{ALL}. (See {CIT_746_74421}",
    f"{ALL} (See {CIT_746_74421})",
    f"{ALL2}. (See {CIT_746_74421})",
    f"{ALL2}. See {CIT_746_74421})",
    f"{ALL}. (See {CIT_746_74411})",
    f"{ALL} (See {CIT_746_74411})",
    f"{ALL}. (See {SS} 734.9(g),3 746.8(a)(3), and 744.2l(b) of the EAR)",
    f"{ALL} (See {SS} 734.9(g)3, 746.8(a)(3), and 744.2l(b) of the EAR)",
    f"{ALL}. (See {SS} 734.9(g),3 744.21(b), and 746.8(a)(3) of the EAR)",
    f"{ALL} (See {SS} 734.9(g),3 744.21(b), and 746.8(a)(3) of the EAR)",
    f"{ALL}. (See {SS} 734.9(g),3 744.21(b) and 746.8(a)(3) of the EAR)",
    f"{ALL}. (See {SS} 734.9(g),3 744.21(b) and 746.8(a)(3). of the EAR)",
    f"{ALL}. (See {SS} 734.9(g),3 744.21(b) and 746.8(a)(3). Of the EAR)",
    f"{ALL}. (See {SS} 744.8(b), 744.11, 734.9(g),3 746.8(a)(3), and 744.21(b) of the EAR)",
    f"{ALL} (See {SS} 744.8(b), 744.11, 734.9(g),3 746.8(a)(3), and 744.21(b) of the EAR)",
    f"{ALL}. (See {SS} 734.9(e)(2) and 744.11 of the EAR) 4",
    f"{ALL}. (See {SS} 734.9(e)(2) and 744.11 of the EAR)4",
    f"{ALL}. (Se {SS} 734.9(e)(2) and 744.11 of the EAR) 4",
    f"{ALL} (See {SS} 734.9(e)(2) and 744.11 of the EAR) 4",
    f"{ALL}. (See {SS} 734.9(e) and 744.11 of the EAR) 4",
    f"{ALL}. (See {S} 734.9(e) and {S} 744.11 of the EAR)4",
    f"{ALL} (See {SS} 734.4(a)(9), 734.9(e)(3), and 744.11 of the EAR) 5",
    f"{ALL2}. (See {CIT_746_74421}). {WORLD}",
    f"{ALL}. (See {CIT_746_74421}). {WORLD}",
]

# Every item on the CCL, with a limit that touches only items outside the CCL.
CCL_ITEMS = [
    "For items on the CCL and EAR99 items listed in supplement no. 7 to part 746 of the EAR",
    "For items on the CCL and EAR99 items listed in supplement no. 7 to part 746 of the EAR.",
    "For items on the CCL and EAR 99 items listed in supplement no. 7 to part 746 of the EAR",
    # The only exception here is for EAR99 technology, which is not on the CCL.
    f"{ALL2}. (See {S} 744.11 of the EAR), except for EAR99-designated technology for the "
    "operation, maintenance, or repair of unmanned aerial vehicles (UAV) released to this "
    "entity by the operator of the UAV",
]

OTHER = [
    # end use: only certain projects
    f"{ALL} when used in projects specified in {S} 746.8(a)(4) of the EAR",
    f"{ALL} when used in projects specified in {S} 746.8(a)(4) of the EAR.",
    # on the CCL and also on another list
    "For items on the CCL and listed in supplement no. 7 to part 746 of the EAR",
    # a licence exception is available
    f"{ALL}. (See {CIT_746_74421}) {GOV}",
    f"{ALL}. (See {CIT_746_74421}) {GOV}.",
    f"{ALL}. (See {S} 744.11 of the EAR). {GOV}",
    f"{ALL2}. (See {CIT_746_74421}). {GOV}",
    f"{ALL2}. See {CIT_746_74421}). {GOV}",
    f"{ALL}. (See {S} 744.11 of the EAR). This license requirement may be overcome by License "
    f"Exception GOV under {S} 740.11(b) when used by the U.S Geological Survey",
    # exceptions
    f"{ALL2} except for: \u2014crude oil, condensates, aromatics, natural gas liquids, "
    "hydrocarbon gas liquids, natural gas plant liquids, refined petroleum products, liquefied "
    "natural gas, natural gas, synthetic natural gas, and compressed natural gas under the "
    "following Harmonized System (HS) codes: 271111, 2711210000, 2711210000, 2709, 2709002010, "
    "2707, 27075000, 2710, 271019, 271112, 271113, 271114, 271119, 27111990, 271311, 271312, "
    "271012250, 2901, 290511, 2701, 29109020, 29151310, 29155020, 29156050, 29159020, 29161210, "
    "29280025, 29321910, 29362920, 29419030, 2909300000, 2917194500, 2922504500, 2924296000, "
    "2925294500, 2928002500, 2933194350; or \u2014items required for the continued operation of "
    "joint ventures with persons from countries in Country Group A:1 in supplement no. 1 to part "
    "740 of the EAR not operating in any body of water, or the airspace above any body of water, "
    "within the following coordinates: Upper Left: 26\u00b04\u203248.931\u2033 N "
    "104\u00b031\u203241.383\u2033 E Upper Right: 26\u00b04\u203248.931\u2033 N "
    "123\u00b019\u203222.225\u2033 E Lower Right: 0\u00b00\u20320.00\u2033 N "
    "123\u00b019\u203222.225\u2033 E Lower Left: 0\u00b00\u20320.00\u2033 N "
    "104\u00b031\u203241.383\u2033 E",
    f"{ALL} (see {S} 744.11 of the EAR), apart from items that are related to transactions that "
    "are authorized by the Department of the Treasury's Office of Foreign Assets Control pursuant "
    "to General License No. 11 of December 20, 2016. Russia does not include the \u201cCrimea "
    "region of Ukraine,\u201d as that term is defined in section 8(d) of E.O. 13685",
    f"{ALL2}, apart from items that are related to transactions that are authorized by the "
    "Department of the Treasury's Office of Foreign Assets Control pursuant to General License "
    f"No. 1B of March 2, 2021. (See {CIT_746_74421})",
    # columns are swapped in the source row; the requirement cell states no requirement
    "Presumption of denial",
]

SCOPE = {"": "blank"}
for _scope, _texts in (("all_subject_items", ALL_SUBJECT_ITEMS), ("ccl_items", CCL_ITEMS),
                       ("other", OTHER)):
    for _t in _texts:
        assert _t not in SCOPE, _t
        SCOPE[_t] = _scope


def cell_text(el):
    """Plain text of a cell: line breaks become spaces, runs of whitespace one space."""
    parts = []

    def walk(node):
        if node.tag.lower() == "br":
            parts.append(" ")
        parts.append(node.text or "")
        for child in node:
            walk(child)
            parts.append(child.tail or "")

    walk(el)
    return " ".join("".join(parts).split())


def main(xml_path):
    root = ET.parse(xml_path).getroot()
    supplements = [d for d in root.iter("DIV9") if d.get("N") == SUPPLEMENT]
    assert len(supplements) == 1
    tables = list(supplements[0].iter("TABLE"))
    assert len(tables) == 1
    table = tables[0]

    head, body, foot = (table.find(t).findall("TR") for t in ("THEAD", "TBODY", "TFOOT"))
    total = len(list(table.iter("TR")))
    assert total == len(head) + len(body) + len(foot)
    assert [cell_text(c) for c in head[0]] == HEADER

    rows, country = [], ""
    for n, tr in enumerate(body, 1):
        cells = [cell_text(c) for c in tr]
        assert len(cells) == 5 and all(c.tag == "TD" for c in tr), n
        country = cells[0] or country     # the country is printed on its first row only
        assert country and cells[1], n
        rows.append({"n": n, "country_heading": country, "entity": cells[1],
                     "requirement_text": cells[2], "scope": SCOPE[cells[2]]})

    counts = Counter(r["requirement_text"] for r in rows)
    unused = [t for t in SCOPE if t not in counts]
    assert not unused, unused
    return rows
