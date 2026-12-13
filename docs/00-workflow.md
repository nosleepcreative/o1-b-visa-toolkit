# Workflow: from CV to evidence portfolio

> Summary: the order of work for an O-1B petition package, what this toolkit
> automates at each step, and what stays with you and your attorney.

This toolkit is not legal advice. An immigration attorney decides strategy,
what gets filed and how it is argued. The toolkit helps you prepare the raw
material faster and keeps it consistent.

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
