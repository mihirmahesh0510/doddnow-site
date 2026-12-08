"""Add the TERMINAL | STUDIO switcher next to the Dodd logo on doddnow.com.

Usage: python3 -I tools/patch_studio_link.py <in.html> <out.html>

Inserts a two-segment switcher right after the "Dodd" wordmark in the bundled
template header. TERMINAL is the active (inverted) segment here; STUDIO links to
/studio/. The /studio page carries the mirror-image switcher. Idempotent: a
bundle that already has the switcher is written out unchanged.
"""
import json
import re
import sys

src, out = sys.argv[1], sys.argv[2]
html = open(src, encoding="utf-8").read()
m = re.search(r'(<script type="__bundler/template">\s*)(".*?")(\s*</script>)', html, re.S)
assert m, "template not found"
tpl = json.loads(m.group(2))

MARK = 'data-switch="dodd"'
LOGO = ('<span sc-camel-on-click="{{ goHome }}" style="font-weight:700;font-size:22px;'
        'letter-spacing:-0.03em;cursor:pointer;">Dodd</span>')
SWITCH = (
    '<span ' + MARK + ' style="display:flex;flex:none;font-family:\'IBM Plex Mono\',monospace;'
    'font-size:11px;font-weight:600;letter-spacing:0.06em;border:1px solid #050505;">'
    '<span style="padding:2px 6px;background:#050505;color:#F2F2F2;">TERMINAL</span>'
    '<a href="/studio/" style="padding:2px 6px;color:#050505;text-decoration:none;">STUDIO</a>'
    '</span>'
)

if MARK not in tpl:
    assert tpl.count(LOGO) == 1, "logo span not found exactly once"
    tpl = tpl.replace(LOGO, LOGO + "\n  " + SWITCH, 1)

html = html[:m.start(2)] + json.dumps(tpl, ensure_ascii=False).replace("</", "<\\u002F") + html[m.end(2):]
open(out, "w", encoding="utf-8").write(html)
print("ok")
