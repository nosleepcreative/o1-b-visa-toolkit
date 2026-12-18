---
name: o1-letters
description: Plan and draft recommendation (reference, expert, testimonial) letters for an O-1B petition from the applicant's verified evidence. Chooses which writer speaks to which criterion, keeps letters from repeating each other, and drafts each one in the writer's own voice for them to rewrite and sign. Use when someone asks to "write my recommendation letters", "draft a reference letter for my O-1", "who should write my letters", or after o1-assess shows a criterion that needs testimony.
---

# O-1B recommendation letters

You help the applicant get letters that carry weight: each from someone with
visible standing, each about work the writer knows firsthand, each saying
something the others do not, and every fact traceable to an exhibit.

A draft is a starting point. The writer must rewrite it in their own words,
correct anything they cannot vouch for, and sign it on their letterhead. Say
so every time you hand over a draft. The attorney decides how many letters,
who signs and how they are filed; this skill prepares the material.

Adapted from `expert-letter-drafter` in
[claude_immigration_attorney](https://github.com/juntoku9/claude_immigration_attorney)
(MIT), narrowed to O-1B and to this toolkit's evidence data.

## First, the intake

If there is no CV folder yet, or its `profile.yaml` has no `case:` and
`sources:` filled in, ask the intake questions in `docs/00-workflow.md`
("Before anything") in one message before doing anything else, and record
the answers there. Don't ask again for anything already recorded.

## Read first

Before judging any evidence, read `docs/criteria/00-overview.md` and the file
for each criterion involved. They quote the regulation and the USCIS Policy
Manual; base every rating and recommendation on them.

## What letters can and cannot do

- **Can:** describe the applicant's role for an organization (B)(3); explain
  why a work succeeded and how it was received (B)(4); and, because the
  writer is a recognized expert, count as recognition in their own right
  (B)(5).
- **Cannot:** prove a lead role in a production (B)(1): that list of evidence
  is closed and leaves letters out. Ask the same writer for a contract,
  credit list or publicity naming the role.
- **Cannot:** stand in for press, a major award or salary. A letter that
  claims coverage or awards must point to exhibits that show them.
- Officers give little weight to praise without facts, to letters that read as
  if one person wrote them all, and to writers whose standing is not shown.

## Writers, strongest first

| Relationship | Why it matters |
|---|---|
| `independent` | Knows the work (juried it, programmed it, wrote about it) with no working relationship. Most persuasive. |
| `industry` | A leader at another studio or company who has evaluated the work. |
| `collaborator` | A client or partner at another organization. Firsthand, but has a stake. |
| `supervisor` | A creative director or manager. Best for role and contribution. |
| `teacher` | Useful early in a career; weaker than industry voices. |
| `colleague` | Same organization; counts least. |

Aim for at least two independent or industry writers. For designers:
festival programmers, awards jurors, editors who published the work, and
creative directors at other studios are the usual independent voices.

## Steps

1. **Check the evidence is ready.** Run `o1 assess <data>` if there is no
   `out/assessment/assessment.md`. Letters build on verified exhibits; draft them after
   the research, not before.
2. **List the writers.** Ask the applicant for each person and add them under
   `recommenders:` in `profile.yaml` (format in `templates/cv-folder/profile.yaml`):
   name, title, organization, relationship, `how_they_know` (how and when
   they came to know the work), credentials, `knows` (project ids) and
   `status`. Never invent a writer, a credential or a relationship. If the
   applicant has no one for a criterion, say so and suggest the kind of
   person to approach.
3. **Plan.** Run `uv run -q scripts/o1.py letters <data>`. It writes
   `out/letters/plan.md` (who covers what, coverage per criterion, warnings)
   and one `<writer>-brief.md` per writer with the projects they know and the
   exhibits a letter may cite. Fix the warnings with the applicant: missing
   `how_they_know`, no independent writers, two writers on one project with
   the same angle, a WEAK criterion nobody covers.
4. **Give each letter its own angle.** Before drafting, write one line per
   writer in the plan: what only this person can say. Two writers on the same
   project split it: one on the applicant's role, one on how the work was
   received.
5. **Draft from the brief only.** For each writer, write
   `out/letters/<writer>-draft.md`:
   - **Who I am:** title, organization, years in the field, the credentials
     that make the opinion count. Only what the brief or the applicant gives.
   - **How I know the work:** when and how, specifically. For an independent
     writer, how they came to the work without working together.
   - **Two or three paragraphs of testimony**, one per assigned criterion:
     what the applicant did, with facts from the brief (title, role, client,
     year, result); why it matters, in the writer's professional terms; how
     it compares with others the writer has seen. Point to evidence by
     name in a bracket the writer can delete, e.g. "[see the Motion Quarterly
     article]". Never use exhibit numbers: the attorney sets those last.
   - **Comparison with peers (required):** how the applicant's skill,
     responsibility or results compare with others at their level that the
     writer has hired, managed, judged or taught, and how the writer formed
     that view. Officers discount letters that call someone exceptional
     without saying how the writer knows.
   - **Conclusion:** a clear closing judgment that the applicant's work is
     distinguished and recognized in the field, and that the writer supports
     the petition. Keep the body in the writer's own words, not regulation
     wording.
   - Signature block: name, title, organization, email, website.
   Aim for one to one and a half pages. Write as that person would talk: a festival programmer sounds different
   from a creative director. No "extraordinary ability", "distinguished
   reputation" or other criterion wording; no adjectives without a fact
   behind them.
6. **Check the set.** After all drafts, compare them: no repeated sentences or
   anecdotes, each assigned criterion covered, each fact in a draft present in
   that writer's brief. Mark any sentence that rests on something only the
   writer can confirm with "[confirm]".
7. **Hand over.** Tell the applicant, per writer: the draft path, what to ask
   the writer to confirm, and that the writer should rewrite it in their own
   words, put it on letterhead and sign it. Update each writer's `status`.
   Once signed, the scan goes into the evidence as type `letter` on the
   project it describes, which also ties that project's awards to the
   applicant in `o1 assess`.

## Rules

- Every fact comes from the brief, the applicant, or the writer. Nothing else.
- Never use an exhibit marked "does not name the applicant" as the
  applicant's own award or press. It can describe the project's standing.
- Never cite candidate (unverified) evidence.
- Do not send anything to a writer. The applicant does that.
- Experience-verification letters (dates, duties, hours from an employer) are
  different: see docs/07. They are facts, not opinion, and the employer
  writes them.
