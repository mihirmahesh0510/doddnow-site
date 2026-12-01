"""Patch the doddnow.com bundle (index.html from Claude Design).

Reads the original export, applies head/meta, mobile CSS and waitlist changes
to both the static outer document and the bundled template, writes index.html.
Usage: python3 -I patch_site.py <original.html> <out.html> [extra_patch.py ...]
"""
import json
import re
import sys

src, out = sys.argv[1], sys.argv[2]
html = open(src, encoding="utf-8").read()

TITLE = "Dodd · Many sources. Many agents. One cited answer."
DESC = ("Dodd is an AI research terminal for US equities. Agents read filings, estimates, "
        "prices, macro and news, then write one answer where every sentence is cited. "
        "Join the free beta.")
OG_IMG = "https://doddnow.com/og.png"

SHARE_META = f"""<meta property="og:type" content="website">
<meta property="og:site_name" content="Dodd">
<meta property="og:image" content="{OG_IMG}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Dodd: Many sources. Many agents. One cited answer.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Dodd · One cited answer.">
<meta name="twitter:description" content="AI agents for equity research. Every sentence cited. Free beta.">
<meta name="twitter:image" content="{OG_IMG}">
"""

# Static <head> that crawlers and phones see before any JS runs.
OUTER_HEAD = f"""<meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{TITLE}</title>
  <meta name="description" content="{DESC}">
  <meta property="og:title" content="Dodd · One cited answer.">
  <meta property="og:description" content="AI agents for equity research. Every sentence cited. Free beta.">
  <meta property="og:url" content="https://doddnow.com/">
  {SHARE_META}  <link rel="canonical" href="https://doddnow.com/">
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%23050505'/%3E%3Ctext x='16' y='23' text-anchor='middle' font-family='Helvetica,Arial' font-weight='700' font-size='20' fill='%23F2F2F2'%3ED%3C/text%3E%3C/svg%3E">
"""

old_outer = f'<meta charset="utf-8">\n  <title>{TITLE}</title>\n'
assert html.count(old_outer) == 1, "outer head not found"
html = html.replace(old_outer, OUTER_HEAD, 1)

# ---- template edits -------------------------------------------------------
m = re.search(r'(<script type="__bundler/template">\s*)(".*?")(\s*</script>)', html, re.S)
assert m, "template not found"
tpl = json.loads(m.group(2))


def sub1(old, new):
    global tpl
    n = tpl.count(old)
    assert n == 1, f"expected 1 match, got {n}: {old[:80]!r}"
    tpl = tpl.replace(old, new, 1)


sub1('<meta property="og:url" content="https://doddnow.com">',
     '<meta property="og:url" content="https://doddnow.com/">\n' + SHARE_META)

for extra in sys.argv[3:]:
    exec(open(extra, encoding="utf-8").read())

html = html[:m.start(2)] + json.dumps(tpl, ensure_ascii=False).replace("</", "<\\u002F") + html[m.end(2):]
open(out, "w", encoding="utf-8").write(html)
print("ok", len(html))
