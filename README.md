# O-1B Visa Toolkit

Skills that let [Claude](https://claude.com) help you prepare an **O-1B visa**
petition. For motion designers, animators, VFX artists, filmmakers and visual
artists. Works in the Claude app and in Claude Code.

The slowest part of an O-1 is not the forms. It is proving everything you
have done: rebuilding your CV to the standard attorneys expect, finding every
article, award and festival listing about your work, screenshotting each one,
and assembling a 50+ page evidence portfolio. This toolkit automates most of
that from one set of files.

> **You don't have to figure everything out.** That is what your lawyer is for.
> This toolkit helps you build your CV, portfolio and recommendation letter
> drafts quickly, so your lawyer can assess your case sooner and with better
> material. If a rule, a criterion or a form confuses you, note the question
> and ask them.

> **Not legal advice.** Always consult a licensed immigration attorney, and
> where their advice differs from anything here, follow theirs. See
> [Disclaimer](#disclaimer).

**Jump to:** [Start with Claude](#start-with-claude) ·
[Build your case](#build-your-case) · [The process](#the-process-at-a-glance) ·
[Without Claude](#without-claude) · [FAQ](#faq) · [Docs](#docs)

## Start with Claude

**1. Add the toolkit.** Pick the one you use:

- **Claude app** (web or desktop): open **Customize**, then **Plugins**. Choose
  **Add marketplace**, enter `nosleepcreative/o1-b-visa-toolkit`, and install
  **o1-visa-toolkit** from the list.
- **Claude Code:** run these two commands in a session.

  ```
  /plugin marketplace add nosleepcreative/o1-b-visa-toolkit
  /plugin install o1-visa-toolkit@o1-visa-toolkit
  ```

**2. Share what you have.** Claude starts by asking a few setup questions in
one message: is this a new petition, an extension or an RFE; do you have an
attorney; is there a date to work back from; and where are your CV or résumé,
LinkedIn, website and other work links, past petition and project files
([the full list](docs/00-workflow.md#before-anything-what-you-already-have)).
Answer what you can; nothing needs to be tidy, and "I don't have that" is fine.

**3. Ask.** For example:

> Help me turn my CV into an O-1 CV.

Claude imports your CV and asks about the gaps. You approve every find, and
nothing is sent to anyone for you.

**No install? Paste a link instead.** Give any Claude this message:

> Read https://github.com/nosleepcreative/o1-b-visa-toolkit and follow its
> CLAUDE.md to help me prepare my O-1B petition.

- **Claude Code:** works fully. Claude clones the repo, asks its setup
  questions, follows the skills and runs the commands. Installing the plugin
  is still better if you'll come back to it, because the skills then load on
  their own.
- **Claude app:** Claude can read the guides and walk you through the CV,
  letters and checks, but it can't run the commands. You'll take screenshots
  and build the PDF yourself, or switch to Claude Code for those.
- **Another AI:** upload [all-docs-for-ai.txt](all-docs-for-ai.txt) instead
  (see [Another AI](#another-ai)).

**Which one should I use?** Either works for the CV, letters and reviews. For
the full evidence portfolio, Claude Code is the better fit: it keeps your files
in one folder on your computer and can screenshot web pages there. In the
Claude app you may need to take screenshots yourself (see [Tools](#tools)).

## The process at a glance

From choosing who files to renewing, with the documents each stage needs.
Purple stages are yours to lead; green ones are your attorney's.

<picture>
  <source media="(max-width: 700px)" srcset="docs/images/petition-stages-before.png">
  <img src="docs/images/petition-stages-before-wide.png" width="100%" alt="Before filing, seven stages: choose who files, build your record, gather from others, consultation, attorney drafts, you check the draft, file with USCIS.">
</picture>

<picture>
  <source media="(max-width: 700px)" srcset="docs/images/petition-stages-after.png">
  <img src="docs/images/petition-stages-after-wide.png" width="100%" alt="After filing: USCIS approves, sends a request for evidence that gets one response, or denies, after which you can refile, file a motion or appeal. Renewing: an extension for the same work, or a new petition for new work.">
</picture>

The same steps in words: [Workflow](docs/00-workflow.md).

## Build your case

Work through these in order. Say it in your own words; the skill in the last
column picks up the rest.

| Stage | Ask Claude | You get | Skill |
|---|---|---|---|
| **1. CV** | "Turn my CV into an O-1 CV" | Word CV in [CAA](https://www.collegeart.org/standards-and-guidelines/guidelines) order, plus a data file for every project | `o1-cv` |
| **2. Research** | "Find press and awards for my projects" | a list of finds, each waiting for your approval, and proof of how widely each outlet is read | `o1-portfolio` |
| **3. Evidence** | "Capture the pages and list my evidence" | full-page screenshots with your quote highlighted, a list of your evidence, and gaps | `o1-portfolio` |
| **4. Readiness** | "Is my O-1 case ready?" | each criterion rated STRONG to INSUFFICIENT, and what to research next | `o1-assess` |
| **5. Letters** | "Plan and draft my recommendation letters" | who covers which criterion, and a draft for each writer to rewrite and sign | `o1-letters` |
| **6. Portfolio** | "Build my O-1 portfolio" | covers, stills and one exhibit per page with its citation, as PDF and Word | `o1-portfolio` |
| **7. Hand over** | "Make a fact sheet for my lawyer" | your clients, roles, awards and links in one verified file | `o1-verify` |
| **8. Draft check** | "Check the petition draft my lawyer sent" | wrong clients, titles, dates and links, with corrections to send back | `o1-verify` |
| **If you get an RFE** | "I got an RFE, how bad is it?" | each finding sorted and traced to your exhibits, with a plan and timeline | `o1-rfe` |

- **Repeat stages 2 to 4** until the gaps close. Add one new article and the
  CV, evidence list and portfolio can all be rebuilt from the same files.
- **Your part:** check every fact, approve each find, and have each writer
  rewrite and sign their own letter.
- **Give your attorney** the CV, evidence list, assessment, portfolio PDF,
  signed letters and fact sheet.
- **Deal memos** come from your US clients. Use the
  [Word template](<templates/word/O-1 deal memo template.docx>) unless your
  attorney gives you one.

Case strategy and petition drafting are your attorney's side. For that, see
[claude_immigration_attorney](https://github.com/juntoku9/claude_immigration_attorney),
which can take this toolkit's evidence list and assessment as input.

## Without Claude

### Word templates

Fill in the blanks; nothing to install.

- [O-1 CV template (CAA)](<templates/word/O-1 CV template (CAA).docx>)
- [O-1 portfolio template](<templates/word/O-1 portfolio template.docx>)
- [O-1 deal memo template](<templates/word/O-1 deal memo template.docx>): a
  one-page memo for you and a US client to sign, with a checklist
  ([Markdown source](templates/deal-memo.md), for Claude or for editing the
  template)

### Folder templates

Ready-made folders, each with one `README.md` that says what goes where. Copy
one, rename it and fill it as you go.

- [CV folder](templates/cv-folder/): your CV and the proof behind it, in the same
  order as the CV. The toolkit works in here too. Keep it for your whole career
- [New petition](templates/case-folder/new-petition/): from the first lawyer
  email to the visa stamp
- [Renewal](templates/case-folder/renewal/): your last petition, what you have
  done since, and the new filing

### Another AI

Using ChatGPT or another AI? Upload [all-docs-for-ai.txt](all-docs-for-ai.txt). It has
the instructions for AI assistants, every guide and every skill in one file,
so the AI asks the same setup questions and follows the same steps. Coding
agents that read `AGENTS.md` pick up the same instructions from the repo.

### Command line

The skills run these commands for you. To run them yourself, you need
[uv](https://docs.astral.sh/uv/), which installs everything else on first run.

<details>
<summary><b>Try it on a fictional applicant</b></summary>

[Mara Ellison](examples/mara-ellison/) is invented. Her CV folder is filled in, with
mock awards, press and stills, so you can see a finished one. Results go to
`examples/mara-ellison/out/`.

```bash
git clone https://github.com/nosleepcreative/o1-b-visa-toolkit
cd o1-b-visa-toolkit
uv run scripts/o1.py cv examples/mara-ellison
uv run scripts/o1.py list examples/mara-ellison
uv run scripts/o1.py portfolio examples/mara-ellison
```

</details>

<details>
<summary><b>Run every step on your own material</b></summary>

Run these from the toolkit folder. Your data lives outside it, here in
`~/CV`.

```bash
uv run scripts/o1.py setup ~/CV
```

Already have a CV folder? Run `setup` on it. It keeps your folder names and only
adds what is missing ([how it fits your own system](docs/03-evidence-data.md#if-you-already-have-a-system)).

Fill in `profile.yaml`, and add one file per work in `projects/`
([format](docs/03-evidence-data.md)). Then:

```bash
uv run scripts/o1.py cv ~/CV          # CV, Word and Markdown
uv run scripts/o1.py research ~/CV    # search queries per project
uvx shot-scraper install                       # once, for captures and PDF
uv run scripts/o1.py capture ~/CV     # screenshot every page
uv run scripts/o1.py list ~/CV        # evidence and gaps
uv run scripts/o1.py assess ~/CV      # readiness worksheet
uv run scripts/o1.py letters ~/CV     # letter plan and briefs
uv run scripts/o1.py portfolio ~/CV   # HTML and Word
(cd ~/CV/out/portfolio && uvx shot-scraper pdf portfolio.html -o portfolio.pdf --format letter --print-background)
uv run scripts/o1.py facts ~/CV       # fact sheet for your lawyer
uv run scripts/o1.py verify ~/CV draft.docx
```

- Record each outlet's readership under `outlets:` and your letter writers
  under `recommenders:` in `profile.yaml` ([docs/11](docs/11-outlet-proof.md),
  [docs/07](docs/07-letters-and-memos.md)).
- Pages that block automated browsers are listed in `out/exhibits/capture-report.md`;
  capture those by hand (see [Tools](#tools)).
- `stills` pulls frames from your own video:
  `uv run scripts/o1.py stills ~/CV <project> <video>`.

</details>

## FAQ

Short answers to common questions; click a group to open it. Rule citations
are to [8 CFR 214.2(o)](https://www.ecfr.gov/current/title-8/section-214.2)
unless noted, checked in December 2026. Your attorney has the final word.

<details>
<summary><b>Using the toolkit: lawyers, the Claude app, other fields, ratings</b></summary>

**Do I still need a lawyer?**
Yes. The toolkit prepares your material so your attorney can spend their time
on the argument. It does not choose your classification, write the petition or
file anything.

**Do I need Claude Code?**
No. The same plugin works in the Claude app. Claude Code is better for the
portfolio, because it works in a folder on your computer and can take the
screenshots. You can also go [without Claude](#without-claude).

**I'm not a motion designer. Will it work for me?**
Yes, for any O-1B field: film, animation, VFX, design, illustration, fine art.
It does not cover O-1A (science, education, business, athletics), which uses
different criteria.

**Does a good readiness rating mean I will be approved?**
No. It shows where your evidence is thin. It is not a prediction.

**Why the CAA format for the CV?**
It is a recognized standard for artists' CVs, so attorneys and officers find
each kind of achievement where they expect it. You will also reuse this CV for
renewals, a green card, jobs, teaching and grants: keep one complete master
record and filter it for each use.
[More](docs/01-cv-conventions.md#why-follow-the-caa-conventions)

</details>

<details>
<summary><b>Evidence and letters: criteria, letter count, team awards, NDAs, deal memos</b></summary>

**How many criteria do I need?**
At least three of the six, or one major award such as an Academy Award or
Emmy. Meeting three is not the end: officers then weigh everything together.
See [the criteria](docs/criteria/00-overview.md).

**How many recommendation letters do I need?**
No rule sets a number. Petitions commonly carry 3 to 8. A few detailed letters
from independent experts beat many generic ones. See
[letters and memos](docs/07-letters-and-memos.md).

**My team won an award but I'm not named. Does it count?**
Not by itself. You need proof that ties you to the work, such as a credits
page or a letter from the studio. `o1 assess` flags awards with no such link.

**What if my work was uncredited or under NDA?**
Ask the employer or client for a signed letter confirming your role and dates.
It can describe confidential work without naming it.

**What is a deal memo?**
A short agreement between you and a US client, signed by both of you, saying
what they will hire you for, when and for how much. It also authorizes your
petitioner to act as agent for the filing. There is a
[fill-in-the-blank Word template](<templates/word/O-1 deal memo template.docx>).

**Does it matter where I was published?**
Yes. Officers weigh how widely an outlet is read, so show its circulation or
traffic next to the article. See [outlet proof](docs/11-outlet-proof.md).

**My press is in another language. Can I use it?**
Yes, with a full English translation that the translator certifies as complete
and accurate, plus their statement that they are competent to translate
(8 CFR 103.2(b)(3)).

</details>

<details>
<summary><b>Filing: who files, consultation, timing, checking the draft</b></summary>

**Can I file for myself?**
No. A US employer, a US agent, or a foreign employer through a US agent files
for you ((o)(2)(i)). Freelancers with several clients usually use an agent,
who must include an itinerary and contracts ((o)(2)(iv)(E)).

**What is the consultation?**
A written opinion, or a letter of no objection, from a group in your field.
Arts petitions need one from a peer group, union or expert. Film and TV
petitions need both a union and a management organization ((o)(5)).
Your attorney usually requests it, so this toolkit doesn't draft one.

**How early can I file?**
Up to one year before the work starts ((o)(2)(i)). Give yourself months to
collect letters and captures first.

**Should I check my lawyer's draft?**
Yes, every line. Wrong clients, titles and links do get through, and the
petition is about you. `o1 verify` and the `o1-verify` skill compare the draft
with your records. See [petition check](docs/10-petition-check.md).

</details>

<details>
<summary><b>After filing: RFEs, denials, renewals, new clients, family</b></summary>

**I got an RFE. Is that bad?**
Not necessarily. It means the officer wants more before deciding. Read what it
asks for: missing paperwork is easier to fix than doubts about your role or
credibility. The notice gives your deadline, at most 12 weeks, and it cannot be
extended (8 CFR 103.2(b)(8)(iv)). See [responding to an RFE](docs/09-rfe.md).

**What if I'm denied?**
Your attorney can advise on filing a new, stronger petition, a motion to reopen
or reconsider, or an appeal. Motions are due within 30 days of the decision
(8 CFR 103.5(a)(1)(i)), so call them right away.

**How long does an O-1 last, and can I renew it?**
Up to 3 years at first. To continue the same work, your petitioner can extend
it by up to 1 year at a time ((o)(12)(ii)). For new work, a new petition can ask
for up to 3 years and needs fresh evidence. Keep adding to your
[CV folder](templates/cv-folder/) so you are not starting over. The
[renewal folder](templates/case-folder/renewal/) has a place for each document.

**Can I take on new clients once approved?**
Ask your attorney before you start. A new employer generally means a new or
amended petition ((o)(2)(iv)(C)). Artists and entertainers may be able to add
engagements without one if the work still calls for someone of O-1 caliber
((o)(2)(iv)(D)).

**Can my family come?**
Your spouse and unmarried minor children can get O-3 status. They cannot work
on it ((o)(6)(iv)).

</details>

## Docs

Guides to each part of the process. Claude reads these for you; they are here
if you want the detail.

0. [Workflow](docs/00-workflow.md)
1. [CV conventions (CAA)](docs/01-cv-conventions.md)
2. [O-1B criteria, mapping and evidence tiers](docs/02-o1b-criteria.md), with a [reference file per criterion](docs/criteria/00-overview.md)
3. [Data format](docs/03-evidence-data.md)
4. [Press research](docs/04-press-research.md)
5. [Screenshots](docs/05-screenshots.md)
6. [Portfolio assembly](docs/06-portfolio.md)
7. [Recommendation letters, deal memos, verification letters](docs/07-letters-and-memos.md)
8. [Readiness check](docs/08-assessment.md)
9. [Responding to an RFE](docs/09-rfe.md)
10. [Checking your petition before it is filed](docs/10-petition-check.md)
11. [Proving how widely an outlet is read](docs/11-outlet-proof.md)

## Tools

- [uv](https://docs.astral.sh/uv/): runs the toolkit and installs its
  dependencies.
- [shot-scraper](https://shot-scraper.datasette.io/): automated full-page
  captures, used by `o1 capture`.
- [GoFullPage](https://gofullpage.com/) (Chrome) or
  [FireShot](https://getfireshot.com/) (Chrome, Firefox, Edge): hand
  captures of pages that block automation, such as LinkedIn, Instagram and
  some awards sites. Chrome's DevTools "Capture full size screenshot" works
  without an extension. See [docs/05](docs/05-screenshots.md#recommended-tools-for-hand-captures).
- [Wayback Machine](https://web.archive.org/): archived copies of pages that
  are down or gone.

## Resources

- [USCIS: O-1 visa](https://www.uscis.gov/working-in-the-united-states/temporary-workers/o-1-visa-individuals-with-extraordinary-ability-or-achievement)
- [8 CFR 214.2(o)](https://www.ecfr.gov/current/title-8/section-214.2): the O visa regulation
- [CAA Standards and Guidelines](https://www.collegeart.org/standards-and-guidelines/guidelines)
- [Declassified SCAD Survival Guide: O-1 visa](https://scad.nosleepcreative.com/o-1-visa-65):
  the guide this toolkit grew out of. Step-by-step O-1 process, attorney notes,
  recommendation-letter request templates and a CAA CV guide.
- [claude_immigration_attorney](https://github.com/juntoku9/claude_immigration_attorney):
  Claude Code skills for drafting petition narratives, expert letters and RFE
  responses (O-1A, EB-1A, NIW focus). Our evidence tiers are adapted from its
  evidence hierarchy (MIT). Its skills can take this toolkit's CV and evidence
  list as inputs.

## Privacy

Your CV folder holds personal information and unpublished evidence. Keep it
outside this repo (the default is `~/CV`) or in a private repo. What
you share with Claude is handled under your own account's privacy settings, so
check those before sharing confidential work. The
`.gitignore` here also ignores `my-*/`, `petition*/` and `workspace/` folders.

## Contributing

Lessons from your own petition (what an attorney asked for, an RFE you
answered, a source that worked well) are welcome as docs PRs. Remove personal
details first. After editing `docs/`, rebuild the single-file version with
`uv run scripts/o1.py all-docs`.

## Disclaimer

This toolkit and its skills are not legal advice, and using them does not
create an attorney-client relationship. The authors are not lawyers.

- **Consult an attorney.** Work with a licensed US immigration attorney on
  any petition or RFE response. Where possible, defer to them: on which
  criteria to argue, which evidence and letters to file, the classification
  to seek, and every deadline.
- **Ratings are not odds.** The readiness check, the RFE read and the letter
  plan are checklists to help you prepare. They do not predict whether a
  petition will be approved.
- **Check everything.** Claude can misread a page, a credit or a rule.
  Verify every fact, citation and capture before it reaches your attorney,
  and make sure every letter is rewritten and approved by the person who
  signs it.
- **Rules change.** Immigration regulations, USCIS policy and forms change.
  The docs here may be out of date; your attorney and
  [USCIS](https://www.uscis.gov/working-in-the-united-states/temporary-workers/o-1-visa-individuals-with-extraordinary-ability-or-achievement)
  are the current sources.

## License

MIT. See [LICENSE](LICENSE).
