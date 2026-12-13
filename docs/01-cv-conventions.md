# CV conventions (CAA visual artist CV)

> Summary: why to use the College Art Association's CV standard (a recognized
> format, and one master CV you keep for your whole career), how to structure
> an O-1 CV with CAA's recommended categories, how each entry should read, and how this toolkit maps
> your data onto those sections.

The College Art Association (CAA) publishes standards for the visual artist CV.
Read the current version at [collegeart.org](https://www.collegeart.org/standards-and-guidelines/guidelines).
This page summarizes how the toolkit applies them; it does not replace them.

## Why follow the CAA conventions

**It is a recognized standard.** CAA is a long-established US professional
association for artists, art historians, designers and educators. Its CV
guidelines are widely used by universities, galleries, grant panels and
residencies, so readers know the format. An
attorney or USCIS officer reading a CAA-format CV finds each kind of
achievement in a predictable place: awards in one section, press in the
bibliography, screenings in the exhibition record. A home-made layout makes
the reader hunt, and buries achievements in job descriptions.

**You will keep this CV for your whole career.** The O-1 is rarely the last
time you need it. The same record feeds visa renewals, a later green card
(EB-1), job applications, teaching and academic positions, grants, festival
submissions and speaker bios. Each of those wants a different cut, but all of
them draw from the same history.

So keep one complete master CV in a standard structure and keep adding to it
as things happen. For each use, filter it down: a one-page résumé for a
studio job, selected exhibitions for a gallery, everything for the attorney.
Filtering a complete record takes minutes. Rebuilding a forgotten one from
old emails and dead links takes weeks.

This toolkit is built around that idea. Your CV folder is the master
record; the CV, evidence list and portfolio are views generated from it.

Keep the proof in the same order. The
[CV folder](../templates/cv-folder/) has a place for each section, so
the certificate behind a line in your CV is easy to find years later.

## CV, not résumé

A résumé is short and tailored. A CV is the complete record of your
professional activity. For an O-1 the CV is the attorney's map of your case, so
completeness wins over brevity: list every award, screening, article and talk.
The attorney will cut.

## Section order

The toolkit prints sections in CAA's recommended order and skips any that are
empty.

| # | Section | Filled from |
|---|---|---|
| 1 | Name and contact | `profile.person` |
| 2 | Education | `profile.education` |
| 3 | Professional experience (related work, teaching) | `profile.experience`, `profile.teaching` |
| 4 | Awards, grants and fellowships | evidence of type `award`, `nomination`, `grant`, `fellowship`; `profile.awards` |
| 5 | Exhibition record, grouped by discipline | evidence of type `exhibition`, `screening`, `festival`, `credit` |
| 6 | Commissions | projects with `commission: true`; evidence of type `commission` |
| 7 | Bibliography (reviews, articles, catalogues, interviews) | evidence of type `press`, `review`, `interview`, `feature`, `catalogue`, `broadcast` |
| 8 | Publications as author | `profile.publications`; evidence of type `publication` |
| 9 | Lectures, presentations, workshops | `profile.lectures`; evidence of type `lecture` |
| 10 | Collections | evidence of type `collection` |
| 11 | Other: residencies, exhibitions juried, service, organizations, technical abilities, languages | several `profile` lists; evidence of type `judging`, `residency` |
| 12 | Client list (in place of gallery affiliation) | `profile.clients` |
| 13 | References | `profile.references`, else "Available upon request." |

## Numbered headings

CAA does not require numbered headings, but many academic CVs use them
(1. Education, 4.1 Exhibition Record: Motion Graphics). Numbers make a long CV
easy to cite: a recommender or attorney can write "see CV section 4.1". The
toolkit numbers them by default. To turn them off:

```yaml
cv:
  numbered: false
```

The numbers are added at build time, so they stay correct when you add, drop
or reorder sections.

## Exhibition record: grouped by work

Film and motion CVs usually list each work once, with its details, and put
every screening, festival or exhibition of that work underneath:

```
Paper Orchard
2022, Animated short, HD, 5 minutes, Logo Designer, Example Animation Studio
    Official Selection, Example Animation Festival 2023, Annecy, France, June 2023.
```

This is the default. The details line comes from the project's `year`,
`format`, `role` and `client` (or `organization`). For one line per event
instead, with the work repeated on each, set `cv: {exhibitions: by-event}`.

## How entries read

- **Reverse chronological** within each section. Year first, in its own column.
- **Titles of works in italics**: *Night Market*.
- **Exhibitions and screenings:** work, selection, "exhibition title", venue or
  festival, city. Example: *Paper Orchard*, Official Selection, Example
  Animation Festival, Annecy, France.
- **Awards:** result, category, awarding body, work. Example: Winner, Best Main
  Title Sequence, Northlight Motion Awards, *Night Market*.
- **Bibliography:** Chicago style, which CAA recommends. Author. "Article
  title." *Publication*, date, pages. URL.
- **Group by discipline** when you work across fields. Motion designers often
  split the exhibition record into title sequences, general motion graphics,
  and film/animation. Set `discipline` on each project to do this.

## Motion, film and VFX applicants

CAA was written for gallery artists. For screen-based work, these adaptations
are common and attorneys accept them:

- Treat festival selections, screenings and broadcasts as the exhibition record.
- Treat screen credits as exhibition entries under the production's discipline,
  and keep the exact on-screen credit in the project's `credit` field.
- Use a client list instead of gallery affiliations.
- List your technical abilities (software, pipelines). They support the
  "critical role" argument.

## Prefer a plain Word document?

`templates/word/O-1 CV template (CAA).docx` has every section in CAA order
with placeholder entries and short notes. Fill it in by hand if you do not
want to use the YAML files and CLI. You lose the automatic link to the
portfolio, but the format is the same.

## Common mistakes

- Leaving out student awards and early festival selections. List them; the
  attorney decides relevance.
- Listing press without dates or publication names. Every bibliography entry
  needs both, and a URL if one exists.
- Inconsistent titles. The same work must have the same title everywhere: CV,
  portfolio, letters. Put alternative titles in `aka` instead.
- Claims with no evidence. If the CV says "featured in X", the portfolio must
  show it. `o1 validate` warns when an approved item has neither a URL nor a file.
