# Workflow: from CV to evidence portfolio

> Summary: the order of work for an O-1B petition package, what this toolkit
> automates at each step, and what stays with you and your attorney.

This toolkit is not legal advice. An immigration attorney decides strategy,
what gets filed and how it is argued. The toolkit helps you prepare the raw
material faster and keeps it consistent.

## Before anything: what you already have

Every skill starts here, once. Claude asks these in one message, reads
whatever you point it to, and records the answers in `profile.yaml` under
`case:` and `sources:` so no skill asks twice. "I don't have that" is a fine
answer to any of them.

**Your case**

1. Is this a new petition, an extension for the same work, or a response to
   an RFE?
2. What is your field, and the title you use (for example, motion designer
   and title designer)?
3. Do you have an attorney or agent yet? A US employer or agent to file for you?
4. Is there a date to work back from: OPT ending, your current visa expiring,
   an RFE due date?

**What you already have**

5. A CV or résumé, however old: a file, or a Google Doc link.
6. Your LinkedIn profile.
7. Every website or portfolio you have, old ones too, and other pages that
   show your work: Vimeo, IMDb, Behance, ArtStation, Instagram. Which other
   names do you work under?
8. Anything already gathered: a press list, award certificates, a press kit,
   or a past petition (its portfolio often has screenshots of pages that are
   now gone).
9. On your biggest projects, does any document other than a letter name you:
   a contract, deal memo, credit list, call sheet or publicity? Letters don't
   prove a lead role (B)(1); these do.
10. Is your pay well above what others in your field and city make: yes, no or
    not sure? No figures needed yet. A yes may open (B)(6).

**Where things live**

11. Do you already keep a folder for your CV, awards and press? Where?
12. Where do your project files live, and is that place shared with anyone?
13. Do you track projects anywhere: Notion, Airtable, a spreadsheet?
14. Any clients or projects you can't name or show (an NDA, a contract, an
    offboarding email)?

Claude reads everything you share before asking anything else, then lists
what it found and what is still missing. It doesn't ask for passport, visa or
case numbers at this stage; the attorney collects those.

### Checking a case for someone else

If the person asking isn't the applicant (a friend, an employer, an
attorney), most of those questions will come back "I don't know". Ask these
four instead, in one message:

1. What is your connection to them, and do they know you're checking?
2. Which links do you have: LinkedIn (a PDF export is best), every website,
   and any other names they work under?
3. Is it a new petition, an extension or an RFE, if you know?
4. Who could write them a letter, such as an employer or client?

Then set `case.applicant_reviewed: false` in `profile.yaml`. It works like this:

- Use public, professional pages only. Don't look for their immigration
  status, home address, family or pay.
- Put questions 9 and 10 above in the report, under "Questions for the
  applicant". Only they can answer those, and either could open a third
  criterion.
- The applicant isn't there to approve finds, so Claude may set `approved` on
  an item when it has opened the page, recorded the `quote`, and confirmed it
  is the same person. Anything else stays `candidate`.
- The result is a first read, and the report says so at the top. Before
  anything goes to an attorney, the applicant goes through every item, and
  `applicant_reviewed` becomes `true`.

## The five things an attorney will ask for

1. **CV.** A detailed record, not a one-page résumé. The attorney uses it to
   judge eligibility, and it becomes the backbone of everything else.
2. **Sponsor or agent.** A US employer, or an agent who files for you.
3. **Recommendation letters.** No fixed number; commonly 3 to 8, from people in your industry.
4. **Evidence portfolio.** A long PDF (often 50+ pages) that proves every claim
   in the CV: press, awards, festival selections, credits, metrics.
5. **Deal memos / itinerary.** Signed agreements with US clients that cover the
   requested period (up to three years).

This toolkit covers 1 and 4 in depth, plans and drafts 3 from your evidence
for the writers to rewrite and sign (see
[07-letters-and-memos.md](07-letters-and-memos.md)), and checks readiness
before you hand everything to your attorney ([08](08-assessment.md)). If an
RFE arrives, [09](09-rfe.md) turns it into an evidence plan.

## The loop

```
profile.yaml + projects/*.yaml        one source of truth
        │
        ├─ o1 cv          → CAA-ordered CV (Markdown + DOCX)
        ├─ o1 research    → search queries per project → candidates to approve
        ├─ o1 capture     → evidence/*.png, capture report
        ├─ o1 list        → evidence list, criteria coverage, gaps
        ├─ o1 portfolio   → portfolio.html → PDF, plus portfolio.docx for Google Docs
        ├─ o1 assess      → readiness worksheet → gaps go back to research
        └─ o1 letters     → letter plan + one brief per writer → drafts (o1-letters)
```

Because every output is generated from the same YAML files, adding one new
article updates the CV bibliography, the evidence list and the portfolio at the
same time.

## Timeline

- **4–6 months before you need the visa** (for example, before OPT ends): pick
  an attorney and start the CV.
- **Weeks 1–2:** build the CV folder from your existing CV ([01](01-cv-conventions.md), [03](03-evidence-data.md)).
- **Weeks 2–4:** research press and awards you have not logged ([04](04-press-research.md)), and proof of each outlet's reach ([11](11-outlet-proof.md)).
  This is usually the slowest part.
- **Weeks 3–5:** capture screenshots, review every capture by eye ([05](05-screenshots.md)).
- **Weeks 4–6:** assemble the portfolio, check criteria gaps with the attorney ([06](06-portfolio.md)).
- In parallel: ask for recommendation letters and deal memos early. They depend
  on other people's schedules.

## While you are still in school or early in your career

- Keep the CV folder current as things happen. Add press the week it appears.
- Capture pages as soon as they go live. Articles move, festival sites get
  rebuilt, and awards pages are replaced every year.
- Ask for an experience-verification letter before you leave any job where your
  work went uncredited.
- Update your IMDb or equivalent credits.
