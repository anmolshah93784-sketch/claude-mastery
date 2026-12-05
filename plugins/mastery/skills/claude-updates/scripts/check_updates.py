#!/usr/bin/env python3
"""Find what is new across the Claude ecosystem since the last recorded check.

Deterministic part of the /claude-updates skill. It fetches a fixed set of
primary sources (changelogs, release notes, blogs), compares them with the
markers stored in the state file, and prints a markdown report of everything
newer. It never decides what matters; that is the model's job in the skill.

Usage:
  check_updates.py                 # report new items (state untouched)
  check_updates.py --json          # same, as JSON
  check_updates.py --commit-state  # report AND advance the markers
  check_updates.py --state PATH    # default: docs/claude-updates/state.json
  check_updates.py --only NAME     # limit to one source (see SOURCES)
  check_updates.py --since-days N  # for dated sources with no marker yet
  check_updates.py --list-sources  # print name, kind, area, URL per source; no fetch

Exit code 0 always, unless the state file cannot be written. Fetch errors are
reported per source so one dead URL never hides the others.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.request

SOURCES = [
    # name, kind, url, area
    (
        "claude-code-changelog",
        "versions",
        "https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md",
        "Claude Code",
    ),
    (
        "claude-code-whats-new",
        "updates-mdx",
        "https://code.claude.com/docs/en/whats-new",
        "Claude Code weekly dev digest (curated: the features that change how you work)",
    ),
    (
        "api-release-notes",
        "dated-md",
        "https://docs.claude.com/en/release-notes/api",
        "Claude API",
    ),
    (
        "claude-apps-release-notes",
        "dated-html",
        "https://docs.claude.com/en/release-notes/claude-apps",
        "Claude apps",
    ),
    (
        "system-prompt-model-pages",
        "links",
        "https://docs.claude.com/en/release-notes/system-prompts",
        "Claude app system prompts (one page per model; a new link = a new model in the apps)",
    ),
    (
        "agent-sdk-python",
        "versions",
        "https://raw.githubusercontent.com/anthropics/claude-agent-sdk-python/main/CHANGELOG.md",
        "Agent SDK (Python)",
    ),
    (
        "agent-sdk-typescript",
        "versions",
        "https://raw.githubusercontent.com/anthropics/claude-agent-sdk-typescript/main/CHANGELOG.md",
        "Agent SDK (TypeScript)",
    ),
    (
        "anthropic-sdk-python",
        "versions",
        "https://raw.githubusercontent.com/anthropics/anthropic-sdk-python/main/CHANGELOG.md",
        "Anthropic SDK (Python)",
    ),
    (
        "anthropic-sdk-typescript",
        "versions",
        "https://raw.githubusercontent.com/anthropics/anthropic-sdk-typescript/main/CHANGELOG.md",
        "Anthropic SDK (TypeScript)",
    ),
    ("anthropic-news", "links", "https://www.anthropic.com/news", "Anthropic news"),
    (
        "anthropic-engineering",
        "links",
        "https://www.anthropic.com/engineering",
        "Anthropic engineering blog",
    ),
    ("claude-blog", "links", "https://claude.com/blog", "Claude blog"),
]

LINK_PATTERNS = {
    "system-prompt-model-pages": (
        r'href="https://platform\.claude\.com(/docs/en/release-notes/system-prompts/[^"#?/]+)"',
        "https://platform.claude.com",
    ),
    "anthropic-news": (r'href="(/news/[^"#?]+)"', "https://www.anthropic.com"),
    # Since 2026-10 engineering posts live under /research/<slug>; team pages
    # (/research/team/...) are skipped and keys stay "/engineering/<slug>".
    "anthropic-engineering": (
        r'href="(/(?:engineering|research)/(?!team/)[^"#?]+)"',
        "https://www.anthropic.com",
    ),
    # Since 2026-10 posts live under /resources/articles/, and engineering posts
    # link out to claude.dev/blog/. Keys stay "/blog/<slug>" so the markers
    # recorded before the move still match.
    "claude-blog": (
        (
            r'href="((?:https://claude\.com)?/(?:blog|resources/articles)/[^"#?]+'
            r'|https://claude\.dev/blog/[^"#?]+)"'
        ),
        "https://claude.com",
    ),
}

MAX_SECTION_CHARS = 6000
MAX_ITEMS_PER_SOURCE = 25
UA = "claude-updates-check/1 (+https://github.com/bernardhaddad/claude-mastery)"


def fetch(url: str) -> str:
    req = urllib.request.Request(
        url, headers={"Accept": "text/markdown, text/html", "User-Agent": UA}
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


# ---------- parsers ----------

VERSION_RE = re.compile(
    r"^##\s+v?(\d+\.\d+\.\d+)(?:\s*\(([0-9-]+)\))?\s*$", re.MULTILINE
)


def parse_versions(text: str):
    """Sections headed `## X.Y.Z` (optionally `(YYYY-MM-DD)`). Newest first."""
    out = []
    matches = list(VERSION_RE.finditer(text))
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[m.end() : end].strip()
        out.append(
            {"key": m.group(1), "title": m.group(1), "date": m.group(2), "body": body}
        )
    return out


def vtuple(v: str):
    return tuple(int(x) for x in v.split("."))


MONTHS = {
    m: i
    for i, m in enumerate(
        [
            "January",
            "February",
            "March",
            "April",
            "May",
            "June",
            "July",
            "August",
            "September",
            "October",
            "November",
            "December",
        ],
        1,
    )
}
DATED_MD_RE = re.compile(r"^#{2,4}\s+([A-Z][a-z]+ \d{1,2}, \d{4})\s*$", re.MULTILINE)
DATED_HTML_RE = re.compile(r"<h[23][^>]*>\s*([A-Z][a-z]+ \d{1,2}, \d{4})\s*</h[23]>")


def parse_date(s: str) -> str:
    m = re.match(r"([A-Z][a-z]+) (\d{1,2}), (\d{4})", s)
    return f"{int(m.group(3)):04d}-{MONTHS[m.group(1)]:02d}-{int(m.group(2)):02d}"


def strip_html(s: str) -> str:
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", s, flags=re.DOTALL)
    s = re.sub(r"</(p|li|div|h\d|tr)>", "\n", s)
    s = re.sub(r"<li[^>]*>", "- ", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n\s*\n+", "\n", s)
    return s.strip()


def parse_dated(text: str, is_html: bool):
    rx = DATED_HTML_RE if is_html else DATED_MD_RE
    out = []
    matches = list(rx.finditer(text))
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[m.end() : end]
        if is_html:
            # stop at the next h2 so footers/nav do not bleed into the last entry
            body = re.split(r"<h2[^>]*>", body, 1)[0]
            body = strip_html(body)
        body = body.strip()
        iso = parse_date(m.group(1))
        out.append({"key": iso, "title": m.group(1), "date": iso, "body": body})
    return out


UPDATE_RE = re.compile(
    r'<Update\s+label="([^"]+)"(?:\s+description="([^"]*)")?[^>]*>(.*?)</Update>',
    re.DOTALL,
)


def parse_updates_mdx(text: str):
    """Mintlify `<Update label=... description=...>` blocks, newest first. Key = label."""
    out = []
    for m in UPDATE_RE.finditer(text):
        body = re.sub(
            r"\[Read the .*?\]\((/docs/en/[^)]+)\)",
            r"Full digest: https://code.claude.com\1",
            m.group(3),
        )
        body = re.sub(r"\n[ \t]+", "\n", body).strip()
        out.append(
            {"key": m.group(1), "title": m.group(1), "date": m.group(2), "body": body}
        )
    if out:
        return out
    # Since 2026-10 the page is plain markdown: "**Week N**", a date line, then
    # the entry, up to the next week heading. Keys stay "Week N".
    weeks = list(WEEK_RE.finditer(text))
    for i, m in enumerate(weeks):
        end = weeks[i + 1].start() if i + 1 < len(weeks) else len(text)
        lines = text[m.end() : end].strip().split("\n", 1)
        out.append(
            {
                "key": m.group(1),
                "title": m.group(1),
                "date": lines[0].strip(),
                "body": (lines[1] if len(lines) > 1 else "").strip(),
            }
        )
    return out


WEEK_RE = re.compile(r"^\*\*(Week \d+)\*\*[ \t]*$", re.MULTILINE)

# News and engineering index pages also link to their category pages
# (/news/product, /news/policy ...); post slugs always contain a hyphen.
CATEGORY_FILTERED = {"anthropic-news", "anthropic-engineering"}


def parse_links(text: str, name: str):
    pat, base = LINK_PATTERNS[name]
    seen, out = set(), []
    for m in re.finditer(pat, text):
        path = m.group(1).rstrip("/")
        slug = path.rsplit("/", 1)[-1]
        url = path if path.startswith("http") else base + path
        if name == "claude-blog":
            key = "/blog/" + slug
        elif name == "anthropic-engineering":
            key = "/engineering/" + slug
        else:
            key = path
        if key in seen or not slug:
            continue
        if name in CATEGORY_FILTERED and "-" not in slug:
            continue
        if "." in slug:  # feeds and files such as rss.xml, not posts
            continue
        seen.add(key)
        out.append(
            {
                "key": key,
                "title": slug.replace("-", " "),
                "date": None,
                "body": url,
            }
        )
    return out


# ---------- diffing ----------


def new_items(kind, items, marker, since_days):
    if kind == "versions":
        if marker:
            return [it for it in items if vtuple(it["key"]) > vtuple(marker)]
        return items[:1]  # first run: just the newest version
    if kind in ("dated-md", "dated-html"):
        if marker:
            return [it for it in items if it["key"] > marker]
        cutoff = (
            dt.datetime.now(dt.UTC).date() - dt.timedelta(days=since_days)
        ).isoformat()
        return [it for it in items if it["key"] >= cutoff]
    if kind in ("links", "updates-mdx"):
        seen = set(marker or [])
        return [it for it in items if it["key"] not in seen]
    raise ValueError(kind)


def next_marker(kind, items, marker):
    if not items:
        return marker
    if kind == "versions":
        return max((it["key"] for it in items), key=vtuple)
    if kind in ("dated-md", "dated-html"):
        return max(it["key"] for it in items)
    if kind in ("links", "updates-mdx"):
        keys = [it["key"] for it in items]
        old = [k for k in (marker or []) if k not in keys]
        return (keys + old)[:200]
    raise ValueError(kind)


def truncate(s: str, n: int) -> str:
    return s if len(s) <= n else s[:n].rstrip() + f"\n… [truncated {len(s) - n} chars]"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default="docs/claude-updates/state.json")
    ap.add_argument("--commit-state", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--only")
    ap.add_argument("--since-days", type=int, default=14)
    ap.add_argument(
        "--list-sources",
        action="store_true",
        help="print each source's name, kind, area and URL, then exit without fetching",
    )
    args = ap.parse_args()

    if args.list_sources:
        for name, kind, url, area in SOURCES:
            print(f"{name}\t{kind}\t{area}\t{url}")
        return 0

    state = {}
    if os.path.exists(args.state):
        with open(args.state) as f:
            state = json.load(f)
    markers = state.get("markers", {})

    report, new_markers = [], dict(markers)
    for name, kind, url, area in SOURCES:
        if args.only and name != args.only:
            continue
        entry = {
            "source": name,
            "area": area,
            "url": url,
            "kind": kind,
            "marker_before": markers.get(name),
            "items": [],
            "error": None,
        }
        try:
            text = fetch(url)
            if kind == "versions":
                items = parse_versions(text)
            elif kind == "dated-md":
                items = parse_dated(text, is_html=False)
            elif kind == "dated-html":
                items = parse_dated(text, is_html=True)
            elif kind == "updates-mdx":
                items = parse_updates_mdx(text)
            else:
                items = parse_links(text, name)
            if not items:
                entry["error"] = "parsed 0 entries: page structure may have changed"
            fresh = new_items(kind, items, markers.get(name), args.since_days)
            entry["items"] = [
                dict(it, body=truncate(it["body"], MAX_SECTION_CHARS))
                for it in fresh[:MAX_ITEMS_PER_SOURCE]
            ]
            entry["omitted"] = max(0, len(fresh) - MAX_ITEMS_PER_SOURCE)
            if items:
                new_markers[name] = next_marker(kind, items, markers.get(name))
        except Exception as e:  # noqa: BLE001 - report, never abort the sweep
            entry["error"] = f"{type(e).__name__}: {e}"
        entry["marker_after"] = new_markers.get(name)
        report.append(entry)

    if args.json:
        print(
            json.dumps(
                {
                    "checked_at": dt.datetime.now(dt.UTC).strftime(
                        "%Y-%m-%dT%H:%M:%S.%fZ"
                    ),
                    "sources": report,
                },
                indent=2,
            )
        )
    else:
        print(
            f"# Claude ecosystem update check — {dt.datetime.now(dt.UTC).date().isoformat()}\n"
        )
        total = sum(len(e["items"]) for e in report)
        errs = [e for e in report if e["error"]]
        print(f"New items: {total}. Sources with errors: {len(errs)}.\n")
        for e in report:
            print(f"## {e['area']} — `{e['source']}`")
            print(
                f"<{e['url']}>  marker: {e['marker_before']!r} → {e['marker_after']!r}"
                if e["kind"] not in ("links", "updates-mdx")
                else f"<{e['url']}>"
            )
            if e["error"]:
                print(f"\n**ERROR:** {e['error']}\n")
            if not e["items"]:
                print("\n_No new entries._\n")
                continue
            for it in e["items"]:
                head = it["title"] + (
                    f" ({it['date']})"
                    if it.get("date") and it["date"] != it["title"]
                    else ""
                )
                print(f"\n### {head}\n")
                print(it["body"])
            if e.get("omitted"):
                print(f"\n_{e['omitted']} more entries omitted._")
            print()

    if args.commit_state:
        state["markers"] = new_markers
        state["last_checked"] = dt.datetime.now(dt.UTC).strftime(
            "%Y-%m-%dT%H:%M:%S.%fZ"
        )
        os.makedirs(os.path.dirname(args.state) or ".", exist_ok=True)
        with open(args.state, "w") as f:
            json.dump(state, f, indent=2, sort_keys=True)
            f.write("\n")
        print(f"\n_State written to {args.state}._", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
