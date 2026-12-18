# Recommendation letters, deal memos and verification letters

> Summary: who to ask for recommendation letters, how `o1 letters` and the
> o1-letters skill plan and draft them from your evidence, how deal memos
> work, and when to get an experience-verification letter.

## Recommendation letters

- **How many:** no rule sets a number. Petitions commonly carry 3 to 8;
  a few strong, independent letters beat many weak ones. Your attorney decides.
- **Who:** people with standing in the industry: creative directors, art
  directors, senior designers, festival programmers, collaborators, alumni.
  They do not need to be in your exact field (a VFX supervisor can write for a
  motion designer). Teachers can write, but letters from industry carry more
  weight. Experts who know your work but did not work with you closely add
  independence (tier 2 in [02](02-o1b-criteria.md)).
- **Cover the criteria:** use the gap report from `o1 list` to choose writers.
  A writer who judged a competition you won can speak to (B)(5); a studio
  director can speak to your critical role, (B)(3).
- **What to give your attorney for each writer:** full name, job title,
  company, how you know each other and what you made together. Optional:
  their website or LinkedIn, their awards and clients, so the letter can
  establish their standing.
- **Process:** ask permission first, tell them a draft will follow, then ask
  for the final letter signed on company letterhead. Allow weeks, not days.

### Planning and drafting with the toolkit

List your writers under `recommenders:` in `profile.yaml` (format in
`templates/cv-folder/profile.yaml`): name, title, organization, relationship
(`independent`, `industry`, `collaborator`, `supervisor`, `teacher`,
`colleague`, strongest first), how they know your work, and the projects they
know. Then:

```bash
uv run scripts/o1.py letters ~/CV
```

It writes `out/letters/plan.md`, which shows who covers which criterion and
warns about gaps: no independent writers, a WEAK criterion nobody speaks to,
two writers on the same project, a writer with no `how_they_know`. It also
writes one brief per writer, listing the projects they know and the verified
exhibits a letter may cite.

Then ask Claude to run the o1-letters skill. It drafts each letter from its
brief in that writer's voice, gives each letter a different angle, and marks
anything the writer must confirm. A letter can describe your role for an
organization (B)(3), explain a success (B)(4), and counts as expert
recognition (B)(5). It cannot replace press, awards or pay records, and it is
not accepted as proof of a lead role in a production (B)(1).

The draft is a starting point: the writer rewrites it in their own words,
corrects it and signs it on letterhead. Check with your attorney before you
send drafts; some prefer to write them. When a signed letter comes back, add
it as evidence of type `letter` on the project it describes. That also ties
the project's team awards to you in `o1 assess`.

## Deal memos and itinerary

A deal memo is a short agreement between you and a US client, on the client's
letterhead and signed by both of you. It sets out your position, the projects
and your duties on each, dates, location and fee. It also authorizes your
petitioner to act as agent for the O-1 filing. Together the memos should cover the whole period you
request. Ask your attorney what totals and level of detail they need.

If your attorney gives you a template, use theirs and keep its wording.
Otherwise use the
[Word deal memo template](<../templates/word/O-1 deal memo template.docx>), a
fill-in-the-blank memo with a projects section and a checklist. Its text comes
from [templates/deal-memo.md](../templates/deal-memo.md), which Claude can fill
in for you.

## Experience-verification letters

If your work went uncredited (internal work, agency projects without named
contributors), ask the employer for a letter on letterhead stating:

- employer name, address and phone;
- the signer's relationship to you;
- start and end dates of your employment;
- a detailed description of your duties and the projects you worked on;
- full-time or part-time status (and hours, if part-time).

Ask before you leave or soon after. People move on and HR records get harder
to reach. Log the letter as evidence of type `letter` with `files:` pointing to
the scan.

## Related tools

[claude_immigration_attorney](https://github.com/juntoku9/claude_immigration_attorney)
is a set of Claude Code skills for attorneys and self-petitioners that drafts
petition narratives, expert letters and RFE responses; the o1-letters skill
adapts its expert-letter-drafter (MIT). It focuses on O-1A and
EB-1A criteria. The evidence list and CV from this toolkit are useful inputs
for it.
