# Responding to a Request for Evidence (RFE)

> Summary: what an O-1B RFE is, how to tell a routine one from a serious one,
> the findings that come up most for designers and animators, and how the
> o1-rfe skill turns the notice into an evidence plan for your attorney.

An RFE means the officer needs more before deciding. It is not a denial. The
notice lists each problem and usually what would fix it. You get one chance
to answer, by the deadline on the notice, with everything at once. There are
no extensions.

## Is it serious?

Every section of an RFE uses the same formal template, so a routine one can
read like a rejection. Look at what it actually says.

**Usually routine:**

- It asks for a document it names, often with the address to get it from
  (a consultation from a union or management organization, a contract, an
  itinerary).
- Some criteria are marked met, or met in part (for example, your past role
  is accepted but your future role is not shown).
- The problems are about how the evidence was framed: letters that praise
  without explaining, a role described by title only, articles of the wrong
  kind. New evidence fixes these.
- It discusses criteria you never claimed. That is template text; no action
  is needed unless your attorney decides to add them.

**More serious:**

- Doubt that your work fits the classification you filed under.
- Doubt about your petitioner, agent or the reality of the work offered.
- Fewer than three criteria that new evidence could realistically meet.
- Facts that do not match: dates, credits, titles.

Ask your attorney for their read; they have seen many.

## Findings designers and animators often get

| Finding | What answers it |
|---|---|
| No management consultation (motion picture and TV) | A consultation or letter of no objection from the management organization the notice names. For commercial work, ask your attorney which body fits. |
| Letters filed as proof of a lead role | Published proof: credits, press or publicity naming your role, contracts. |
| Credited as one of several | A credit or document that shows your leading role, plus a letter comparing your role with the others'. |
| Project descriptions written by you | Third-party documents: the client's or festival's own pages, press, credits. |
| Tutorials, advice articles, a quote in a how-to piece | Articles about your work and its reception. Keep teaching as context only. |
| Online articles without context | The author's name and the outlet's web traffic or circulation for the format it ran in. |
| Future role not shown | Deal memos and an itinerary with named projects, your duties, and where you sit in the team. |
| Critical role shown by title only | An organization chart, the team's size, the organization's standing, and a senior person's letter on your impact. |
| Letters that call you exceptional without saying why | New letters that say how the writer knows your work, compare you with peers, and back each claim. |
| Salary shown with prevailing-wage data only | Contracts and salary surveys showing pay well above others in the field. Only if your attorney argues it. |

## With the toolkit

1. Save the notice, then ask Claude to run the o1-rfe skill. It transcribes
   the notice into `rfe/notice.md`, sorts each finding (met, met in part,
   not met, not argued, requirement), gives a plain read of how serious it
   is, and traces each finding to the exhibits you filed.
2. It writes `out/rfe/analysis.md` (findings, root causes, timeline) and
   `out/rfe/evidence-plan.md` (each new item, who provides it, status).
3. New evidence goes in your CV folder as usual: `o1 research`,
   `o1 capture`, then `o1 list` to check it.
4. New letters go through `o1 letters` and the o1-letters skill, aimed at
   exactly what the officer said the old letters lacked
   ([07](07-letters-and-memos.md)).
5. Hand your attorney the analysis, the evidence plan, the new exhibits and
   the signed letters. They write and file the response.

## Timeline

Start with whatever depends on other people: consultations and letters take
weeks. Research and captures can run alongside. Leave the last week or two
for your attorney to write and assemble the response.

## Related tools

The o1-rfe skill adapts `rfe-response-drafter` from
[claude_immigration_attorney](https://github.com/juntoku9/claude_immigration_attorney)
(MIT), which also drafts the response brief and can take this toolkit's
analysis as input.
