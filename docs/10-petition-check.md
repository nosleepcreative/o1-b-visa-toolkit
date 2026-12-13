# Checking your petition before it is filed

> Summary: why to check the attorney's draft yourself, the errors that slip
> into petitions, and how `o1 facts`, `o1 verify` and the o1-verify skill
> check a draft against your own records.

Your petitioner signs the petition form, but the package is about you, and a
false statement in it can hurt your case. Attorneys
and their writing teams draft from intake forms, CVs, portfolios and
templates, often under deadline, and mistakes get through. A wrong fact can
draw an RFE, and a false claim about your work can be treated as
misrepresentation. Read every draft before you approve it, and ask for
corrections in writing.

## Errors to look for

- **Clients or projects you never worked on**, often carried over from
  another applicant's template.
- **Wrong or inflated titles**: "Creative Director" for "Senior Motion
  Designer"; "director" for "title designer".
- **Your role misdescribed**: "directed the film" when you made its titles;
  "led the campaign" when you were one of a team.
- **Awards upgraded**: finalist written as winner; a team or project award
  presented as yours.
- **Wrong dates**: the year of a project, a job or an award.
- **Wrong or dead links**, or links to a page about someone else.
- **Numbers with no source**: views, ratings, revenue, circulation.
- **Inconsistencies** between the brief, deal memos, itinerary, letters and
  forms: name spelling, titles, dates.
- **Exhibit references** pointing at the wrong document.

## Prevent them: give your attorney a fact sheet

```bash
uv run scripts/o1.py facts ~/CV
```

`out/petition/facts.md` lists your exact name, the titles you held and when, every
project with your role, year and client, your recognition exactly as titled
(and whether each item names you), and a "Do not claim" list: unverified
items and awards that recognize a project but not you. Add anything people
often get wrong about you under `not_mine:` in `profile.yaml` (for example,
a film you are often credited with but did not work on). Send the sheet
before drafting starts, and ask that the petition match it.

## Check the draft

```bash
uv run scripts/o1.py verify ~/CV path/to/draft.docx
```

It reads .docx (including link targets hidden behind text), .pdf, .md and
.txt, and writes `out/petition/verify-report.md`:

- links that are not in your records, or that do not load;
- years next to a project that differ from your records;
- job titles and quoted titles your records do not have;
- misspellings of your name;
- every sentence that mentions each of your projects, beside your record of
  that project, so you can compare roles and clients at a glance;
- your projects the draft leaves out;
- names (clients, studios, productions) the draft uses that your records do
  not, to review one by one.

Add `--offline` to skip loading the links. Then ask Claude to run the
o1-verify skill. It reads the draft sentence by sentence against your
records, rates each problem, writes the corrections with the exact wording
to change, and drafts a polite note for you to send your attorney. Run it
again on the corrected draft.

To see it work, run it on the fictional example's test draft, which has
planted errors:

```bash
uv run scripts/o1.py verify examples/mara-ellison examples/mara-ellison/99_O1_Visa/petition-draft-with-errors.md --offline
```

## Related tools

The o1-verify skill adapts `petition-audit` from
[claude_immigration_attorney](https://github.com/juntoku9/claude_immigration_attorney)
(MIT), which attorneys can run on their own drafts.
