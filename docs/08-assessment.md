# Readiness check

> Summary: once the CV and portfolio are built, `o1 assess` and the o1-assess
> skill rate each O-1B criterion and list what evidence is still missing. A
> checkpoint for the applicant, not a legal opinion or approval odds.

This toolkit's job is to prepare evidence. The readiness check closes the loop:
it shows where the evidence is thin, so the next round of research goes where
it counts. Case strategy and the petition itself belong to your attorney.

## Run it

```bash
uv run scripts/o1.py list ~/CV
uv run scripts/o1.py assess ~/CV
```

`out/assessment/assessment-worksheet.md` has:

- a provisional rating for each criterion, with the reason;
- every exhibit with its tier, whether it is tied to you personally, and
  whether it has a capture;
- flags: unlinked team awards, missing captures, self-made evidence,
  evidence that only looks independent (below), candidates waiting for review;
- the petition requirements that are not evidence (petitioner, advisory
  opinion, contracts, itinerary, letters).

No screenshots yet? `assess` still works from links alone, for a quick first
read: it says so in its flags. Build the CV folder and research each project
first, though. A quick check written straight from web searches misses work
and gets rewritten.

Then ask Claude to run the o1-assess skill. It checks the captures, re-rates
with reasons, and writes `out/assessment/assessment.md` with a research to-do list.

## Ratings

| Rating | Provisional rule (`o1 assess`) |
|---|---|
| STRONG | 2+ tier 1 exhibits tied to you, from 2+ different sources |
| MODERATE | 1 tier 1 exhibit tied to you, or 2+ tier 1 exhibits of the work that don't show your role |
| WEAK | Only tier 2-4 evidence, or one tier 1 exhibit not tied to you |
| INSUFFICIENT | Nothing approved |

Published recognition (B)(2) has one more condition for STRONG: at least two of
the outlets need [documented reach](11-outlet-proof.md). Without it the rating
stops at MODERATE.

Readiness: **DRAFTING VIABLE** (3+ (B) criteria at MODERATE or better, 2+
STRONG, or a major award), **DRAFTING RISKY** (three at MODERATE or better, or
two plus a third with some evidence), **NOT READY** (anything less).

## Pursue, hold or drop

The check also says which criteria are worth arguing. These are the toolkit's
labels, not immigration terms:

| Call | Meaning | What to do |
|---|---|---|
| **Pursue** | the evidence is strong enough to argue | build the petition around it |
| **Hold** | not yet; one named document you can realistically get would change it | get the document, then decide |
| **Drop** | nothing realistic would fix it | leave it out and spend no time on it |

Holds are ranked, so you know which criterion to work on next.

### With letters

Most applicants can get letters, so each criterion gets two calls: one on
today's evidence and one that assumes the letters come in. The rating itself
doesn't change until the letters exist and have been read.

| Criterion | What letters can do | What it still needs |
|---|---|---|
| (A) Major award | nothing | the award or nomination |
| (B)(1) Lead role in productions | not accepted as proof; the [regulation's list](criteria/b1-lead-role-productions.md) is closed | a contract, credit, publicity or review naming your role, and contracts for future work |
| (B)(2) Published recognition | nothing | press about you or your work |
| (B)(3) Critical role for organizations | **can carry your role** | separate proof of the organization's reputation, and a future role |
| (B)(4) Commercial success | tie your work to the success | published figures or reviews |
| (B)(5) Expert recognition | **can carry it** | proof of who the writers are, and real achievements for them to cite |
| (B)(6) High salary | little | pay records and a wage comparison |

Letters usually get a case to two criteria. The third needs a document, so
look for that first.

You only need three criteria. Arguing a fourth or fifth on thin, self-made or
paid-entry evidence doesn't help: the officer reads everything, and weak
claims make the strong ones look padded. A dropped criterion's best items can
still support another criterion; a festival selection can back up a lead
role under (B)(1), for example.

## "Tied to you"

Independent evidence of a project is not evidence about you until something
shows your part in it. An exhibit counts as tied when:

- its capture highlights your name (set `quote:` on the item), or
- it is a credit, interview, letter, contract or commission, or
- another item on the same project is one of those.

The common case for designers: a team award (Red Dot to "Team Example") plus
a credits page or a letter that lists your role.

Check the award page's own credit list too. If it names a team and you are not
on it, the award recognises the project, not your part in it: set
`names_applicant: false` on the item and the check stops counting it as yours.

Coverage of a famous event you worked on is the same kind of trap. A news story
about the event shows that the event has a distinguished reputation. It does not
show your role. Set `about: event` on it, and get a letter that says what you did.

## Common mistakes the check catches

- A client's own website filed as published recognition (it's related party).
- A team award with no proof of your role.
- Only student-year recognition, with nothing since.
- Several criteria resting on one project. Fine, but say so, and look for
  recognition from other work.
- Evidence that only looks independent. Mark it with `caveat` on the item and
  it drops to a lower tier:

  | `caveat` | What it is | Tier |
  |---|---|---|
  | `paid-entry` | an awards festival or competition where the entry fee buys the laurel | 3 |
  | `monthly-awards` | a festival that names winners every month | 3 |
  | `self-written` | an invited Q&A series where you wrote the answers (VoyageLA, Bold Journey, Canvas Rebel, Shoutout) | 4 |
  | `pay-to-feature` | a feature you or your studio paid for | 4 |
  | `exhibitor` | a table, booth or stand you had at an art book fair, zine fest or market: it shows you took part, not a lead role | 3 |
  | `participation` | a tier many entrants get: quarter- or semi-finalist, draft selection, an "excellence" badge | 3 |
  | `student-only` | a competition or festival open only to students | 2 |

  An `exhibitor` table can still corroborate your practice. Some fairs choose
  their exhibitors, so look up the acceptance rate and put it in `note` with
  its source: it makes the item worth more, though still not a lead role. A
  `student-only` award can still support a criterion; the other caveats
  usually mean leaving the item out.

  The worksheet guesses `self-written` from known Q&A sites,
  `monthly-awards` from a month in the name or link, `exhibitor` from fair
  and booth words, `participation` from tier names like "quarter-finalist",
  and `student-only` from "student" in the source or title, and asks you to
  confirm. A guess lowers the tier until you confirm it, correct it, or set `tier`.
  It can't spot a paid-entry festival from its link: check its FilmFreeway
  page for monthly deadlines, awards without screenings, dozens of categories
  or laurels for sale. If that page is gone, use the festival's own rules and
  past winners pages or an archived copy. If you still can't tell, say so in
  `note` and don't lead with it.

Rating scale and readiness levels adapted from `case-strength-assessor` in
[claude_immigration_attorney](https://github.com/juntoku9/claude_immigration_attorney)
(MIT). For attorney-side assessment and petition drafting, use that repo with
this toolkit's `evidence-list.md` and `assessment.md`.
