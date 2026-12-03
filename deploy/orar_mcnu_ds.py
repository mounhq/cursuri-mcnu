"""orar-andrei: the mcnu design system, the look of mcnu.ro shared with cursuri, prezenta and puncte-sabd.

    python3 orar_mcnu_ds.py /srv/orar-andrei/public/index.html /path/to/puncte-mcnu/shared

The second argument is the folder with mcnu.css and mcnu.js (the design system's source of truth).
The timetable is an offline app, so unlike the other services it does not link those files: they are
inlined here, and only the fonts stay separate (public/fonts/*.woff2, which the service worker keeps
the first time they are used). To pick up a later change in mcnu.css, restore the page from the backup
and run this again.

What changes:
- Palette, borders and type: the timetable's own tokens (--paper, --sheet, --line, --inv...) now point at
  the mcnu ones. Structural borders become hairlines, surfaces get the mcnu radius, small labels go mono.
- Fonts: Plus Jakarta Sans and IBM Plex Mono, self-hosted. The embedded Basement Grotesque and the
  Google Fonts request for Archivo are gone.
- The page's "--accent" (a percentage: how much of a subject colour goes into stripes in dark mode) is
  renamed "--subj-mix", because --accent is the service's accent colour in the design system (orange here).
- ADV, the advance widths that fit the hero's room number to its box, are now those of Jakarta 700
  (measured in Chrome with canvas.measureText at 1000px).
- A top line with the |mcnu>.ro home link and the theme switch, and the shared footer.
tools/orar.py only rewrites the <script id="orar-data"> block, so it keeps working on the patched page.
"""
import pathlib
import re
import sys

path = sys.argv[1]
ds = pathlib.Path(sys.argv[2])
page = open(path, encoding='utf-8').read()
mcnu_css = (ds / 'mcnu.css').read_text(encoding='utf-8')
mcnu_js = (ds / 'mcnu.js').read_text(encoding='utf-8')

if 'mcnu-ds:orar' in page:
    raise SystemExit('already patched')


def once(text, old, new):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f'expected 1x, found {n}: {old[:90]}')
    return text.replace(old, new)


# ---------------------------------------------------------------- head
THEME_INIT = ("<script>try{var m=document.cookie.match(/(?:^|; )mcnu-theme=(dark|light)/),t=m?m[1]:localStorage.getItem('mcnu:theme');"
              "if(t==='dark'||t==='light')document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>")
page = once(page,
            '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900&display=swap">\n',
            THEME_INIT + '\n<link rel="preload" href="fonts/plus-jakarta-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>\n')
page = once(page, '<meta name="theme-color" content="#E8E8E3" media="(prefers-color-scheme: light)">',
            '<meta name="theme-color" content="#f8f7f3" media="(prefers-color-scheme: light)">')
page = once(page, '<meta name="theme-color" content="#141413" media="(prefers-color-scheme: dark)">',
            '<meta name="theme-color" content="#161618" media="(prefers-color-scheme: dark)">')

# ---------------------------------------------------------------- stylesheet
style = re.search(r'<style>\n(.*?)</style>', page, re.S)
if not style:
    raise SystemExit('no <style> block')
css = style.group(1)

# 1. the embedded display font goes
css, n = re.subn(r'/\* Basement Grotesque[^\n]*\n@font-face\{font-family:"Orar Display";[^\n]*\n', '', css)
if n != 1:
    raise SystemExit('embedded display font not found')

# 2. tokens: the mcnu palette under the names the components already use
TOKENS = '''/* mcnu-ds:orar. Tokens: the mcnu palette under the names the timetable's components use.
   --accent / --accent-ink are the service's accent (orange). Subject colours still come from the data (--c). */
:root{
  --accent:#b4530f;
  --accent-ink:#ffffff;
  --sheet:var(--raised);
  --mute:var(--muted);
  --grid:var(--hair);
  --hatch:rgba(0,0,0,.07);
  --tint:30%;
  --strong:80%;      /* how much of a subject colour a solid block keeps */
  --hero-strong:58%; /* the big "now" block keeps less, it covers half a screen */
  --on-solid:#1d1c1a;
  --subj-mix:0%;     /* dark mode: how much of the subject colour goes into stripes and codes */
  --line:var(--hair);   /* structural borders */
  --inv:var(--ink);     /* selected / highlighted surfaces */
  --on-inv:var(--raised);
  --rowh:54px;
  --p0:#2F3BFF;  /* săptămâni impare */
  --p1:#DC2A0A;  /* săptămâni pare */
  --display:var(--font-text);
  --text:var(--font-text);
  padding-top:env(safe-area-inset-top,0px);
  padding-bottom:env(safe-area-inset-bottom,0px);
}
@media (prefers-color-scheme:dark){
  :root:not([data-theme="light"]){--accent:#f0a05a;--accent-ink:#1f1206;--hatch:rgba(255,255,255,.06);--tint:11%;--strong:24%;--hero-strong:26%;--on-solid:#efeee9;--subj-mix:88%;--inv:color-mix(in oklch,var(--ink) 16%,var(--raised));--on-inv:var(--ink)}
}
:root[data-theme="dark"]{--accent:#f0a05a;--accent-ink:#1f1206;--hatch:rgba(255,255,255,.06);--tint:11%;--strong:24%;--hero-strong:26%;--on-solid:#efeee9;--subj-mix:88%;--inv:color-mix(in oklch,var(--ink) 16%,var(--raised));--on-inv:var(--ink)}
'''
start = css.index(':root{')
end = css.index('\n', css.index(':root[data-theme="dark"]{')) + 1
css = css[:start] + TOKENS + css[end:]
css = once(css, '*,*::before,*::after{box-sizing:inherit}\n', '')   # mcnu.css sets border-box everywhere

# 3. "--accent" was a percentage here; that name now belongs to the accent colour
if css.count('var(--accent)') < 5:
    raise SystemExit('expected the subject-mix uses of var(--accent)')
css = css.replace('var(--accent)', 'var(--subj-mix)')

# 4. type: Jakarta instead of Basement Grotesque (which was heavy at weight 400) and Archivo
def display_font(m):
    return f'font:650 {m.group(1)}/{max(float(m.group(2)), 1.02):g} var(--display)'


css, n = re.subn(r'font:400 ([^;{}]+?)/([\d.]+) var\(--display\)', display_font, css)
if n < 20:
    raise SystemExit(f'expected the display-font rules, found {n}')
WEIGHTS = {'800': '650', '700': '600', '600': '500', '500': '450'}
css = re.sub(r'font-weight:(800|700|600|500)\b', lambda m: 'font-weight:' + WEIGHTS[m.group(1)], css)
css = re.sub(r'font:(800|700|600|500) ', lambda m: 'font:' + WEIGHTS[m.group(1)] + ' ', css)
css = re.sub(r'font-stretch:\d+%;?', '', css)   # Archivo's width axis
css = once(css, '.wordmark{margin:0;font:650 clamp(58px,15vw,124px)/1.02 var(--display);letter-spacing:-.045em}\n', '')
css = once(css, '  .wordmark{font-size:52px}\n', '')

# 5. structure: hairlines instead of 2px rules, thinner rings
css = css.replace('2px solid var(--line)', '1px solid var(--line)')
css = css.replace('border-top:2px solid currentColor', 'border-top:1px solid currentColor')
css = css.replace('border:2px solid var(--on-solid)', 'border:1px solid var(--on-solid)')
css = css.replace('border:2px solid currentColor', 'border:1.5px solid currentColor')
css = css.replace('border:2px dashed var(--ink)', 'border:1px dashed var(--field)')
css = css.replace('inset 0 0 0 3px', 'inset 0 0 0 2px')
css = css.replace('text-decoration-thickness:2px', 'text-decoration-thickness:1.5px')
css = once(css, 'gap:2px;min-width:320px;background:var(--grid)', 'gap:1px;min-width:320px;background:var(--grid)')
css = once(css, '.sc{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:2px;', '.sc{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:1px;')
css = once(css, 'border-width:2px 0 0}}', 'border-width:1px 0 0}}')
css = once(css, '.slot-btn.is-opt{border-style:dotted;border-width:3px}', '.slot-btn.is-opt{border-style:dotted;border-width:2px}')

# 6. the mcnu layer: what the tokens alone cannot say
LAYER = '''
/* ---- mcnu-ds:orar. The mcnu look on top of the timetable's own components ---- */
body{background:var(--grain) 0 0/220px 220px,var(--paper)}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
a{text-decoration-color:color-mix(in srgb,var(--accent) 65%,transparent)}
.wrap{padding-top:clamp(1.25rem,4vh,2rem)}
.mc-topline{margin-bottom:clamp(1.5rem,5vh,2.5rem)}
.mc-footer{margin-top:clamp(2rem,6vh,3rem)}

/* masthead */
.who{margin-top:.7rem;color:var(--faint);font:500 var(--fs-meta)/1.5 var(--font-mono)}
.clock-time{color:var(--ink);font:600 clamp(2rem,7.5vw,3.25rem)/1 var(--font-text);letter-spacing:-.03em}
.clock-date{color:var(--soft);font:500 var(--fs-meta)/1.4 var(--font-mono)}
.clock-week{color:var(--faint);font:400 var(--fs-meta)/1.4 var(--font-mono)}

/* the sheet: one raised panel with hairline sections, like the paper on mcnu.ro */
.sheet{border-radius:var(--radius);overflow:clip;box-shadow:0 1px 2px var(--shadow)}

/* controls */
.btn,.worth,.grading,.opt-change,.dlg-back,.dlg-close,.foot summary,.foot button{border-radius:var(--radius-sm)}
.btn{border-color:transparent;background:var(--ink);color:var(--paper)}
.btn--ghost,.worth,.grading,.opt-change,.dlg-back,.foot summary,.foot button{border-color:var(--hair);background:var(--tile);color:var(--ink)}
.worth[aria-checked="true"]{border-color:transparent}
.seg{border-radius:var(--radius-sm);overflow:hidden}
.dp-row{border-radius:12px;overflow:hidden}
.dp.is-today:not(.is-sel){box-shadow:inset 0 -3px 0 var(--accent)}
.slot-btn,.multi,.subj,.pick-opt{border-radius:12px;overflow:hidden}
.multi:has(+.multi-warn){border-radius:12px 12px 0 0}
.multi-warn{border-radius:0 0 12px 12px}
.day-free{border-radius:12px}
.tg,.sc{border-radius:12px;overflow:hidden}
.ev{border-radius:6px}
.sc-x{border-radius:5px;overflow:hidden}
.sd-track{border-radius:6px;overflow:hidden}
.lg i{border-radius:3px}
.install img{border-radius:10px}
.news{padding-left:21px;box-shadow:inset 3px 0 0 var(--accent)}
.dlg{border-radius:var(--radius);box-shadow:0 24px 48px -16px rgb(0 0 0 / .45)}
@media (max-width:600px){.dlg{border-radius:var(--radius) var(--radius) 0 0}}

/* the room number in the hero: fitted to its box with ADV (Jakarta 700) in the script */
.hero-room-num{font-weight:700;line-height:.86}

/* "now" in the week grid, in the service's accent */
.tg-now{border-top:2px solid var(--accent)}
.tg-now span{padding:3px 5px;border-radius:4px 0 0 0;background:var(--accent);color:var(--accent-ink);font:500 .66rem/1 var(--font-mono)}

/* small labels go mono, as on mcnu.ro */
.dp-d,.tg-ddate,.tg-hr span,.sd-scale,.sc-h,.sc-n small,.sc-off,.slot-room small,.hero-room-lbl,.dlg-kind,.gap{font-family:var(--font-mono);font-weight:500;letter-spacing:.02em}
.sc-h{color:var(--faint);font-size:.7rem;letter-spacing:.08em;text-transform:uppercase}
.dlg-kind{font-size:.72rem;letter-spacing:.08em;text-transform:uppercase}

/* badges */
.par{padding:.12rem .5rem .16rem;border:0;border-radius:999px;font:500 .7rem/1.3 var(--font-mono);letter-spacing:.02em}
.opt-badge,.day-rel,.pick-clash,.hero-clash,.hero-opt,.ev-tag.sgtag,.ev-tag.optag,.ev-tag.mbtag,.subj-opt{border-radius:999px}
.opt-badge,.day-rel{font-family:var(--font-mono);font-weight:500}
.subj-opt{padding:.1rem .45rem;border-color:var(--hair);font:500 .68rem/1.3 var(--font-mono)}
'''
css = mcnu_css.rstrip('\n') + '\n\n' + css.rstrip('\n') + '\n' + LAYER
page = page[:style.start(1)] + css + page[style.end(1):]

# ---------------------------------------------------------------- markup
KET_HOME = '<span class="mc-ket">|</span>mcnu<span class="mc-ket">⟩</span>.ro'
THEME_BTN = ('<button class="mc-theme" type="button" data-theme-toggle aria-label="Comută tema"><svg viewBox="0 0 16 16" aria-hidden="true">'
             '<circle cx="8" cy="8" r="6.25" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 1.75a6.25 6.25 0 0 1 0 12.5z" fill="currentColor"/></svg></button>')
page = once(page, '<div class="wrap">\n  <header class="mast">',
            '<div class="wrap">\n'
            '  <div class="mc-topline">\n'
            f'    <a class="mc-home" href="https://mcnu.ro" translate="no">{KET_HOME}</a>\n'
            f'    <span class="mc-clock">{THEME_BTN}</span>\n'
            '  </div>\n'
            '  <header class="mast">')
page = once(page, '<h1 class="wordmark">Orar</h1>', '<h1 class="mc-title is-display wordmark">Orar</h1>')
page = once(page, '  </footer>\n</div>\n\n<dialog class="dlg" id="dlg"></dialog>',
            '  </footer>\n'
            '  <footer class="mc-footer">\n'
            f'    <a href="https://mcnu.ro" translate="no">{KET_HOME}</a>\n'
            '    <span><a href="https://cursuri.mcnu.ro/">Cum se dă nota</a></span>\n'
            '    <span class="mc-sep">© 2026</span>\n'
            '  </footer>\n'
            '</div>\n\n<dialog class="dlg" id="dlg"></dialog>')

# ---------------------------------------------------------------- script
ADV = ('{"0":708,"1":403,"2":597,"3":611,"4":654,"5":615,"6":602,"7":559,"8":632,"9":602,"A":712,"B":691,"C":774,"D":740,"E":595,"F":586,'
       '"G":808,"H":733,"I":279,"J":393,"K":679,"L":543,"M":893,"N":741,"O":878,"P":648,"Q":878,"R":661,"S":647,"T":542,"U":718,"V":697,'
       '"W":1020,"X":661,"Y":660,"Z":571,"a":580,"b":672,"c":608,"d":672,"e":612,"f":406,"g":652,"h":593,"i":252,"j":252,"k":577,"l":252,'
       '"m":924,"n":593,"o":652,"p":672,"q":672,"r":374,"s":514,"t":413,"u":593,"v":566,"w":883,"x":558,"y":586,"z":481,".":378,"-":600,'
       '"/":506," ":178,"_":663}')
page = once(page, '  // Room names in Basement Grotesque: advance widths (1/1000 em), so long rooms like "Amf.703" still fit.\n',
            '  // Room names in Plus Jakarta Sans 700: advance widths (1/1000 em), so long rooms like "Amf.703" still fit.\n')
page, n = re.subn(r'  const ADV = \{[^\n]*\};\n', lambda m: '  const ADV = ' + ADV + ';\n', page)
if n != 1:
    raise SystemExit('ADV table not found')

# the shared runtime (theme switch), inline because the app works offline
page = once(page, "<script>\n(() => {\n  'use strict';\n  const KEY = 'orar-andrei:instalare';",
            '<script>\n' + mcnu_js.rstrip('\n') + "\n</script>\n<script>\n(() => {\n  'use strict';\n  const KEY = 'orar-andrei:instalare';")

open(path, 'w', encoding='utf-8').write(page)
print(f'patched {path}: {len(page)} chars')
