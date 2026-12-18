# Finding press and awards you have not logged

> Summary: a repeatable search routine for finding coverage of each project,
> how to judge what you find, and how candidates are recorded for review.

Most applicants have more coverage than they know about: blog round-ups,
festival programs, design annuals, client case studies, podcasts. Finding it
is the slowest part of the portfolio. Do it per project, systematically.

## Generate the queries

```bash
uv run scripts/o1.py research ~/CV
```

This writes `out/exhibits/research-queries.md` with queries for each project: exact
title plus client, award words (winner, finalist, shortlist), festival words
(official selection, screening), your name plus the title, `site:` searches on
discipline-specific outlets, and collaborator names.

## Run them

With Claude, the `o1-portfolio` skill runs the queries with web search,
opens the promising results and records them. By hand, run each query in a
search engine and open the first two pages of results.

Also search places search engines index poorly:

- Festival programs and catalogs (often PDFs on the festival site)
- Design annuals and their digital editions (Issuu, publisher sites)
- Your clients' and studio's own case studies, press releases and LinkedIn posts
- Podcasts and YouTube talks that mention the work (cite the timestamp)
- Non-English press (it counts; it must be translated for filing)

## Judge what you find

- Does the page **name you or the work**? If it names only the studio, it may
  still help, but you will need a letter that ties you to it.
- Who published it? Independent outlets (tier 1) beat client pages (tier 3).
- How widely is the outlet read? Record its circulation, readership or traffic
  once under `outlets` in `profile.yaml` ([11](11-outlet-proof.md)). For an
  award or festival, put the number of entries or countries in `note`.
- Is it dated? Undated pages are weaker; look for an archive date.
- Is it really independent? Paid-entry and monthly awards festivals, invited
  Q&A series you answered yourself, and paid features look like recognition
  but carry little weight. Log them with a `caveat`
  ([08](08-assessment.md#common-mistakes-the-check-catches)) so the
  assessment doesn't count them as tier 1.

## Record candidates

Add each find to the project file with `status: candidate`:

```yaml
  - id: fps-podcast-41
    type: interview
    source: Frames Per Second Podcast
    title: "Episode 41: Student films to watch"
    date: 2024-07
    url: https://...
    quote: "Paper Orchard is the one I keep thinking about"
    status: candidate
    found_via: '"Paper Orchard" festival OR "official selection"'
```

Then review the candidates and change each to `approved` or `rejected`.
Rejected items stay in the file, so the next research pass does not re-add them.

Never record something you have not seen on the page. If a search snippet
suggests coverage but the page does not load, leave it out or note that it
needs checking.
