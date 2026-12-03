"""Calmer colours for orar-andrei: same layout and type, softer surfaces, muted colour blocks."""
import re, sys
path = sys.argv[1]
page = open(path, encoding='utf-8').read()
a = page.index('<style>'); b = page.index('</style>', a)
css = page[a:b]

DARK = ('--paper:#141413;--sheet:#1C1C1A;--ink:#E6E4DE;--mute:#A09E98;--grid:#2C2B29;--hatch:rgba(255,255,255,.06);'
        '--tint:22%;--strong:44%;--on-solid:#F2F0EA;--line:#4A4945;--inv:#353430;--on-inv:#F2F0EA;color-scheme:dark')
OLD_DARK = '--paper:#1A1A19;--sheet:#000000;--ink:#F3F3EE;--mute:#A6A6A0;--grid:#2E2E2C;--hatch:rgba(255,255,255,.16);--tint:28%;color-scheme:dark'

def once(old, new, count=1):
    global css
    n = css.count(old)
    if n != count:
        raise SystemExit(f'expected {count}x, found {n}: {old[:70]}')
    css = css.replace(old, new)

# Tokens. Light stays close to before; dark moves off pure black.
once('  --sheet:#FFFFFF;\n  --ink:#000000;', '  --sheet:#FCFCF9;\n  --ink:#121211;')
once('  --hatch:rgba(0,0,0,.17);\n  --tint:34%;',
     '  --hatch:rgba(0,0,0,.09);\n  --tint:30%;\n  --strong:80%;      /* how much of a subject colour a solid block keeps */\n'
     '  --on-solid:#000000;\n  --line:#121211;     /* structural borders */\n  --inv:#121211;      /* selected / highlighted surfaces */\n  --on-inv:#FCFCF9;')
once(OLD_DARK, DARK, 2)

# Selected states and dark strips: a raised grey in dark mode instead of a white slab.
once('background:var(--ink);color:var(--sheet)', 'background:var(--inv);color:var(--on-inv)', css.count('background:var(--ink);color:var(--sheet)'))
once('.dp.is-sel .dp-dots i{background:var(--sheet)}', '.dp.is-sel .dp-dots i{background:var(--on-inv)}')
# Structural borders get their own, softer colour; the red "now" line keeps the ink.
css = css.replace('solid var(--ink)', 'solid var(--line)')
once('.tg-now{position:absolute;left:0;right:0;top:calc(var(--t) * var(--rowh));z-index:3;height:0;border-top:3px solid var(--line)',
     '.tg-now{position:absolute;left:0;right:0;top:calc(var(--t) * var(--rowh));z-index:3;height:0;border-top:3px solid var(--ink)')

# Solid subject blocks: muted fill, text colour that works on it.
SOLID = 'background:color-mix(in srgb,var(--c) var(--strong),var(--sheet));color:var(--on-solid)'
once('.hero[data-flag]{background:var(--c);color:#000}', '.hero[data-flag]{' + SOLID + '}')
once('background:var(--c);color:#000;border-right:2px solid var(--line)', SOLID + ';border-right:2px solid var(--line)', 2)  # .slot-time, .subj-tab
once('.ev.is-course{background:var(--c);color:#000}', '.ev.is-course{' + SOLID + '}')
once('.ev.is-course::before{background:#000}', '.ev.is-course::before{background:var(--on-solid)}')
once('.ev.is-course.is-now{box-shadow:inset 0 0 0 3px #000}', '.ev.is-course.is-now{box-shadow:inset 0 0 0 3px var(--on-solid)}')
once('.dlg-top{padding:18px 18px 16px;background:var(--c);color:#000;', '.dlg-top{padding:18px 18px 16px;' + SOLID + ';')
once('.sd-track{position:relative;height:24px;border:2px solid #000;background:#fff}',
     '.sd-track{position:relative;height:24px;border:2px solid var(--on-solid);background:var(--sheet)}')
once('.sd-now{position:absolute;top:-7px;bottom:-7px;width:3px;margin-left:-1px;background:#000}',
     '.sd-now{position:absolute;top:-7px;bottom:-7px;width:3px;margin-left:-1px;background:var(--on-solid)}')
once('.hero-clash{display:inline-block;margin-top:8px;padding:3px 8px;background:#000;color:#fff;',
     '.hero-clash{display:inline-block;margin-top:8px;padding:3px 8px;background:var(--on-solid);color:var(--sheet);')
once('.hero-opt{display:block;width:max-content;margin-top:8px;padding:3px 9px;background:#000;color:#fff;',
     '.hero-opt{display:block;width:max-content;margin-top:8px;padding:3px 9px;background:var(--on-solid);color:var(--sheet);')

# Optionals: quieter dotted frame, stripes against the sheet instead of against white ink.
once('repeating-linear-gradient(135deg,var(--c) 0 5px,var(--ink) 5px 7px)', 'repeating-linear-gradient(135deg,var(--c) 0 5px,var(--sheet) 5px 7px)', 3)
once('.ev.is-opt{outline:3px dotted var(--ink);outline-offset:-3px}', '.ev.is-opt{outline:2px dotted var(--mute);outline-offset:-2px}')
once('.ev.is-opt.is-course::before{background:repeating-linear-gradient(135deg,#000 0 5px,transparent 5px 8px)}',
     '.ev.is-opt.is-course::before{background:repeating-linear-gradient(135deg,var(--on-solid) 0 5px,transparent 5px 8px)}')
once('.ev.is-opt.is-course{outline-color:#000}', '.ev.is-opt.is-course{outline-color:var(--on-solid)}')
once('.ev.is-opt.is-course .ev-tag.optag{background:#000;color:#fff}', '.ev.is-opt.is-course .ev-tag.optag{background:var(--on-solid);color:var(--sheet)}')
once('.lg-opt{background:var(--sheet);outline:2px dotted var(--ink);', '.lg-opt{background:var(--sheet);outline:2px dotted var(--mute);')
once('.lg-course{background:#FFD21F;box-shadow:inset 5px 0 0 #000}',
     '.lg-course{background:color-mix(in srgb,#FFD21F var(--strong),var(--sheet));box-shadow:inset 5px 0 0 var(--on-solid)}')

# The big "now" block keeps less colour than the small tiles; focus rings stay at full contrast.
once("  --strong:80%;      /* how much of a subject colour a solid block keeps */\n",
     "  --strong:80%;      /* how much of a subject colour a solid block keeps */\n  --hero-strong:58%; /* the big \"now\" block keeps less, it covers half a screen */\n")
once("--tint:22%;--strong:44%;", "--tint:22%;--strong:44%;--hero-strong:38%;", 2)
once(".hero[data-flag]{background:color-mix(in srgb,var(--c) var(--strong),var(--sheet));",
     ".hero[data-flag]{background:color-mix(in srgb,var(--c) var(--hero-strong),var(--sheet));")
css = css.replace("outline:3px solid var(--line)", "outline:3px solid var(--ink)")

page = page[:a] + css + page[b:]
page = page.replace('<meta name="theme-color" content="#1A1A19" media="(prefers-color-scheme: dark)">',
                    '<meta name="theme-color" content="#141413" media="(prefers-color-scheme: dark)">')
open(path, 'w', encoding='utf-8').write(page)
print('ok', css.count('var(--line)'), 'line refs')
