---
name: o1-rfe
description: Help an O-1B applicant respond to a USCIS Request for Evidence (RFE). Reads the notice, sorts each finding by how serious it is, traces it to the exhibits that were filed, and turns it into new evidence to gather, letters to request and a deal memo and itinerary to fix, with a timeline back from the deadline. Use when someone says "I got an RFE", "help me respond to my RFE", "what does this RFE mean", or "how bad is my RFE". Prepares the evidence; the attorney writes and files the response.
---

# O-1B RFE response prep

An RFE is a request, not a denial. The officer has said what is missing, and
usually what would fix it. Your job is to help the applicant read it calmly,
see which findings matter, and gather new evidence for each one, so the
attorney can write the response from a complete record.

Not legal advice. The attorney decides what to argue, what to drop and what
to file. Say so in every report.

Adapted from `rfe-response-drafter` in
[claude_immigration_attorney](https://github.com/juntoku9/claude_immigration_attorney)
(MIT), narrowed to O-1B and to the applicant's side. For drafting the response
brief itself, point the attorney there.

## Read first

Before judging any evidence, read `docs/criteria/00-overview.md` and the file
for each criterion involved. They quote the regulation and the USCIS Policy
Manual; base every rating and recommendation on them.

## First, the intake

If there is no CV folder yet, or its `profile.yaml` has no `case:` and
`sources:` filled in, ask the intake questions in `docs/00-workflow.md`
("Before anything") in one message together with the inputs below. Don't
hold up an RFE for them: the deadline comes first, and you can start on the
notice while the applicant gathers the rest. Don't ask again for anything
already recorded.

## Inputs

- The RFE notice. Ask for the PDF or a scan; transcribe it to
  `rfe/notice.md` in the CV folder, keeping the officer's wording exactly.
- What was filed: the evidence list (`out/exhibits/evidence-list.md`), the letters,
  the deal memos and itinerary, the consultations. Ask the applicant or their
  attorney for anything not in the CV folder.
- The deadline on the notice. There are no extensions.

## Step 1: Read the notice into a findings table

Read it three times: once for the overall picture, once for each finding,
once for the lists of what the officer says you may submit. Then write
`out/rfe/analysis.md` starting with this table, in the notice's order:

| # | Section | Finding (officer's words) | Status | What they say to submit |
|---|---|---|---|---|

Status is one of:

- **Met**: the officer accepts it. Note it; do not reargue it.
- **Met in part**: commonly "past role met, future role not shown". Only the
  missing part needs work.
- **Not met**: argued, found insufficient. This is the work.
- **Not argued**: the notice lists every criterion with standard text,
  including ones never claimed. These need no action unless the attorney
  decides to add them.
- **Requirement**: not a criterion: consultations, contracts, itinerary.

## Step 2: Read how serious it is

Most RFEs read worse than they are, because every section uses the same
stern template. Judge seriousness from the content, and write a short
"How serious is this" section:

**Signs it is routine:**

- A missing document the officer names, with an address to get it from (a
  consultation, a contract, an itinerary).
- Criteria marked met, or met in part.
- Findings about framing: the letters do not say how the writer formed the
  opinion; the role description does not compare the applicant with others;
  the articles are not the right kind. These are fixed with new evidence the
  applicant can get.
- Sections on criteria that were never argued.
- "You may submit one, some, or all of the requested items" and lists of
  acceptable evidence: the officer is telling you what would work.

**Signs it is serious:**

- Doubt about whether the applicant fits the classification at all, or the
  wrong standard (arts vs. motion picture and television).
- Doubt about the petitioner, the agent or whether the work is real.
- Fewer than three criteria that could be met even with new evidence.
- Questions about the facts: dates, credits or claims that do not match.

Give the applicant this read in plain words, then let the attorney confirm it.

## Step 3: Trace each finding to the record

For each finding that needs work, look at what was filed for it (use the
exhibit labels in the petition as filed) and name the root cause:

| Root cause | What the notice points to |
|---|---|
| Wrong kind of evidence | it asks for reviews, press or contracts, but letters were filed |
| Does not name the applicant | the press or project page never mentions them |
| Applicant is one of several | they share a credit, or only "the team" is credited |
| Self-described | the only source for a project or role is the applicant |
| Not recognition for achievement | tutorials, career-advice pieces, a brief quote in a how-to article |
| Missing context | no circulation for the outlet, no author, no reputation of the organization |
| Opinion without basis | letters call the applicant "exceptional" without saying how they know or comparing |
| Future not shown | a deal memo with a title but no duties, hierarchy or distinguished projects |
| Organization not shown | no structure, size or reputation for the employer or client |
| Missing requirement | a consultation, contract or itinerary not filed |

Then mark each finding **fixable** (new evidence exists or can be got),
**partly fixable**, or **drop** (better to withdraw it and strengthen three
others). Three strong criteria beat five weak ones.

## Step 4: Plan the new evidence

The response must add new evidence. Rearguing the same exhibits rarely
works. Write `out/rfe/evidence-plan.md`:

| New item | Answers finding # | Who provides it | Status |
|---|---|---|---|

What usually answers each finding in O-1B:

- **Consultation:** the notice names the organizations. Motion picture and
  television petitions need both a union (peer group) and a management
  organization; for commercial and advertising work, ask the attorney
  whether a commercial producers' association fits better than a film
  studio association. A letter of no objection is acceptable from either.
- **Lead role in productions (B)(1):** published proof of the role: credits
  that list the applicant first or by a leading title, reviews or press that
  name them, publicity releases, contracts. Letters alone are not enough.
  For the future part: an itinerary of named productions, each with its
  standing, and the applicant's role compared with others on it.
- **Published recognition (B)(2):** articles about the applicant's work in
  major outlets, with the author named and circulation or traffic for the
  format published (web figures for web articles). Drop tutorials and
  advice pieces, or keep them only as context.
- **Critical role for organizations (B)(3):** the role in the organization as
  a whole: an organization chart showing where the applicant sits, the
  size of the team, what the organization is known for (press, clients,
  awards), and a letter from a senior person on what would not happen
  without them. The title alone does not count.
- **Commercial or critical success (B)(4):** results reported by third
  parties: viewership, rankings, award wins for the work, trade coverage of
  its performance.
- **Recognition from experts (B)(5):** new letters from people with visible
  standing, each saying how they know the work, what the applicant did
  personally, how they compare with others, and how the writer reached
  that view. Plus documents that back each claim.
- **Salary (B)(6):** only if the attorney adds it. Contracts plus salary
  surveys showing the pay is high compared with others in the field;
  prevailing-wage data alone does not show that. Adding a criterion that was
  not argued invites more scrutiny; let the attorney decide.

Run `o1 research` and the o1-portfolio skill for anything findable online,
and `o1 capture` for new pages.

## Step 5: Letters

Use the o1-letters skill, with the RFE in mind:

- Read the notice's comments on the original letters and fix exactly those
  problems.
- Prefer writers the officer has not heard from, especially independent and
  industry writers. A strong original writer can update and re-sign a
  rewritten letter; letters several years old should be refreshed, with
  current titles and letterhead.
- Give every writer one distinct angle, written as one line in the plan
  (for example: the applicant's role under live production pressure; their
  influence through teaching; their work for an international brand
  system). The officer summarizes letters that say the same thing.
- Every letter must compare the applicant with peers and say how the writer
  formed that view.

## Step 6: Deal memo and itinerary

If the future part of a criterion was not shown, the deal memos and
itinerary are the fix. Check that:

- the title is the same in every memo and matches the petition;
- together they cover the whole period requested;
- each project lists its name, type, approximate start date, length,
  platform, the applicant's role, and what they will do;
- the role description shows duties beyond a typical contributor and where
  the applicant sits in the team;
- the client or employer's standing is documented (size, clients, awards).

## Step 7: Timeline

Work back from the deadline. Allow weeks for letters and consultations,
which depend on other people; start those first. Everything goes in one
response: partial responses are decided on the record. Build a dated plan in
`out/rfe/analysis.md`, with the applicant's tasks and the attorney's tasks
separated.

## Step 8: Hand over

Tell the applicant: the seriousness read, the findings that need work, the
evidence plan, who to contact first, and the timeline. Hand the attorney
`out/rfe/analysis.md`, `out/rfe/evidence-plan.md`, the new exhibits and the
signed letters. Rebuild the evidence list and portfolio so the new exhibits
are listed and captured.

## Rules

- Quote the officer exactly; never paraphrase a finding into something milder
  or harsher.
- Address every finding, even ones you would drop: say "drop" and why.
- Never invent evidence, credits, circulation figures or salaries.
- Do not contact anyone, send letters or file anything. The applicant and
  attorney do that.
- No approval odds.
