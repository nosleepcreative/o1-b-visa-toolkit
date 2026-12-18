#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6", "python-docx>=1.1", "pillow>=10", "pypdf>=4"]
# ///
"""o1: build O-1 petition materials from one folder of YAML files.

Every command takes the applicant's CV folder (the one holding profile.yaml
and projects/). Output goes to <folder>/out/. Screenshots start in evidence/ and
can be filed in any section of the folder: they are found by file name.

  setup      start a CV folder, or add the toolkit's files to one you already have
  validate   check the data files and report problems
  cv         CAA-ordered CV            -> out/cv/cv.md, out/cv/cv.docx
  list       evidence list, criteria, gaps -> out/exhibits/evidence-list.md, out/exhibits/evidence-list.csv
  research   web search queries        -> out/exhibits/research-queries.md
  shots      shot-scraper batch file   -> out/exhibits/shots.yml
  assess     case-readiness worksheet  -> out/assessment/assessment-worksheet.md
  letters    recommender plan + briefs -> out/letters/
  verify     check a petition draft against your data -> out/petition/verify-report.md
  capture    screenshot every URL       -> evidence/*.png, out/exhibits/capture-report.md
  portfolio  evidence portfolio        -> out/portfolio/portfolio.html, out/portfolio/portfolio.docx
  stills     frames from your own video -> evidence/stills/<project>-NN.jpg
  all-docs        rebuild all-docs-for-ai.txt from docs/ (repo maintainers)
  word-templates  rebuild templates/word/*.docx (repo maintainers)

Run with uv, which installs the dependencies on first use:
  uv run scripts/o1.py cv examples/mara-ellison
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import html
import json
import os
import re
import shutil
import sys
import unicodedata
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- vocabulary

# O-1B (arts) evidentiary criteria, 8 CFR 214.2(o)(3)(iv). Slugs are ours.
CRITERIA = {
    "major-award": "(A) Nominated for / received a significant national or international award",
    "lead-role-productions": "(B)(1) Lead, starring or critical role in productions or events with a distinguished reputation",
    "published-recognition": "(B)(2) National or international recognition in major newspapers, trade journals, magazines or other published material",
    "critical-role-orgs": "(B)(3) Lead, starring or critical role for organizations with a distinguished reputation",
    "commercial-success": "(B)(4) Record of major commercial or critically acclaimed successes",
    "expert-recognition": "(B)(5) Significant recognition from organizations, critics, government agencies or recognized experts",
    "high-salary": "(B)(6) High salary or substantial remuneration compared with others in the field",
    "comparable": "(C) Comparable evidence (when a criterion does not readily apply)",
}
B_CRITERIA = [k for k in CRITERIA if k.startswith(("lead", "published", "critical", "commercial", "expert", "high"))]

# Evidence types -> where they land on the CV, and the criterion they usually support.
TYPES = {
    "award": ("awards", ["expert-recognition"]),
    "nomination": ("awards", ["expert-recognition"]),
    "grant": ("awards", ["expert-recognition"]),
    "fellowship": ("awards", ["expert-recognition"]),
    "exhibition": ("exhibitions", ["lead-role-productions"]),
    "screening": ("exhibitions", ["lead-role-productions"]),
    "festival": ("exhibitions", ["lead-role-productions"]),
    "credit": ("credits", ["critical-role-orgs"]),
    "commission": ("commissions", ["critical-role-orgs"]),
    "press": ("bibliography", ["published-recognition"]),
    "review": ("bibliography", ["published-recognition"]),
    "interview": ("bibliography", ["published-recognition"]),
    "feature": ("bibliography", ["published-recognition"]),
    "catalogue": ("bibliography", ["published-recognition"]),
    "broadcast": ("bibliography", ["published-recognition"]),
    "publication": ("publications", []),
    "lecture": ("lectures", ["expert-recognition"]),
    "judging": ("juried", ["expert-recognition"]),
    "collection": ("collections", ["expert-recognition"]),
    "residency": ("residencies", ["expert-recognition"]),
    "membership": ("organizations", []),
    "metrics": (None, ["commercial-success"]),
    "contract": (None, ["high-salary"]),
    "letter": (None, ["expert-recognition"]),
    "other": (None, []),
}

# Evidence strength tiers, adapted from the evidence hierarchy in
# github.com/juntoku9/claude_immigration_attorney (MIT). 1 = independent third
# party, 2 = solicited third party, 3 = related party, 4 = self-generated.
TIERS = {
    1: "independent third party",
    2: "solicited third party",
    3: "related party",
    4: "self-generated",
}
TYPE_TIER = {
    **{t: 1 for t in ("award", "nomination", "grant", "fellowship", "exhibition", "screening", "festival",
                      "press", "review", "interview", "feature", "catalogue", "broadcast", "collection",
                      "judging", "residency")},
    "letter": 2, "credit": 3, "commission": 3, "metrics": 3, "contract": 3, "lecture": 3,
    "membership": 3, "publication": 4, "other": 4,
}

# Evidence that looks independent but is not: the tier it drops to unless `tier` is set,
# what it is, and what to do with it.
LEAVE_OUT = "Leave it out of the petition unless the attorney wants it."
CAVEATS = {
    "paid-entry": (3, "a paid-entry awards festival or competition: the fee buys the laurel, so it shows little recognition", LEAVE_OUT),
    "monthly-awards": (3, "a monthly or rolling awards festival: winners every month, so a win carries little weight", LEAVE_OUT),
    "self-written": (4, "an invited Q&A series where the applicant wrote the answers: self-generated, not coverage", LEAVE_OUT),
    "pay-to-feature": (4, "a feature the applicant or their studio paid for: advertising, not coverage", LEAVE_OUT),
    "exhibitor": (3, "a table, booth or stand at a fair or market: it shows they took part, not a lead role",
                  "Use it only to corroborate the practice, never to carry (B)(1). Check whether the fair selects its "
                  "exhibitors, and put the acceptance rate and its source in `note`."),
    "participation": (3, "a tier or badge given to many entrants (quarter- or semi-finalist, draft selection, excellence badge): "
                         "it shows the work was entered, not that it was singled out",
                      "Don't present it as an award. Argue only a placement that was singled out (winner, finalist)."),
    "student-only": (2, "a student-only competition or festival: a smaller pool than the open field, and it dates the record",
                     "It can support the case, but pair it with recognition from the open field since graduating."),
}
# Outlets that publish Q&As the subject writes themself (the "Rising Stars" / "Meet ..." series).
SELF_WRITTEN_OUTLETS = re.compile(
    r"\b(voyage[a-z]*|[a-z]*voyager|boldjourney|canvasrebel|shoutout[a-z]*|sdvoyager|socalvoyager)\.com", re.I)
MONTHLY_WORDS = re.compile(r"\b(monthly|january|february|march|april|may|june|july|august|september|october|november|december)"
                           r"(?=[\s_-]*(20\d\d|edition|winners|awards|selection))", re.I)
# Fairs and markets where artists rent a table, and the words exhibitor listings use.
EXHIBITOR_WORDS = re.compile(r"art\s*book\s*fair|artbookfair|zine\s*(fest|fair)|comic\s*(con|fest)|craft\s*(fair|market)"
                             r"|\b(exhibitor|vendor)\b|\b(table|booth|stand)\s+#?[a-z]{0,2}-?\d", re.I)
# Not plain "excellence": Communication Arts' Award of Excellence is selective.
PARTICIPATION_WORDS = re.compile(r"quarter[\s-]*final|semi[\s-]*final|draft\s*selection|excellence\s*badge|\bparticipa", re.I)
STUDENT_WORDS = re.compile(r"\bstudent|\bstudents'|\bcollegiate|\bgraduate\s+(show|award)|\bthesis\s+(show|award)", re.I)
RECOGNITION_TYPES = ("award", "nomination", "festival", "screening", "grant", "fellowship")


def caveat(ev: dict) -> tuple[str, bool]:
    """(caveat, guessed). An explicit `caveat` wins; otherwise guess from the URL and name, for the applicant to confirm."""
    if ev.get("caveat"):
        return str(ev["caveat"]), False
    text = " ".join(str(ev.get(k) or "") for k in ("url", "source", "title"))
    if ev.get("type") in PRESS_TYPES and SELF_WRITTEN_OUTLETS.search(str(ev.get("url") or "")):
        return "self-written", True
    if ev.get("type") in ("award", "festival", "screening", "nomination") and MONTHLY_WORDS.search(text.replace("/", " ")):
        return "monthly-awards", True
    words = " ".join(str(ev.get(k) or "") for k in ("url", "source", "title", "result")).replace("/", " ").replace(".", " ")
    if ev.get("type") in ("exhibition", "screening") and EXHIBITOR_WORDS.search(words):
        return "exhibitor", True
    if ev.get("type") in RECOGNITION_TYPES and PARTICIPATION_WORDS.search(
            " ".join(str(ev.get(k) or "") for k in ("title", "result"))):
        return "participation", True
    if ev.get("type") in RECOGNITION_TYPES and STUDENT_WORDS.search(" ".join(str(ev.get(k) or "") for k in ("source", "title"))):
        return "student-only", True
    return "", False


# Types that are coverage in an outlet, whose reach has to be shown for (B)(2).
PRESS_TYPES = ("press", "review", "interview", "feature", "catalogue", "broadcast")

DISCIPLINES = {
    "motion": "Motion Design and Title Sequences",
    "film": "Film and Animation",
    "animation": "Film and Animation",
    "vfx": "Visual Effects",
    "art": "Visual Art",
    "interactive": "Interactive and Immersive Work",
}

IMAGE_EXT = (".png", ".jpg", ".jpeg", ".webp")
DASH = "\u2014"

# ------------------------------------------------------------------- loading


def slug(text: str, n: int = 48) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")
    return s[:n].strip("-") or "item"


def year_of(value) -> str:
    return str(value)[:4] if value else "n.d."


def nice_date(value) -> str:
    """2025-09-14 -> September 14, 2025; 2025-09 -> September 2025; 2025 -> 2025."""
    if not value:
        return ""
    s = str(value)
    for fmt, out in (("%Y-%m-%d", "%B %-d, %Y"), ("%Y-%m", "%B %Y")):
        try:
            return dt.datetime.strptime(s, fmt).strftime(out)
        except ValueError:
            pass
    return s


@dataclass
class Exhibit:
    project: dict
    ev: dict
    ref: str = ""  # how reports name it. Never a number: lawyers reorder exhibits.
    outlet_pieces: list = field(default_factory=list)  # set on the first exhibit from each outlet

    @property
    def key(self) -> str:
        return f"{self.project['id']}__{self.ev['id']}"

    @property
    def tier(self) -> int:
        if self.ev.get("tier"):
            return int(self.ev["tier"])
        c = caveat(self.ev)[0]
        return CAVEATS[c][0] if c in CAVEATS else TYPE_TIER.get(self.ev.get("type", "other"), 4)

    @property
    def criteria(self) -> list[str]:
        return self.ev.get("criteria") or TYPES.get(self.ev.get("type", "other"), (None, []))[1]


# Not searched for screenshots: generated files, and petitions as filed.
def skip_dir(name: str) -> bool:
    """True for out/ and the visa folder, however its name is punctuated: O1_Visa, "O1 Visa", "o1-visa"."""
    return name == "out" or re.sub(r"[^a-z0-9]", "", name.lower()) in ("99o1visa", "o1visa")


# Subfolder of out/ for each generated file. The skills add letters/ drafts,
# assessment/assessment.md, petition/<draft>.md and rfe/.
OUT_DIRS = {
    "cv.md": "cv", "cv.docx": "cv",
    "research-queries.md": "exhibits", "shots.yml": "exhibits", "capture-report.md": "exhibits",
    "evidence-list.md": "exhibits", "evidence-list.csv": "exhibits",
    "assessment-worksheet.md": "assessment",
    "portfolio.html": "portfolio", "portfolio.docx": "portfolio", "portfolio_assets": "portfolio",
    "verify-report.md": "petition",
}


@dataclass
class Data:
    root: Path
    profile: dict
    projects: list[dict]
    problems: list[str] = field(default_factory=list)

    @property
    def out(self) -> Path:
        p = self.root / "out"
        p.mkdir(exist_ok=True)
        return p

    def out_path(self, name: str) -> Path:
        """Where a generated file goes: out/<stage>/<name>."""
        folder = self.out / OUT_DIRS[name]
        folder.mkdir(exist_ok=True)
        return folder / name

    def exhibits(self, statuses=("approved",)) -> list[Exhibit]:
        items = [
            Exhibit(p, ev)
            for p in self.projects
            for ev in p.get("evidence") or []
            if ev.get("status", "approved") in statuses
        ]
        for ex in items:
            ex.ref = f"{ex.ev.get('source') or ex.ev['id']} ({ex.project.get('title', ex.project['id'])})"
        refs = [ex.ref for ex in items]
        for ex in items:  # two from one source on one project: add the evidence id
            if refs.count(ex.ref) > 1:
                ex.ref = f"{ex.ref[:-1]}, {ex.ev['id']})"
        return items

    def captures(self, ex: Exhibit) -> list[Path]:
        """Images for an exhibit: explicit `files`, else <project>__<id>.* wherever it is filed."""
        files = [self.root / f for f in ex.ev.get("files") or []]
        if files:
            return [f for f in files if f.exists()]
        return [p for name, p in sorted(self.filed.items()) if name.startswith(ex.key)]

    @cached_property
    def filed(self) -> dict[str, Path]:
        """Every screenshot (<project>__<id>.png) and still (<project>-01.jpg) by file name. They start in evidence/ and can be
        moved into any section of the CV folder. If a name is there twice, evidence/ wins."""
        found: dict[str, Path] = {}
        petitions = {str(p).strip("/") for p in (self.profile.get("folders") or {}).get("petitions") or []}
        for folder, dirs, names in os.walk(self.root):
            here = Path(folder).relative_to(self.root)
            dirs[:] = sorted(d for d in dirs if not skip_dir(d) and not d.startswith(".")
                             and d not in petitions and (here / d).as_posix() not in petitions)
            for n in names:
                p = Path(folder) / n
                if ("__" in n or re.search(r"-\d+$", p.stem)) and p.suffix.lower() in IMAGE_EXT:
                    if n not in found or p.parent == self.root / "evidence":
                        found[n] = p
        return found

    def shot_path(self, key: str) -> str:
        """Where a page's screenshot is, or where a new one should go, relative to the CV folder."""
        p = next((self.filed[key + x] for x in IMAGE_EXT if key + x in self.filed), None)
        return p.relative_to(self.root).as_posix() if p else f"evidence/{key}.png"


def outlet_for(data: Data, ex: Exhibit) -> dict | None:
    """The profile.yaml `outlets` record for a press exhibit, matched on its source name."""
    want = slug(ex.ev.get("outlet") or ex.ev.get("source", ""))
    for o in data.profile.get("outlets") or []:
        if want in [slug(n) for n in [o.get("name", ""), *(o.get("aka") or [])] if n]:
            return o
    return None


def outlet_key(o: dict) -> str:
    return f"outlet__{slug(o.get('name', ''))}"


def outlet_captures(data: Data, o: dict) -> list[Path]:
    """Images of the page that proves an outlet's reach."""
    if o.get("files"):
        return [f for f in (data.root / x for x in o["files"]) if f.exists()]
    return [data.filed[n] for n in (f"{outlet_key(o)}{x}" for x in IMAGE_EXT) if n in data.filed]


def needs_outlet(ex: Exhibit) -> bool:
    return ex.ev.get("type") in PRESS_TYPES and "published-recognition" in ex.criteria


def outlet_gap(data: Data, ex: Exhibit) -> str:
    """What is missing from the proof of an outlet's reach; '' when it is complete."""
    o = outlet_for(data, ex)
    if not o or not o.get("reach"):
        return "no reach recorded"
    if not o.get("reach_source") and not o.get("files"):
        return "reach has no source"
    if not outlet_captures(data, o):
        return "reach source not captured"
    return ""


def outlet_line(o: dict) -> str:
    """Caption text: what the outlet is, its reach, and where the figure comes from."""
    src = ", ".join(x for x in (o.get("reach_source", ""), f"checked {nice_date(o['as_of'])}" if o.get("as_of") else "") if x)
    about = str(o.get("about", "")).strip().rstrip(".")
    return f"About {o.get('name', '')}: " + (f"{about}. " if about else "") + f"Reach: {o['reach']}" + (f" ({src})" if src else "") + "."


def used_outlets(data: Data) -> list[dict]:
    out: list[dict] = []
    for ex in data.exhibits():
        o = outlet_for(data, ex) if needs_outlet(ex) else None
        if o and o not in out:
            out.append(o)
    return out


def load(data_dir: str) -> Data:
    root = Path(data_dir).resolve()
    if not (root / "profile.yaml").exists():
        sys.exit(f"No profile.yaml in {root}. Run `o1 setup` on it first; it works on a new folder or one you already have.")
    profile = yaml.safe_load((root / "profile.yaml").read_text()) or {}
    projects = []
    for f in sorted((root / "projects").glob("*.yaml")):
        proj = yaml.safe_load(f.read_text()) or {}
        if proj.get("template"):
            continue
        proj.setdefault("id", f.stem)
        proj["_file"] = f.name
        projects.append(proj)
    pf = profile.get("portfolio") or {}
    sec_ids = [sec.get("id") for sec in pf.get("sections") or []]

    def order(p):
        y = year_of(p.get("date") or p.get("year"))
        sec = sec_ids.index(p.get("section")) if p.get("section") in sec_ids else len(sec_ids)
        if pf.get("order") == "client":  # alphabetical by client, then title
            return (sec, str(p.get("client") or p.get("organization") or "~").lower(), str(p.get("title", "")).lower())
        return (sec, p.get("order", 999), -int(y) if y.isdigit() else 0, p["_file"])

    projects.sort(key=order)
    data = Data(root, profile, projects)
    check(data)
    return data


def check(data: Data) -> None:
    pr = data.problems
    if not (data.profile.get("person") or {}).get("name"):
        pr.append("profile.yaml: person.name is missing")
    for o in data.profile.get("outlets") or []:
        label = f"profile.yaml outlet '{o.get('name', '?')}'"
        if not o.get("name"):
            pr.append(f"{label}: name is missing")
        if o.get("reach") and not (o.get("reach_source") or o.get("files")):
            pr.append(f"{label}: reach has no reach_source; every figure needs a page or document behind it")
        if o.get("reach") and not o.get("as_of"):
            pr.append(f"{label}: as_of is missing (the date the reach figure was checked)")
    seen = set()
    for p in data.projects:
        where = f"projects/{p['_file']}"
        if not p.get("title"):
            pr.append(f"{where}: title is missing")
        secs = [x.get("id") for x in (data.profile.get("portfolio") or {}).get("sections") or []]
        if secs and p.get("section") not in secs:
            pr.append(f"{where}: section '{p.get('section')}' is not in profile.yaml portfolio.sections ({', '.join(secs)}); it will sort last")
        for f in p.get("drafts") or []:
            pr.append(f"{where}: {f} is a draft; review it, then remove it from drafts")
        if p.get("discipline") and p["discipline"] not in DISCIPLINES:
            pr.append(f"{where}: unknown discipline '{p['discipline']}' (use one of {', '.join(DISCIPLINES)})")
        for ev in p.get("evidence") or []:
            ev.setdefault("id", slug(f"{ev.get('source', 'item')}-{ev.get('date', '')}"))
            label = f"{where} evidence '{ev['id']}'"
            key = (p["id"], ev["id"])
            if key in seen:
                pr.append(f"{label}: duplicate id; give one of them an explicit id")
            seen.add(key)
            t = ev.get("type")
            if t not in TYPES:
                pr.append(f"{label}: type '{t}' is not one of {', '.join(TYPES)}")
            if not ev.get("source"):
                pr.append(f"{label}: source is missing (publication, festival, award body or venue)")
            if ev.get("status", "approved") not in ("approved", "candidate", "rejected"):
                pr.append(f"{label}: status must be approved, candidate or rejected")
            if ev.get("caveat") and ev["caveat"] not in CAVEATS:
                pr.append(f"{label}: caveat '{ev['caveat']}' is not one of {', '.join(CAVEATS)}")
            for c in ev.get("criteria") or []:
                if c not in CRITERIA:
                    pr.append(f"{label}: unknown criterion '{c}'")
            if ev.get("status", "approved") == "approved" and not ev.get("url") and not ev.get("files"):
                pr.append(f"{label}: no url and no files, so there is nothing to show as evidence")


# ------------------------------------------------------------- text helpers


def entry_text(ev: dict, proj: dict) -> str:
    """One CV line for a piece of evidence, CAA style. *x* marks italics."""
    t = ev.get("type")
    work = f"*{proj.get('title')}*" if proj.get("title") else ""
    src = ev.get("source", "")
    loc = ev.get("location", "")
    bits: list[str]
    if t in ("award", "nomination", "grant", "fellowship"):
        head = ", ".join(x for x in (ev.get("result"), ev.get("title") or ev.get("category")) if x)
        bits = [head, src, work]
    elif t in ("exhibition", "screening", "festival"):
        show = f"“{ev['title']}”" if ev.get("title") else ""
        sel = ev.get("result", "")
        bits = [work, sel, show, src, loc]
    elif t == "credit":
        by = proj.get("client") or proj.get("production_company") or proj.get("organization") or proj.get("distributor") or ""
        bits = [work, ev.get("role") or proj.get("role", ""), by]
    elif t in ("press", "review", "interview", "feature", "catalogue", "broadcast"):
        return bib_entry(ev)
    elif t == "lecture":
        rest = ", ".join(b for b in (src, loc) if b) + "."
        return (f"“{ev['title']},” " if ev.get("title") else f"{work}, ") + rest
    elif t == "judging":
        bits = [ev.get("role", "Juror"), ev.get("title", ""), src]
    else:
        bits = [ev.get("title", ""), work, src, loc]
    return ", ".join(b for b in bits if b) + "."


def showing_text(ev: dict) -> str:
    """A screening, festival or exhibition line under its work: no title repeated."""
    show = f"“{ev['title']}”" if ev.get("title") else ""
    when = nice_date(ev["date"]) if ev.get("date") else ""
    bits = [ev.get("result", ""), show, ev.get("source", ""), ev.get("location", ""), when]
    return ", ".join(str(b) for b in bits if b) + "."


def bib_entry(ev: dict) -> str:
    """Chicago-style bibliography entry, as CAA recommends for reviews and articles."""
    parts = []
    if ev.get("author"):
        parts.append(f"{ev['author']}.")
    if ev.get("title"):
        parts.append(f"“{ev['title']}.”")
    tail = f"*{ev.get('source', '')}*"
    if ev.get("date"):
        tail += f", {nice_date(ev['date'])}"
    if ev.get("pages"):
        tail += f", {ev['pages']}"
    parts.append(tail + ".")
    if ev.get("url"):
        parts.append(ev["url"])
    return " ".join(parts)


def plain_entry(item: dict, fields: list[str]) -> str:
    return ", ".join(str(item[f]) for f in fields if item.get(f)) + "."


# ---------------------------------------------------------------------- CV

Block = tuple  # ("title"|"h1"|"h2"|"p"|"entry", text[, year])


def cv_blocks(data: Data) -> list[Block]:
    prof, person = data.profile, data.profile.get("person") or {}
    B: list[Block] = [("title", person.get("name", "Name"))]
    contact = " · ".join(str(person[k]) for k in ("title", "location", "email", "website", "phone") if person.get(k))
    if contact:
        B.append(("p", contact))

    def section(title, entries, sub=None):
        entries = [e for e in entries if e and e[1].strip(" .,")]
        if not entries:
            return
        if sub is None:
            B.append(("h1", title))
        else:
            B.append(("h2", sub))
        def key(e):  # newest first; undated ("n.d." or blank) last
            y = str(e[0] or "")
            return (y[:1].isdigit(), y)
        for year, text in sorted(entries, key=key, reverse=True):
            B.append(("entry", text, str(year) if str(year or "").strip() else "n.d."))

    def h1(title):
        B.append(("h1", title))

    # Collect project evidence by CV section.
    by_section: dict[str, list[Exhibit]] = {}
    for ex in data.exhibits():
        sec = TYPES.get(ex.ev.get("type"), (None,))[0]
        if ex.project.get("kind") == "award" and sec == "awards":
            continue  # a standalone award page: its evidence is proof, listed once below
        if sec and not ex.ev.get("cv_hide"):
            by_section.setdefault(sec, []).append(ex)

    def ev_year(ex):
        if ex.ev.get("type") == "credit":  # a credits page's date is not the work's date
            return year_of(ex.project.get("year") or ex.ev.get("date"))
        return year_of(ex.ev.get("date") or ex.project.get("year"))

    def ev_entries(sec, extra=()):
        rows = [(ev_year(ex), entry_text(ex.ev, ex.project)) for ex in by_section.get(sec, [])]
        return rows + list(extra)

    # 2. Education
    section("Education", [
        (str(e.get("year", "")), plain_entry(e, ["degree", "field", "institution", "location"])) for e in prof.get("education") or []
    ])
    # 3. Professional experience (+ teaching)
    exp = [(span(e), plain_entry(e, ["role", "organization", "location"]) + (f" {e['summary']}" if e.get("summary") else ""))
           for e in prof.get("experience") or []]
    teach = [(span(e), plain_entry(e, ["role", "organization", "location"]) + (f" Courses: {', '.join(e['courses'])}." if e.get("courses") else ""))
             for e in prof.get("teaching") or []]
    if teach:
        h1("Professional Experience")
        section(None, exp, sub="Related Work Experience")
        section(None, teach, sub="Teaching Experience")
    else:
        section("Professional Experience", exp)
    # 4. Awards
    section("Awards, Grants and Fellowships", ev_entries("awards", [
        (year_of(p.get("date") or p.get("year")), plain_entry({"t": p.get("title"), "b": p.get("awarding_body")}, ["t", "b"]))
        for p in data.projects if p.get("kind") == "award" and p.get("cv_hide") is not True
    ] + [
        (year_of(a.get("date") or a.get("year")), plain_entry(a, ["result", "title", "source"])) for a in prof.get("awards") or []
    ]))
    # 5. Exhibition record, grouped by discipline
    exh = by_section.get("exhibitions", []) + by_section.get("credits", [])
    if exh:
        h1("Exhibition Record")
        groups: dict[str, list] = {}
        by_work = (prof.get("cv") or {}).get("exhibitions", "by-work") != "by-event"
        for ex in exh:
            label = DISCIPLINES.get(ex.project.get("discipline", ""), "Selected Exhibitions and Screenings")
            groups.setdefault(label, []).append(ex)
        for label, exs in groups.items():
            if not by_work:
                section(None, [(ev_year(ex), entry_text(ex.ev, ex.project)) for ex in exs], sub=label)
                continue
            # One block per work: title, details line, then its showings indented (film-CV style).
            B.append(("h2", label))
            works: dict[str, list] = {}
            for ex in exs:
                works.setdefault(ex.project["_file"], []).append(ex)
            for items in sorted(works.values(), key=lambda xs: str(xs[0].project.get("year", "")), reverse=True):
                proj = items[0].project
                B.append(("work", f"*{proj.get('title', '')}*"))
                credit = next((x.ev for x in items if x.ev.get("type") == "credit"), {})
                by = proj.get("client") or proj.get("production_company") or proj.get("organization") or proj.get("distributor")
                B.append(("detail", ", ".join(str(x) for x in (proj.get("year"), proj.get("format"),
                                                              credit.get("role") or proj.get("role"), by) if x)))
                shows = sorted((x for x in items if x.ev.get("type") != "credit"),
                               key=lambda x: str(x.ev.get("date", "")), reverse=True)
                for x in shows:
                    B.append(("sub", showing_text(x.ev)))
    # 6. Commissions
    section("Commissions", ev_entries("commissions", [
        (str(p.get("year", "")), f"*{p['title']}*, {p.get('client', '')}.") for p in data.projects if p.get("commission")
    ]))
    # 7. Bibliography
    section("Bibliography", ev_entries("bibliography"))
    # 8. Publications as author
    section("Publications as Author", ev_entries("publications", [
        (year_of(p.get("date")), bib_entry(p)) for p in prof.get("publications") or []
    ]))
    # 9. Lectures
    section("Lectures, Presentations and Workshops", ev_entries("lectures", [
        (year_of(l.get("date")), (f"“{l['title']},” " if l.get("title") else "") + plain_entry(l, ["event", "location"]))
        for l in prof.get("lectures") or []
    ]))
    # 10. Collections
    section("Collections", ev_entries("collections"))
    # 11. Other categories
    others = [
        ("Artist Residencies", ev_entries("residencies", [(year_of(r.get("date")), plain_entry(r, ["title", "location"])) for r in prof.get("residencies") or []])),
        ("Exhibitions Juried", ev_entries("juried", [(year_of(j.get("date")), plain_entry(j, ["role", "title", "organization"])) for j in prof.get("judging") or []])),
        ("Professional Service", [(year_of(s.get("date")), plain_entry(s, ["role", "organization"])) for s in prof.get("service") or []]),
        ("Professional Organizations", [(str(m.get("since", "")), plain_entry(m, ["organization", "role"])) for m in prof.get("organizations") or []]),
    ]
    simple = [("Technical Abilities", prof.get("skills")), ("Languages", prof.get("languages"))]
    if any(rows for _, rows in others) or any(v for _, v in simple):
        h1("Other")
        for sub, rows in others:
            section(None, rows, sub=sub)
        for sub, vals in simple:
            if vals:
                B.append(("h2", sub))
                B.append(("p", ", ".join(vals)))
    # 12. Client list
    if prof.get("clients"):
        h1("Client List")
        B.append(("p", ", ".join(prof["clients"])))
    # 13. References
    h1("References")
    refs = prof.get("references")
    if refs:
        for r in refs:
            B.append(("p", plain_entry(r, ["name", "title", "organization", "email"])))
    else:
        B.append(("p", "Available upon request."))
    return B


def span(e: dict) -> str:
    start, end = str(e.get("start") or "n.d."), str(e.get("end") or "present")
    return start if start == end else f"{start}–{end}"


def blocks_to_md(blocks: list[Block]) -> str:
    out = []
    for b in blocks:
        kind, text = b[0], b[1]
        if kind == "title":
            out.append(f"# {text}\n")
        elif kind == "h1":
            out.append(f"\n## {text}\n")
        elif kind == "h2":
            out.append(f"\n### {text}\n" if text else "")
        elif kind == "entry":
            out.append(f"- **{b[2]}** · {text}")
        elif kind == "work":
            out.append(f"\n{text}  ")
        elif kind == "detail":
            out.append(f"{text}\n")
        elif kind == "sub":
            out.append(f"- {text}")
        else:
            out.append(f"{text}\n")
    return "\n".join(out).strip() + "\n"


def add_runs(par, text: str, size=None):
    from docx.shared import Pt

    for i, chunk in enumerate(re.split(r"\*", text)):
        if not chunk:
            continue
        run = par.add_run(chunk)
        if i % 2:  # never write italic=False: TextEdit reads it as italic
            run.italic = True
        if size:
            run.font.size = Pt(size)


WORD_FONT = "Times New Roman"  # installed with Word and macOS, and available in Google Docs


def new_doc(margin_in=1.0):
    from docx import Document
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt

    doc = Document()
    for s in doc.sections:
        s.page_width, s.page_height = Inches(8.5), Inches(11)
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Inches(margin_in)
    for fonts in doc.styles.element.iter(qn("w:rFonts")):  # one font for headings and body
        fonts.attrib.clear()
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            fonts.set(qn(a), WORD_FONT)
    doc.styles["Normal"].font.name = WORD_FONT
    doc.styles["Normal"].font.size = Pt(10.5)
    strip_color(doc.styles.element)
    drop_legacy_styles(doc)
    return doc


def drop_legacy_styles(doc) -> None:
    """Remove the Word 2010 copy of the default (blue) styles."""
    for rid, rel in list(doc.part.rels.items()):
        if rel.reltype.endswith("/stylesWithEffects"):
            del doc.part.rels[rid]


def save_doc(doc, path: Path) -> None:
    """Save, repeating font, size and heading weight on the text itself.

    TextEdit, the default .docx app on a Mac without Word, ignores styles.
    """
    cells = [p for t in doc.tables for row in t.rows for c in row.cells for p in c.paragraphs]
    for p in doc.paragraphs + cells:
        heading = p.style.name == "Title" or p.style.name.startswith("Heading")
        for run in p.runs:
            run.font.name = WORD_FONT
            run.font.size = run.font.size or p.style.font.size or doc.styles["Normal"].font.size
            if heading and p.style.font.bold:
                run.bold = True
    doc.save(path)


def strip_color(root) -> None:
    """Drop text, border and fill colors so Word files print plain black."""
    from docx.oxml.ns import qn

    for el in list(root.iter(qn("w:color"), qn("w:shd"), qn("w:highlight"))):
        el.getparent().remove(el)
    for el in root.iter():
        if el.get(qn("w:color")):
            el.set(qn("w:color"), "auto")
            for a in ("w:themeColor", "w:themeShade", "w:themeTint"):
                el.attrib.pop(qn(a), None)


def blocks_to_docx(blocks: list[Block], path: Path) -> None:
    from docx.shared import Inches, Pt

    doc = new_doc()
    for b in blocks:
        kind, text = b[0], b[1]
        if kind == "title":
            doc.add_heading(text, 0)
        elif kind == "h1":
            doc.add_heading(text, 1)
        elif kind == "h2" and text:
            doc.add_heading(text, 2)
        elif kind == "entry":
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent, pf.first_line_indent = Inches(1.1), Inches(-1.1)
            pf.tab_stops.add_tab_stop(Inches(1.1))
            pf.space_after = Pt(3)
            p.add_run(f"{b[2]}\t").bold = True
            add_runs(p, text)
        elif kind == "work":
            p = doc.add_paragraph()
            p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(8), Pt(0)
            add_runs(p, text)
        elif kind == "detail":
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(2)
            add_runs(p, text)
        elif kind == "sub":
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent, pf.first_line_indent, pf.space_after = Inches(0.6), Inches(-0.2), Pt(1)
            add_runs(p, text)
        elif kind == "p":
            add_runs(doc.add_paragraph(), text)
    save_doc(doc, path)


def number_headings(blocks: list[Block]) -> list[Block]:
    """Number headings as 1., 1.1, 1.2, 2. ... (off with profile: cv: {numbered: false})."""
    out, n1, n2 = [], 0, 0
    for b in blocks:
        if b[0] == "h1":
            n1, n2 = n1 + 1, 0
            b = ("h1", f"{n1}. {b[1]}") + tuple(b[2:])
        elif b[0] == "h2" and b[1]:
            n2 += 1
            b = ("h2", f"{n1}.{n2} {b[1]}") + tuple(b[2:])
        out.append(b)
    return out


def cmd_cv(data: Data, args) -> None:
    blocks = cv_blocks(data)
    if (data.profile.get("cv") or {}).get("numbered", True):
        blocks = number_headings(blocks)
    (data.out_path("cv.md")).write_text(blocks_to_md(blocks))
    blocks_to_docx(blocks, data.out_path("cv.docx"))
    print(f"wrote {data.out_path('cv.md')}\nwrote {data.out_path('cv.docx')}")


# -------------------------------------------------------------------- list


def coverage(exhibits: list[Exhibit]) -> dict[str, list[Exhibit]]:
    cov: dict[str, list[Exhibit]] = {k: [] for k in CRITERIA}
    for ex in exhibits:
        for c in ex.criteria:
            cov.setdefault(c, []).append(ex)
    return cov


def cmd_list(data: Data, args) -> None:
    exs = data.exhibits()
    rows = []
    for ex in exs:
        caps = data.captures(ex)
        rows.append({
            "project": ex.project.get("title", ex.project["id"]),
            "type": ex.ev.get("type", ""),
            "tier": ex.tier,
            "source": ex.ev.get("source", ""),
            "title": ex.ev.get("title", ""),
            "date": str(ex.ev.get("date", "")),
            "criteria": ", ".join(ex.criteria),
            "capture": ", ".join(c.name for c in caps) or "MISSING",
            "url": ex.ev.get("url", ""),
            "verified": "",
        })
    with open(data.out_path("evidence-list.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["project"])
        w.writeheader()
        w.writerows(rows)

    name = (data.profile.get("person") or {}).get("name", "")
    md = [f"# Evidence list: {name}\n", f"Generated {dt.date.today().isoformat()}. Not legal advice; your attorney decides what is filed, in what order, and how exhibits are numbered.\n"]
    md.append("Tier: 1 independent third party, 2 solicited third party, 3 related party, 4 self-generated.\n")
    md.append("| Project | Type | Tier | Source | Date | Criteria | Capture | Verified |\n|---|---|---|---|---|---|---|---|")
    for r in rows:
        md.append(f"| {r['project']} | {r['type']} | {r['tier']} | {r['source']} | {r['date']} | {r['criteria']} | {r['capture']} | [ ] |")

    cov = coverage(exs)
    md.append("\n## Criteria coverage\n")
    md.append("| Criterion | Exhibits |\n|---|---|")
    for k, label in CRITERIA.items():
        md.append(f"| {label} | {'; '.join(ex.ref for ex in cov[k]) or '—'} |")
    met = [k for k in B_CRITERIA if cov[k]]
    md.append("\n## Gaps\n")
    notes = []
    if not cov["major-award"] and len(met) < 3:
        notes.append(f"Only {len(met)} of the six (B) criteria have evidence. O-1B needs a major award or at least three (B) criteria.")
    for k in B_CRITERIA:
        if len(cov[k]) == 1:
            notes.append(f"{CRITERIA[k]}: a single exhibit. Look for more, or for a recommendation letter that speaks to it.")
    for k in B_CRITERIA + ["major-award"]:
        if cov[k] and all(ex.tier > 1 for ex in cov[k]):
            notes.append(f"{CRITERIA[k]}: no independent (tier 1) evidence. Related-party or self-made evidence alone is weak.")
    press = [ex for ex in exs if needs_outlet(ex)]
    if press:
        md_outlets = ["\n## Outlet proof\n", "| Outlet | Used for | Reach | Source | Status |", "|---|---|---|---|---|"]
        by_outlet: dict[str, list[Exhibit]] = {}
        for ex in press:
            o = outlet_for(data, ex)
            by_outlet.setdefault((o or {}).get("name") or ex.ev.get("source", ""), []).append(ex)
        for oname, group in by_outlet.items():
            o, gap = outlet_for(data, group[0]) or {}, outlet_gap(data, group[0])
            md_outlets.append(f"| {oname} | {', '.join(dict.fromkeys(str(x.project.get('title', '')) for x in group))} | {o.get('reach', '') or '—'} | {o.get('reach_source', '') or '—'} | {gap or 'complete'} |")
            if gap:
                notes.append(f"{oname} ({', '.join(dict.fromkeys(str(x.project.get('title', '')) for x in group))}): {gap}. Officers weigh how widely an outlet is read.")
        at = next(i for i, line in enumerate(md) if line.startswith("\n## Gaps"))
        md[at:at] = md_outlets
    missing = [ex for ex, r in zip(exs, rows) if r["capture"] == "MISSING"]
    if missing:
        notes.append(f"{len(missing)} exhibits have no capture yet: {'; '.join(ex.ref for ex in missing)}. Run `o1 shots`, then shot-scraper.")
    pending = len(data.exhibits(statuses=("candidate",)))
    if pending:
        notes.append(f"{pending} research candidates are waiting for review (status: candidate).")
    md += [f"- {n}" for n in notes] or ["- None found."]
    (data.out_path("evidence-list.md")).write_text("\n".join(md) + "\n")
    print(f"wrote {data.out_path('evidence-list.md')}\nwrote {data.out_path('evidence-list.csv')}")
    print(f"{len(exs)} exhibits; (B) criteria with evidence: {len(met)}/6")


# ------------------------------------------------------------------ assess
# Rules-based pre-pass for the o1-assess skill. Rating scale and readiness
# levels adapted from case-strength-assessor in
# github.com/juntoku9/claude_immigration_attorney (MIT).

LINK_TYPES = ("credit", "interview", "letter", "contract", "commission")


def event_only(ex) -> bool:
    """Coverage of the event or client (`about: event`), not of the applicant or their work."""
    return (ex.ev if isinstance(ex, Exhibit) else ex).get("about") == "event"


def linked(ex: Exhibit, data: Data, criterion: str = "") -> str:
    """How an exhibit is tied to the applicant personally, or '' if it is not.
    A letter can't tie anything for (B)(1): that criterion's list of evidence is closed and leaves letters out."""
    types = [t for t in LINK_TYPES if not (t == "letter" and criterion == "lead-role-productions")]
    if ex.ev.get("names_applicant") is False:  # its own credit list leaves them out
        return ""
    if event_only(ex):  # a contract proves the job, not that this article is about them
        return ""
    if ex.ev.get("quote"):
        return "name highlighted"
    if ex.ev.get("type") in types:
        return ex.ev.get("type")
    for other in data.exhibits():
        if other.project is ex.project and other.ev.get("type") in types:
            return f"via the {other.ev.get('type')} from {other.ev.get('source', other.ev['id'])}"
    return ""


def rate(exs: list[Exhibit], data: Data, criterion: str = "") -> tuple[str, str]:
    if not exs:
        return "INSUFFICIENT", "no approved exhibits"
    if all(event_only(x) for x in exs):
        return "WEAK", "shows the event's reputation only, not the applicant's role in it"
    exs = [x for x in exs if not event_only(x)]
    t1 = [x for x in exs if x.tier == 1 and x.ev.get("names_applicant") is not False]
    t1_linked = [x for x in t1 if linked(x, data, criterion)]
    sources = {x.ev.get("source") for x in t1_linked}
    if len(t1_linked) >= 2 and len(sources) >= 2:
        if criterion == "published-recognition":
            proven = {x.ev.get("source") for x in t1_linked if not (needs_outlet(x) and outlet_gap(data, x))}
            if len(proven) < 2:
                return "MODERATE", f"enough independent coverage tied to the applicant, but reach is documented for only {len(proven)} of {len(sources)} outlets"
        return "STRONG", f"{len(t1_linked)} independent exhibits tied to the applicant, from {len(sources)} sources"
    if t1_linked:
        return "MODERATE", "one independent source tied to the applicant; add a second"
    if len(t1) >= 2:
        return "MODERATE", "independent evidence of the work, but nothing ties the applicant to it yet"
    return "WEAK", "related-party or self-made evidence only" if not t1 else "a single independent exhibit, not tied to the applicant"


def cmd_assess(data: Data, args) -> None:
    exs = data.exhibits()
    cands = data.exhibits(statuses=("candidate",))
    name = (data.profile.get("person") or {}).get("name", "")
    by_c: dict[str, list[Exhibit]] = {k: [] for k in CRITERIA}
    for ex in exs:
        for c in ex.criteria:
            by_c.setdefault(c, []).append(ex)
    ratings = {k: rate(by_c[k], data, k) for k in CRITERIA}
    b = {k: ratings[k][0] for k in B_CRITERIA}
    viable = [k for k in B_CRITERIA if b[k] in ("STRONG", "MODERATE")]
    strong = [k for k in B_CRITERIA if b[k] == "STRONG"]
    if ratings["major-award"][0] == "STRONG":
        verdict = "DRAFTING VIABLE (major award)"
    elif len(viable) >= 3 and len(strong) >= 2:
        verdict = "DRAFTING VIABLE"
    elif len(viable) >= 3 or (len(viable) >= 2 and len([k for k in B_CRITERIA if b[k] != "INSUFFICIENT"]) >= 3):
        verdict = "DRAFTING RISKY"
    else:
        verdict = "NOT READY"

    md = [f"# Assessment worksheet: {name}\n",
          f"Generated {dt.date.today().isoformat()} by `o1 assess`. A rules-based pre-pass for the o1-assess skill, "
          "which reviews it and writes `assessment.md`. Not legal advice and not approval odds: readiness to invest in drafting.\n",
          f"**Provisional readiness: {verdict}.** (B) criteria at MODERATE or better: {len(viable)} of 6 "
          f"({len(strong)} STRONG). O-1B needs a major award, or at least three (B) criteria.\n",
          "Rules: STRONG = 2+ tier 1 exhibits tied to the applicant, from 2+ sources. MODERATE = one such exhibit, "
          "or 2+ tier 1 exhibits of the work with nothing tying the applicant to it. WEAK = tier 2-4 only, or a single "
          "unlinked tier 1. INSUFFICIENT = nothing approved. \"Tied to the applicant\" = the capture highlights their "
          "name (`quote`), or the item, or another item on the same project, is a credit, interview, letter, contract or commission. "
          "For published recognition (B)(2), STRONG also needs 2+ outlets with documented reach (`outlets` in profile.yaml).\n",
          "## Criteria\n", "| Criterion | Provisional | Why | Exhibits |", "|---|---|---|---|"]
    for k, label in CRITERIA.items():
        r, why = ratings[k]
        md.append(f"| {label} | {r} | {why} | {'; '.join(x.ref for x in by_c[k]) or '—'} |")

    md += ["\n## Exhibits\n", "| Project | Source | Type | Tier | Tied to applicant | Capture | Criteria |", "|---|---|---|---|---|---|---|"]
    for ex in exs:
        caps = data.captures(ex)
        md.append(f"| {ex.project.get('title', '')} | {ex.ev.get('source', '')} | {ex.ev.get('type', '')} | {ex.tier} "
                  f"| {'event only' if event_only(ex) else linked(ex, data) or '**no**'} | {'yes' if caps else '**missing**'} | {', '.join(ex.criteria)} |")

    flags = []
    if (data.profile.get("case") or {}).get("applicant_reviewed") is False:
        flags.append("First read for someone else: the applicant has not reviewed this. Approved items were only checked on "
                     "public pages. Go through them with the applicant, then set `case.applicant_reviewed: true`.")
    for proj in data.projects:
        mine = [x for x in exs if x.project is proj]
        if any(event_only(x) for x in mine) and not any(x.ev.get("type") in ("letter", "credit") or x.ev.get("quote") for x in mine):
            flags.append(f"{proj.get('title', proj['id'])}: the event's reputation is shown, but nothing describes what the "
                         "applicant did. For (B)(1), get a contract, credit list or publicity naming them; for (B)(3), a letter "
                         "from the client or producer about their role.")
    for ex in exs:
        t, crit = ex.ev.get("type"), ex.criteria
        if ex.ev.get("names_applicant") is False:
            flags.append(f"{ex.ref} lists its own credits and the applicant is not on them. "
                         "It recognises the project, not their part in it.")
        elif event_only(ex):
            if set(crit) - {"lead-role-productions", "critical-role-orgs"}:
                flags.append(f"{ex.ref} is about the event, not the applicant. It can only support the event's "
                             "reputation, under (B)(1) or (B)(3). Change its `criteria`.")
        elif ex.tier == 1 and not linked(ex, data):
            flags.append(f"{ex.ref} shows the work but not the applicant's role. "
                         "Add a credit, a `quote` with their name, or a letter on the same project.")
        if "published-recognition" in crit and ex.ev.get("cv_hide"):
            flags.append(f"{ex.ref} is marked `cv_hide` (context, not coverage) but counted as published recognition. Reclassify it.")
        if needs_outlet(ex) and outlet_gap(data, ex):
            flags.append(f"{ex.ref}: {outlet_gap(data, ex)}. Record the outlet's circulation, readership or "
                         "traffic under `outlets` in profile.yaml and capture the source (docs/11-outlet-proof.md).")
        c, guessed = caveat(ex.ev)
        if c in CAVEATS:
            how = "Looks like" if guessed else "Marked as"
            flags.append(f"{ex.ref}: {how} {CAVEATS[c][1]} (tier {ex.tier}). "
                         + ("Check it, then set `caveat` to confirm, or `tier` to override. " if guessed else "")
                         + CAVEATS[c][2])
        elif t == "publication" or ex.tier == 4:
            flags.append(f"{ex.ref} is self-generated (tier 4): corroboration only.")
        if "major-award" in crit:
            flags.append(f"{ex.ref} is argued as a major award (A). Confirm with the attorney; most design awards belong under (B)(5).")
        if not data.captures(ex) and any(data.captures(x) for x in exs):
            flags.append(f"{ex.ref} has no capture yet.")
    if exs and not any(data.captures(x) for x in exs):
        flags.append("No captures yet (a quick assessment from links). Ratings assume every page says what its record says; "
                     "capture and check them before the attorney relies on this.")
    for ex in cands:
        flags.append(f"Candidate, not counted: {ex.project.get('title', '')} / {ex.ev.get('source', '')}. {str(ex.ev.get('note', '')).strip()}")
    md += ["\n## Flags\n"] + ([f"- {f}" for f in flags] or ["- None."])

    md += ["\n## Not evidence, but required for the petition\n",
           "The toolkit cannot check these. Confirm each with the attorney.\n",
           "- [ ] Petitioner: a U.S. employer, or a U.S. agent filing for several employers (8 CFR 214.2(o)(2)(i), (iv)(E)).",
           "- [ ] Advisory opinion (consultation) from a peer group or labor organization in the field (8 CFR 214.2(o)(5)). "
           "O-1B motion picture and TV cases need one from a union and one from a management organization.",
           "- [ ] Contracts, deal memos, or a summary of oral agreements for the work in the U.S. (8 CFR 214.2(o)(2)(ii)(B)).",
           "- [ ] An itinerary of events, with dates and locations, if the work spans several engagements or employers.",
           "- [ ] Recommendation letters that speak to specific criteria and corroborate the documents (see docs/07-letters-and-memos.md).",
           "- [ ] Evidence the applicant \"will perform\" in future productions, events or roles, for (B)(1) and (B)(3)."]
    (data.out_path("assessment-worksheet.md")).write_text("\n".join(md) + "\n")
    print(f"wrote {data.out_path('assessment-worksheet.md')}")
    print(f"provisional readiness: {verdict}; (B) at MODERATE+: {len(viable)}/6, STRONG: {len(strong)}")


# ----------------------------------------------------------------- letters
# Writer types and the matrix approach adapted from expert-letter-drafter in
# github.com/juntoku9/claude_immigration_attorney (MIT).

RELATIONSHIPS = {  # strongest first
    "independent": "Independent expert: knows the work, no working relationship",
    "industry": "Industry leader at another company who has evaluated the work",
    "collaborator": "Collaborator or client at another organization",
    "supervisor": "Former or current supervisor with firsthand knowledge",
    "teacher": "Teacher or faculty member",
    "colleague": "Colleague at the same organization",
}


# What testimony can speak to. A letter cannot establish press coverage, a
# major award or salary; it can describe a role, explain a success, and is
# itself recognition from an expert, which is (B)(5) evidence when the writer's
# standing is shown.
LETTER_CRITERIA = ("lead-role-productions", "critical-role-orgs", "commercial-success", "expert-recognition")
CRITERION_CODES = {"A": "major-award", "B1": "lead-role-productions", "B2": "published-recognition",
                   "B3": "critical-role-orgs", "B4": "commercial-success", "B5": "expert-recognition",
                   "B6": "high-salary", "C": "comparable"}


def code(k: str) -> str:
    return CRITERIA.get(k, k).split(" ", 1)[0]


def cmd_letters(data: Data, args) -> None:
    writers = data.profile.get("recommenders") or []
    name = (data.profile.get("person") or {}).get("name", "")
    out = data.out / "letters"
    out.mkdir(exist_ok=True)
    if not writers:
        print("no recommenders in profile.yaml: add a `recommenders:` list (see templates/cv-folder/profile.yaml)")
        return
    exs = data.exhibits()
    by_proj: dict[str, list[Exhibit]] = {}
    for ex in exs:
        by_proj.setdefault(ex.project["id"], []).append(ex)
    projects = {p["id"]: p for p in data.projects}
    ratings = {k: rate([x for x in exs if k in x.criteria], data)[0] for k in CRITERIA}

    def assigned(w):
        if w.get("criteria"):
            return [CRITERION_CODES.get(str(c).upper().replace("(", "").replace(")", ""), c) for c in w["criteria"]]
        found = []
        for pid in w.get("knows") or []:
            for ex in by_proj.get(pid, []):
                found += [c for c in ex.criteria if c in LETTER_CRITERIA and c not in found]
        return found + ([] if "expert-recognition" in found else ["expert-recognition"])

    plan = [f"# Letter plan: {name}\n",
            f"Generated {dt.date.today().isoformat()} by `o1 letters`. Each writer gets a brief in this folder; "
            "the o1-letters skill drafts from it. A draft is a starting point the writer rewrites in their own words.\n",
            "## Writers\n", "| Writer | Relationship | Knows | Criteria | Status |", "|---|---|---|---|---|"]
    for w in writers:
        plan.append(f"| {w.get('name')}, {w.get('title', '')}, {w.get('organization', '')} | {w.get('relationship', '?')} "
                    f"| {', '.join(projects.get(k, {}).get('title', k) for k in w.get('knows') or []) or '—'} "
                    f"| {', '.join(code(c) for c in assigned(w)) or '—'} | {w.get('status', 'to ask')} |")
    plan += ["\n## Coverage\n", "| Criterion | Evidence rating | Writers |", "|---|---|---|"]
    for k in B_CRITERIA:
        who = [w.get("name", "?") for w in writers if k in assigned(w)]
        plan.append(f"| {CRITERIA[k]} | {ratings[k]} | {', '.join(who) or '**none**'} |")
    warn = []
    kinds = [w.get("relationship") for w in writers]
    if not any(k in ("independent", "industry") for k in kinds):
        warn.append("No independent or industry writer. Letters from people you worked for or with count for less; add at least two who know your work from outside.")
    if sum(k in ("colleague", "teacher") for k in kinds) > len(kinds) / 2:
        warn.append("Most writers are colleagues or teachers. Balance them with industry voices.")
    for k in B_CRITERIA:
        who = [w for w in writers if k in assigned(w)]
        if k in LETTER_CRITERIA and ratings[k] in ("MODERATE", "WEAK") and not who:
            warn.append(f"{CRITERIA[k]} is {ratings[k]} on evidence and no writer covers it.")
        if len(who) > 2 and k != "expert-recognition":
            warn.append(f"{CRITERIA[k]}: {len(who)} writers. Give each a different project or angle, or move one to another criterion.")
    for w in writers:
        bad = [c for c in assigned(w) if c not in CRITERIA]
        if bad:
            warn.append(f"{w.get('name')}: unknown criteria {', '.join(map(str, bad))}. Use B1 to B6 or the slugs in docs/02.")
        if w.get("relationship") not in RELATIONSHIPS:
            warn.append(f"{w.get('name')}: relationship should be one of {', '.join(RELATIONSHIPS)}.")
    shared: dict[str, list[str]] = {}
    for w in writers:
        for pid in w.get("knows") or []:
            shared.setdefault(pid, []).append(w.get("name", "?"))
    for pid, names in shared.items():
        if len(names) > 1:
            warn.append(f"{', '.join(names)} all know {projects.get(pid, {}).get('title', pid)}. Give each a different angle "
                        "(the role, the reception, the craft) so the letters do not repeat each other.")
    for w in writers:
        if "TODO" in " ".join(str(v) for v in w.values()):
            warn.append(f"{w.get('name')}: details marked TODO. Fill them in before drafting.")
        if not w.get("knows"):
            warn.append(f"{w.get('name')}: no projects listed under `knows`. A letter needs specific work the writer knows firsthand.")
        if not w.get("how_they_know"):
            warn.append(f"{w.get('name')}: `how_they_know` is empty. The letter must say how and when they came to know the work.")
    plan += ["\nEvery letter from a writer with shown standing is itself (B)(5) evidence (recognition from experts); "
             "the other criteria come from the projects the writer knows.\n"]
    plan += ["\n## Warnings\n"] + ([f"- {x}" for x in warn] or ["- None."])
    (out / "plan.md").write_text("\n".join(plan) + "\n")

    for w in writers:
        b = [f"# Letter brief: {w.get('name')}\n",
             f"For a recommendation letter supporting {name}'s O-1B petition. Facts below are from the applicant's "
             "verified evidence; the writer confirms or corrects every one before signing.\n",
             "## The writer\n"]
        for k in ("name", "title", "organization", "website"):
            if w.get(k):
                b.append(f"- **{k.capitalize()}:** {w[k]}")
        b.append(f"- **Relationship:** {RELATIONSHIPS.get(w.get('relationship', ''), w.get('relationship', '?'))}")
        if w.get("how_they_know"):
            b.append(f"- **How they know the work:** {str(w['how_they_know']).strip()}")
        for c in w.get("credentials") or []:
            b.append(f"- **Credential:** {c}")
        b += ["\n## Criteria this letter should speak to\n"]
        b += [f"- {CRITERIA[c]} (evidence today: {ratings.get(c, '?')})" for c in assigned(w) if c in CRITERIA] or ["- Not assigned yet."]
        b += ["\n## Work the writer knows\n"]
        for pid in w.get("knows") or []:
            pr = projects.get(pid)
            if not pr:
                b.append(f"- Unknown project id `{pid}`.")
                continue
            b.append(f"### {pr.get('title')}\n")
            for k in ("role", "client", "organization", "production_company", "year", "format"):
                if pr.get(k):
                    b.append(f"- **{k.replace('_', ' ').capitalize()}:** {pr[k]}")
            if pr.get("description"):
                b.append(f"\n{str(pr['description']).strip()}\n")
            evs = by_proj.get(pid, [])
            if evs:
                b.append("Verified evidence the letter may cite (by name, not exhibit number):\n")
                for ex in evs:
                    caps = data.captures(ex)
                    tag = " (about the event, not the applicant)" if event_only(ex) else " (does not name the applicant)" if ex.ev.get("names_applicant") is False else ""
                    b.append(f"- {citation(ex, caps[0] if caps else None)}{tag}")
            else:
                b.append("No verified evidence for this project yet. The letter can describe the applicant's role "
                         "from the writer's own knowledge, but cite no awards or press until they are verified.")
            b.append("")
        b += ["## Do not claim\n",
              "- Anything not listed above, unless the writer knows it firsthand and says how.",
              "- Awards or press marked \"does not name the applicant\" as the applicant's own recognition.",
              "- Candidate evidence that is not yet verified."]
        (out / f"{slug(w.get('name', 'writer'))}-brief.md").write_text("\n".join(b) + "\n")
    print(f"wrote {out / 'plan.md'} and {len(writers)} briefs")
    for x in warn:
        print(f"warning: {x}")


# ------------------------------------------------------------------ verify
# Check an attorney's petition draft against the applicant's own records.
# Checklist ideas from petition-audit in
# github.com/juntoku9/claude_immigration_attorney (MIT).

URL_RE = re.compile(r"https?://[^\s<>\"'\)\]”’]+")
YEAR_RE = re.compile(r"\b(19[5-9]\d|20[0-4]\d)\b")
QUOTED_RE = re.compile(r"[“\"]([^“”\"]{3,80})[”\"]|(?<![*\w])\*([^*\n]{3,80})\*(?!\*)")
ROLE_RE = re.compile(r"\b(?:served|worked|acted|employed|engaged|hired|credited|role)\s+as\s+(?:an?\s+|the\s+)?"
                     r"((?:[A-Z][\w&/+-]*(?:\s+(?:and|of|&)\s+|\s+)?){1,6})")
CAPS_RE = re.compile(r"\b([A-Z][\w&'-]+(?:[ \t]+(?:of|and|&|the|for|de)?[ \t]*[A-Z][\w&'-]+){1,4})")
HONORIFIC_RE = re.compile(r"^(?:Mr|Ms|Mrs|Mx|Dr|Prof)\.?\s+")
SENTENCE_RE = re.compile(r"(?<!\bMr\.)(?<!\bMs\.)(?<!\bDr\.)(?<!\bMrs\.)(?<!\bMx\.)(?<=[.!?])\s+|\n+")
COMMON_CAPS = {"united states", "u.s. citizenship", "immigration services", "department of homeland security",
               "request for evidence", "extraordinary ability", "extraordinary achievement", "motion picture",
               "the beneficiary", "the petitioner", "dear officer", "policy manual", "code of federal regulations"}


def norm_url(u: str) -> str:
    u = u.strip().rstrip(".,;:").lower()
    u = re.sub(r"^https?://(www\.)?", "", u)
    return u.split("#")[0].rstrip("/")


def read_draft(path: Path) -> str:
    suf = path.suffix.lower()
    if suf == ".docx":
        import docx
        d = docx.Document(str(path))
        parts = [para.text for para in d.paragraphs]
        for t in d.tables:
            for row in t.rows:
                parts.append(" | ".join(c.text for c in row.cells))
        # hyperlink targets are not in the text; add them so links get checked
        rels = [r.target_ref for r in d.part.rels.values() if "hyperlink" in r.reltype]
        return "\n".join(parts + rels)
    if suf in (".md", ".markdown", ".txt", ".html"):
        return re.sub(r"<!--.*?-->", " ", path.read_text(errors="ignore"), flags=re.S)
    if suf == ".pdf":
        from pypdf import PdfReader
        r = PdfReader(str(path))
        text = [pg.extract_text() or "" for pg in r.pages]
        for pg in r.pages:
            for a in pg.get("/Annots") or []:
                a = a.get_object()
                uri = (a.get("/A") or {}).get("/URI")
                if uri:
                    text.append(str(uri))
        return "\n".join(text)
    return path.read_text(errors="ignore")


def fact_base(data: Data) -> dict:
    """Everything the records say, for matching against a draft."""
    prof = data.profile
    person = prof.get("person") or {}
    names = [person.get("name", "")] + list(person.get("aka") or [])
    roles, orgs, titles, urls = set(), set(), set(), {}
    for k in ("experience", "teaching", "lectures", "judging", "service", "organizations", "education"):
        for e in prof.get(k) or []:
            for f in ("role", "degree", "title"):
                if e.get(f):
                    (roles if f == "role" else titles).add(str(e[f]))
            for f in ("organization", "institution"):
                if e.get(f):
                    orgs.add(str(e[f]))
    orgs |= {str(c) for c in prof.get("clients") or []}
    for w in prof.get("recommenders") or []:
        if w.get("organization"):
            orgs.add(str(w["organization"]))
    if person.get("title"):
        roles |= {t.strip() for t in re.split(r"\band\b|,|/", str(person["title"])) if t.strip()}
        roles.add(str(person["title"]))
    if person.get("website"):
        urls[norm_url(person["website"])] = "your website"
    for pr in data.projects:
        titles.add(str(pr.get("title", "")))
        titles |= {str(a) for a in pr.get("aka") or []}
        if pr.get("role"):
            roles.add(str(pr["role"]))
            roles |= {t.strip() for t in re.split(r"\band\b|,|/", str(pr["role"])) if t.strip()}
        for f in ("client", "production_company", "organization", "distributor"):
            if pr.get(f):
                orgs.add(re.sub(r"\s*\(.*?\)", "", str(pr[f])).strip())
        orgs |= {str(c) for c in pr.get("collaborators") or []}
        for f in ("video", "url"):
            if pr.get(f):
                urls[norm_url(pr[f])] = f"{pr.get('title')} ({f})"
        for u in pr.get("background_sources") or []:
            urls[norm_url(u)] = f"{pr.get('title')} (background source)"
        for ev in pr.get("evidence") or []:
            for f in ("title", "source"):
                if ev.get(f):
                    (titles if f == "title" else orgs).add(str(ev[f]))
            if ev.get("url"):
                st = ev.get("status", "approved")
                urls[norm_url(ev["url"])] = f"{pr.get('title')}: {ev.get('source', ev.get('id'))}" + (
                    f" [{st}]" if st != "approved" else "") + (
                    " [about the event, not you]" if event_only(ev) else " [does not name you]" if ev.get("names_applicant") is False else "")
    return {"names": [n for n in names if n], "roles": roles, "orgs": orgs, "titles": titles, "urls": urls}


def known(term: str, pool, strict: bool = False) -> bool:
    """Is term in the records? strict: the term must equal or sit inside a recorded value
    (so "Creative Director" does not match a recorded "Director")."""
    t = HONORIFIC_RE.sub("", term).lower().strip(" .,:;")
    for x in pool:
        x = str(x).lower()
        if len(x) < 3:
            continue
        if t == x or t in x:
            return True
        if not strict and len(x) > 4 and re.search(rf"\b{re.escape(x)}\b", t):
            return True
    return False


def check_url(u: str, timeout: int = 15) -> str:
    import urllib.request
    import urllib.error
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (o1-visa-toolkit link check)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return str(r.status)
    except urllib.error.HTTPError as e:
        return str(e.code)
    except Exception as e:  # DNS, TLS, timeout
        return type(e).__name__


def cmd_verify(data: Data, args) -> None:
    draft = Path(args.draft).expanduser()
    if not draft.exists():
        sys.exit(f"no such file: {draft}")
    text = read_draft(draft)
    fb = fact_base(data)
    sentences = [x for x in SENTENCE_RE.split(text) if x and x.strip()]
    F = []  # (severity, check, detail)

    # 1. links
    seen = set()
    for u in URL_RE.findall(text):
        u = u.rstrip(".,;:")
        n = norm_url(u)
        if n in seen:
            continue
        seen.add(n)
        mine = fb["urls"].get(n)
        status = "" if args.offline else check_url(u)
        bad = status and not status.startswith(("2", "3"))
        if not mine:
            F.append(("WARNING", "Link not in your records", f"{u}" + (f" (HTTP {status})" if status else "") +
                      ". Confirm it is about you and your work."))
        elif "[does not name you]" in mine or "[about the event, not you]" in mine or "candidate]" in mine:
            F.append(("CRITICAL", "Link to evidence you flagged", f"{u} is {mine}."))
        if bad:
            sev = "CRITICAL" if status in ("404", "410", "URLError", "gaierror") else "WARNING"
            F.append((sev, "Link does not load", f"{u} returned {status}. "
                      + ("Fix or replace it." if sev == "CRITICAL" else "The site may block automated checks; open it yourself.")))

    # 2. project mentions: years and roles next to them
    mentions = []
    for pr in data.projects:
        names = [pr.get("title", "")] + list(pr.get("aka") or [])
        names += re.findall(r"[\"\u201c]([^\"\u201d]{4,})[\"\u201d]", str(pr.get("title", "")))
        names = [n for n in names if n and len(n) > 3]
        for snt in sentences:
            if not any(n.lower() in snt.lower() for n in names):
                continue
            mentions.append((pr, snt.strip()))
            yrs = set(YEAR_RE.findall(snt))
            ok = {str(pr.get("year", ""))} | {str(pr.get("date", ""))[:4]}
            for e in pr.get("evidence") or []:
                ok.add(str(e.get("date", ""))[:4])
            wrong = sorted(y for y in yrs if y not in ok)
            if wrong and pr.get("year"):
                F.append(("WARNING", "Year differs from your records",
                          f"\"{snt.strip()[:220]}\" says {', '.join(wrong)}; your records say {pr.get('year')} for {pr.get('title')}."))

    # 3. quoted or italic titles not in the records
    for m in QUOTED_RE.finditer(text):
        t = (m.group(1) or m.group(2) or "").strip()
        if len(t.split()) > 9 or not re.search(r"[A-Z]", t[:1]):
            continue
        if not (known(t, fb["titles"]) or known(t, fb["orgs"]) or known(t, fb["roles"])):
            F.append(("INFO", "Title not in your records", f"\"{t}\". Is this your work, an award or an article about you?"))

    # 4. job titles attributed to the applicant
    for m in ROLE_RE.finditer(text):
        t = m.group(1).strip(" ,.")
        if t and not known(t, fb["roles"], strict=True):
            F.append(("WARNING", "Role not in your records", f"\"...as {t}...\". Your recorded roles: "
                      + "; ".join(sorted(fb["roles"], key=len)[:12])))

    # 5. the applicant's name, spelled differently
    import difflib
    for full in fb["names"]:
        for part in [p for p in full.replace("(", " ").replace(")", " ").split() if len(p) > 3]:
            for w in set(re.findall(r"\b[A-Z][a-z]{3,}\b", text)):
                if w != part and difflib.SequenceMatcher(None, w.lower(), part.lower()).ratio() >= 0.8:
                    F.append(("WARNING", "Name spelling", f"\"{w}\" in the draft; your name is spelled \"{part}\"."))

    # 6. capitalized names the records do not know: a review list, not errors
    vocab = fb["orgs"] | fb["titles"] | fb["roles"] | set(fb["names"])
    counts: dict[str, int] = {}
    for m in CAPS_RE.finditer(text):
        t = m.group(1).strip(" .,")
        if t.lower() in COMMON_CAPS or known(t, vocab) or len(t) < 5:
            continue
        counts[t] = counts.get(t, 0) + 1
    unknown_names = sorted(counts.items(), key=lambda kv: -kv[1])[:80]

    order = {"CRITICAL": 0, "WARNING": 1, "INFO": 2}
    uniq = list(dict.fromkeys(F))
    uniq.sort(key=lambda f: order[f[0]])
    tally = {k: sum(1 for f in uniq if f[0] == k) for k in order}
    R = [f"# Petition check: {draft.name}\n",
         f"Generated {dt.date.today().isoformat()} by `o1 verify` against your records in `{data.root.name}`. "
         "These are mechanical checks. The o1-verify skill reads the draft line by line for the rest. "
         "Not legal advice: raise each finding with your attorney.\n",
         f"**{tally['CRITICAL']} critical, {tally['WARNING']} warnings, {tally['INFO']} to review.**\n",
         "## Findings\n", "| Severity | Check | Detail |", "|---|---|---|"]
    R += [f"| {a} | {b} | {c.replace('|', '/')} |" for a, b, c in uniq] or ["| | | None. |"]
    R += ["\n## Your projects as the draft describes them\n",
          "Check each sentence against your record: the role, the client, the year, and what you did.\n"]
    for pr in data.projects:
        snts = [s for p, s in mentions if p is pr]
        if not snts:
            continue
        who = pr.get("client") or pr.get("production_company") or pr.get("organization") or "?"
        R.append(f"### {pr.get('title')}\n\nYour record: {pr.get('role') or 'role not recorded'}, for {who}, {pr.get('year', 'n.d.')}.\n")
        R += [f"- {s[:400]}" for s in dict.fromkeys(snts)]
        R.append("")
    missing = [pr.get("title") for pr in data.projects if not any(p is pr for p, _ in mentions)]
    if missing:
        R += ["## Your projects the draft does not mention\n"] + [f"- {t}" for t in missing] + [""]
    R += ["## Names the draft uses that your records do not\n",
          "Clients, organizations, productions or people. Most will be fine (the law, USCIS, writers' employers); "
          "check every one that is presented as your client, your project or your employer.\n"]
    R += [f"- {t} ({n})" for t, n in unknown_names] or ["- None."]
    out = data.out_path("verify-report.md")
    out.write_text("\n".join(R) + "\n")
    print(f"wrote {out}: {tally['CRITICAL']} critical, {tally['WARNING']} warnings, {tally['INFO']} to review")


# ---------------------------------------------------------------- research


SITES = {
    "motion": ["artofthetitle.com", "motionographer.com", "stashmedia.tv", "motionawards.com", "behance.net"],
    "film": ["imdb.com", "filmfreeway.com", "letterboxd.com", "cartoonbrew.com", "shortoftheweek.com"],
    "animation": ["cartoonbrew.com", "annecy.org", "animationmagazine.net", "imdb.com"],
    "vfx": ["imdb.com", "befores-afters.com", "cgsociety.org", "fxguide.com", "visualeffectssociety.com"],
    "art": ["artforum.com", "hyperallergic.com", "artsy.net"],
    "interactive": ["fwa.com", "awwwards.com", "thewebbyawards.com"],
}


def plain(value) -> str:
    """A name as people write it: "Example Studio (design studio, New York)" -> "Example Studio"."""
    return re.sub(r"\s*\([^)]*\)", "", str(value or "")).strip()


def employer_of(p: dict) -> str:
    """The employer, when a `client-work` entry is named after a job ("Technical Artist, Example Studio") rather
    than a work; else "". Nobody publishes that title, so research searches the employer instead.
    A title with a quoted name in it (Example Studio "Undertow" Film) is a work."""
    title, role = str(p.get("title") or ""), plain(p.get("role"))
    employer = plain(p.get("client") or p.get("organization") or p.get("production_company"))
    if p.get("kind") != "client-work" or not employer or re.search(r'["\u201c]', title):
        return ""
    named = [x for x in (employer, role) if x and re.search(rf"(?<!\w){re.escape(x)}(?!\w)", title, re.I)]
    return employer if named else ""


def employer_queries(name: str, p: dict, employer: str) -> list[str]:
    """Find credits that name the applicant, then each client project, then the employer's reputation."""
    q = [f'"{name}" "{employer}"',
         f'"{employer}" credits OR "case study" OR "behind the scenes"']
    for c in dict.fromkeys(plain(c) for c in p.get("collaborators") or []):
        if c and c.lower() != employer.lower():
            q += [f'"{employer}" "{c}"', f'"{name}" "{c}"']
    q += [f'"{employer}" award OR winner OR finalist OR shortlist',
          f'"{employer}" interview OR profile OR feature']
    return q + [f'site:{site} "{employer}"' for site in SITES.get(p.get("discipline", ""), [])]


def site_names(person: dict) -> list[str]:
    """Names a person's own domain might use: each name they go by, plus each artist first name with their surname
    (Mara Ellison, who signs work "MoPaper": maraellison, mopaper, moellison)."""
    flat = lambda s: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())
    legal = plain(person.get("name"))
    surname = flat(legal.split()[-1]) if len(legal.split()) > 1 else ""
    out = []
    for n in [legal] + [plain(a) for a in person.get("aka") or []]:
        out.append(flat(n))
        words = re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])|[^\W\d_]+", n)
        if surname and words:
            out.append(flat(words[0]) + surname)
    return [x for x in dict.fromkeys(out) if len(x) > 3]


def find_sites(data: Data) -> list[str]:
    """The first section of the research file: find every site and profile before searching projects."""
    person, sources = data.profile.get("person") or {}, data.profile.get("sources") or {}
    links = [str(u) for u in [person.get("website"), *(sources.get("links") or [])] if u]
    hosts = list(dict.fromkeys(h for h in (re.sub(r"^(https?://)?(www\.)?", "", u).split("/")[0].lower() for u in links) if h))
    shared = r"(^|\.)(instagram|linkedin|vimeo|youtube|behance|artstation|imdb|facebook|twitter|x|tiktok|therookies|linktr)\.(com|co|net|ee)$"
    own = [h for h in hosts if not re.search(shared, h)]
    known = {h.split(".")[0] for h in own}
    names = [n for n in dict.fromkeys([person.get("name"), *(person.get("aka") or [])]) if n]
    jobs = list(dict.fromkeys(plain(e.get("organization")) for e in data.profile.get("experience") or [] if e.get("organization")))
    md = ["## First: find every site they have\n",
          "People often have a second portfolio, and the professional work may be on it. Do this before the projects, and add "
          "what you find to `sources.links` and new names to `person.aka` in profile.yaml, then run `o1 research` again.\n",
          f"Already known: {', '.join(hosts) or 'none'}\n"]
    md += [f'- `"{n}" portfolio OR website OR reel`' for n in names]
    md += [f'- `"{n}" "{j}"`' for n in names for j in jobs[:4]]
    md += [f"- `site:{h}` (pages the menu doesn't link to; also open {h}/sitemap.xml)" for h in own]
    guesses = [f"{s}.{tld}" for s in site_names(person) for tld in ("com", "net") if f"{s}.{tld}" not in own]
    if guesses:
        md.append(f"- Open, in case one is theirs: {', '.join(guesses)}")
    md += ["- The links on each profile: Instagram bio, LinkedIn contact info, Vimeo and Behance About pages",
           "\nOther people share names. Count a site as theirs only when two facts match, such as school, employer, "
           "project or a link from a profile you already trust. Note the ones that are someone else.\n"]
    return md


def cmd_research(data: Data, args) -> None:
    name = (data.profile.get("person") or {}).get("name", "")
    md = [f"# Press and award search queries: {name}\n",
          "Run each query, open every promising result, and add real finds to the project file with `status: candidate`. "
          "Note any query you skipped or that was blocked: an empty or refused search is not proof that nothing exists.\n"]
    md += find_sites(data)
    for p in data.projects:
        t = p.get("title", p["id"])
        employer = employer_of(p)
        aka = ([] if employer else [t]) + list(p.get("aka") or [])
        client = p.get("client", "")
        q = employer_queries(name, p, employer) if employer else []
        for title in aka:
            q += [f'"{title}" {client}'.strip(),
                  f'"{title}" award OR winner OR finalist OR shortlist OR "honorable mention"',
                  f'"{title}" festival OR "official selection" OR screening',
                  f'"{name}" "{title}"']
        if not employer:
            q += [f'site:{site} "{t}"' for site in SITES.get(p.get("discipline", ""), [])]
            q += [f'"{t}" "{coll}"' for coll in p.get("collaborators") or []]
        known = [ev.get("source") for ev in p.get("evidence") or []]
        md.append(f"## {t} ({p.get('year', '')})\n")
        if known:
            md.append(f"Already logged: {', '.join(k for k in known if k)}\n")
        md += [f"- `{x}`" for x in dict.fromkeys(q)]
        md.append("")
    todo = list(dict.fromkeys(str((outlet_for(data, ex) or {}).get("name") or ex.ev.get("source", "")) for ex in
                              data.exhibits(statuses=("approved", "candidate")) if needs_outlet(ex) and outlet_gap(data, ex)))
    if todo:
        md.append("## Outlets that still need proof of reach\n")
        md.append("Record what you find under `outlets` in profile.yaml. See docs/11-outlet-proof.md.\n")
        for o in todo:
            md += [f'- `"{o}" media kit OR "advertise with us"`', f'- `"{o}" circulation OR readership OR "monthly visitors" OR subscribers`']
        md.append("")
    md.append("## About you, not one project\n")
    md += [f"- `\"{name}\" interview`", f"- `\"{name}\" juror OR jury OR judge`", f"- `\"{name}\" speaker OR panel OR talk`"]
    (data.out_path("research-queries.md")).write_text("\n".join(md) + "\n")
    print(f"wrote {data.out_path('research-queries.md')}")


# ------------------------------------------------------------------- shots

# Removes fixed or sticky overlays (cookie banners, newsletter popups, chat
# widgets) so they do not cover the article. Runs before each capture.
CLEAN_JS = """
document.querySelectorAll('#onetrust-consent-sdk, .qc-cmp2-container, #qc-cmp2-container, #didomi-host, [id^="sp_message_container"], .fc-consent-root, #CybotCookiebotDialog, #usercentrics-root, .truste_overlay, .truste_box_overlay').forEach(el => el.remove());
document.querySelectorAll('body *').forEach(el => {
  const s = getComputedStyle(el);
  if (s.position !== 'fixed' && s.position !== 'sticky') return;
  const bg = s.backgroundColor.match(/rgba\\([^)]*,\\s*([\\d.]+)\\)/);
  const dim = (bg && +bg[1] > 0 && +bg[1] < 1) || +s.opacity < 1;  // a translucent full-screen backdrop
  if (el.offsetHeight < innerHeight * 0.9 || dim) el.remove();
});
document.body.classList.remove('modal-open', 'no-scroll', 'noscroll', 'overflow-hidden');
document.documentElement.style.overflow = 'visible';
document.body.style.overflow = 'visible';
""".strip()


# Removes common ad slots and their empty containers. Cosmetic only: the page's
# own text, masthead and URL stay, which is what an evidence capture must show.
AD_JS = """
(() => {
  const sel = [
    'ins.adsbygoogle', '.adsbygoogle', '[id^="google_ads"]', '[id^="div-gpt-ad"]', '[id*="gpt-ad"]',
    '[data-google-query-id]', '[data-ad]', '[data-ad-slot]', '[data-adunit]', '[data-ad-unit]',
    '.ad', '.ads', '.ad-slot', '.ad-unit', '.ad-container', '.ad-wrapper', '.advert', '.advertisement',
    '[class*="ad-slot"]', '[class*="adSlot"]', '[class*="AdSlot"]', '[class*="ad-banner"]', '[class*="ad-leaderboard"]',
    '[id*="taboola"]', '[class*="taboola"]', '[id*="outbrain"]', '[class*="outbrain"]', '.OUTBRAIN',
    '[aria-label="Advertisement"]', '[aria-label="advertisement"]',
    'iframe[src*="doubleclick"]', 'iframe[src*="googlesyndication"]', 'iframe[src*="amazon-adsystem"]',
    'iframe[id*="google_ads"]', 'iframe[name*="google_ads"]'
  ].join(',');
  document.querySelectorAll(sel).forEach(el => el.remove());
  // "Advertisement" labels left behind on their own
  document.querySelectorAll('body *').forEach(el => {
    if (el.children.length === 0 && /^\\s*(advertisement|sponsored|ad)\\s*$/i.test(el.textContent)) el.remove();
  });
})();
""".strip()


# Wraps the first match of the evidence's `quote` in a yellow highlight.
HIGHLIGHT_JS = """
(() => {
  const q = __QUOTE__.toLowerCase();
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = w.nextNode());) {
    const i = n.textContent.toLowerCase().indexOf(q);
    if (i < 0) continue;
    const r = document.createRange();
    r.setStart(n, i); r.setEnd(n, i + q.length);
    const m = document.createElement('mark');
    m.style.cssText = 'background:#ffe14d;outline:2px solid #e0b800;';
    r.surroundContents(m);
    return;
  }
})();
""".strip()


def cmd_shots(data: Data, args, quiet: bool = False) -> None:
    entries = []
    for ex in data.exhibits():
        cap = ex.ev.get("capture") or {}
        url = cap.get("url") or ex.ev.get("url")
        if not url or cap.get("skip") or ex.ev.get("files"):
            continue
        e = {"url": url, "output": data.shot_path(ex.key), "width": cap.get("width", 1280), "wait": cap.get("wait", 2000)}
        js = CLEAN_JS
        if cap.get("ads") != "keep":
            js += "\n" + AD_JS
        if cap.get("hide"):  # site-specific selectors to remove, e.g. [".newsletter", "#related"]
            hide = cap["hide"] if isinstance(cap["hide"], list) else [cap["hide"]]
            js += "\ndocument.querySelectorAll(" + json.dumps(", ".join(hide)) + ").forEach(el => el.remove());"
        if ex.ev.get("quote"):
            js += "\n" + HIGHLIGHT_JS.replace("__QUOTE__", json.dumps(str(ex.ev["quote"])[:80]))
        if cap.get("javascript"):
            js += "\n" + cap["javascript"]
        e["javascript"] = js
        if cap.get("selector"):
            e["selector"] = cap["selector"]
            e["padding"] = cap.get("padding", 24)
        entries.append(e)
    for o in used_outlets(data):  # the page that proves each outlet's reach
        cap = o.get("capture") or {}
        if not o.get("reach_source") or o.get("files") or cap.get("skip"):
            continue
        js = CLEAN_JS
        if o.get("quote"):
            js += "\n" + HIGHLIGHT_JS.replace("__QUOTE__", json.dumps(str(o["quote"])[:80]))
        e = {"url": cap.get("url") or o["reach_source"], "output": data.shot_path(outlet_key(o)),
             "width": cap.get("width", 1280), "wait": cap.get("wait", 2000), "javascript": js}
        if cap.get("selector"):
            e.update(selector=cap["selector"], padding=cap.get("padding", 24))
        entries.append(e)
    (data.root / "evidence").mkdir(exist_ok=True)
    (data.out_path("shots.yml")).write_text(yaml.safe_dump(entries, sort_keys=False, width=1000))
    if quiet:
        return
    print(f"wrote {data.out_path('shots.yml')} ({len(entries)} pages)")
    print(f"next:  uv run scripts/o1.py capture {data.root}   (or: cd {data.root} && uvx shot-scraper multi out/exhibits/shots.yml --no-clobber)")
    print("first time only:  uvx shot-scraper install")


def cmd_capture(data: Data, args) -> None:
    """Capture every page one at a time, so one failing site does not stop the rest."""
    import subprocess

    cmd_shots(data, args, quiet=True)
    entries = yaml.safe_load((data.out_path("shots.yml")).read_text()) or []
    base = ["shot-scraper"] if shutil.which("shot-scraper") else ["uvx", "shot-scraper"]
    ok, skipped, failed, suspect = [], [], [], []
    for i, e in enumerate(entries, 1):
        out = data.root / e["output"]
        if out.exists() and not args.force:
            skipped.append(e)
            continue
        cmd = base + ["shot", e["url"], "-o", str(out), "--width", str(e.get("width", 1280)),
                      "--wait", str(e.get("wait", 2000)), "--timeout", str(args.timeout), "--fail", "-j", e.get("javascript", "")]
        if e.get("selector"):
            cmd += ["-s", e["selector"], "--padding", str(e.get("padding", 24))]
        print(f"[{i}/{len(entries)}] {e['url']}", flush=True)
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0 and out.exists():
            ok.append(e)
            if out.stat().st_size < 25_000:  # error, bot-check and blank pages are tiny
                suspect.append(e)
                print("    check: very small capture, may be an error or bot-check page", flush=True)
        else:
            lines = [l.strip() for l in r.stderr.strip().splitlines() if l.strip()]
            errs = [l for l in lines if "Error" in l or "error" in l]
            msg = (errs or lines or ["unknown error"])[-1]
            msg = msg.split("Error: ", 1)[-1]
            failed.append((e, msg[:200]))
            print(f"    failed: {msg[:120]}", flush=True)
    report = [f"# Capture report", "", f"{len(ok)} captured, {len(skipped)} already present, {len(failed)} failed.", ""]
    if failed:
        report += ["## Capture these by hand", "",
                   "Open each page in your browser, take a full-page screenshot (FireShot, GoFullPage), and save it",
                   "under the file name shown. Or retry with a longer `capture.wait`, or `uv run scripts/o1.py capture --force`.", ""]
        def hint(msg):
            if any(k in msg for k in ("404", "410", "NAME_NOT_RESOLVED", "CERT_")):
                return "page is gone or broken: find an archived copy at https://web.archive.org/web/*/" 
            if any(k in msg for k in ("500", "502", "503", "504")):
                return "site error: open it in your own browser; if it fails there too, find an archived copy at https://web.archive.org/web/*/"
            if any(k in msg for k in ("403", "429", "HTTP2_PROTOCOL", "Timeout")):
                return "site blocks automated browsers: capture it by hand in your own browser"
            return "retry later, or capture by hand"
        report += [f"- [ ] {e['url']}\n  save as `{e['output']}`\n  error: {msg}\n  fix: {hint(msg)}"
                   + (e['url'] if hint(msg).endswith("/*/") else "") for e, msg in failed]
    if suspect:
        report += ["", "## Check these", "",
                   "Captured, but the image is very small. Sites often answer automated browsers with an error,",
                   "a bot check (Cloudflare \"Verifying your browser\") or a page whose content has not loaded yet.",
                   "Open each file. If it is not the real page, delete it and capture by hand, or raise `capture.wait`.", ""]
        report += [f"- [ ] `{e['output']}`\n  {e['url']}" for e in suspect]
    (data.out_path("capture-report.md")).write_text("\n".join(report) + "\n")
    print(f"\n{len(ok)} captured, {len(skipped)} already present, {len(failed)} failed. See {data.out_path('capture-report.md')}")


# --------------------------------------------------------------- portfolio

PAGE_W_IN, IMG_H_IN = 7.3, 8.0  # usable image box on a Letter page with 0.6in margins

# Facts shown on a project's cover page, in this order.
COVER_FACTS = [
    ("date", "Date"), ("year", "Year"), ("role", "Role"), ("client", "Client"),
    ("organization", "Organization"), ("production_company", "Production company"),
    ("distributor", "Distributor"), ("awarding_body", "Awarding body"),
    ("format", "Format"), ("credit", "Credit"), ("video", "Video"),
]
KIND_LABEL = {"project": "Project", "award": "Award", "article": "Article", "talk": "Talk",
              "workshop": "Workshop", "panel": "Panel", "client-work": "Client work"}


def slice_capture(src: Path, dest_dir: Path, max_pages: int, crop: list | None) -> list[Path]:
    """Cut a tall full-page screenshot into page-sized pieces."""
    from PIL import Image

    img = Image.open(src)
    img = img.convert("RGB") if img.mode not in ("RGB", "L") else img
    if crop:
        top, bottom = crop[0], crop[1] if len(crop) > 1 and crop[1] else img.height
        img = img.crop((0, top, img.width, min(bottom, img.height)))
    slice_h = int(img.width * IMG_H_IN / PAGE_W_IN)
    if img.height <= slice_h * 1.5:  # scans and short pages: shrink to fit one page
        slice_h = img.height
    out = []
    for i, y in enumerate(range(0, img.height, slice_h)):
        if i >= max_pages:
            break
        piece = img.crop((0, y, img.width, min(y + slice_h, img.height)))
        if piece.height < 40:
            break
        p = dest_dir / f"{src.stem}_{i + 1}.jpg"
        piece.save(p, quality=88)
        out.append(p)
    return out


def accessed(ex: Exhibit, cap_file: Path | None) -> str:
    if "accessed" in ex.ev:  # left blank: an older screenshot whose date is not known, so print none
        return nice_date(ex.ev["accessed"]) if ex.ev["accessed"] else ""
    if cap_file and ex.ev.get("url"):
        return dt.date.fromtimestamp(cap_file.stat().st_mtime).strftime("%B %-d, %Y")
    return ""


def citation(ex: Exhibit, cap_file: Path | None) -> str:
    """Chicago-style citation for any evidence item. *x* marks italics."""
    ev = ex.ev
    title = ev.get("title", "")
    if ev.get("result") and ev.get("type") in ("award", "nomination", "festival", "screening", "exhibition"):
        title = f"{title} ({ev['result']})" if title else ev["result"]
    parts = []
    if ev.get("author"):
        parts.append(f"{ev['author']}.")
        if title:
            parts.append(f"“{title}.”")
        tail = f"*{ev.get('source', '')}*"
    else:
        parts.append(f"{ev.get('source', '')}.")
        tail = ""
    rest = [nice_date(ev["date"])] if ev.get("date") else []
    if ev.get("pages"):
        rest.append(str(ev["pages"]))
    if tail:  # Publication, date, pages.
        parts.append(", ".join([tail] + rest) + ".")
    elif title:  # “Title,” date.  (Chicago puts the comma inside the quotes)
        parts.append(f"“{title},” " + ", ".join(rest) + "." if rest else f"“{title}.”")
    elif rest:
        parts.append(", ".join(rest) + ".")
    acc = accessed(ex, cap_file)
    if acc:
        parts.append(f"Accessed {acc}.")
    if ev.get("url"):
        parts.append(ev["url"])
    return " ".join(parts)


def italics_html(text: str) -> str:
    out = []
    for i, chunk in enumerate(text.split("*")):
        out.append(f"<i>{html.escape(chunk)}</i>" if i % 2 else html.escape(chunk))
    return "".join(out)


def stills_for(data: Data, proj: dict) -> list[Path]:
    files = [data.root / f for f in proj.get("stills") or []]
    if not files:
        files = sorted((data.root / "evidence" / "stills").glob(f"{proj['id']}-*"))
    if not files:  # moved into a section of the CV folder
        files = [p for name, p in sorted(data.filed.items()) if re.fullmatch(re.escape(proj["id"]) + r"-\d+", p.stem)]
    return [f for f in files if f.exists() and f.suffix.lower() in IMAGE_EXT]


VIEWER_CSS = """
@media screen {
  html { background: #d9d9d6; }
  body { padding: 24px 0 84px; }
  .page { width: 8.5in; height: 11in; min-height: 11in; padding: 0.6in; margin: 0 auto 24px;
          background: #fff; box-shadow: 0 2px 14px rgba(0,0,0,.18); zoom: var(--fit, 1); scroll-margin-top: 24px; }
  body.outlined { padding-left: 290px; }
  .outline { display: none; position: fixed; inset: 0 auto 0 0; width: 290px; z-index: 9; overflow-y: auto;
             padding: 18px 10px 90px; background: #f6f6f4; border-right: 1px solid #c9c9c5; color: #222;
             font: 13px/1.35 Helvetica, Arial, sans-serif; }
  body.outlined .outline { display: block; }
  .outline a { display: block; padding: 5px 10px; border-radius: 6px; color: inherit; text-decoration: none; }
  .outline a:hover { background: #e6e6e2; }
  .outline .l0 { margin-top: 14px; font-weight: 600; }
  .outline .l0:first-child { margin-top: 0; }
  .outline .l1 { margin-left: 8px; }
  .outline .l2 { display: none; margin-left: 22px; font-size: 12px; color: #555; }
  .outline .l2.open { display: block; }
  .outline .gap::after { content: ' missing'; color: #b3261e; font-weight: 600; }
  .outline a.in { font-weight: 600; }
  .outline a[aria-current] { background: #222; color: #fff; }
  .outline a[aria-current].gap::after { color: #ffb4ab; }
  .page.cover { height: auto; }
  body.paged .page { display: none; margin: 0 auto; }
  body.paged .page.on { display: flex; }
  .viewer-bar { position: fixed; left: 50%; bottom: 18px; transform: translateX(-50%); z-index: 10;
                display: flex; gap: 6px; align-items: center; padding: 6px 8px; border-radius: 999px;
                background: rgba(20,20,20,.88); color: #fff; font: 13px/1 Helvetica, Arial, sans-serif;
                box-shadow: 0 4px 18px rgba(0,0,0,.25); user-select: none; max-width: calc(100vw - 12px); white-space: nowrap; }
  .viewer-bar button { all: unset; cursor: pointer; padding: 7px 12px; border-radius: 999px; }
  .viewer-bar button:hover { background: rgba(255,255,255,.16); }
  .viewer-bar input { width: 3.2em; text-align: right; font: inherit; color: #fff; background: transparent;
                      border: 1px solid rgba(255,255,255,.3); border-radius: 6px; padding: 4px 5px; }
}
@media screen and (max-width: 480px) { .viewer-bar { gap: 0; } .viewer-bar button { padding: 7px 8px; } .viewer-bar [data-go=first], .viewer-bar [data-go=last] { display: none; } }
@media screen and (max-width: 900px) {  /* small windows: the outline opens over the page */
  body.outlined { padding-left: 0; }
  .outline { box-shadow: 0 0 24px rgba(0,0,0,.3); }
}
@media print { .viewer-bar, .outline { display: none; } }
"""

VIEWER_JS = """
(() => {
  const pages = [...document.querySelectorAll('.page')];
  if (!pages.length) return;
  const bar = document.createElement('div');
  bar.className = 'viewer-bar';
  bar.innerHTML = '<button data-go="first" title="First (Home)">&laquo;</button>' +
    '<button data-go="prev" title="Previous (&larr;)">&lsaquo; Prev</button>' +
    '<span><input aria-label="Page"> / ' + pages.length + '</span>' +
    '<button data-go="next" title="Next (&rarr;)">Next &rsaquo;</button>' +
    '<button data-go="last" title="Last (End)">&raquo;</button>' +
    '<button data-go="mode" title="Toggle paged / scroll (S)">Show all</button>' +
    '<button data-go="outline" title="Show or hide the outline (O)">Outline</button>';
  document.body.appendChild(bar);
  // Outline: projects, and the exhibits of the project you are in.
  const nav = document.createElement('nav');
  nav.className = 'outline';
  nav.setAttribute('aria-label', 'Outline');
  const links = [];
  pages.forEach((p, k) => {
    if (!p.dataset.outline) return;
    const add = (text, level, gap) => {
      const a = document.createElement('a');
      a.href = '#' + (k + 1);
      a.textContent = text;
      a.className = 'l' + level + (gap ? ' gap' : '');
      links.push({ a, page: k, level });
      nav.appendChild(a);
    };
    if (p.dataset.group) add(p.dataset.group, 0);  // a header with no page of its own
    add(p.dataset.outline, +p.dataset.level, p.querySelector('.missing'));
  });
  document.body.appendChild(nav);
  const wide = () => innerWidth > 900;
  const mark = () => {
    let at = -1, proj = -1;
    links.forEach((l, n) => { if (l.page <= i) { at = n; if (l.level < 2) proj = n; } });
    links.forEach((l, n) => {
      let parent = n;
      while (parent > 0 && links[parent].level === 2) parent--;
      l.a.classList.toggle('open', l.level === 2 && parent === proj);
      l.a.classList.toggle('in', n === proj);
      if (n === at) l.a.setAttribute('aria-current', 'page'); else l.a.removeAttribute('aria-current');
    });
    if (at >= 0 && document.body.classList.contains('outlined')) {
      const a = links[at].a, top = a.offsetTop;
      if (top < nav.scrollTop || top + a.offsetHeight > nav.scrollTop + nav.clientHeight - 90) nav.scrollTop = top - 120;
    }
  };
  const box = bar.querySelector('input'), mode = bar.querySelector('[data-go=mode]');
  let i = Math.min(Math.max((parseInt(location.hash.slice(1)) || 1) - 1, 0), pages.length - 1);
  const fit = () => {  // scale a whole page into the window in paged mode
    const px = 96 * 11, room = innerHeight - 120;
    const side = wide() && document.body.classList.contains('outlined') ? 290 : 0;
    const across = (innerWidth - side - 32) / (96 * 8.5);
    document.body.style.setProperty('--fit', document.body.classList.contains('paged') ? Math.min(1, room / px, across) : Math.min(1, across));
  };
  const setOutline = on => {
    document.body.classList.toggle('outlined', on);
    fit(); mark();
  };
  const show = n => {
    i = Math.min(Math.max(n, 0), pages.length - 1);
    pages.forEach((p, k) => p.classList.toggle('on', k === i));
    box.value = i + 1;
    history.replaceState(null, '', '#' + (i + 1));
    if (document.body.classList.contains('paged')) scrollTo(0, 0); else pages[i].scrollIntoView();
    mark();
  };
  nav.addEventListener('click', ev => {
    const a = ev.target.closest('a');
    if (!a) return;
    ev.preventDefault();
    if (!wide()) setOutline(false);
    show(parseInt(a.getAttribute('href').slice(1)) - 1);
  });
  addEventListener('scroll', () => {  // keep the outline in step when scrolling through all pages
    if (document.body.classList.contains('paged')) return;
    let n = 0;
    pages.forEach((p, k) => { if (p.getBoundingClientRect().top < innerHeight / 3) n = k; });
    if (n !== i) { i = n; box.value = i + 1; mark(); }
  }, { passive: true });
  const setPaged = on => {
    document.body.classList.toggle('paged', on);
    mode.textContent = on ? 'Show all' : 'Pages';
    fit(); show(i);
  };
  bar.addEventListener('click', ev => {
    const go = ev.target.closest('button')?.dataset.go;
    if (go === 'first') show(0); else if (go === 'prev') show(i - 1);
    else if (go === 'next') show(i + 1); else if (go === 'last') show(pages.length - 1);
    else if (go === 'mode') setPaged(!document.body.classList.contains('paged'));
    else if (go === 'outline') setOutline(!document.body.classList.contains('outlined'));
  });
  box.addEventListener('change', () => show((parseInt(box.value) || 1) - 1));
  addEventListener('keydown', ev => {
    if (ev.target === box) return;
    const k = ev.key;
    if (k === 'ArrowRight' || k === 'PageDown' || (k === ' ' && document.body.classList.contains('paged'))) { show(i + 1); ev.preventDefault(); }
    else if (k === 'ArrowLeft' || k === 'PageUp') { show(i - 1); ev.preventDefault(); }
    else if (k === 'Home') show(0); else if (k === 'End') show(pages.length - 1);
    else if (ev.metaKey || ev.ctrlKey || ev.altKey) return;
    else if (k === 's' || k === 'S') setPaged(!document.body.classList.contains('paged'));
    else if (k === 'o' || k === 'O') setOutline(!document.body.classList.contains('outlined'));
  });
  addEventListener('resize', fit);
  addEventListener('hashchange', () => show((parseInt(location.hash.slice(1)) || 1) - 1));
  setOutline(wide());
  setPaged(true);
})();
"""

CSS = """
@page { size: Letter; margin: 0.6in; }
* { box-sizing: border-box; }
body { margin: 0; font: 10.5pt/1.4 'Times New Roman', Times, serif; color: #111; }
.page { height: 9.8in; break-after: page; display: flex; flex-direction: column; overflow: hidden; }
.page:last-child { break-after: auto; }
.kicker { font: 600 8.5pt/1.2 'Times New Roman', Times, serif; letter-spacing: .08em; text-transform: uppercase; color: #555; }
.title { justify-content: center; }
.title h1 { font-size: 26pt; margin: 0 0 .1in; }
.title p { font-size: 12pt; margin: .04in 0; }
.cover { height: auto; min-height: 9.8in; overflow: visible; padding: .5in .4in 0; }
.cover h2 { font-size: 22pt; margin: .08in 0 .18in; }
.cover h3 { font: 600 9pt 'Times New Roman', Times, serif; letter-spacing: .06em; text-transform: uppercase; color: #555; margin: .2in 0 .05in; }
.cover dl { display: grid; grid-template-columns: 1.4in 1fr; gap: .04in .15in; margin: 0 0 .1in; }
.cover dt { font: 600 9pt 'Times New Roman', Times, serif; color: #555; }
.cover dd { margin: 0; word-break: break-word; }
.cover p { margin: 0 0 .08in; }
.cover ol { padding-left: .25in; margin: 0; }
.draft { font: 600 8pt 'Times New Roman', Times, serif; color: #a15c00; background: #fff1cc; padding: 1px 5px; margin-left: 6px; letter-spacing: 0; text-transform: none; }
.head { border-bottom: 1px solid #111; padding-bottom: .08in; margin-bottom: .14in; }
.head .cite { font-size: 10pt; line-height: 1.35; margin-top: .04in; word-break: break-word; }
.head .meta { font: 8.5pt/1.35 'Times New Roman', Times, serif; color: #333; margin-top: .04in; }
.shot { flex: 1; min-height: 0; display: flex; justify-content: center; align-items: flex-start; }
.shot img { max-width: 100%; max-height: 100%; object-fit: contain; border: 1px solid #bbb; }
.stills { flex: 1; min-height: 0; display: grid; grid-template-columns: 1fr 1fr; align-content: start; gap: .12in; }
.stills img { width: 100%; height: auto; max-height: 2.8in; object-fit: contain; border: 1px solid #ccc; }
.missing { flex: 1; border: 2px dashed #c33; color: #c33; display: flex; align-items: center; justify-content: center; font: 12pt/1.7 'Times New Roman', Times, serif; text-align: center; }
table { border-collapse: collapse; width: 100%; font: 8.5pt/1.3 'Times New Roman', Times, serif; }
td, th { border-bottom: 1px solid #ddd; padding: 3px 4px; text-align: left; vertical-align: top; }
"""


def portfolio_model(data: Data, max_pages: int):
    """[(project, [(exhibit, slices, first_capture)], stills)], in portfolio order"""
    assets = data.out_path("portfolio_assets")
    assets.mkdir(exist_ok=True)
    for old in assets.glob("*.jpg"):
        old.unlink()
    exs = data.exhibits()
    shown: list[dict] = []
    model: list = []
    for proj in data.projects:
        items = []
        for ex in (x for x in exs if x.project is proj):
            caps = data.captures(ex)
            cap = ex.ev.get("capture") or {}
            pieces = []
            for c in caps:
                pieces += slice_capture(c, assets, cap.get("max_pages", max_pages), cap.get("crop"))
            items.append((ex, pieces, caps[0] if caps else None))
            o = outlet_for(data, ex) if needs_outlet(ex) else None
            if o and o.get("reach") and o not in shown:  # once, after the first exhibit from that outlet
                shown.append(o)
                ocap = o.get("capture") or {}
                for c in outlet_captures(data, o):
                    ex.outlet_pieces += slice_capture(c, assets, ocap.get("max_pages", 1), ocap.get("crop"))
        stills = []
        for src in stills_for(data, proj):
            from PIL import Image

            im = Image.open(src).convert("RGB")
            im.thumbnail((1600, 1600))
            dst = assets / f"still_{proj['id']}_{src.stem}.jpg"
            im.save(dst, quality=88)
            stills.append(dst)
        if not items and not stills:
            continue
        model.append((proj, items, stills))
    return model


def outline_attr(level: int, label: str, group: str = "") -> str:
    """Marks a page for the outline beside the portfolio web page: 0 top level, 1 project, 2 exhibit.
    `group` is a header to put above it."""
    return f" data-level='{level}' data-outline='{html.escape(label)}'" + (f" data-group='{html.escape(group)}'" if group else "")


def cover_html(proj: dict, items, e, group: str = "") -> str:
    drafts = set(proj.get("drafts") or [])
    mark = lambda f: "<span class='draft'>Draft, needs review</span>" if f in drafts else ""
    kind = KIND_LABEL.get(proj.get("kind", "project"), str(proj.get("kind", "Project")).title())
    facts = [(label, proj.get(k)) for k, label in COVER_FACTS if proj.get(k)]
    if proj.get("date") and proj.get("year"):
        facts = [f for f in facts if f[0] != "Year"]
    out = [f"<section class='page cover'{outline_attr(1, str(proj.get('title', '')), group)}><div class='kicker'>{e(kind)}</div><h2>{e(str(proj.get('title', '')))}</h2><dl>"]
    out += [f"<dt>{label}</dt><dd>{e(nice_date(v) if label == 'Date' else str(v))}</dd>" for label, v in facts]
    out.append("</dl>")
    if proj.get("description"):
        label = "Award description" if proj.get("kind") == "award" else "Description"
        out.append(f"<h3>{label}{mark('description')}</h3><p>{e(proj['description'])}</p>")
    if proj.get("background"):
        out.append(f"<h3>Background information{mark('background')}</h3>")
        out += [f"<p>{e(para)}</p>" for para in str(proj["background"]).strip().split("\n\n")]
        if proj.get("background_sources"):
            out.append("<p class='meta' style='font:8pt Times New Roman,Times,serif;color:#555'>Sources: "
                       + "; ".join(e(u) for u in proj["background_sources"]) + "</p>")
    if items:
        out.append("<h3>Exhibits</h3><ul>")
        out += [f"<li>{e(ex.ev.get('source', ''))}{(' ' + DASH + ' ' + e(ex.ev['title'])) if ex.ev.get('title') else ''}</li>"
                for ex, _, _ in items]
        out.append("</ul>")
    out.append("</section>")
    return "".join(out)


def cmd_portfolio(data: Data, args) -> None:
    model = portfolio_model(data, args.max_pages)
    person = data.profile.get("person") or {}
    e = html.escape
    H = [f"<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'><title>{e(person.get('name', ''))} {DASH} Evidence Portfolio</title><style>{CSS}{VIEWER_CSS}</style></head><body>"]
    H.append(f"<section class='page title'{outline_attr(0, 'Title page')}><h1>{e(person.get('name', ''))}</h1>"
             f"<p>{e(person.get('title', ''))}</p><p>Supporting evidence portfolio, O-1B petition</p>"
             f"<p>{dt.date.today().strftime('%B %Y')}</p></section>")
    for n, (proj, items, stills) in enumerate(model):
        H.append(cover_html(proj, items, e, group="Projects" if n == 0 else ""))
        for i in range(0, len(stills), 6):
            cap = proj.get("stills_caption", "Selected stills")
            vid = f"<div class='meta'>{e(proj['video'])}</div>" if proj.get("video") else ""
            H.append(f"<section class='page'><div class='head'><div class='kicker'>{e(str(proj.get('title', '')))}</div>"
                     f"<div class='cite'>{e(cap)}</div>{vid}</div><div class='stills'>"
                     + "".join(f"<img src='portfolio_assets/{s.name}'>" for s in stills[i:i + 6]) + "</div></section>")
        for ex, pieces, first in items:
            cite = italics_html(citation(ex, first))
            meta = []
            if ex.ev.get("quote"):
                meta.append(f"Quote: “{e(ex.ev['quote'])}”")
            if ex.ev.get("note"):
                meta.append(e(ex.ev["note"]))
            o = outlet_for(data, ex) if needs_outlet(ex) else None
            if o and o.get("reach"):
                meta.append(e(outlet_line(o)))
            total = max(len(pieces), 1)
            for i in range(total):
                part = f" ({i + 1}/{total})" if total > 1 else ""
                mark = outline_attr(2, str(ex.ev.get('source', ''))) if i == 0 else ""
                H.append(f"<section class='page'{mark}><div class='head'><div class='kicker'>{e(str(ex.project.get('title', '')))} · {e(ex.ev.get('type', ''))}{part}</div>"
                         f"<div class='cite'>{cite}</div>" + (f"<div class='meta'>{'<br>'.join(meta)}</div>" if meta else "") + "</div>")
                if pieces:
                    H.append(f"<div class='shot'><img src='portfolio_assets/{pieces[i].name}'></div>")
                else:
                    H.append(f"<div class='missing'><div>Capture missing.<br>Save a full-page screenshot as<br><code>evidence/{e(ex.key)}.png</code><br>"
                             "or run <code>o1 capture</code>. See <code>out/exhibits/capture-report.md</code>.</div></div>")
                H.append("</section>")
            for i, piece in enumerate(ex.outlet_pieces):
                part = f" ({i + 1}/{len(ex.outlet_pieces)})" if len(ex.outlet_pieces) > 1 else ""
                H.append(f"<section class='page'><div class='head'><div class='kicker'>{e(str(ex.ev.get('source', '')))} · proof of outlet reach{part}</div>"
                         f"<div class='cite'>{e(outlet_line(o))}</div></div><div class='shot'><img src='portfolio_assets/{piece.name}'></div></section>")
    H.append(f"<script>{VIEWER_JS}</script></body></html>")
    (data.out_path("portfolio.html")).write_text("\n".join(H))
    print(f"wrote {data.out_path('portfolio.html')}")
    if not args.no_docx:
        portfolio_docx(data, model)
        print(f"wrote {data.out_path('portfolio.docx')} (upload to Google Drive to edit as a Google Doc)")
    print(f"PDF:   cd {data.out / 'portfolio'} && uvx shot-scraper pdf portfolio.html -o portfolio.pdf --format letter --print-background")


def portfolio_docx(data: Data, model) -> None:
    from docx.shared import Inches, Pt
    from PIL import Image

    def picture(path: Path, max_w=PAGE_W_IN, max_h=IMG_H_IN - 0.3):
        w, h = Image.open(path).size
        if h / w > max_h / max_w:
            doc.add_picture(str(path), height=Inches(max_h))
        else:
            doc.add_picture(str(path), width=Inches(max_w))

    person = data.profile.get("person") or {}
    doc = new_doc(margin_in=0.6)
    doc.add_heading(person.get("name", ""), 0)
    doc.add_paragraph(f"{person.get('title', '')}\nSupporting evidence portfolio, O-1B petition\n{dt.date.today().strftime('%B %Y')}")
    for proj, items, stills in model:
        drafts = set(proj.get("drafts") or [])
        doc.add_page_break()
        doc.add_heading(str(proj.get("title", "")), 1)
        for k, label in COVER_FACTS:
            if proj.get(k) and not (k == "year" and proj.get("date")):
                p = doc.add_paragraph()
                p.add_run(f"{label}: ").bold = True
                p.add_run(nice_date(proj[k]) if k == "date" else str(proj[k]))
        for field, label in (("description", "Award description" if proj.get("kind") == "award" else "Description"),
                             ("background", "Background information")):
            if proj.get(field):
                doc.add_heading(label + (" [DRAFT, needs review]" if field in drafts else ""), 3)
                for para in str(proj[field]).strip().split("\n\n"):
                    doc.add_paragraph(para)
        if proj.get("background_sources"):
            r = doc.add_paragraph().add_run("Sources: " + "; ".join(proj["background_sources"]))
            r.font.size = Pt(8)
        if stills:
            doc.add_page_break()
            doc.add_paragraph().add_run(proj.get("stills_caption", "Selected stills") + (f"  {proj['video']}" if proj.get("video") else "")).bold = True
            for s in stills[:6]:
                picture(s, max_w=3.5, max_h=2.4)
        for ex, pieces, first in items:
            o = outlet_for(data, ex) if needs_outlet(ex) else None
            reach = [outlet_line(o)] if o and o.get("reach") else []
            for i in range(max(len(pieces), 1)):
                doc.add_page_break()
                part = f" ({i + 1}/{len(pieces)})" if len(pieces) > 1 else ""
                h = doc.add_paragraph()
                h.add_run(f"{ex.project.get('title', '')} · {ex.ev.get('type', '')}{part}\n").bold = True
                add_runs(h, citation(ex, first), size=9.5)
                for extra in ([f"Quote: “{ex.ev['quote']}”"] if ex.ev.get("quote") else []) + ([ex.ev["note"]] if ex.ev.get("note") else []) + reach:
                    r = h.add_run("\n" + extra)
                    r.font.size = Pt(8.5)
                if pieces:
                    picture(pieces[i])
                else:
                    doc.add_paragraph(f"[Capture missing: save a screenshot as evidence/{ex.key}.png]")
            for piece in ex.outlet_pieces:
                doc.add_page_break()
                h = doc.add_paragraph()
                h.add_run(f"{ex.ev.get('source', '')} · proof of outlet reach\n").bold = True
                add_runs(h, outlet_line(o), size=9.5)
                picture(piece)
    save_doc(doc, data.out_path("portfolio.docx"))


# ------------------------------------------------------------------ stills


def cmd_stills(data: Data, args) -> None:
    """Pull evenly spaced frames from one of your own video files."""
    import shutil
    import subprocess

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        sys.exit("ffmpeg and ffprobe are needed for stills (brew install ffmpeg)")
    if not any(p["id"] == args.project for p in data.projects):
        sys.exit(f"no project with id '{args.project}' (ids are project file names)")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", args.video],
                               capture_output=True, text=True, check=True).stdout.strip())
    start = args.start or 0.0
    end = min(args.end or dur, dur)
    dest = data.root / "evidence" / "stills"
    dest.mkdir(parents=True, exist_ok=True)
    for old in dest.glob(f"{args.project}-*"):
        old.unlink()
    for i in range(args.count):
        t = start + (i + 0.5) * (end - start) / args.count
        out = dest / f"{args.project}-{i + 1:02d}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", args.video, "-frames:v", "1",
                        "-vf", "scale='min(1920,iw)':-2", "-q:v", "3", str(out)], check=True)
        print(f"wrote {out}  ({t:.1f}s)")
    print("Look through them, delete weak frames, and rerun portfolio. Name order = page order.")


# ----------------------------------------------------------- word templates

CV_TEMPLATE = [
    ("Name and contact", None, ["[Your Name]", "[Title, e.g. Motion Designer] · [City, State] · [email] · [website]"],
     "List every item; your attorney will cut. Reverse chronological order in every section."),
    ("Education", "[Year]", ["[Degree], [Field], [Institution], [City, State]."], None),
    ("Professional Experience", "[Start]–[End]",
     ["[Role], [Organization], [City]. [One sentence: scope, team size, notable clients.]"],
     "Split into Related Work Experience and Teaching Experience if you teach."),
    ("Awards, Grants and Fellowships", "[Year]",
     ["[Result: Winner / Finalist / Shortlist], [Category], [Awarding body], *[Title of work]*."],
     "Include student awards and honorable mentions."),
    ("Exhibition Record", "[Year]",
     ["*[Title of work]*, [Official Selection / Screening], “[Exhibition or program title]”, [Festival or venue], [City, Country]."],
     "Group by discipline with sub-headings, e.g. Title Sequences, Motion Graphics, Film and Animation."),
    ("Commissions", "[Year]", ["*[Title of work]*, [Client]."], None),
    ("Bibliography", "[Year]",
     ["[Author]. “[Article title].” *[Publication]*, [Month Day, Year], [pages]. [URL]"],
     "Reviews, articles, catalogues and interviews about you or your work, Chicago style."),
    ("Publications as Author", "[Year]", ["[Your Name]. “[Title].” *[Publication]*, [Date]. [URL]"], None),
    ("Lectures, Presentations and Workshops", "[Year]", ["“[Talk title],” [Event], [City]."], None),
    ("Collections", "[Year]", ["*[Title of work]*, [Collection], [City]."], None),
    ("Other", "[Year]",
     ["Exhibitions Juried: Juror, [Category], [Competition].",
      "Professional Service: [Role], [Organization].",
      "Professional Organizations: [Organization], [Member since].",
      "Technical Abilities: [Software, pipelines].",
      "Languages: [Languages]."],
     "Use only the sub-sections that apply: residencies, juried, curated, service, organizations, skills, languages."),
    ("Client List", None, ["[Client], [Client], [Client]"], "In place of gallery affiliations, for commercial work."),
    ("References", None, ["Available upon request."], None),
]


def guidance(doc, text):
    from docx.shared import Pt

    r = doc.add_paragraph().add_run(f"Note: {text}")
    r.italic = True
    r.font.size = Pt(9)


def write_cv_template(path: Path) -> None:
    from docx.shared import Inches, Pt

    doc = new_doc()
    guidance(doc, "O-1 CV template, College Art Association (CAA) order. Replace everything in [brackets]. "
                  "Delete every paragraph that starts with \"Note:\" before sending. If you remove a section, renumber the rest. Guide: docs/01-cv-conventions.md")
    number = 0
    for title, year, entries, note in CV_TEMPLATE:
        if title == "Name and contact":
            doc.add_heading(entries[0], 0)
            doc.add_paragraph(entries[1])
            guidance(doc, note)
            continue
        number += 1
        doc.add_heading(f"{number}. {title}", 1)
        if note:
            guidance(doc, note)
        for text in entries:
            p = doc.add_paragraph()
            if year:
                pf = p.paragraph_format
                pf.left_indent, pf.first_line_indent = Inches(1.1), Inches(-1.1)
                pf.tab_stops.add_tab_stop(Inches(1.1))
                pf.space_after = Pt(3)
                p.add_run(f"{year}\t").bold = True
            add_runs(p, text)
    save_doc(doc, path)


def write_portfolio_template(path: Path) -> None:
    from docx.shared import Pt

    doc = new_doc(margin_in=0.6)
    doc.add_heading("[Your Name]", 0)
    doc.add_paragraph("[Title]\nSupporting evidence portfolio, O-1B petition\n[Month Year]")
    guidance(doc, "O-1 evidence portfolio template. Structure: title page, then for each "
                  "project a cover page, a page of stills, and one exhibit per page. "
                  "Leave exhibits unnumbered: your attorney sets the final order and numbers. "
                  "Follow your attorney's requirements where they differ. Guide: docs/06-portfolio.md")
    doc.add_page_break()
    guidance(doc, "Keep projects of one kind together: title sequences, screen graphics, films, client work, press and awards. "
                  "With many client projects, order them alphabetically by client.")
    r = doc.add_paragraph().add_run("PROJECT")
    r.bold, r.font.size = True, Pt(8.5)
    doc.add_heading("[Project title]", 1)
    for label in ("Date", "Role", "Client", "Production company", "Distributor", "Format", "Credit", "Video"):
        p = doc.add_paragraph()
        p.add_run(f"{label}: ").bold = True
        p.add_run(f"[{label.lower()}]")
    doc.add_heading("Description", 3)
    doc.add_paragraph("[Two or three sentences: what it is, what you did, why it mattered.]")
    doc.add_heading("Background information", 3)
    doc.add_paragraph("[Facts that show the reputation of the client, event or distributor: audience, reach, "
                      "number of submissions, notable attendees. Cite a source for each.]")
    guidance(doc, "Replace adjectives with facts. Not “a prestigious festival” but “2,100 submissions from 60 countries”.")
    doc.add_heading("Exhibits", 3)
    doc.add_paragraph("[Source, Title]\n[Source, Title]")
    doc.add_page_break()
    doc.add_paragraph().add_run("Selected stills  [video URL]").bold = True
    doc.add_paragraph("[Paste 4 to 6 stills from the work here, two per row.]")
    doc.add_page_break()
    p = doc.add_paragraph()
    p.add_run("[Project title] · [type]\n").bold = True
    add_runs(p, "[Author]. “[Title].” *[Publication]*, [Month Day, Year]. Accessed [Month Day, Year]. [URL]", size=9.5)
    r = p.add_run("\nQuote: “[the sentence on the page that names you or the work]”")
    r.font.size = Pt(8.5)
    doc.add_paragraph("[Paste the full-page screenshot here. One or two items per page.]")
    guidance(doc, "Capture full pages with FireShot, GoFullPage, or automatically with shot-scraper (docs/05-screenshots.md).")
    save_doc(doc, path)


def write_deal_memo_template(src: Path, path: Path) -> None:
    """Word copy of templates/deal-memo.md: the memo, then a page of notes."""
    from docx.shared import Pt

    def runs(p, text):
        for i, chunk in enumerate(text.split("**")):
            if chunk:
                run = p.add_run(chunk)
                if i % 2:  # never write bold=False: TextEdit reads it as bold
                    run.bold = True

    def render(md: str) -> None:
        for block in re.split(r"\n\s*\n", md.strip()):
            lines = block.split("\n")
            if lines[0].startswith("#"):
                top = lines[0].startswith("# ")
                h = doc.add_heading(lines[0].lstrip("# "), 0 if top else 2)
                h.runs[0].font.size = Pt(18 if top else 12)
                h.paragraph_format.space_after = Pt(8 if top else 3)
            elif lines[0].endswith("\\"):
                for n, ln in enumerate(lines):
                    p = doc.add_paragraph()
                    pf = p.paragraph_format
                    pf.line_spacing, pf.space_after = 1.0, Pt(9 if n == len(lines) - 1 else 2)
                    if ln.startswith("Signature:"):
                        pf.space_before = Pt(14)
                    runs(p, ln.rstrip("\\"))
            elif lines[0].startswith("- [ ]"):
                for ln in lines:
                    doc.add_paragraph("\u2610 " + ln[6:]).paragraph_format.space_after = Pt(3)
            else:
                p = doc.add_paragraph()
                p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(6)
                runs(p, " ".join(lines))

    _, memo, notes = src.read_text().split("\n---\n")
    doc = new_doc(margin_in=0.8)
    render(memo)
    guidance(doc, "This page is for you. Delete it before sending or signing. Fill in everything in [BRACKETS]. "
                  "If your attorney gives you their own template, use that one. Not legal advice.")
    doc.paragraphs[-1].paragraph_format.page_break_before = True
    render(notes)
    save_doc(doc, path)


def cmd_word_templates(args) -> None:
    out = REPO / "templates" / "word"
    out.mkdir(parents=True, exist_ok=True)
    write_cv_template(out / "O-1 CV template (CAA).docx")
    write_portfolio_template(out / "O-1 portfolio template.docx")
    write_deal_memo_template(REPO / "templates" / "deal-memo.md", out / "O-1 deal memo template.docx")
    print(f"wrote 3 Word templates to {out}")


# ---------------------------------------------------------------- all-docs

ALL_DOCS_INTRO = """\
# O-1B Visa Toolkit: all docs in one file

For AI assistants that can't open the repo. These guides help artists and
designers prepare an O-1B visa petition: a CV in College Art Association (CAA)
format, press and award research, evidence screenshots, an evidence portfolio,
recommendation letters, and a check of the draft before filing. This is not
legal advice; an immigration attorney decides what is filed.

Start with the first section (CLAUDE.md): it says what to ask first and
which guide to follow. The skills at the end are step-by-step instructions
for each task.

The guides mention `o1` commands, a small program in the repo. If you can't run
it, do the same step by hand with the person you are helping. Never invent
facts, awards, press or quotes: use only what they give you or what you can
verify, and say what is missing.

Guides, in order:
"""


def cmd_all_docs(args) -> None:
    """Join the instructions, every guide and every skill into one file for any AI; copy CLAUDE.md to AGENTS.md."""
    shutil.copyfile(REPO / "CLAUDE.md", REPO / "AGENTS.md")
    docs = ([REPO / "CLAUDE.md"] + sorted((REPO / "docs").glob("*.md"))
            + sorted((REPO / "docs" / "criteria").glob("*.md")) + sorted((REPO / "skills").glob("*/SKILL.md")))
    texts = [(d.relative_to(REPO).as_posix(), skill_text(d) if d.name == "SKILL.md" else d.read_text().strip()) for d in docs]
    parts = [ALL_DOCS_INTRO + "\n".join(f"- {t.splitlines()[0].lstrip('# ')} ({name})" for name, t in texts)]
    parts += [f"\n---\n<!-- source: {name} -->\n\n{t}" for name, t in texts]
    out = REPO / "all-docs-for-ai.txt"
    out.write_text("\n".join(parts) + "\n")
    print(f"wrote {out} from {len(docs)} files, and AGENTS.md from CLAUDE.md")


def skill_text(path: Path) -> str:
    """A skill without its front matter, titled by its name so the list reads well."""
    text = path.read_text().strip()
    if text.startswith("---"):
        text = text.split("---", 2)[2].strip()
    return text


# -------------------------------------------------------------------- setup

# Words that identify a CV section in a folder name, for people who already have their own layout.
SECTION_WORDS = {
    "About you": "about|bio|headshot|press kit", "Education": "education|degree|diploma|school",
    "Work experience": "experience|employment|work history|jobs", "Awards": "award|honou?rs|prize",
    "Exhibitions and screenings": "exhibition|screening|festival|shows", "Commissions": "commission|client work",
    "Press about you": "bibliography|press$|press coverage|articles", "Writing by you": "publication|writing",
    "Talks and workshops": "lecture|talk|workshop|speaking|panel", "Collections": "collection",
    "Clients": "client list|clients$", "References and letters": "reference|recommendation|letters",
}
PETITION_WORDS = r"\b(visa(?! card)|petition|immigration|uscis|o ?1 ?[ab]?)\b"


def cmd_setup(args) -> None:
    """New folder: copy the template. Existing folder: add only what is missing; never move, rename or overwrite."""
    root, template = Path(args.data).expanduser().resolve(), REPO / "templates" / "cv-folder"
    if root == REPO or REPO in root.parents and "my-demos" not in root.parts:
        sys.exit("That folder is inside the toolkit, which is public. Choose a private folder outside it.")
    if root.exists() and not root.is_dir():
        sys.exit(f"{root} is a file, not a folder.")
    for p in (root, *root.parents):
        if (p / ".git").exists():
            print(f"warning: {p} is a git repository. Make sure it is never published with this folder in it.", file=sys.stderr)
            break
    dirs = sorted(d.name for d in root.iterdir() if d.is_dir() and not d.name.startswith(".")) if root.exists() else []
    had_files = root.exists() and any(not f.name.startswith(".") for f in root.iterdir())
    had_profile = (root / "profile.yaml").exists()
    plain = {d: re.sub(r"[^a-z0-9]+", " ", d.lower()).strip() for d in dirs}
    petitions = [d for d in dirs if re.search(PETITION_WORDS, plain[d])]
    if not had_files:
        shutil.copytree(template, root, dirs_exist_ok=True)
        added, petitions = ["the full CV folder template"], ["99_O1_Visa"]
    else:
        added = []
        for rel in ("profile.yaml", "projects/_project.yaml"):
            if not (root / rel).exists() and not (rel.startswith("projects") and any((root / "projects").glob("*.yaml"))):
                (root / rel).parent.mkdir(exist_ok=True)
                shutil.copyfile(template / rel, root / rel)
                added.append(rel)
        if not (root / "evidence").exists():
            (root / "evidence").mkdir()
            added.append("evidence/")
    if had_profile:
        print("profile.yaml was already there and is unchanged. Add `case:`, `sources:` and `folders:` blocks by hand if it has none (templates/cv-folder/profile.yaml).")
    else:
        pf = root / "profile.yaml"
        text = pf.read_text()
        for key, value in (("petitions", petitions), ("work", args.work or ""), ("tracker", args.tracker or "")):
            line = f"  {key}: {json.dumps(value, ensure_ascii=False)}"
            text = re.sub(rf"(?m)^  {key}: (\[[^\]]*\]|\"\")", lambda _: line, text, count=1)
        pf.write_text(text)
    print(f"{root}\nadded: {', '.join(added) or 'nothing, it was already set up'}")
    if had_files:
        print("nothing was moved, renamed or overwritten")
        missing = []
        for label, words in SECTION_WORDS.items():
            hits = [d for d in dirs if re.search(rf"\b({words})", plain[d])]
            if hits:
                print(f"  {label}: {', '.join(hits)}")
            else:
                missing.append(label.lower())
        if missing:
            print(f"  no folder found for: {', '.join(missing)}. Fine if you keep them elsewhere")
        if not had_profile:
            print(f"  past petitions, never searched: {', '.join(petitions) or 'none found'}. Correct this under folders.petitions in profile.yaml")


# --------------------------------------------------------------------- main


def main() -> None:
    ap = argparse.ArgumentParser(prog="o1", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    su = sub.add_parser("setup", help="start a CV folder, or add the toolkit's files to one you already have")
    su.add_argument("data", help="a new folder, or your existing CV folder")
    su.add_argument("--work", help="where your project files live, if that is somewhere else")
    su.add_argument("--tracker", help="link or path to your project list (Notion, Airtable, a spreadsheet)")
    st = sub.add_parser("stills", help="pull frames from your own video file into evidence/stills/")
    st.add_argument("data")
    st.add_argument("project", help="project id (its file name without .yaml)")
    st.add_argument("video", help="path to a local video file")
    st.add_argument("--count", type=int, default=6)
    st.add_argument("--start", type=float, help="seconds; skip slates or logos at the start")
    st.add_argument("--end", type=float, help="seconds; skip end credits")
    cp = sub.add_parser("capture", help="screenshot every evidence URL, continuing past failures")
    cp.add_argument("data")
    cp.add_argument("--force", action="store_true", help="recapture files that already exist")
    cp.add_argument("--timeout", type=int, default=45000, help="ms per page (default 45000)")
    vf = sub.add_parser("verify", help="check a petition draft against your records")
    vf.add_argument("data")
    vf.add_argument("draft", help="the draft: .docx, .pdf, .md or .txt")
    vf.add_argument("--offline", action="store_true", help="skip checking whether links load")
    for name in ("validate", "cv", "list", "assess", "letters", "research", "shots", "portfolio"):
        sp = sub.add_parser(name)
        sp.add_argument("data", help="CV folder (holds profile.yaml)")
        if name == "portfolio":
            sp.add_argument("--max-pages", type=int, default=3, help="page slices per capture (default 3)")
            sp.add_argument("--no-docx", action="store_true")
    sub.add_parser("all-docs", help="rebuild all-docs-for-ai.txt (repo maintainers)")
    sub.add_parser("word-templates", help="rebuild templates/word/*.docx (repo maintainers)")
    args = ap.parse_args()
    if args.cmd == "all-docs":
        return cmd_all_docs(args)
    if args.cmd == "word-templates":
        return cmd_word_templates(args)
    if args.cmd == "setup":
        return cmd_setup(args)
    data = load(args.data)
    for p in data.problems:
        print(f"warning: {p}", file=sys.stderr)
    if args.cmd == "validate":
        n = len(data.exhibits())
        c = len(data.exhibits(statuses=("candidate",)))
        print(f"{len(data.projects)} projects, {n} approved exhibits, {c} candidates, {len(data.problems)} problems")
        sys.exit(1 if data.problems else 0)
    {"assess": cmd_assess, "letters": cmd_letters, "verify": cmd_verify, "capture": cmd_capture, "stills": cmd_stills, "cv": cmd_cv, "list": cmd_list, "research": cmd_research, "shots": cmd_shots, "portfolio": cmd_portfolio}[args.cmd](data, args)


if __name__ == "__main__":
    main()
