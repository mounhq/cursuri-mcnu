"""orar-andrei: MCNU brand kit v1.0 (2026-11-30) on top of the mcnu design system patch (orar_mcnu_ds.py).
Swaps the inlined mcnu.css / mcnu.js (12 Nov versions) for the current ones from puncte-mcnu/shared,
and updates the wordmark, theme-color, the season pre-paint and the light orange (4.2:1 on Bone -> 5.1:1).
    python3 orar_brand.py index.html <old mcnu.css> <old mcnu.js> <shared dir>
"""
import sys, pathlib
page_path, old_css_p, old_js_p, shared = sys.argv[1:5]
page = open(page_path, encoding='utf-8').read()
old_css = open(old_css_p, encoding='utf-8').read().rstrip('\n')
old_js = open(old_js_p, encoding='utf-8').read().rstrip('\n')
new_css = (pathlib.Path(shared) / 'mcnu.css').read_text(encoding='utf-8').rstrip('\n')
new_js = (pathlib.Path(shared) / 'mcnu.js').read_text(encoding='utf-8').rstrip('\n')
if 'MCNU brand kit v1.0' in page:
    raise SystemExit('already branded')
def once(t, old, new):
    n = t.count(old)
    if n != 1: raise SystemExit(f'expected 1x, found {n}: {old[:90]!r}')
    return t.replace(old, new)
page = once(page, old_css, new_css)
page = once(page, old_js, new_js)
page = once(page, '<a class="mc-home" href="https://mcnu.ro" translate="no"><span class="mc-ket">|</span>mcnu<span class="mc-ket">⟩</span>.ro</a>',
                  '<a class="mc-home" href="https://mcnu.ro" aria-label="mcnu.ro"></a>')
page = once(page, '<a href="https://mcnu.ro" translate="no"><span class="mc-ket">|</span>mcnu<span class="mc-ket">⟩</span>.ro</a>', '<a href="https://mcnu.ro">mcnu.ro</a>')
page = once(page, '<meta name="theme-color" content="#f8f7f3" media="(prefers-color-scheme: light)">', '<meta name="theme-color" content="#EDEBE6" media="(prefers-color-scheme: light)">')
page = once(page, '<meta name="theme-color" content="#161618" media="(prefers-color-scheme: dark)">', '<meta name="theme-color" content="#0B0B0C" media="(prefers-color-scheme: dark)">')
season = ";try{var p=new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/Bucharest',month:'numeric',day:'numeric'}).formatToParts(new Date()),g=function(k){return+p.find(function(x){return x.type===k}).value},n=g('month')*100+g('day');if(n>=1201||n<=106)document.documentElement.setAttribute('data-season','craciun')}catch(e){}"
head_js = "document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>"
page = once(page, head_js, head_js.replace('</script>', season + '</script>'))
page = once(page, '<link rel="preload" href="fonts/plus-jakarta-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>',
                  '<link rel="preload" href="fonts/plus-jakarta-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>\n'
                  '<link rel="preload" href="fonts/basement-grotesque-black-ro.woff2" as="font" type="font/woff2" crossorigin>')
n = page.count('#b4530f')
page = page.replace('#b4530f', '#9E4A0E')
page = page.replace('/* mcnu-ds:orar.', '/* MCNU brand kit v1.0 (2026-11-30, cursuri-mcnu/deploy/orar_brand.py). mcnu-ds:orar.', 1)
open(page_path, 'w', encoding='utf-8').write(page)
print(f'branded {page_path}: {len(page)} chars, light orange replaced {n}x')
