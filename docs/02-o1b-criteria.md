# O-1B criteria and how evidence maps to them

> Summary: the O-1B (arts) evidentiary criteria, the slugs this toolkit uses
> for them, which evidence types support which criterion by default, and the
> evidence-strength tiers. Not legal advice; confirm with your attorney.

For each criterion in depth (the regulation text, what the officer looks for,
evidence for designers, and what gets discounted) see the
[criteria reference](criteria/00-overview.md).

## Two O-1B standards

- **O-1B Arts** ("distinction"): fine arts, visual arts, design, motion design,
  animation, culinary, performing arts. Most motion designers file here.
- **O-1B Motion Picture or Television** ("extraordinary achievement"): a
  stricter standard for film and TV industry work.

The evidence categories below come from 8 CFR 214.2(o)(3)(iv)
([eCFR](https://www.ecfr.gov/current/title-8/section-214.2)). Your attorney
chooses the standard and the criteria to argue.

## Criteria and slugs

The beneficiary needs **(A)**, or evidence for **at least three of (B)(1)–(6)**.

| Slug | Criterion (paraphrased) |
|---|---|
| `major-award` | (A) Nominated for or received a significant national or international award (for example Academy Award, Emmy, Grammy, Directors Guild Award) |
| `lead-role-productions` | (B)(1) Performed and will perform as a lead, starring or critical participant in productions or events with a distinguished reputation |
| `published-recognition` | (B)(2) National or international recognition, shown by critical reviews or other published material by or about you in major newspapers, trade journals or magazines |
| `critical-role-orgs` | (B)(3) Performed and will perform in a lead, starring or critical role for organizations with a distinguished reputation |
| `commercial-success` | (B)(4) Record of major commercial or critically acclaimed successes (ratings, box office, standing in the field) |
| `expert-recognition` | (B)(5) Significant recognition from organizations, critics, government agencies or recognized experts |
| `high-salary` | (B)(6) High salary or substantial remuneration compared with others in the field |
| `comparable` | (C) Comparable evidence, when a criterion does not readily apply to the occupation |

Most awards that motion designers win (design annuals, Red Dot, motion awards)
are argued under (B)(5) or (B)(2), not (A). Tag an award `major-award` only if
your attorney agrees it is that level.

## Default mapping

Each evidence `type` has a default criterion. Override it with `criteria:` on
the item.

| Type | Default criteria |
|---|---|
| award, nomination, grant, fellowship, lecture, judging, collection, residency, letter | `expert-recognition` |
| exhibition, screening, festival | `lead-role-productions` |
| credit, commission | `critical-role-orgs` |
| press, review, interview, feature, catalogue, broadcast | `published-recognition` |
| metrics | `commercial-success` |
| contract | `high-salary` |
| publication, membership, other | none |

A festival selection can support both (B)(1) and (B)(5); list both if so.
`o1 list` shows which exhibits back each criterion, and flags gaps.

## Evidence strength tiers

Adapted from the evidence hierarchy in
[claude_immigration_attorney](https://github.com/juntoku9/claude_immigration_attorney) (MIT).

| Tier | Meaning | Examples |
|---|---|---|
| 1 | Independent third party | Press, reviews, award listings, festival programs |
| 2 | Solicited third party | Recommendation letters from experts you did not work with closely, verification letters |
| 3 | Related party | Client metrics letters, your employer's credits page, commissions |
| 4 | Self-generated | Your own website, social posts, portfolio pages |

Aim for at least one tier 1 exhibit for every criterion you argue. Tiers 3 and
4 corroborate; they rarely carry a criterion alone. `o1 list` warns when a
criterion has no tier 1 evidence. Override the default with `tier:` on an item.

## Writing about evidence

Replace adjectives with facts. "A prestigious award" persuades no one; "chosen
from 1,400 entries from 38 countries" does. Put that fact in the item's `note`,
with its source, and it appears in the portfolio caption.
