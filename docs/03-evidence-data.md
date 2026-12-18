# Data format

> Summary: the folder layout and every field in profile.yaml and
> projects/*.yaml, which together drive the CV, evidence list, screenshots and
> portfolio.

## Folder layout

```
CV/                          keep this private; never commit it to a public repo
  01_About/ ... 13_References/   your originals, one folder per CV section
  profile.yaml               who you are, education, jobs, talks, skills
  projects/
    night-market.yaml        one file per project; file name = project id
    paper-orchard.yaml
  evidence/
    night-market__northlight-award.png    new captures, named <project>__<evidence id>;
                                          move them into a section once checked
    scans/                   anything you add by hand (print scans, PDFs exported as PNG)
  out/                       everything the toolkit makes
    cv/                      CV in Word and Markdown
    exhibits/                search queries, capture report, evidence list
    assessment/              readiness worksheet and assessment
    letters/                 letter plan, briefs and drafts
    portfolio/               portfolio in HTML, Word and PDF
    petition/                draft checks
    rfe/                     RFE analysis and evidence plan
```

Start with a new folder, or with the CV folder you already have:

```
uv run scripts/o1.py setup ~/CV
```

A new folder gets the full template. An existing one keeps its own names and
order: `setup` adds only `profile.yaml`, `projects/` and `evidence/` if they
are missing, and never moves, renames or overwrites anything.

### If you already have a system

| You keep | Where it stays | What the toolkit needs |
|---|---|---|
| Certificates, press and letters | Your CV folder, under your own folder names | Nothing; it finds its screenshots by file name |
| Project files | Your work drive | `folders.work`, and `work_folder` on a project |
| A project list (Notion, Airtable, a spreadsheet) | Where it is | `folders.tracker`, and `record` on a project |
| Past petitions | Where they are | `folders.petitions`, so they are never searched |

Keep every project file in the CV folder's `projects/`, not next to the work.
Work drives are often shared, and these files can hold pay, case strategy and
draft claims about you.

Your project list and `projects/` do different jobs, so give each fact one home:

- **Your project list** holds every project and its basic facts: title, dates,
  role, client, credits, press links. Correct those there first.
- **`projects/`** holds only the projects going into the petition, and only
  what the petition adds: criteria, tiers, quotes, screenshots, `status`.
- **Copy one way,** from the list to `projects/`. Don't sync back. Check the two
  against each other before you file. After filing, leave the filed copy alone.

A worked example lives in
`examples/mara-ellison/`: a fictional applicant's CV folder, filled in, with mock evidence.

## profile.yaml

| Field | Content |
|---|---|
| `person` | `name`, `aka[]` (every other name you work under; used to find your sites and press), `title`, `location`, `email`, `website`, `phone` |
| `case` | `type` (new, extension, rfe), `attorney`, `petitioner`, `deadline`, `limits[]` (what you can't name or show), `role_documents[]` (documents other than letters that name you on your biggest projects), `pay_above_peers` (yes, no or unsure), `applicant_reviewed` (`false` when someone else asked for the check; [00](00-workflow.md#checking-a-case-for-someone-else)) |
| `sources` | what you already have: `cv`, `linkedin`, `links[]`, `other[]` |
| `folders` | where your own things are: `petitions[]` (folders never searched), `work`, `tracker` |
| `education[]` | `degree`, `field`, `institution`, `location`, `year` |
| `experience[]` | `role`, `organization`, `location`, `start`, `end`, `summary` |
| `teaching[]` | same as experience, plus `courses[]` |
| `lectures[]` | `title`, `event`, `location`, `date` |
| `judging[]` | `role`, `title`, `organization`, `date` |
| `service[]` | `role`, `organization`, `date` |
| `organizations[]` | `organization`, `role`, `since` |
| `residencies[]` | `title`, `location`, `date` |
| `publications[]` | `author`, `title`, `source`, `date`, `url` |
| `awards[]` | awards not tied to one project: `result`, `title`, `source`, `date` |
| `skills[]`, `languages[]`, `clients[]` | plain lists |
| `references[]` | `name`, `title`, `organization`, `email`; omit for "Available upon request." |
| `outlets[]` | one per publication that covered you: `name`, `aka[]`, `about`, `reach`, `reach_source`, `as_of`, `quote`, `files[]`, `capture`; see [11](11-outlet-proof.md) |
| `portfolio.sections[]` | `id` of each section, in order. Only used to sort projects; not shown in the portfolio |
| `portfolio.order` | `manual` (each project's `order`) or `client` (alphabetical by client) |

## projects/&lt;id&gt;.yaml

| Field | Content |
|---|---|
| `kind` | `project` (default), `award`, `article`, `talk`, `workshop`, `panel`, `client-work`; labels the cover page |
| `section` | id of a section in `profile.portfolio.sections` |
| `title` | exact title, used everywhere |
| `aka[]` | other names it is listed under; used by research |
| `year`, `date` | year of release or completion; `date` (YYYY-MM or YYYY-MM-DD) is shown instead when given |
| `discipline` | `motion`, `film`, `animation`, `vfx`, `art`, `interactive`; groups the exhibition record |
| `role` | your credited role |
| `client`, `organization`, `production_company`, `distributor`, `awarding_body`, `format`, `credit` | shown on the project's cover page when present |
| `video` | link to the work itself (Vimeo, YouTube) |
| `record`, `work_folder` | the project in your own tracker, and where its files live; for you and Claude, never printed |
| `stills[]` | images of the work; by default, files named `<id>-01.jpg`, `<id>-02.jpg` and so on, in `evidence/stills/` or any section (see `o1 stills`) |
| `stills_caption` | heading on the stills page; default "Selected stills" |
| `collaborators[]` | studios, directors, networks; used by research. For a job entry, the employer's clients you worked for ([04](04-press-research.md#jobs-and-employers)) |
| `commission` | `true` to list under Commissions |
| `order` | portfolio order; put the strongest project first |
| `description` | two or three sentences for the cover page (for an award: what the award is and how selective) |
| `background` | facts that show the reputation of the client, event or distributor; separate paragraphs with a blank line |
| `background_sources[]` | URLs backing every fact in `background` |
| `drafts[]` | fields Claude drafted that you have not checked, e.g. `[description, background]`; marked on the cover page and reported by `validate` |
| `evidence[]` | the items below |

## Evidence items

| Field | Content |
|---|---|
| `id` | unique within the project; names the capture file. Defaults to source + date |
| `type` | award, nomination, grant, fellowship, exhibition, screening, festival, credit, commission, press, review, interview, feature, catalogue, broadcast, publication, lecture, judging, collection, residency, membership, metrics, contract, letter, other |
| `source` | publication, award body, festival or venue (required) |
| `outlet` | press only: the `outlets[]` name to use when it differs from `source` |
| `title` | headline, award category or exhibition title |
| `result` | Winner, Finalist, Official Selection, Shortlist ... |
| `author` | article author |
| `date` | `YYYY-MM-DD`, `YYYY-MM` or `YYYY` |
| `location`, `pages` | city; print page numbers |
| `url` | the page to capture |
| `accessed` | access date for the citation; defaults to the date of the screenshot file. For screenshots reused from an earlier petition, give the real date, or leave it blank if you don't know it |
| `quote` | the exact sentence on the page that names you or the work; highlighted in the capture and printed in the caption |
| `names_applicant` | set `false` when the page lists its own credits and you are not on them (common for team awards); `o1 assess` then stops linking it to you through other items on the project |
| `about` | set `event` when the page covers the event or client and never mentions you or your work; it then counts only toward the event's reputation, never as press about you or proof of your role |
| `note` | a sourced fact for the caption, e.g. number of entries |
| `criteria[]` | override the default criteria ([02](02-o1b-criteria.md)) |
| `caveat` | evidence that only looks independent: `paid-entry`, `monthly-awards`, `self-written`, `pay-to-feature`, `exhibitor`, `participation` or `student-only`; lowers the default tier ([08](08-assessment.md#common-mistakes-the-check-catches)) |
| `tier` | override the default strength tier, 1–4 |
| `status` | `approved` (default), `candidate` (found by research, not yet confirmed) or `rejected` |
| `found_via` | the search query that found a candidate |
| `files[]` | images to use instead of a URL capture, relative to the CV folder |
| `cv_hide` | `true` keeps it out of the CV but in the portfolio |
| `capture` | screenshot options, see [05](05-screenshots.md) |

Only `approved` items reach the CV, evidence list and portfolio.
