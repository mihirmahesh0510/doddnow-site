# Mobile layout for doddnow.com. exec()'d by patch_site.py; uses `tpl` and `sub1`.
# Adds m-* class hooks to the template markup and one <=640px media query.


def suball(old, new, expect):
    global tpl
    n = tpl.count(old)
    assert n == expect, f"expected {expect} matches, got {n}: {old[:80]!r}"
    tpl = tpl.replace(old, new)


def hook(cls, style_prefix, expect=1):
    suball(f'style="{style_prefix}', f'class="{cls}" style="{style_prefix}', expect)


# Header: wrap nav to its own row, drop desktop-only bits.
hook("m-head", "display:flex;align-items:center;gap:20px;height:64px;padding:0 32px;")
hook("m-nav", "display:flex;gap:2px;font-family:'IBM Plex Mono',monospace;font-size:12px;\">")
sub1('<span style="font-family:\'IBM Plex Mono\',monospace;font-size:12px;color:#555555;">FREE BETA</span>',
     '<span class="m-hide" style="font-family:\'IBM Plex Mono\',monospace;font-size:12px;color:#555555;">FREE BETA</span>')
sub1('Join waitlist<span style="', 'Join waitlist<span class="m-hide" style="')
hook("m-tape", "flex:none;display:flex;align-items:center;gap:8px;height:100%;padding:0 14px 0 32px;")

# Hero.
hook("m-pad m-hero", "position:relative;overflow:hidden;padding:64px 32px 44px;")
hook("m-ascii", "position:absolute;top:0;right:0;bottom:0;width:72%;")
hook("m-h1", "position:relative;margin:0;font-size:clamp(50px,9.4vw,140px);")
hook("m-input", "flex:1;min-width:0;padding:0 12px;background:transparent;")
hook("m-cta", "display:flex;align-items:center;gap:10px;padding:0 18px;background:#050505;")

# Section side padding (32px -> 16px) and tighter vertical rhythm.
for prefix in [
    "padding:0 32px 88px;display:flex;flex-direction:column;gap:10px;",
    "padding:88px 32px;border-top:1px solid #050505;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));",
    "padding:88px 32px;border-top:1px solid #050505;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr));",
    "padding:72px 32px 56px;",
    "padding:72px 32px;display:grid;",
    "background:#050505;color:#F2F2F2;padding:88px 32px;",
    "padding:72px 32px 88px;",
    "padding:72px 32px 0;",
    "padding:56px 32px 88px;",
    "padding:88px 32px 96px;",
]:
    hook("m-pad", prefix)

# Big section headings.
suball('<h2 style="margin:0;font-size:52px;', '<h2 class="m-h2" style="margin:0;font-size:52px;', 5)

# Fixed-column grids that don't collapse on their own.
hook("m-day", "display:grid;grid-template-columns:72px 64px minmax(0,1fr);")
hook("m-stack", "display:grid;grid-template-columns:200px minmax(0,1fr);")
hook("m-stack", "display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);")
hook("m-stack", "display:grid;grid-template-columns:repeat(3,minmax(0,1fr));")
hook("m-two", "display:grid;grid-template-columns:repeat(4,minmax(0,1fr));")

# Join section input row.
hook("m-join", "display:flex;align-items:center;gap:12px;height:56px;padding:0 16px;")
suball('<input ref="{{ fInputRef }}" value="{{ ff.email }}" sc-camel-on-change="{{ ff.onEmail }}" sc-camel-on-key-down="{{ ff.onKey }}" placeholder="you@firm.com" style="flex:1;',
       '<input ref="{{ fInputRef }}" value="{{ ff.email }}" sc-camel-on-change="{{ ff.onEmail }}" sc-camel-on-key-down="{{ ff.onKey }}" placeholder="you@firm.com" style="min-width:0;flex:1;', 1)

# Footer: keyboard hints mean nothing on a phone.
hook("m-foot", "display:flex;justify-content:space-between;align-items:center;height:32px;padding:0 32px;")
hook("m-hide", "display:flex;gap:14px;white-space:nowrap;\"><span><span")

MOBILE_CSS = """@media (max-width:640px){
body{overflow-x:clip}
.m-hide{display:none!important}
.m-head{flex-wrap:wrap;height:auto!important;padding:10px 16px!important;gap:8px 12px!important}
.m-nav{order:3;width:100%;justify-content:space-between}
.m-nav>span{padding:6px 8px!important}
.m-tape{padding-left:16px!important}
.m-pad{padding-left:16px!important;padding-right:16px!important}
.m-pad[style*="88px"],.m-pad[style*="72px"]{padding-top:56px!important;padding-bottom:56px!important}
.m-hero{padding-top:40px!important;padding-bottom:32px!important;gap:24px!important}
.m-ascii{width:100%!important;opacity:.16}
.m-h1{font-size:clamp(34px,10.6vw,56px)!important}
.m-cta{padding:0 14px!important;font-size:14px!important}
.m-h2{font-size:34px!important;line-height:1.1!important}
.m-day{grid-template-columns:44px 40px minmax(0,1fr)!important;gap:10px!important}
.m-stack{grid-template-columns:minmax(0,1fr)!important;gap:12px!important}
.m-two{grid-template-columns:repeat(2,minmax(0,1fr))!important}
.m-join{font-size:16px!important;gap:8px!important;padding:0 10px!important}
.m-join input{font-size:16px!important}
.m-foot{padding:0 16px!important;justify-content:center!important}
}"""
suball("@media (prefers-reduced-motion:reduce){[data-marq]{animation:none!important}}</style>",
       "@media (prefers-reduced-motion:reduce){[data-marq]{animation:none!important}}" + MOBILE_CSS + "</style>", 1)
