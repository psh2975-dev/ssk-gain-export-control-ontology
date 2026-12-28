# SSK-GAIN export control ontology, 0.10.0

This is release 0.10.0. The previous release is 0.9.0
(https://doi.org/10.5281/zenodo.25684664).

An OWL 2 ontology with SHACL shapes that writes down when an export of an item to a destination
requires a license under the control list of the United States and under the requirements that part 746 of the
same regulations sets for whole countries, and connects that requirement to
sanctions listings, to the ownership and supply relations of companies, and to trade flows. The
package also holds a reading of the control list in tables, an answer key made from two separate
readings, the material that was used to check it, and the programs that recompute every number below
from the stored data.

It continues release 0.1.13 (https://doi.org/10.5281/zenodo.21808343). All 128 terms of 0.1.13 are
still here: 100 unchanged in name and 28 as deprecated equivalents of a new name.

New since release 0.9.0:

- The requirements that part 746 sets by item and country are read, so 14,315 pairs that were undetermined
  now have an answer.
- `gvc:hasSupplyDestination` states the country to which the goods of a supply relation go.
- Persons can be suppliers, customers and owners, and `intl:listsPerson` names a listed person. Data that had
  no violation in 0.9.0 has none now. A new warning asks for the destination of a supply relation that names a
  controlled item. A validator that counts warnings therefore reports such data as not conforming unless
  warnings are allowed.
- `mappings/` gives the closest terms of three earlier vocabularies.

Repository of release 0.9.0 and later: https://github.com/psh2975-dev/ssk-gain-export-control-ontology
Archived copy: https://doi.org/10.5281/zenodo.25707821 (the content of the tag `v0.10.0`)
Release 0.1.13 keeps its own repository: https://github.com/psh2975-dev/ssk-gain-ontology

## Contents

| Folder | Content |
|:--|:--|
| `ontology/` | `ontology.ttl` (everything), the modules `core.ttl`, `intl.ttl`, `gvc.ttl`, `bridge.ttl`, and `shapes.ttl` |
| `docs/` | `terms.md`: definitions of the 176 terms. `renamed_terms.md`: old and new names |
| `mappings/` | the closest terms in FollowTheMoney, CoyPu and TarrifIQ for each of our terms, and how they were found |
| `queries/` | 25 competency questions in SPARQL, ready to run, with a small fictitious case and the answers worked out by hand |
| `data/` | the control list, Country Chart, part 746 and Entity List as tables, the answer key and the material used to check it; `data/README.md` describes each file |
| `readers/` | the programs that made the tables from the text of the regulation |
| `evaluation/` | one program for each result |
| `results/` | the stored results |

Terms are named `https://w3id.org/ssk-gain/ontology/<module>#<name>`.

## Run the checks

```
pip install -r requirements.txt
python verify_all.py
```

The checks compare what they compute with `results/`. To read the regulation again as well, fetch the
five files listed in `data/sources.json` into a folder next to this one, under the names given there:

```
mkdir ../regulation
curl --compressed -H "Accept: application/xml" -o ../regulation/eCFR_15CFR738_2026-08-28.xml "https://www.ecfr.gov/api/versioner/v1/full/2026-08-28/title-15.xml?part=738"
curl --compressed -H "Accept: application/xml" -o ../regulation/eCFR_15CFR740_2026-08-28.xml "https://www.ecfr.gov/api/versioner/v1/full/2026-08-28/title-15.xml?part=740"
curl --compressed -H "Accept: application/xml" -o ../regulation/eCFR_15CFR744_2026-08-28.xml "https://www.ecfr.gov/api/versioner/v1/full/2026-08-28/title-15.xml?part=744"
curl --compressed -H "Accept: application/xml" -o ../regulation/eCFR_15CFR746_2026-08-28.xml "https://www.ecfr.gov/api/versioner/v1/full/2026-08-28/title-15.xml?part=746"
curl --compressed -H "Accept: application/xml" -o ../regulation/eCFR_15CFR774_2026-08-28.xml "https://www.ecfr.gov/api/versioner/v1/full/2026-08-28/title-15.xml?part=774"
python verify_all.py ../regulation
```

Keep that folder, and the files written below, outside this package, because the checksums cover every
file in it.

The graph of the control list is not stored, because the programs build it from the tables. To write it
to a file, or to write a few entries only:

```
python evaluation/graph.py ../control_list.ttl
python evaluation/graph.py ../some_entries.ttl 3B001 3B991
```

Entries for which the list states no requirement (9A011, for example) are refused, because an empty answer
to a query on them would look like "not required".

Queries on the whole list at once can be slow in rdflib. The checks ask two entries at a time.

## Before you use it

**"Not required" is not a clearance.** The answers come from the Commerce Control List, the Country
Chart and the requirements of part 746 that follow from the item and the country alone. Other parts of the
regulations can require a license all the same, above all the end-use and end-user controls of part 744. This is research material, not legal advice.

- **The edition is that of 2026-08-28, and the regulations have been amended since.** In the edition of
  2026-12-22 the words of 20 of the 378 entries are different, 3A004 is a new entry, and part 742 and the
  Country Chart have changed too: Syria, for example, now has columns of its own in the chart. The
  requirements for advanced computing items are among the changes: 3A090.b to Singapore, for example, is
  "not required" here, and section 742.6(a)(6)(iii)(A) of the later edition requires a license for it with
  some exceptions. Read the current text before you rely on an answer.
- License exceptions are not considered: "required" means required unless an exception applies. Technology
  and software (product groups D and E) are not read.
- "Undetermined" is an answer of its own. It is given when the text sets a condition that the item number
  does not settle, when the destination is described in words that the tables do not resolve, and when the
  entry itself sends the reader elsewhere. That is so for items that the entry as a whole places under
  another agency (7A005.a, 7A105.b.2 and 9A106.a to .c, for example): they are "required" where a row of
  the entry says so and "undetermined" otherwise, never "not required".
- An answer holds for a product that is subject to these regulations. Several entries say that some
  products of an item come under the United States Munitions List or the Nuclear Regulatory Commission
  (5A001.e and 7A105.a, for example), and many others mention these in general words. The item number does
  not show that. `other_agency_mentions` in `data/corrections.json` names the 150 entries.
- **End-use controls named in the entries.** Under section 738.4(a)(2)(ii)(B) the chart shows that no
  license is required only if the License Requirements section of the entry does not refer to another
  part. The sections of 3A991 and 5A992 refer to section 744.17 for fast microprocessors, so 3A991.a.1 to
  a.3 and 5A992.c are undetermined for Country Group D:1 (3A001, 5A002 and 5A004 have the same note, but
  no "not required" there). References that stand elsewhere in an entry are not counted, nor is Note 1 to
  1C350, which names part 744 for sample shipments only. Five entries (0A504, 6A002, 6A003, 6A993 and
  8A002) name section 744.9 under Related Controls, for certain cameras, sensors and systems that go to a
  military end user or into a military commodity. Items of the last four can therefore be "not required"
  here although that section can require a license for them: 6A993.a, for example, for 190 destinations.
  9A012 points to section 744.3 in the same way, and 3B993 and 3B994 to sections 744.11 and 744.23, but
  every item of these two is undetermined for every destination. `data/corrections.json` lists every
  mention of part 744 in the entries under `item_references`.
- Many notes take certain products or shipments out of an entry or free them from the requirement. They
  are not read, because the item number does not show whether they apply. Examples are small samples (Note
  1 to 1C350), mixtures in consumer goods (1C350, 1C355, 1C395 and 1C995), compounds made from the listed
  chemicals (1C350 and 1C355), equipment that accompanies its user (1A005, 1A006 and 8A002.q), and
  computers of 4A003 with an adjusted peak performance of up to 70 weighted teraflops outside Country
  Groups E:1 and E:2. The answers do not take account of these notes.
- **Part 746.** The Country Chart sends the reader to part 746 for some destinations. `data/part746.json` holds
  the requirements of that part that follow from the item and the country, with the words of the regulation:
  every item on the list to Cuba (746.2(a)), North Korea (746.4(a)), Syria (746.9(a)), Russia and Belarus
  (746.8(a)(1)); most items to Iran (746.7(a)(1)(i)); the items with certain reasons for control to Iraq
  (746.3(a)(1)); and the items with the reason UN to ten countries (746.1(b)). What stays undetermined:
  items to Ukraine that no column of the chart covers, because section 746.6 concerns certain regions only;
  62 items to Iran, because section 746.7(a)(1)(ii) goes by tariff code; and 313 items to Iraq, most of them because
  the row with the reason names other destinations and the words of the section can be read either way.
  Section 746.8(a)(12)(ii) takes 5A991 and 5A992.c out of the requirement for certain civil end users in
  Russia and Belarus; like a license exception it is not counted. The parts of part 746 that depend on the
  end use, the end user, a tariff code or a foreign-made product are not read.
- Each requirement is read by itself. If only several conditional requirements together cover every case
  of an item, the answer stays undetermined (6A003.b.4.b to India).
- The rule that extends the requirements of a listed party to companies it owns by 50 percent or more (15
  CFR 744.11(a)(1)) was stayed until 9 November 2026 in this edition, and the stay was later extended to
  10 January 2027 (Federal Register document 2026-22793). No answer here counts it. Check whether it is in
  force now.
- `intl:isControlledUnderColumn` is a shortcut from an entry to a chart column and does not carry the
  exceptions of a requirement. Use `intl:LicenseRequirement` to decide on an item.
- The destination of a supply relation is stated with `gvc:hasSupplyDestination`. It is the country to which the
  goods go, which can differ from the country of the customer.
- A supplier, a customer, an owner or a listed party can be an organization or a natural person (`core:Person`).
  A listing names a person with `intl:listsPerson` and an organization with `intl:listsOrganization`, so a query
  about listed parties needs both. The direct relation `gvc:supplies` and the ownership path
  (`intl:OwnershipPath`) are for organizations only. `data/entity_list.json` leaves the names out, and the
  checks write every entry of it as an organization.
- The entry of a listed party can set a condition on its requirement. Of the 3,414 entries, 82 apply only when an item is
  used in the projects of section 746.8(a)(4), 8 only to the items of Supplement No. 7 to part 746, and 4 have
  other wording. The ontology has no terms for these conditions, so such an entry gives "undetermined" (`other`
  in `intl:coveredItemScope`, `open` in `data/entity_list.json`).
- The companies, supply relations and trade values in the examples are fictitious.
- Names and addresses of the listed parties are left out of `data/entity_list.json`. The entry number is
  the position of the row in Supplement No. 4 to part 744.

## Results

The question asked is: do the control list and part 746 require a license for this item and this destination?
Product groups A, B and C have 412 entries (ECCNs). For 34 of them the list states no requirement, for
example because the entry only refers to another agency. The question is asked for the other 378
entries, their 2,500 items and 200 destinations, which gives 500,000 pairs: 304,379 required, 176,057
not required and 19,564 undetermined. Without part 746 it is 293,912, 172,209 and 33,879: part 746 settles 14,315
pairs and changes no answer that the list had already settled (`part746.py`).

| Result | Value | Program |
|:--|:--|:--|
| Answers from the graph equal to the key | 500,000 of 500,000 | `all_pairs.py` |
| Answers of the published query `license3.rq` equal to the key | 500,000 of 500,000 | `license_queries.py` |
| Lines of `license1.rq` to `license4.rq` that differ from what the tables give | 8 of 748,189, all from one reserved item (7A611.y) | `license_queries.py` |
| Entries with a wrong answer if the requirement is written for the whole entry and by chart column only | 57 of 378 (15.1%) | `coarse_encodings.py` |
| Pairs whose answer changes from "not required" to "required" when the customer is on the Entity List | 27.7% | `listed_parties.py` |
| Violations of the shapes in the graph of the whole list | 0 (16 warnings) | `control_list_shapes.py` |
| Constraints of the shapes that report a faulty example | 265 of 265 | `shape_examples.py` |
| Competency questions answered as worked out by hand | 25 of 25 | `competency_questions.py` |
| Pairs on which two readings of part 746 agree | 499,662 of 500,000 | `part746.py` |
| Terms with an exact or close counterpart in an earlier vocabulary | 37 of 176 | `mappings.py` |
| One query over requirement, listing, ownership, supply and trade | 12 cases as expected | `cross_domain_example.py` |

The 27.7% is an average over the 2,128 entries of the Entity List whose country is resolved and is not
under a country-wide control of part 746, each paired with the 2,500 items; 1,106 of them are in China.

Parts of a combined constraint (`sh:or`, `sh:and`) are not counted one by one.

## How far the answer key can be trusted

That the graph equals the key shows that the terms can carry these requirements. It does not show that
the key is right. What was done for that, with the numbers of `independent_checks.py`:

- **Two readings.** Two programs were written separately to read the regulation. Among the 373 entries
  that both had read, 23 had a different answer for at least one pair (1,758 pairs, counted over the items
  that both readings name) and 69 had a different set of items (328 items stand in one reading only); five
  entries were missing in one of the readings. Each difference was settled against the text, and the
  result is the key of the list and the chart, to which part 746 was added later. Where the wording follows no pattern, the reading was entered row by row instead of
  by a rule (`readers/mixed_rows.json` and `readers/second_reader_by_hand.json`). The second reading was
  made without the tables and answers of the first, but the totals of the first became known while it was
  being made. People read only the two samples described below, not every difference. Before the two late
  groups of corrections described next, it changed or added 95 entries of the first reading, and the
  second reading still differed from it in four entries (0B501, 1B233, 7A005, 9A004), for reasons given in
  `data/corrections.json`; with those two groups it differs in eleven. Because the second reading helped to correct the key, this small remainder is
  not an independent confirmation.
- **What these checks did not find.** The checks above were made with the list and the chart alone. The references of the chart to part 746 were first overlooked.
  Neither reading took all of them into account, and the two people did not in the two of their questions
  where it mattered. Until a later comparison with every footnote of the chart, the key gave "not
  required" for 2,440 pairs to the eight destinations named above; the first tool gives the same answer
  for 1,428 of them. In release 0.9.0 they are undetermined. Part 746 is now read for them. The same happened with references that stand in the
  entries themselves: a later comparison of the 378 entries changed 139 more pairs from "not required" to
  undetermined, in 3A991, 5A992, 1C011, 6A108, 7A105 and 9A106, and in 1B001.d.4, where a row leaves the
  item out by name but its note speaks of the whole paragraph. The second reading had "not required" for
  all of them, the first reading and the first tool for 102. `independent_checks.py` and
  `readers/check_readings.py` now fail if one of these references is left out. Errors of another kind can
  remain.
- **Part 746.** A second program was written from the text of the part without sight of the first. The two
  differ in 338 pairs. For 51 pairs to Iran the second gave "not required" where the first leaves the answer
  open, because the section goes by tariff code. For 287 pairs to Iraq both had "required", but the second named
  a point that can be read two ways, and the key now says undetermined. No person has checked this part.
- **Two people.** They answered 40 questions about the control list without seeing the key. The questions
  were drawn from the pairs that no public tool had confirmed, in 40 of the 91 entries that the tools did
  not fully confirm. Entries whose requirements, with all their notes, filled more than 3,000 characters
  of the question sheet were left out of the draw, so the longest texts (1C350, 1C355 and 1C395) were not
  checked in this way. Both gave the same answer every time. It was equal to the key in 38 cases. In the
  other two they called undetermined what the key had settled. For 0B501.a the text proved them right. For
  1B001.d.4 the text can be read either way, and the key now follows them. In two of the 38 cases (1C999.b
  to Cuba and 3A999.c to Iran) the answer of the list and the chart alone has since become undetermined; the two
  people were not asked about part 746. With these changes, 38 are equal
  now. They also classified 12 texts of the Entity List, all as in the key. One pair per entry was asked,
  so this does not show that every pair of an entry is right.
- **Two public tools.** These figures are for the answers of the list and the chart alone. At least one of them gives the same answer as the key for 84.1% of the determined
  pairs (96.9% of the pairs that require a license, 62.3% of those that do not), and both do for 24.8%.
  The first tool uses the edition of 2026-07-23 and the second that of 2026-12-15. Entries whose text
  differs from the edition read here were left out: 2 for the first tool (9A012 and 9A610) and 20 for the
  second, among them 3A001, 3A090, 4A090 and 5A002. For the second, 1C353 and 6A002 were left out as well,
  although only the markup of their notes differs. The first tool gives another answer in 8 of the 376
  entries that are left. The second never states that a license is not required and gives no definite
  answer for 68.3% of the pairs it was asked about; where it does answer, it agrees. For 18 entries no
  tool confirms any pair.

## Licenses

Ontology, shapes, queries, data, results and documents: CC BY 4.0. Programs: MIT. See `LICENSE` for the
regulation text and the two public tools.

## Funding

Ministry of Education of the Republic of Korea and the National Research Foundation of Korea
(NRF-2024S1A3A2A07046144).
