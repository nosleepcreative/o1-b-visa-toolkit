---
name: o1-verify
description: Check an O-1B petition package before it is filed, against the applicant's own verified records. Catches what attorneys and their writing teams get wrong - clients or projects the applicant never worked on, wrong or inflated job titles, wrong dates, wrong or dead links, misdescribed roles, awards upgraded or claimed for team work, and facts with no source. Use when someone says "check my petition", "review the draft my lawyer sent", "is everything in my petition right", or before signing or approving any petition, support letter, deal memo or RFE response.
---

# Petition check

The petitioner signs the petition, but it describes the applicant, who bears
the consequences of what it says. A wrong
client, an inflated title or a dead link can draw an RFE, and a false claim
can be treated as misrepresentation. Petition writers often work from
templates, intake forms and portfolios under time pressure, and errors slip
in: a client from another case, a title rounded up to fit a criterion, an
award result upgraded, a link to the wrong page.

Your job is to read the draft against the applicant's records, sentence by
sentence, and give them a list of corrections to send their attorney. You
check facts; you do not rewrite strategy. Not legal advice.

Adapted from `petition-audit` in
[claude_immigration_attorney](https://github.com/juntoku9/claude_immigration_attorney)
(MIT), turned around: that skill checks a draft against the attorney's
documents; this one checks it against what the applicant knows is true.

## First, the intake

If there is no CV folder yet, or its `profile.yaml` has no `case:` and
`sources:` filled in, ask the intake questions in `docs/00-workflow.md`
("Before anything") in one message before doing anything else, and record
the answers there. Don't ask again for anything already recorded.

## Read first

`docs/criteria/00-overview.md` and the criterion files for the criteria the
draft argues. You need them to spot evidence filed under the wrong criterion.

## Steps

1. **Get the package.** The petition letter (support brief), the exhibit
   list, deal memos, itinerary and letters, as .docx, .pdf, .md or .txt. Ask
   for the version the attorney intends to file.
2. **Run the mechanical checks** on each document:
   ```bash
   uv run -q scripts/o1.py facts <data>
   uv run -q scripts/o1.py verify <data> <draft>
   ```
   `out/petition/facts.md` is the applicant's record. `out/petition/verify-report.md` lists
   links not in the records or not loading, years that differ, names and
   titles the records do not know, name misspellings, every sentence that
   mentions each project, and projects the draft leaves out.
3. **Read the draft line by line.** Extract every factual claim about the
   applicant and check it against `out/petition/facts.md`, the project files and the
   captures. For each, decide: **matches**, **wrong**, **inflated**,
   **unsupported** (no record and no exhibit), or **not the applicant's**.
   Check in particular:
   - **Who did what.** "Directed the film" when the applicant made its
     titles. "Led the campaign" when they were one designer on it. The
     record's `role` field is the limit.
   - **Clients and employers.** Every client, studio, network or brand
     presented as the applicant's must appear in the records. A name from
     another case is the classic template error.
   - **Titles.** Job titles must match `Positions held` exactly. No
     promotions ("Creative Director" for "Senior Motion Designer").
   - **Projects.** Every project must be in the records, with the right year,
     client and format.
   - **Awards and press.** The exact award name, year and result (winner,
     finalist, shortlist, honorable mention). An award for a team or project
     that does not name the applicant must not be presented as theirs
     (`names_applicant: false`, listed under "Do not claim").
   - **Numbers.** Views, ratings, revenue, circulation, team size, pay: each
     needs a source in the record or an exhibit.
   - **Links.** Each must open the page the sentence describes, about this
     applicant. A link that loads can still be the wrong page.
   - **Exhibit references.** "See Exhibit 12" must point at the document the
     sentence describes.
   - **Consistency.** Name spelling, titles, dates and the field of endeavor
     the same in the brief, deal memos, itinerary, letters and forms.
   - **Criteria.** Evidence argued under a criterion it cannot meet (letters
     as proof of a lead role in productions; a team award as personal
     recognition).
4. **Write the report** to `out/petition/<draft-name>.md`:

   ```
   # Petition check: <document>
   Verdict: READY TO APPROVE / CORRECTIONS NEEDED / DO NOT FILE

   ## Corrections for your attorney (most serious first)
   ### 1. <short title>
   - Where: page, section, paragraph
   - Draft says: "<exact text>"
   - Your record: <what is true, with the file or exhibit>
   - Change to: <corrected wording, or "remove">

   ## Claims with no source
   ## Checked and correct (summary count per section)
   ```

   Severity: **critical** for anything false (a client, project, title,
   award or result that is not the applicant's; a wrong link; a wrong date
   on a key fact); **warning** for unsupported or inflated claims and
   inconsistencies; **note** for wording the applicant may want to soften.
   DO NOT FILE when any critical finding stands; CORRECTIONS NEEDED for
   warnings only.
5. **Draft the message.** Write a short, polite note the applicant can send
   their attorney: what was checked, the numbered corrections, and a request
   for a corrected draft before signing. Do not send it yourself.
6. **Re-check the corrected draft** the same way. Repeat until clean.

## Rules

- The applicant's records are the source of truth. If the draft has a fact
  the records lack, ask the applicant before calling it wrong: they may have
  forgotten to record it. If true, add it to the data with its evidence.
- Quote the draft exactly. Never soften a false claim into "could be
  clearer".
- Do not judge strategy (which criteria to argue, how much to include).
  Flag only what is false, unsupported, inconsistent or misfiled.
- Do not contact the attorney or anyone else.
- Personal data (pay, addresses, passport details) stays out of reports that
  might be shared beyond the applicant and attorney.
