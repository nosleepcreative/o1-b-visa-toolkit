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
    petition/                fact sheet and draft checks
    rfe/                     RFE analysis and evidence plan
```

Start with:

```
cp -r templates/cv-folder ~/CV
```

A worked example lives in
`examples/mara-ellison/`: a fictional applicant's CV folder, filled in, with mock evidence.

## profile.yaml

| Field | Content |
|---|---|
| `person` | `name`, `title`, `location`, `email`, `website`, `phone` |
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
| `stills[]` | images of the work; by default, files named `<id>-01.jpg`, `<id>-02.jpg` and so on, in `evidence/stills/` or any section (see `o1 stills`) |
| `stills_caption` | heading on the stills page; default "Selected stills" |
| `collaborators[]` | studios, directors, networks; used by research |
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
| `accessed` | access date for the citation; defaults to the capture date |
| `quote` | the exact sentence on the page that names you or the work; highlighted in the capture and printed in the caption |
| `names_applicant` | set `false` when the page lists its own credits and you are not on them (common for team awards); `o1 assess` then stops linking it to you through other items on the project |
| `note` | a sourced fact for the caption, e.g. number of entries |
| `criteria[]` | override the default criteria ([02](02-o1b-criteria.md)) |
| `tier` | override the default strength tier, 1–4 |
| `status` | `approved` (default), `candidate` (found by research, not yet confirmed) or `rejected` |
| `found_via` | the search query that found a candidate |
| `files[]` | images to use instead of a URL capture, relative to the CV folder |
| `cv_hide` | `true` keeps it out of the CV but in the portfolio |
| `capture` | screenshot options, see [05](05-screenshots.md) |

Only `approved` items reach the CV, evidence list and portfolio.
