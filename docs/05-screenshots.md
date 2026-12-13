# Capturing evidence screenshots

> Summary: batch full-page captures with shot-scraper, cleaning overlays,
> highlighting the quote that names you, per-item capture options, and manual
> fallbacks for pages that resist automation.

## Why automate

Clicking through FireShot or GoFullPage for 60 pages takes a day, and you
redo it whenever a page changes. A batch file captures everything in one
command, names files consistently, and can be re-run before filing.

## Setup (once)

[shot-scraper](https://shot-scraper.datasette.io/) is a command-line wrapper
around Playwright. With [uv](https://docs.astral.sh/uv/) there is nothing to
install permanently:

```bash
uvx shot-scraper install
```

## Capture

```bash
uv run scripts/o1.py capture ~/CV
```

- Files land in `evidence/<project>__<evidence id>.png`. Once checked, move each
  one into its section of your CV folder, such as `04_Awards/.../01_Proof`. Keep
  the file name: the toolkit uses it to find the screenshot wherever you file it,
  except in `out/` and `99_O1_Visa/`.
- Pages already captured are skipped; add `--force` to recapture.
- Each page is captured on its own, so a site that blocks or times out does
  not stop the rest. Failures are listed in `out/exhibits/capture-report.md`, with the
  file name to save a manual capture under.
- Prefer one batch run? `uv run scripts/o1.py shots ~/CV` writes
  `out/exhibits/shots.yml` for `uvx shot-scraper multi out/exhibits/shots.yml --no-clobber`,
  which is faster but stops at the first failing page.
- Every capture first removes fixed and sticky overlays (cookie banners,
  consent backdrops, newsletter pop-ups, chat widgets) and common ad slots
  (Google ad units, GPT slots, Taboola, Outbrain, ad iframes), so the article
  reads without gaps. The masthead, headline, byline, date and URL stay: those
  are what make the capture evidence.
- A site's own promotions (podcast boxes, "most read" lists) are not ads and
  stay. Remove them per item with `capture: {hide: [".promo", "#most-read"]}`.
  Keep ads with `capture: {ads: keep}`.
- If an item has a `quote`, the first match on the page is highlighted in
  yellow, so a reviewer can find your name at a glance.

## Per-item options

Add `capture:` to an evidence item:

```yaml
    capture:
      wait: 4000             # ms to wait after load (slow sites)
      selector: "article"    # capture just this element instead of the full page
      javascript: "document.querySelector('.paywall')?.remove()"
      max_pages: 2           # how many portfolio pages the capture may fill
      crop: [0, 3000]        # pixel range to keep (top, bottom) before slicing
      url: https://...       # capture a different URL from the one cited
      skip: true             # do not capture automatically
```

## Recommended tools for hand captures

For pages `o1 capture` cannot reach, use one of these in your own browser and
save the image under the file name `out/exhibits/capture-report.md` gives:

| Tool | Cost | Notes |
|---|---|---|
| [GoFullPage](https://gofullpage.com/) | free; Premium adds editing | Chrome extension. One click (or Alt-Shift-P) scrolls and stitches the whole page. Export PNG or PDF. |
| [FireShot](https://getfireshot.com/) | free; Pro adds editing and batch | Chrome, Firefox and Edge. Full page, selection or visible area; saves PNG, JPEG or PDF. |
| Chrome DevTools | free, built in | Cmd-Opt-I, then Cmd-Shift-P, run "Capture full size screenshot". No install. |

Close cookie banners and pop-ups before capturing; these tools do not remove
them the way `o1 capture` does. Save PNG at full width so text stays sharp.

## Pages that resist automation

Read `out/exhibits/capture-report.md` first. It sorts failures by cause:

- **Blocked (403, protocol errors):** the site refuses automated browsers but
  opens normally for you. Capture it in your own browser and save it under the
  file name the report gives, so the portfolio picks it up. Use one of the
  tools above.
- **Site error (5xx):** if it also fails in your browser, the page is down.
  Use an archived copy from the Wayback Machine and say so in `note`.
- **Gone (404, domain not found):** use an archived copy.

If you use Claude in Chrome, Claude can open a blocked page in your own Chrome,
scroll it, and stitch the visible screenshots into one image. It cannot press
extension or DevTools shortcuts, and the mouse pointer may appear in the
image, so check the result. Use it for a handful of pages, not as the default.

- **Logins and paywalls:** run `uvx shot-scraper auth https://site auth.json`,
  log in in the browser that opens, then add `-a auth.json` to the `multi`
  command.
- **Instagram, LinkedIn, Facebook:** usually blocked. Capture by hand,
  save to `evidence/scans/`, and list it in `files:`.
- **Print magazines and annuals:** scan or photograph the page (cover plus the
  page that names you), save as PNG, list in `files:`.
- **PDF catalogs:** export the relevant pages as PNG and list them in `files:`.
- **Video (talks, broadcasts):** capture a frame showing your name or the
  work, and put the timestamp in `note`.

## Check every capture by eye

Automation misses things: a consent wall that is not fixed-position, a lazy
image that never loaded, a page that redirected to the home page. Open each
PNG before you assemble the portfolio. Recapture with a longer `wait`, a
`selector`, or by hand.

## Keep an archive copy

Links die, sometimes between filing and an RFE. Consider saving each URL to
the Internet Archive (https://web.archive.org/save) and noting the archive
link in `note`.
