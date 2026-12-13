# Assembling the evidence portfolio

> Summary: how the portfolio PDF and Google Doc are built from the data,
> the page conventions they follow, and the evidence list and gap report.

## What attorneys typically ask for

Requirements vary by firm; follow yours. Common ones:

- A single PDF, often 50 pages or more, organized **by project**.
- One or two items per page, so each piece of evidence is legible.
- A cover page between projects describing the work and your role.
- Every claim in the CV backed by something in the portfolio.
- Non-English material accompanied by an English translation.

## Build

```bash
uv run scripts/o1.py list ~/CV
uv run scripts/o1.py portfolio ~/CV
cd ~/CV/out/portfolio && uvx shot-scraper pdf portfolio.html -o portfolio.pdf --format letter --print-background
```

Outputs in `out/`:

| File | Use |
|---|---|
| `exhibits/evidence-list.md` / `.csv` | your evidence with type, tier, criteria and capture status; criteria coverage; gaps |
| `portfolio/portfolio.html` → `portfolio.pdf` | title page, a cover page and stills page per project, one exhibit per page |
| `portfolio/portfolio.docx` | the same content for editing; upload to Google Drive and open as a Google Doc to share with your attorney |

## Page layout

- US Letter, 0.6 in margins.
- **Order:** projects are grouped by section if `profile.portfolio.sections` is
  set, then sorted by `order` (or alphabetically by client with
  `portfolio.order: client`). Sections only set the order; their names
  don't appear in the portfolio.
- **A cover page per project**: role, date, client, production company,
  distributor, format, credit, video link, then Description, Background
  information (with its sources) and the list of exhibits. Fields still in
  `drafts` are marked "Draft, needs review".
- **A stills page** with up to six images of the work, two per row, and the
  video link.
- **One exhibit per page**, headed by the project name and type and a full
  Chicago citation with the access date, then the quote and note.
- Full-page captures are cut into page-sized slices; `max_pages` (default 3)
  limits how many pages one capture can take. Use `crop` to start at the part
  that names you.
- Missing captures show a red placeholder, so gaps cannot slip through.
- **An outline beside the web page** (`portfolio.html`): your projects and
  the exhibits of the project you are in. Click to jump, press O to hide it.
  Exhibits with no capture say "missing". It does not appear in the PDF.

## Project pages: what Claude drafts

The cover page carries the argument for why a project matters. With the
`o1-portfolio` skill, Claude drafts:

- **Description:** from your CV entry, the project's own page and press.
- **Background information:** research on the client, event or distributor:
  audience or subscriber numbers, distribution, number of submissions,
  notable attendees. This is what the "distinguished reputation" criteria
  look for. Every fact needs a URL in `background_sources`.
- **Award descriptions:** what the award is, who judges it, how many entries.

Each drafted field is listed in `drafts` until you check it. `validate` keeps
warning until the list is empty.

## Stills from the work

```bash
uv run scripts/o1.py stills ~/CV night-market ~/Videos/night-market-final.mov --count 6 --start 3 --end 120
```

This pulls evenly spaced frames from your own video file into
`evidence/stills/`. Delete weak frames and rename to reorder; the portfolio
picks them up automatically. Or list hand-picked images in `stills:`.

## Prefer a plain Word document?

`templates/word/O-1 portfolio template.docx` has the same structure with
placeholders: title page, project cover page, stills
page and an exhibit page. Fill it in by hand if you are not using the CLI.

## No exhibit numbers

The portfolio has no exhibit numbers and no index page. Your attorney decides
the final order and labels the exhibits, so numbers added here would soon be
wrong. Instead, each page carries the project name, the source and a full
citation, so it still makes sense if it is moved. Reports and letter briefs
refer to evidence by name for the same reason.

## Read the gap report

`evidence-list.md` ends with gaps, for example:

- fewer than three (B) criteria with evidence;
- a criterion backed by a single exhibit;
- a criterion with no independent (tier 1) evidence;
- exhibits with no capture;
- research candidates still waiting for review.

Bring this report to your attorney. Gaps are often filled by a recommendation
letter that speaks to the criterion, or by evidence you already have but did
not think to log.
