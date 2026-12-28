# Data files

All files are UTF-8 JSON. Answers are strings of one letter per country, in the order of `countries` in
the same file: `y` a license is required, `n` not required, `u` undetermined. `n` is not a clearance: other parts of
the regulations can require a license all the same, and the edition read is that of 2026-08-28. See
"Before you use it" in the `README.md` of the package. The item `""` stands for an
entry without items.

| File | Content |
|:--|:--|
| `control_list.json` | First reading of the control list. `chart`: country to the columns marked for it. `chart_other`: the four countries whose row of the chart refers to another section. `country_groups`: group to countries. `group_names_not_in_chart`: names used there that the chart does not have. `items`: entry to its heading and items (item above, text); an item named `0` is the product in the heading of the entry when it stands beside numbered items (4A005), and is not a number of the regulation. `rows`: one requirement each, with the wording and the reading of it (`parts`: items included and excluded, and whether a further condition remains; `columns`, `countries`: destinations; `dest_open`: the destination is not resolved) |
| `corrections.json` | What was changed in the first reading, with the words of the regulation, the reason and which reading was wrong. `country_notes`: the destinations that the Country Chart sends to another section. `chart_footnotes`: every footnote of the chart, the countries marked with it and how it is handled. `item_references`: every place where an entry mentions part 744 or places items named by their number under another agency, and how it is handled. `other_agency_mentions`: every entry that mentions the ITAR, the munitions list, the Nuclear Regulatory Commission or the Department of State. `evaluation/regulation.py` applies the file |
| `part746.json` | The requirements of part 746 that follow from the item and the country alone, with the words of the regulation: which items each covers, for which countries, what stays open and why, and what was not read |
| `part746_second_reading.json` | Answers of the second reading of part 746, for the 15 countries where they are not all "not required" |
| `answer_key.json` | `truth`: the answer key, entry to item to answers, for 378 entries and 2,500 items, with part 746. `chart_only`: the same questions answered from the columns of the Country Chart alone, for `coarse_encodings.py` |
| `second_reading.json` | Answers of the second reading, before any correction |
| `entity_list.json` | The 3,414 entries of the Entity List without names and addresses: country, wording of the requirement, and what it covers in the first and in the second reading (`all_items`: all items subject to the regulations; `ccl_items`: all items on the control list; `open`: with a condition; `blank`: the cell is empty). `scope` holds the settled value |
| `reader_sample.json` | Answers of two people, from the list and the chart alone, for 40 pairs and 12 entries of the Entity List, and how these were drawn |
| `public_tools.json` | Answers of two public tools, with the version of each tool and what was left out because the edition differs |
| `country_codes.json` | Name in the Country Chart to ISO 3166-1 alpha-3 code. Kosovo has no such code; `XKX` is the code in common use |
| `shape_examples.json` | Faulty examples for the shapes, in Turtle, and the constraints each one must break. All identifiers in them are invented |
| `sources.json` | The five files of the regulation that were read, with address and sha256 |

`control_list.json` holds 412 entries. The 34 that are not in the answer key state no
requirement: most of them say that the items are subject to the ITAR. That is not "not required".
