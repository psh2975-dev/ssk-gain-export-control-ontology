# Correspondences with three earlier vocabularies

For each of the 176 current terms, the closest term in FollowTheMoney, CoyPu and TarrifIQ, and how the two
relate. `mappings.ttl` states them with SKOS, `mappings.csv` has one line for each term and vocabulary, also
where there is no counterpart. The ontology does not import `mappings.ttl`, so the reasoner and the shapes do
not see it.

| Vocabulary | Version read | Terms | Exact | Close | Broad | Narrow | Related | None |
|:--|:--|--:|--:|--:|--:|--:|--:|--:|
| FollowTheMoney | files of its repository, fetched on 2026-12-22 | 683, with 76 values of `topics` | 3 | 20 | 11 | 1 | 48 | 93 |
| CoyPu (global, gta, rta, vtf, coy-cube, em-dat, world-port-index) | files of its repository, fetched on 2026-12-22 | 454 | 0 | 20 | 28 | 3 | 33 | 92 |
| TarrifIQ | file of its repository, fetched on 2026-12-25 | 49 | 0 | 3 | 11 | 4 | 34 | 124 |

Broad: the other term is wider than ours. Narrow: it is narrower. Related: connected, but neither stands for
the other. In 37 of the 176 terms at least one vocabulary has an exact or close counterpart; for 58 terms none
of the three has any.

What this shows of the domains: persons, companies, ownership, listings and their sources are already in
FollowTheMoney; countries, products, supply between companies and trade measures are already in CoyPu. What the
three do not have are terms for the way a control list states a requirement: the entry and its items, the
reason for control, the column of the Country Chart, and what a requirement covers.

This does not show that new terms are the only way to do it. In our tests a graph that uses FollowTheMoney, CoyPu
and SKOS together, filled from the same tables, gave the same answers as this ontology to every question asked.
What is offered here is the connection made, checked and published, not better answers.

## How it was made

Two readers, both language models, judged every term from the definitions alone and without sight of each
other. They gave the same relation in 150, 145 and 154 of the 175 terms for the three vocabularies (kappa 0.76,
0.73 and 0.72), and agreed on whether there is a counterpart at all in 160, 164 and 167 (kappa 0.83, 0.87 and
0.88). The differences were settled by the rules given to both, then by the definitions, and where neither
decides by taking the closer of the two, so that what earlier vocabularies already have is not understated.
The column `basis` of `mappings.csv` says which.

These figures are for the 175 terms of the first round. Later `intl:listsPerson` was added and the definitions of ten
other terms were widened to persons. Two other language models judged these eleven terms in the same way and
agreed in 31 of the 33 places, and in all three for the new term. For the ten older terms nothing was changed: where the
new judgments differed from the first result, the closer one was kept.

FollowTheMoney: the addresses are those that the `ontology.py` of its repository builds. Values of its property
`topics` have no address and stand only in `mappings.csv`. TarrifIQ states no license, so only the addresses of
its terms are given and none of its texts.
