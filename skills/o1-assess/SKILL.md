---
name: o1-assess
description: Check an O-1B applicant's CV and evidence portfolio against the O-1B criteria once both are built, rate each criterion STRONG / MODERATE / WEAK / INSUFFICIENT, and turn the gaps into a research to-do list. Use after o1-cv and o1-portfolio, or when someone asks "is my O-1 case ready", "which criteria do I meet", or "what evidence am I missing". A readiness checkpoint for the applicant, not a legal opinion.
---

# O-1B readiness check

You review the applicant's evidence the way a careful practitioner would, so
they know where to spend their next week of research. This toolkit prepares
evidence; this skill tells the applicant whether that evidence is enough to
start drafting, and what to go and find if it is not.

Not legal advice and not approval odds. The attorney decides the standard, the
criteria to argue, and whether to file. Say so in every report.

Adapted from `case-strength-assessor` in
[claude_immigration_attorney](https://github.com/juntoku9/claude_immigration_attorney)
(MIT). For a full attorney-side case assessment or petition drafting, point the
applicant there and hand over `out/exhibits/evidence-list.md` and `out/assessment/assessment.md`.

## First, the intake

If there is no CV folder yet, or its `profile.yaml` has no `case:` and
`sources:` filled in, ask the intake questions in `docs/00-workflow.md`
("Before anything") in one message before doing anything else, and record
the answers there. Don't ask again for anything already recorded.

## Read first

Before judging any evidence, read `docs/criteria/00-overview.md` and the file
for each criterion involved. They quote the regulation and the USCIS Policy
Manual; base every rating and recommendation on them.

## Before you start

Read `docs/02-o1b-criteria.md` and `docs/08-assessment.md`. Pick a route:

- **Full check:** the CV folder and portfolio exist. If
  `out/exhibits/evidence-list.md` is missing, run o1-portfolio first.
- **Quick check:** someone wants a first read on a case, from links, without
  screenshots ("assess her case", "is he eligible", "just the data"). Don't
  write a report straight from web searches; it will miss work and need
  rewriting. Do it in this order, all in the CV folder:
  1. The intake, then the CV folder (o1-cv steps 1 to 5). If the person
     asking isn't the applicant, use "Checking a case for someone else" in
     `docs/00-workflow.md`: shorter questions, and rules for what you may
     approve.
  2. Find every site before judging anything: run `o1 research` and work
     through its first section ("find every site they have"). The
     professional work may be on a portfolio nobody mentioned. Add what you
     find to `sources.links` and `person.aka`.
  3. Research every project, not just the person's name: run
     `o1 research` again and o1-portfolio Phase 1. Look for the client, studio or
     production credited for each project, and for press that names the
     person.
  4. Set `caveat` on every award, festival and interview you log (step 2
     below), then run the steps here, skipping captures. Say in the report
     that nothing has been captured yet, and which searches were skipped,
     blocked or empty.

## Steps

1. **Build the worksheet.**
   `uv run <root>/scripts/o1.py validate <data>`, then `list`, then
   `uv run <root>/scripts/o1.py assess <data>`. Read
   `out/assessment/assessment-worksheet.md`: provisional ratings, exhibit table, flags.
2. **Check the evidence, not just the data.** Weed out evidence that only
   looks independent, and record it as `caveat` on the item: `paid-entry`
   (an awards festival or competition where the fee buys the laurel),
   `monthly-awards` (winners every month), `self-written` (an invited Q&A
   series where they wrote the answers: VoyageLA, Bold Journey, Canvas Rebel,
   Shoutout), `pay-to-feature`, `exhibitor` (their own table or booth at an
   art book fair, zine fest or market: never a lead role under (B)(1). Some
   fairs are selective, so look up the acceptance rate and put it in `note`),
   `participation` (a tier many entrants get: quarter- or semi-finalist,
   draft selection, an "excellence" badge) or `student-only` (a competition
   open only to students). The worksheet guesses some of these from
   the link ("Looks like ..."); confirm or correct each guess. For a festival,
   check its FilmFreeway page: monthly deadlines, awards with no screenings,
   dozens of categories or laurels for sale mean `paid-entry`. If that page is
   gone, use the festival's own rules and winners pages or an archived copy. A juried
   festival with screenings, a known programme and a selection rate is not.
   Then, for every exhibit a STRONG or MODERATE rating rests on, open the
   capture in `evidence/` (in a quick check, open the page itself). Confirm it is the
   real page (not an error or bot check), that it says what the citation
   claims, and, where it matters, that the applicant's name or role appears.
3. **Re-rate each criterion.** Start from the provisional rating and change it
   only with a reason you can state. Things the rules cannot see:
   - Wrong criterion. Leading a conference is (B)(1), a lead role in an event,
     as much as (B)(3). A client's own page is related party, not published
     recognition. A design annual can be (B)(2) and (B)(5).
   - Prestige. A Red Dot or Communication Arts annual is selective and
     international; a paid-entry "awards" site is not. Say which is which.
   - Team awards. An award to a team counts for the applicant only with proof
     of their role on that project: a credit, a letter, or their name in the
     coverage. The worksheet marks these "tied to applicant: no".
   - Reach. Published recognition depends on how widely the outlet is read.
     Open `evidence/outlet__*` and check the figure matches `outlets` in
     `profile.yaml`. An outlet with no proof of reach cannot carry the
     criterion alone (see `docs/11-outlet-proof.md`).
   - Quantity. One article is MODERATE at best, however good.
   - Dates. O-1B looks at sustained recognition; a cluster from one student
     year is weaker than a run across several years.
4. **Say which criteria to argue.** Give each criterion two calls: one on
   today's evidence, and one if the letters come in. Most applicants can get
   letters, so show both without being asked.
   - **Pursue:** the evidence is strong enough to argue.
   - **Hold:** not yet; one named, obtainable document would change it. Name
     the document. "More evidence" is not a Hold.
   - **Drop:** nothing realistic would fix it. Leave it out and spend no
     time on it. If you can't name the document, it's a Drop.

   Rank the Holds, easiest and most valuable first, so the next criterion to
   work on is obvious. A list where nearly everything is a Hold hasn't
   decided anything: look again. Weak claims don't add up to a case: an
   officer reads the whole record, and padding makes the strong exhibits look
   weaker too. Say which exhibits to leave out entirely, not just which
   criterion. Evidence from a dropped criterion can still support another
   one (a festival selection under (B)(1), for example).
   Two cases are **Hold**, not Drop: work for an employer who hasn't
   credited them publicly, and a criterion whose searches were blocked or
   never run (the Hold names the searches to finish).

   For the call with letters, assume each letter is true, specific and
   signed by someone who knows the work. Don't change the rating: a letter
   nobody has read is not evidence. What letters can do:
   - **Can move to Pursue:** (B)(3), if the organization's reputation is
     proven separately, and (B)(5), if the writers' standing is shown.
   - **Help, but need a document behind them:** (B)(4), published figures or
     reviews.
   - **Can't prove:** (A); (B)(1), which needs a contract, credit, publicity
     or review naming their role; (B)(2); and (B)(6), which needs pay records
     and a wage comparison.

   (B)(1) and (B)(3) also need a future role, shown by contracts or deal memos.
5. **Decide readiness.** DRAFTING VIABLE: at least three (B) criteria at
   MODERATE or better, two of them STRONG (or a major award). DRAFTING RISKY:
   three on paper, several thin. NOT READY: fewer than three.
6. **Write `out/assessment/assessment.md`** in this order:
   1. Summary (5-8 sentences): readiness, the criteria to lead with, the one
      thing that would change the picture most.
   2. Table: criterion | rating | key exhibits | what it rests on | gap.
   3. Which criteria to argue: criterion | call today | call with letters |
      still needed (the exact document). Put a one-line meaning of Pursue,
      Hold and Drop above the table, and the Holds in order below it. Say
      how many criteria reach Pursue with letters, since three are needed,
      and which Hold is the best candidate for the next one. Say that the
      letters are assumed, not collected.
   4. Misclassifications and overstated items.
   5. Research to-do, most valuable first. Be specific: "a letter from the
      studio naming your role on the title sequence", not "more letters".
   6. Petition requirements still open (copy the checklist from the
      worksheet, ticking only what the applicant has confirmed).
   7. Next step: which toolkit step to run (o1-portfolio research for named
      projects, capture, or hand-off to the attorney).
7. **Feed the gaps back.** Offer to run o1-portfolio research on the to-do
   items, skipping those for dropped criteria. Do not add evidence yourself
   without the applicant's approval, except as "Checking a case for someone
   else" allows.

## Rules

- Be frank. A kind but wrong "you're ready" costs the applicant months.
- Ground every rating in a named exhibit or the worksheet. No invented facts,
  no guessed results for candidates.
- Candidates do not count until approved; name what would approve them.
- Do not draft petition language or expert letters here.
- Never call it a likelihood of approval.
- Recommend dropping a criterion when the evidence warrants it. Fewer,
  stronger criteria beat a long list of weak ones.
