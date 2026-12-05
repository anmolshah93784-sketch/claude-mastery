#!/usr/bin/env python3
"""Render the latest Claude ecosystem digest as a phone-friendly HTML page.

Deterministic part of the artifact publish step in /claude-updates. Reads the
newest docs/claude-updates/YYYY-MM-DD.md (or the file given), converts its
small markdown subset (## sections, - bullets, **bold**, `code`, [text](url))
to HTML, and embeds a JSON data island (id="digest") that the phone
notification routine parses.

Usage:
  render_digest.py [DIGEST.md] [--out PATH]     # default: newest digest, stdout
"""

from __future__ import annotations

import argparse
import glob
import html
import json
import os
import re
import sys

SECTION_CHIP = {
    "Adopt now": ("adopt", "Adopt"),
    "Know about": ("know", "Know"),
    "Sources not checked": ("warn", "Not checked"),
    "Noise": ("muted", "Skipped"),
}


def inline(md: str) -> str:
    """Digest text comes from third-party pages, so every character that could
    close a tag, an attribute or the JSON island is escaped, not trusted."""
    s = html.escape(md, quote=True)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)

    def link(m: re.Match) -> str:
        url = m.group(2)
        if not re.fullmatch(
            r"https?://[A-Za-z0-9._~:/?#@!$&'()*+,;=%\-]+", html.unescape(url)
        ):
            return m.group(0)
        return f'<a href="{url}" target="_blank" rel="noopener">{m.group(1)}</a>'

    return re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", link, s)


def json_island(data: dict) -> str:
    """JSON that can never terminate its own <script> block."""
    return json.dumps(data).replace("</", "<\\/").replace("<!--", "<\\!--")


def parse(md: str) -> dict:
    lines = md.splitlines()
    title = lines[0].lstrip("# ").strip() if lines else "Claude ecosystem digest"
    date = re.search(r"(\d{4}-\d{2}-\d{2})", title)
    meta = next((ln for ln in lines[1:6] if ln.startswith("Window:")), "")
    sections: list[dict] = []
    cur = None
    for ln in lines[1:]:
        if ln.startswith("## "):
            cur = {"name": ln[3:].strip(), "items": [], "text": []}
            sections.append(cur)
        elif cur is None:
            continue
        elif ln.startswith("- "):
            cur["items"].append(ln[2:].strip())
        elif ln.strip():
            cur["text"].append(ln.strip())
    return {
        "title": title,
        "date": date.group(1) if date else "",
        "meta": meta,
        "sections": sections,
    }


def plain(md: str) -> str:
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r"\1", md)
    return re.sub(r"[*`]", "", s)


def render(d: dict, log: list[tuple[str, str]]) -> str:
    data = {
        "generated_for": d["date"],
        "window": d["meta"],
        "adopt": [
            plain(i)[:400]
            for s in d["sections"]
            if s["name"] == "Adopt now"
            for i in s["items"]
        ],
        "know": [
            plain(i)[:300]
            for s in d["sections"]
            if s["name"] == "Know about"
            for i in s["items"]
        ],
        "not_checked": [
            plain(i)
            for s in d["sections"]
            if s["name"] == "Sources not checked"
            for i in s["items"]
        ],
    }
    parts = [
        f"<title>Claude Digest {d['date']}</title>"
        if d["date"]
        else "<title>Claude Digest</title>"
    ]
    parts.append(CSS)
    parts.append(
        '<script type="application/json" id="digest">' + json_island(data) + "</script>"
    )
    parts.append('<main class="wrap">')
    parts.append(
        '<header class="top"><p class="eyebrow">Claude ecosystem digest</p>'
        f"<h1>{html.escape(d['date'] or d['title'])}</h1>"
        f'<p class="meta">{inline(d["meta"])}</p></header>'
    )
    for s in d["sections"]:
        cls, chip = SECTION_CHIP.get(s["name"], ("muted", s["name"]))
        parts.append(
            f'<section class="sec sec-{cls}"><h2><span class="chip chip-{cls}">{html.escape(chip)}</span>{html.escape(s["name"])}</h2>'
        )
        if s["text"]:
            parts.append("<p>" + inline(" ".join(s["text"])) + "</p>")
        if s["items"]:
            parts.append(
                "<ul>" + "".join(f"<li>{inline(i)}</li>" for i in s["items"]) + "</ul>"
            )
        parts.append("</section>")
    if log:
        parts.append(
            '<section class="sec sec-log"><h2>Earlier digests</h2><ul class="log">'
        )
        for date, note in log:
            parts.append(
                f'<li><span class="mono">{html.escape(date)}</span> {inline(note)}</li>'
            )
        parts.append("</ul></section>")
    parts.append(
        '<footer class="foot">Written by the weekly <code>/claude-updates</code> sweep from primary sources only. '
        "Source of truth: <code>docs/claude-updates/</code> in this repository.</footer></main>"
    )
    return "\n".join(parts)


CSS = """<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=Source+Sans+3:wght@400;600&family=JetBrains+Mono:wght@400&display=swap">
<style>
:root{--bg:#F7F6F2;--ink:#1D1F24;--muted:#5C6070;--accent:#2B5DDB;--line:#E3E1DA;--adopt:#E7EEFF;--adopt-ink:#1C3E9C;--know:#EEF0F4;--know-ink:#3A4050;--warn:#FFF1DC;--warn-ink:#8A4B00;--code:#ECEAE3;
--serif:"Fraunces",Georgia,"Times New Roman",serif;--sans:"Source Sans 3","Segoe UI",system-ui,sans-serif;--mono:"JetBrains Mono",ui-monospace,Menlo,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){color-scheme:dark;--bg:#15171C;--ink:#E8E9EC;--muted:#9AA0B0;--accent:#7FA3FF;--line:#2A2E38;--adopt:#1B2A52;--adopt-ink:#BFD0FF;--know:#22262F;--know-ink:#C3C8D4;--warn:#3A2A10;--warn-ink:#FFC978;--code:#23262E}}
:root[data-theme="dark"]{color-scheme:dark;--bg:#15171C;--ink:#E8E9EC;--muted:#9AA0B0;--accent:#7FA3FF;--line:#2A2E38;--adopt:#1B2A52;--adopt-ink:#BFD0FF;--know:#22262F;--know-ink:#C3C8D4;--warn:#3A2A10;--warn-ink:#FFC978;--code:#23262E}
body{background:var(--bg);color:var(--ink);font-family:var(--sans);font-size:17px;line-height:1.5;padding-inline:16px;padding-block:0}
.wrap{max-width:720px;margin:0 auto;display:grid;gap:28px;padding-block:24px 48px}
.top{display:grid;gap:6px;border-bottom:1px solid var(--line);padding-bottom:18px}
.eyebrow{margin:0;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
h1{margin:0;font-family:var(--serif);font-weight:700;font-size:38px;line-height:1.1;text-wrap:balance;font-variant-numeric:tabular-nums}
.meta{margin:0;color:var(--muted);font-size:15px}
.sec{display:grid;gap:10px}
h2{margin:0;font-family:var(--serif);font-weight:500;font-size:24px;display:flex;align-items:center;gap:10px;text-wrap:balance}
.chip{font-family:var(--sans);font-size:11px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;padding:3px 8px;border-radius:999px}
.chip-adopt{background:var(--adopt);color:var(--adopt-ink)}.chip-know{background:var(--know);color:var(--know-ink)}.chip-warn{background:var(--warn);color:var(--warn-ink)}.chip-muted{background:var(--know);color:var(--muted)}
ul{margin:0;padding:0;list-style:none;display:grid;gap:10px}
li{padding:12px 14px;border:1px solid var(--line);border-radius:8px;background:color-mix(in srgb,var(--bg) 92%,var(--ink) 8%)}
.sec-adopt li{border-left:3px solid var(--accent)}
.sec-muted li,.sec-log li{border:0;padding:0;background:none}
.sec p{margin:0;color:var(--muted)}
.log li{display:flex;gap:10px;align-items:baseline}
.mono{font-family:var(--mono);font-size:14px;color:var(--muted);white-space:nowrap}
code{font-family:var(--mono);font-size:.88em;background:var(--code);padding:1px 5px;border-radius:4px}
a{color:var(--accent);text-decoration-thickness:1px;text-underline-offset:2px}
a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.foot{color:var(--muted);font-size:14px;border-top:1px solid var(--line);padding-top:14px}
@media (max-width:480px){h1{font-size:30px}body{font-size:16px}}
</style>"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("digest", nargs="?")
    ap.add_argument("--out")
    a = ap.parse_args()
    path = a.digest
    if not path:
        files = sorted(glob.glob("docs/claude-updates/20*.md"))
        if not files:
            print("no digest found under docs/claude-updates/", file=sys.stderr)
            return 1
        path = files[-1]
    with open(path) as f:
        d = parse(f.read())
    log: list[tuple[str, str]] = []
    readme = os.path.join(os.path.dirname(path), "README.md")
    if os.path.exists(readme):
        with open(readme) as rf:
            for ln in rf:
                m = re.match(
                    r"- \[(\d{4}-\d{2}-\d{2})\]\([^)]+\)\s*—\s*(.*)", ln.strip()
                )
                if m and m.group(1) != d["date"]:
                    log.append((m.group(1), m.group(2)))
    out = render(d, log)
    if a.out:
        with open(a.out, "w") as f:
            f.write(out)
        print(a.out)
    else:
        sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
