"""Wire the doddnow.com waitlist form to the Google Apps Script backend.

Usage: python3 -I tools/patch_waitlist.py <in.html> <out.html> <apps-script-exec-url>

First run on an unpatched bundle: replaces the no-op submit() with a POST to the
web app, shows "Added to the waitlist" only after the backend answers ok, keeps
the input and shows an error on failure, and adds a hidden honeypot field.
Later runs (already patched): only swap the endpoint URL.
Backend source: tools/waitlist_apps_script.gs
"""
import json
import re
import sys

src, out, url = sys.argv[1], sys.argv[2], sys.argv[3]
assert re.fullmatch(r"(https://|http://localhost:\d+/)[A-Za-z0-9._~:/?#@!$&'()*+,;=%-]*", url), "bad url"

html = open(src, encoding="utf-8").read()
m = re.search(r'(<script type="__bundler/template">\s*)(".*?")(\s*</script>)', html, re.S)
assert m, "template not found"
tpl = json.loads(m.group(2))


def sub1(old, new):
    global tpl
    n = tpl.count(old)
    assert n == 1, f"expected 1 match, got {n}: {old[:80]!r}"
    tpl = tpl.replace(old, new, 1)


URL_LINE = re.compile(r'  WAITLIST_URL = "[^"]*";\n')

if URL_LINE.search(tpl):
    tpl = URL_LINE.sub(lambda _: f'  WAITLIST_URL = {json.dumps(url)};\n', tpl, count=1)
else:
    # Form state: honeypot value.
    sub1('form: { email: "", role: "", status: "idle", err: "", herr: "", hint: "" }',
         'form: { email: "", role: "", status: "idle", err: "", herr: "", hint: "", hp: "" }')

    # Endpoint, right after the state field.
    sub1('cite: null, auto: true };\n',
         f'cite: null, auto: true }};\n  WAITLIST_URL = {json.dumps(url)};\n')

    # submit(): POST, success only after the backend confirms.
    sub1('''    if (!f.role) return this.setF({ err: "Pick the option that describes you." });
    this.setF({ status: "done", err: "" });
  }''', '''    if (!f.role) return this.setF({ err: "Pick the option that describes you." });
    if (f.status === "sending") return;
    if (f.hp) return this.setF({ status: "done", err: "", hint: "" });
    this.setF({ status: "sending", err: "", hint: "Sending…" });
    const fail = () => this.setF({ status: "idle", hint: "", err: "Couldn't save your signup. Press Enter to retry, or email mihir@doddnow.com." });
    const ctl = typeof AbortController === "function" ? new AbortController() : null;
    const timer = ctl && setTimeout(() => ctl.abort(), 15000);
    fetch(this.WAITLIST_URL, {
      method: "POST",
      headers: { "Content-Type": "text/plain;charset=utf-8" },
      body: JSON.stringify({ email: f.email.trim(), role: f.role, hp: f.hp, ts: new Date().toISOString(), referrer: document.referrer || "", page: location.href, ua: navigator.userAgent }),
      signal: ctl ? ctl.signal : undefined
    })
      .then(r => r.ok ? r.json() : null)
      .then(j => { if (j && j.ok) this.setF({ status: "done", err: "", hint: "" }); else fail(); })
      .catch(fail)
      .finally(() => timer && clearTimeout(timer));
  }''')

    # Honeypot handler for the hidden field.
    sub1('submit: () => this.submit(),\n',
         'submit: () => this.submit(), hp: f.hp, onHp: (e) => this.setF({ hp: e.target.value }),\n')

    # Hidden honeypot input inside the join form (off-screen, skipped by keyboard and screen readers).
    sub1('''              <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;">
                <span style="font-family:'IBM Plex Mono',monospace;font-size:12px;color:#555555;padding-right:6px;">I AM</span>''',
         '''              <input value="{{ ff.hp }}" sc-camel-on-change="{{ ff.onHp }}" name="company_website" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-10000px;width:1px;height:1px;opacity:0;">
              <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;">
                <span style="font-family:'IBM Plex Mono',monospace;font-size:12px;color:#555555;padding-right:6px;">I AM</span>''')

html = html[:m.start(2)] + json.dumps(tpl, ensure_ascii=False).replace("</", "<\\u002F") + html[m.end(2):]
open(out, "w", encoding="utf-8").write(html)
print("ok", len(html))
