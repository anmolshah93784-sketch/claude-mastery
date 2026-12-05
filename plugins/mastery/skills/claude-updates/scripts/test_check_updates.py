#!/usr/bin/env python3
"""Tests for check_updates.py that need no network.

Run: python3 plugins/mastery/skills/claude-updates/scripts/test_check_updates.py
"""

import importlib.util
import io
import os
import sys
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "check_updates.py")

spec = importlib.util.spec_from_file_location("check_updates", SCRIPT)
cu = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cu)

failed = 0
total = 0


def check(cond: bool, label: str) -> None:
    global failed, total
    total += 1
    print(("ok   " if cond else "FAIL ") + label)
    failed += not cond


def boom(url: str) -> str:
    raise AssertionError(f"network fetch attempted: {url}")


# Claude blog after the 2026-10 move: articles under /resources/articles/ and
# engineering posts on claude.dev keep "/blog/<slug>" keys, so old markers match.
page = (
    '<a href="/resources/articles/claude-code-mods" class="c">'
    '<a href="https://claude.dev/blog/claude-code-in-the-cloud/" class="c">'
    '<a href="/blog/older-post">'
    '<a href="/resources/articles/claude-code-mods">'
)
items = cu.parse_links(page, "claude-blog")
check(
    [i["key"] for i in items]
    == ["/blog/claude-code-mods", "/blog/claude-code-in-the-cloud", "/blog/older-post"],
    "claude blog keys survive the move to /resources/articles and claude.dev",
)
check(
    items[0]["body"] == "https://claude.com/resources/articles/claude-code-mods"
    and items[1]["body"] == "https://claude.dev/blog/claude-code-in-the-cloud",
    "claude blog links point at the live URLs",
)

# Engineering posts moved to /research/<slug> (2026-10); keys stay
# "/engineering/<slug>", team pages are skipped.
eng = (
    '<a href="/research/team/alignment"><a href="/research/how-we-contain-claude">'
    '<a href="/engineering/older-post"><a href="/engineering">'
)
items = cu.parse_links(eng, "anthropic-engineering")
check(
    [i["key"] for i in items]
    == ["/engineering/how-we-contain-claude", "/engineering/older-post"]
    and items[0]["body"] == "https://www.anthropic.com/research/how-we-contain-claude",
    "engineering keys survive the move to /research and skip team pages",
)

# The news index links to category pages; only hyphenated post slugs count.
news = '<a href="/news/product"><a href="/news/policy"><a href="/news/distillation-defenses">'
check(
    [i["key"] for i in cu.parse_links(news, "anthropic-news")]
    == ["/news/distillation-defenses"],
    "news category pages are not reported as posts",
)

# The weekly digest page switched from <Update> blocks to plain markdown.
wn = (
    "# What's new\n\n**Week 38**\n\nSeptember 14-18, 2026\n\n**Feature**: text.\n\n"
    "**Week 37**\n\nSeptember 7-11, 2026\n\nOlder.\n"
)
weeks = cu.parse_updates_mdx(wn)
check(
    [w["key"] for w in weeks] == ["Week 38", "Week 37"]
    and weeks[0]["date"] == "September 14-18, 2026"
    and weeks[0]["body"] == "**Feature**: text.",
    "weekly digest parses the plain-markdown week format",
)

# Feed links on an index page (rss.xml) are not posts.
check(
    [
        i["key"]
        for i in cu.parse_links(
            '<a href="/resources/articles/rss.xml"><a href="/resources/articles/real-post">',
            "claude-blog",
        )
    ]
    == ["/blog/real-post"],
    "feed files are not reported as posts",
)

# --list-sources: one tab-separated line per source and no fetch. The fetch
# function is replaced with one that raises, so any network attempt fails the
# test regardless of proxy environment variables.
cu.fetch = boom
sys.argv = [
    SCRIPT,
    "--list-sources",
    "--state",
    os.path.join(HERE, "nonexistent-state.json"),
]
out = io.StringIO()
try:
    with redirect_stdout(out):
        rc = cu.main()
    fetched = False
except AssertionError as e:
    rc, fetched = -1, str(e)

lines = [ln for ln in out.getvalue().splitlines() if ln.strip()]
rows = [ln.split("\t") for ln in lines]
check(fetched is False, f"no fetch attempted ({fetched or 'confirmed'})")
check(rc == 0, "--list-sources returns 0")
check(
    len(lines) == len(cu.SOURCES),
    f"prints one line per source ({len(lines)} of {len(cu.SOURCES)})",
)
check(all(len(r) == 4 for r in rows), "each line has name, kind, area, URL")
check(
    all(len(r) == 4 and r[3].startswith("https://") for r in rows),
    "URL column is https",
)
check(
    [r[0] for r in rows if len(r) == 4] == [s[0] for s in cu.SOURCES],
    "sources listed in definition order",
)
check(
    not os.path.exists(os.path.join(HERE, "nonexistent-state.json")),
    "state file untouched",
)

print(f"{total - failed}/{total} passed")
sys.exit(1 if failed else 0)
