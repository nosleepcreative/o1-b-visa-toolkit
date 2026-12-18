# Finding press and awards you have not logged

> Summary: a repeatable search routine for finding coverage of each project,
> how to judge what you find, and how candidates are recorded for review.

Most applicants have more coverage than they know about: blog round-ups,
festival programs, design annuals, client case studies, podcasts. Finding it
is the slowest part of the portfolio. Do it per project, systematically.

## Find every site first

Many people have more than one portfolio, and the professional work may be on
the one they forgot to mention. Missing it can turn a fair case into "not
ready". `o1 research` starts its file with a section for this:

- searches on every name in `person.aka`, not just the legal name;
- domains built from those names, to open and check;
- `site:` searches and the sitemap of each known site, for pages its menu
  doesn't link to;
- the links on each profile: Instagram bio, LinkedIn contact info, Vimeo.

Add what you find to `sources.links`, then generate the queries again.

**Check it's the same person.** Names are shared. Count a page as yours only
when two facts match, such as school, employer, project, or a link from a
profile you already trust.

## Generate the queries

```bash
uv run scripts/o1.py research ~/CV
```

This writes `out/exhibits/research-queries.md` with queries for each project: exact
title plus client, award words (winner, finalist, shortlist), festival words
(official selection, screening), your name plus the title, `site:` searches on
discipline-specific outlets, and collaborator names.

### Jobs and employers

Some entries are a job, not a work: "Technical Artist, Example Studio". Nobody
publishes that title, so searching for it finds nothing. When an entry has
`kind: client-work` and its title contains the `client` or your `role`, the
queries search the employer instead: your name plus the employer, the employer
plus each name in `collaborators`, your name plus each of those names, and the
employer's awards and press (its reputation matters for (B)(3)).

- List the employer's clients and productions you worked on in `collaborators`.
- Put the published names of the works in `aka`; each gets the usual title queries.
- Once you know a production's real title, give it its own project file.
- A title with the work's name in quotes (`Example Studio "Undertow" Film`)
  counts as a work and is searched by title.

Studios often credit the client and not the staff. When nothing public names
you on an employer's project:

- Log your own site or LinkedIn as a `credit` with `tier: 4`. It records the
  claim; it doesn't prove it.
- Log press about the production as `about: event`. It shows the project's
  reputation, not your part in it.
- For (B)(3), plan a letter from the employer that names each project, your
  role and why it mattered.
- For (B)(1), ask for a contract, credit list, call sheet or publicity that
  names you in the role. A letter doesn't count for this one.
- Until those come in, the assessment says **Hold**, not Drop: the work is
  real and the proof is obtainable.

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

When a page or search doesn't work:

- **The page won't load as plain text** (Instagram, sites built in
  JavaScript): open it in a real browser.
- **It needs a sign-in** (LinkedIn): ask for a PDF export or a paste.
- **The search tool declines a person's name, or returns nothing at all:**
  search by project, client, employer or artist name instead, and give the
  applicant the name searches to run themselves.
- **Keep a list of searches that were skipped, blocked or empty.** "No press
  found" is only true if the searches ran. Otherwise write "not fully
  searched", and don't drop a criterion because of it.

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
