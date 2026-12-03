"""orar-andrei: MCNU brand kit v1.2 (2026-11-30). Swaps the inlined v1.0 mcnu.css/mcnu.js for v1.2,
sets data-service="orar-andrei" (Amber), adds "MCNU / orar-andrei", square corners, accent never as
text on Bone, and the room-number widths for JetBrains Mono (600/1000 em, every glyph).
    python3 orar_v12.py index.html <v1.0 mcnu.css> <v1.0 mcnu.js> <shared dir> <patch_v12.py dir>
"""
import sys, re, pathlib
page_p, old_css_p, old_js_p, shared, libdir = sys.argv[1:6]
sys.path.insert(0, libdir)
s = open(page_p, encoding='utf-8').read()
if 'brand kit v1.2' in s: raise SystemExit('already v1.2')
def once(t, a, b):
    n = t.count(a)
    if n != 1: raise SystemExit(f'expected 1x, found {n}: {a[:80]!r}')
    return t.replace(a, b)
s = once(s, open(old_css_p).read().rstrip('\n'), (pathlib.Path(shared)/'mcnu.css').read_text().rstrip('\n'))
s = once(s, open(old_js_p).read().rstrip('\n'), (pathlib.Path(shared)/'mcnu.js').read_text().rstrip('\n'))
s = once(s, '<html lang="ro"', '<html lang="ro" data-service="orar-andrei"')
s = s.replace('<a class="mc-home" href="https://mcnu.ro" aria-label="mcnu.ro"></a>',
         '<span class="mc-brand"><a class="mc-home" href="https://mcnu.ro" aria-label="mcnu.ro"></a><span class="mc-service" translate="no">/ orar-andrei</span></span>')
s = once(s, '<link rel="preload" href="fonts/plus-jakarta-sans-latin-wght-normal.woff2"', '<link rel="preload" href="fonts/jetbrains-mono-400.woff2"')
exec(open(libdir + '/patch_v12.py').read().split('for f in CSSFILES')[0])   # fix_css()
tot = {}
def style(m):
    css, n = fix_css(m.group(2))
    for a, b in n.items(): tot[a] = tot.get(a, 0) + b
    return m.group(1) + css + m.group(3)
s = re.sub(r'(<style[^>]*>)(.*?)(</style>)', style, s, flags=re.S)
# orar used --text as its text-font token; in v1.2 --text is the text colour
s = s.replace('--text:var(--font-text);', '', 1)
s = re.sub(r'((?<![-\w])font(?:-family)?\s*:[^;{}]*?)var\(--text\)', r'\1var(--font-text)', s)
s = re.sub(r'((?<![-\w])font(?:-family)?\s*:[^;{}]*?)var\(--text\)', r'\1var(--font-text)', s)
# room number fit: JetBrains Mono has one advance for every glyph
s, n = re.subn(r'(  const ADV = )\{[^\n]*\};\n', lambda m: m.group(1) + 'new Proxy({}, { get: () => 600 });\n', s)
if n != 1: raise SystemExit('ADV not found')
s = s.replace('// Room names in Plus Jakarta Sans 700: advance widths (1/1000 em), so long rooms like "Amf.703" still fit.',
              '// Room names in JetBrains Mono 700: every glyph advances 600/1000 em, so long rooms like "Amf.703" still fit.')
open(page_p, 'w', encoding='utf-8').write(s)
print('v1.2', tot)
