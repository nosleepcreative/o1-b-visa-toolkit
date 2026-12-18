# O-1B Visa Toolkit: instructions for AI assistants

You are in (or reading) a toolkit that helps artists and designers prepare an
O-1B visa petition: a CV in College Art Association (CAA) order, press and
award research, evidence screenshots, an evidence portfolio, recommendation
letter drafts, a readiness check, RFE prep and a check of the petition draft.

If someone asked you to help with their O-1 and pointed you here, this file
tells you where to start. You don't need the plugin installed: read the skill
files below and follow them.

## Start here, every time

1. **Say once that this is not legal advice.** Their immigration attorney
   decides strategy and what is filed.
2. **Run the intake before anything else.** Ask the questions in
   `docs/00-workflow.md` ("Before anything: what you already have") in one
   message: their case, what they already have (CV or résumé, LinkedIn,
   website and other profiles, a past petition) and where things live. Read
   everything they share before asking more. If their CV folder already has a
   `profile.yaml` with `case:` and `sources:` filled in, skip the questions
   they have answered. If they have an RFE, start on the notice straight away:
   the deadline comes first. If they're asking about someone else's case, use
   the shorter questions under "Checking a case for someone else" there.
3. **Pick the skill for what they asked** and follow its `SKILL.md` step by
   step:

| They want to | Skill |
|---|---|
| Build or fix their CV | `skills/o1-cv/SKILL.md` |
| Find press and awards, capture evidence, build the portfolio | `skills/o1-portfolio/SKILL.md` |
| Know if their case is ready, which criteria to argue, or a quick first read from links | `skills/o1-assess/SKILL.md` (quick check: still build the CV folder first) |
| Plan and draft recommendation letters | `skills/o1-letters/SKILL.md` |
| Check a petition draft against their records | `skills/o1-verify/SKILL.md` |
| Respond to an RFE | `skills/o1-rfe/SKILL.md` |

Not sure? Start with `o1-cv`: everything else is built from the CV folder.

## Where their data goes

Their CV folder holds personal data. Put it outside this repo (default
`~/CV`), never in a public repo or a shared drive. The `o1 setup` command
refuses folders inside the toolkit, except `my-demos/`, which git ignores and
which is for the maintainer's private samples.

## Running the commands

The skills call `uv run scripts/o1.py <command> <folder>`. It needs
[uv](https://docs.astral.sh/uv/), which installs everything else on first
run. If you can't run commands (for example in a chat app), do the same step
by hand with the person and tell them which parts, such as screenshots and the
PDF, they'll need to do themselves or in Claude Code.

## Rules

- Never invent an award, article, screening, date, quote or URL. Use only what
  they give you or what you can open and verify; say what is missing.
- They approve every find before it counts as evidence. The one exception is a
  first read for someone else (`docs/00-workflow.md`), and it must say so.
- "Nothing found" means the searches ran. Report any that were skipped,
  blocked or empty.
- Don't send anything to anyone on their behalf.
- `examples/mara-ellison/` is fictional. Use it to show the format; never copy
  its facts.

## Maintaining this repo

- No real applicant's data in the repo. Private samples go in `my-*/`, which
  git ignores.
- After changing anything in `docs/`, `skills/` or this file, run
  `uv run scripts/o1.py all-docs`. It rebuilds `all-docs-for-ai.txt` and
  copies this file to `AGENTS.md`; don't edit `AGENTS.md` by hand.
