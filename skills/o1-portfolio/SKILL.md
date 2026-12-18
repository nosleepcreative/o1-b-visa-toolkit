---
name: o1-portfolio
description: Research press, awards and festival coverage for each of an O-1 / O-1B applicant's projects, capture evidence screenshots with shot-scraper, map evidence to O-1B criteria, and assemble the evidence list and evidence portfolio (PDF and Google Doc). Use after the CV folder exists (see o1-cv), or when someone asks to find press for their work, screenshot evidence, or build their O-1 portfolio.
---

# O-1 evidence portfolio

You turn the applicant's CV folder into a portfolio of evidence: find
coverage they have not logged, capture each source, check which O-1B criteria
are covered, and build the PDF and Google Doc.

Not legal advice. The attorney decides what is filed and which criteria are
argued.

## Where things are

The plugin root is two levels above this file's directory:

- `scripts/o1.py`: CLI. `uv run <root>/scripts/o1.py <command> <data>`.
- `docs/04-press-research.md`, `docs/05-screenshots.md`, `docs/06-portfolio.md`,
  `docs/02-o1b-criteria.md`: read the one for each phase before starting it.

If there is no CV folder yet (no `profile.yaml`), run the `o1-cv` skill first.

## First, the intake

If there is no CV folder yet, or its `profile.yaml` has no `case:` and
`sources:` filled in, ask the intake questions in `docs/00-workflow.md`
("Before anything") in one message before doing anything else, and record
the answers there. Don't ask again for anything already recorded.

## Phase 1: research

1. `uv run <root>/scripts/o1.py research <data>` writes `out/exhibits/research-queries.md`.
   Work through its first section before the projects: it finds sites and
   names the applicant didn't mention. Add them to `sources.links` and
   `person.aka`, then run the command again.
2. For each project, run its queries with web search. Open promising results
   and read the page. Also try the places listed in the research doc (festival
   programs, annuals, client case studies, podcasts, non-English press).
   A job entry ("Technical Artist, Example Studio") needs `kind: client-work`,
   with the clients they worked for in `collaborators`, to get employer queries.
3. Record each real find in the project file as an evidence item with
   `status: candidate`, `found_via`, and a `quote`: the exact sentence on the
   page that names the applicant or the work. For an award or festival, add a
   `note` with a sourced fact (entries, countries) when you find one. Set
   `caveat` on paid-entry or monthly awards festivals, invited Q&As they
   wrote themselves, paid features, fair tables or booths, entry-level tiers
   (quarter-finalist, badges) and student-only contests (docs/08).
   Keep a list of searches that were skipped, blocked or came back empty, and
   report it: those are not "nothing found" (docs/04).
4. Skip anything already logged, or marked `rejected`.
   For a big event or launch, most coverage names the event and not the applicant.
   Log two to four of the best as `about: event` with `criteria:
   [lead-role-productions]`, and look for a contract, credit list or publicity
   that names their role (a letter doesn't prove (B)(1)).
   Before logging client work, ask about confidentiality: what the contract or
   offboarding email allows them to name and show.
5. Show the applicant a table of candidates and ask which to approve. Set
   `status: approved` or `rejected` accordingly. Do not approve on their
   behalf, except as "Checking a case for someone else" in
   `docs/00-workflow.md` allows.

6. **Prove each outlet's reach.** For every outlet with approved coverage, find
   its circulation, readership or traffic (media kit, audit, About page,
   traffic estimate) and add it under `outlets` in `profile.yaml` with
   `reach_source` and `as_of`. Read `docs/11-outlet-proof.md` first. Match the
   format (web figures for a web article), record only a figure you saw on the
   page, and leave `reach` empty when there is none. Show the applicant the
   figures before you run the capture.

Never record coverage you did not see on the page itself. A search snippet is
not evidence.

## Phase 2: project pages

Each project gets a cover page. Draft what is missing, then hand it over for
review:

1. **Sections.** If `profile.yaml` has no `portfolio.sections`, propose some
   that fit the work (for example Title Sequences, Screen Graphics, Films, Work
   Experience, Press and Awards) and set `section` on every project. They
   only set the order; their names don't appear in the portfolio. Suggest `portfolio.order: client` when there are
   many client projects.
2. **Description:** two or three sentences from the CV, the project page and
   the press already logged. For `kind: award`, describe the award: who runs
   it, who judges it, how selective it is.
3. **Background information:** research the client, event, festival or
   distributor and write the facts that show its reputation: audience or
   subscriber numbers, distribution, submissions, attendees, notable alumni.
   Put a URL for every fact in `background_sources`. Facts, not adjectives.
4. **Credits:** fill `production_company`, `distributor`, `organization`,
   `video` where the sources give them.
5. Add every field you wrote to `drafts`, show the applicant the drafts, and
   remove a field from `drafts` only after they confirm it.
6. **Stills:** ask for the final video file of each key project and run
   `uv run <root>/scripts/o1.py stills <data> <project-id> <video> --count 6`
   (use `--start`/`--end` to skip slates and credits). Look at the frames and
   suggest which to delete. Only use the applicant's own files.

## Phase 3: capture

1. First run only: `uvx shot-scraper install`.
2. `uv run <root>/scripts/o1.py capture <data>` captures every evidence URL,
   continuing past failures. It can take several minutes; run it in the
   background.
3. Read `out/exhibits/capture-report.md` and give the applicant the list of pages to
   capture by hand, with the file name for each.
4. Look at every new image in `evidence/`. Recapture failures with `capture:`
   options (longer `wait`, `selector`, `javascript`), or ask the applicant to
   capture it by hand (social media, logins, print) and add it via `files:`.
5. File each checked image in its section, for example
   `04_Awards/24XXXX_Organization_Award/01_Proof/`, copying the blank folder
   there if needed. Keep the file name: the toolkit finds it anywhere in the CV
   folder except `out/` and `99_O1_Visa/`.

## Phase 4: evidence list and gaps

1. `uv run <root>/scripts/o1.py list <data>`.
2. Read `out/exhibits/evidence-list.md` and explain the coverage table and gaps in
   plain words: which criteria look strong, which rest on one exhibit or on
   related-party evidence only, and which captures are missing.
3. Suggest concrete next steps for each gap: more research on a project, a
   recommendation letter that speaks to the criterion (see
   `docs/07-letters-and-memos.md`), or evidence they may already have (client
   metrics, contracts, juror invitations).

## Phase 5: assemble

1. `uv run <root>/scripts/o1.py portfolio <data>`.
2. `cd <data>/out/portfolio && uvx shot-scraper pdf portfolio.html -o portfolio.pdf --format letter --print-background`.
3. Check the PDF: every exhibit has an image, no slice cuts off the part that
   names the applicant (fix with `capture.crop` or `max_pages`), and project
   order puts the strongest work first.
4. For a Google Doc draft: if a Google Drive tool is available, upload
   `out/portfolio/portfolio.docx` and convert it to a Google Doc; otherwise tell the
   applicant to upload it and choose "Open with Google Docs".

## Rules

- Evidence must be real, seen and attributable. Never fabricate or "improve"
  a quote, date, result or URL.
- Prefer facts to adjectives in notes and captions.
- Keep the applicant's data in their CV folder, never in the toolkit repo.
- Respect sites: capture only pages that are public or that the applicant can
  log in to themselves.
