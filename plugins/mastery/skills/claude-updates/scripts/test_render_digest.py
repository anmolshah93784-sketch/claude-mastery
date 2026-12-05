#!/usr/bin/env python3
"""Tests for render_digest.py: untrusted digest text must not inject into the page.

Run: python3 plugins/mastery/skills/claude-updates/scripts/test_render_digest.py
"""

import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "render_digest", os.path.join(HERE, "render_digest.py")
)
rd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rd)

failed = 0


def check(cond: bool, label: str) -> None:
    global failed
    print(("ok   " if cond else "FAIL ") + label)
    failed += not cond


hostile = (
    "# Claude ecosystem digest — 2026-09-28\n"
    "Window: a → b. Sources: 1 checked, 0 errored.\n\n"
    "## Adopt now\n"
    '- **Evil** </script><script>alert(1)</script> [x](https://e.com/a"onmouseover="alert(2)) '
    "[ok](https://example.com/p?q=1&r=2) `<b>` -->\n"
    "## Noise\n0 skipped.\n"
)
page = rd.render(rd.parse(hostile), [])

island = re.search(
    r'<script type="application/json" id="digest">(.*?)</script>', page, re.DOTALL
)
check(island is not None, "JSON island present and closed exactly once")
data = (
    json.loads(island.group(1).replace("<\\/", "</").replace("<\\!--", "<!--"))
    if island
    else {}
)
check("</script>" not in island.group(1), "island cannot terminate its own script tag")
check(
    data.get("adopt") and "alert(1)" in data["adopt"][0],
    "hostile text survives as data",
)
# The JSON island legitimately carries the hostile text as data; every HTML
# check below runs on the rest of the page.
body = page.replace(island.group(0), "") if island else page
check("<script" not in body, "no script element outside the JSON island")
check(
    'href="https://e.com' not in body and 'onmouseover="' not in body,
    "hostile URL is not turned into a link (no attribute injection)",
)
check(
    'href="https://example.com/p?q=1&amp;r=2"' in body,
    "legitimate link kept, ampersand escaped",
)
check("<b>" not in body, "angle brackets in text are escaped")
check("&lt;script&gt;alert(1)&lt;/script&gt;" in body, "script text rendered inert")

total = 8
print(f"{total - failed}/{total} passed")
sys.exit(1 if failed else 0)
