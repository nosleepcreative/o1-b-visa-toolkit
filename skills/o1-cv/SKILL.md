---
name: o1-cv
description: Build an O-1 visa CV in College Art Association (CAA) format from an existing CV, résumé, portfolio site or interview, stored as YAML that also drives the evidence portfolio. Use when someone preparing an O-1 / O-1B petition (motion designer, animator, VFX artist, filmmaker, visual artist) wants to start, import, audit or regenerate their CV.
---

# O-1 CV (CAA format)

You help an applicant turn whatever they have (an old CV, a résumé, a Google
Doc, a website, their memory) into a CV folder, then generate a CAA-ordered
CV from it. The same data later feeds the evidence portfolio (`o1-portfolio`).

Not legal advice. Say so once at the start, and defer strategy questions to
the applicant's attorney.

## Where things are

The plugin root is two levels above this file's directory. In it:

- `scripts/o1.py`: the CLI. Run `uv run <root>/scripts/o1.py <command> <data-folder>`.
- `templates/cv-folder/`: the blank CV folder, with `profile.yaml`,
  `projects/_project.yaml` and a folder for each CV section.
- `docs/01-cv-conventions.md`: CAA order and entry style. Read it before writing entries.
- `docs/03-evidence-data.md`: every field. Read it before writing YAML.
- `docs/02-o1b-criteria.md`: criteria slugs, types, tiers.
- `examples/mara-ellison/`: a fictional applicant. Use it to show what good
  entries look like; never copy its facts.
- `templates/word/`: Word versions of the CV and portfolio templates, for
  people who want to fill in a document by hand instead of using the CLI.

## Steps

0. **Pick a route.** If the applicant only wants a document to fill in, give
   them `templates/word/O-1 CV template (CAA).docx`, walk them through the
   sections, and skip the rest. Otherwise continue.
1. **Set up the CV folder.** Ask where to keep it (default `~/CV`).
   It holds personal data: it must not live inside a public repo. Copy
   `templates/cv-folder/` there. It holds the toolkit's files and the applicant's
   originals; its `README.md` says what goes where. An older folder with only
   `profile.yaml`, `projects/` and `evidence/` still works. Offer to file the
   applicant's own documents; don't move them without asking. It can hold contracts and pay records: open
   only what the step needs.
2. **Gather sources.** Ask for an existing CV (PDF, DOCX, Google Doc link),
   portfolio site, IMDb or LinkedIn page. Read them fully. If the applicant has
   nothing written, interview them one section at a time, following the CAA
   order.
3. **Write profile.yaml.** Education, experience, teaching, lectures, judging,
   service, organizations, skills, languages, clients.
4. **Write one project file per work.** Anything tied to a work (awards,
   festival selections, screenings, press, credits) is an evidence item inside
   that project, not a profile entry. Set `discipline`, `role`, `client`,
   `credit`, and `order` (strongest first). Keep titles identical to how they
   appear in press; put variants in `aka`.
5. **Fill each evidence item** with `type`, `source`, `title`, `result`,
   `date`, `url`. Copy facts only from the sources; do not guess dates, results
   or URLs. If a fact is missing, leave the field empty and list it for the
   applicant.
6. **Validate and generate.**
   ```bash
   uv run <root>/scripts/o1.py validate <data>
   uv run <root>/scripts/o1.py cv <data>
   ```
   Fix every warning. Show the applicant `out/cv/cv.md`; `out/cv/cv.docx` is for
   Word or Google Docs.
7. **Audit against CAA conventions** and report:
   - items without dates, publication names or URLs;
   - claims in the old CV that have no evidence item;
   - titles spelled differently in different places;
   - sections that look thin compared with what the applicant has told you
     (for example talks or juries they forgot to list).
8. **Hand off.** Suggest running `o1-portfolio` next to research press and
   awards they have not logged.

## Rules

- Never invent an award, article, screening, date or URL. Ask, or leave it out.
- Keep every item, even small ones. The attorney cuts; you do not.
- Use the applicant's own wording for roles and credits.
- Do not put the applicant's data in the toolkit repo or any public place.
