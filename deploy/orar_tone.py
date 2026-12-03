"""Dark mode for orar-andrei without muddy colours: dark tiles with a hint of the subject's colour,
the colour itself in the stripe and the code. Light mode keeps its pastel blocks.

    python3 orar_tone.py /srv/orar-andrei/public/index.html
"""
import sys

path = sys.argv[1]
page = open(path, encoding='utf-8').read()
a = page.index('<style>'); b = page.index('</style>', a)
css = page[a:b]


def once(old, new, count=1):
    global css
    n = css.count(old)
    if n != count:
        raise SystemExit(f'expected {count}x, found {n}: {old[:80]}')
    css = css.replace(old, new)


# Mix in OKLCH: darkening yellow or orange in sRGB is what turned them olive and brown.
css = css.replace('color-mix(in srgb,', 'color-mix(in oklch,')

# Light: unchanged amounts; the accent mix is 0, so stripes and codes stay black as before.
once('  --on-solid:#000000;\n', '  --on-solid:#000000;\n  --accent:0%;       /* dark mode: how much of the subject colour goes into stripes and codes */\n')
# Dark: tiles keep only a hint of colour (lectures more than labs); the colour moves to the stripe and the code.
once('--tint:22%;--strong:44%;--hero-strong:38%;--on-solid:#F2F0EA;',
     '--tint:11%;--strong:24%;--hero-strong:26%;--on-solid:#F2F0EA;--accent:88%;', 2)

ACCENT = 'color-mix(in oklch,var(--c) var(--accent),var(--on-solid))'
once('.ev.is-course::before{background:var(--on-solid)}', '.ev.is-course::before{background:' + ACCENT + '}')
once('.ev-code{font:400 15px/1 var(--display);letter-spacing:-.01em}',
     '.ev-code{font:400 15px/1 var(--display);letter-spacing:-.01em;color:' + ACCENT + '}\n.ev.is-off .ev-code{color:inherit}')
once('.slot-time b{font:400 21px/1 var(--display);letter-spacing:-.03em}',
     '.slot-time b{font:400 21px/1 var(--display);letter-spacing:-.03em;color:' + ACCENT + '}')
once('.subj-tab{padding:12px 4px;background:color-mix(in oklch,var(--c) var(--strong),var(--sheet));color:var(--on-solid);',
     '.subj-tab{padding:12px 4px;background:color-mix(in oklch,var(--c) var(--strong),var(--sheet));color:' + ACCENT + ';')
# The big "now" block: the room number carries the colour in dark mode, the block stays dark.
once('.hero-room-num{display:block;', '.hero-room-num{display:block;color:' + ACCENT + ';')

page = page[:a] + css + page[b:]
open(path, 'w', encoding='utf-8').write(page)
print('ok')
