# Proving how widely an outlet is read

> Summary: for published recognition (B)(2), an article needs proof that its
> outlet matters. Where to find reach figures, how to record them once per
> outlet, and how the toolkit captures and checks them.

The regulation asks for coverage in "major newspapers, trade journals,
magazines, or other publications". The USCIS Policy Manual says officers
weigh the content and "the level of recognition enjoyed by the publication",
for example "high relative circulation, readership, or viewership figures"
([(B)(2)](criteria/b2-published-recognition.md)). An officer may never have
heard of a motion design site that everyone in your field reads, so show it.

## What to collect

For each outlet, one entry:

- **What it is:** one factual sentence. Trade journal or general press, year
  founded, who publishes it.
- **Reach:** one figure with its unit: copies per issue, monthly visits,
  subscribers, viewers.
- **Source:** the page or document the figure comes from.
- **Date:** when you checked it.

Match the format. Use web traffic for an online article and circulation for a
print one; a magazine's print run does not show who saw a web-only post.

"Relative" matters. 80,000 readers is small for a newspaper and large for a
trade title. If you can, add how it compares with others in the field, and ask
a letter writer to say why professionals read it.

## Where to look, strongest first

| Source | Good for | Watch out for |
|---|---|---|
| Circulation audits (AAM, BPA Worldwide) | print magazines and newspapers | many small titles are not audited |
| The outlet's media kit or "Advertise" page | trade magazines, design sites | the outlet's own claim; note the year |
| The outlet's About page | history, publisher, editorial standards | often has no figure |
| Traffic estimates (Similarweb, Semrush) | online-only outlets | estimates; record the month and tool |
| Independent coverage or awards for the outlet | standing in the field | supports reach, does not replace it |
| An email from the editor | outlets that publish no figures | save it as a PDF or image |

Follower counts are weak alone: they show an audience for the account, not for
the article. Wikipedia can lead you to a source, but cite the source.

If no figure exists, do not estimate one. Leave `reach` empty and use a letter
to explain the outlet's standing.

## Record it

Once per outlet, in `profile.yaml`. Every press item with the same `source`
uses it:

```yaml
outlets:
  - name: Example Design Magazine      # same as `source` on the press item
    aka: [EDM]                         # other spellings used in `source`
    about: Monthly design trade magazine, founded 1998
    reach: 85,000 print copies per issue
    reach_source: https://example.com/media-kit
    as_of: 2026-01-15
    quote: "85,000 copies"             # optional; highlighted in the capture
```

For a PDF media kit, save the page with the figure as an image in
`evidence/scans/` and list it under `files:`. If one outlet has both a magazine
and a website, make two entries and point each press item at the right one
with `outlet: <name>`.

## What the toolkit does with it

- `o1 research` adds search queries for outlets that still need proof.
- `o1 capture` saves each `reach_source` page as `evidence/outlet__<name>.png`.
- `o1 list` lists every outlet with its reach and what is missing.
- `o1 assess` flags press items with no proof, and does not rate (B)(2) STRONG
  until two outlets have it.
- `o1 portfolio` prints the reach in each press caption and puts the captured
  page after the first exhibit from that outlet.
- `o1 facts` lists outlets and figures for your attorney.

This applies to press, reviews, interviews, features, catalogues and
broadcasts. For awards and festivals, put the equivalent facts (number of
entries, countries, jurors) in the item's `note`.
