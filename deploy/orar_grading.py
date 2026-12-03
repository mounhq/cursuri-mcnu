"""orar-andrei: links to how each subject is graded, on cursuri.mcnu.ro.

    python3 orar_grading.py /srv/orar-andrei/public/index.html

- Header: a "Cum se dă nota" button next to "Doar ce contează", to https://cursuri.mcnu.ro/.
- Materii: next to "Detalii", a "Cum se dă nota" link to that subject's card (cursuri.mcnu.ro/#af).
- A class's details dialog: the same link, like the one in the exam dialog.
Course ids on cursuri.mcnu.ro are the orar subject codes in lowercase. Once the page has read
cursuri.mcnu.ro/data.json, a subject missing from it links to the top of the site instead.
"""
import sys

path = sys.argv[1]
page = open(path, encoding='utf-8').read()


def once(old, new):
    global page
    n = page.count(old)
    if n != 1:
        raise SystemExit(f'expected 1x, found {n}: {old[:80]}')
    page = page.replace(old, new)


if 'class="grading"' in page:
    raise SystemExit('already patched')

ARROW = ('<svg width="11" height="11" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 9l6-6M4 3h5v5" '
         'stroke="currentColor" stroke-width="2.2" fill="none" stroke-linecap="square"/></svg>')

# CSS: the header button looks like "Doar ce contează"; both sit in one row that wraps on narrow phones.
once(".dlg-link{display:inline-block;margin:16px 0 6px;font-weight:800;font-size:14px}",
     ".dlg-link{display:inline-block;margin:16px 0 6px;font-weight:800;font-size:14px}\n"
     "/* How each subject is graded: links to cursuri.mcnu.ro */\n"
     ".mast-acts{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 0}\n"
     ".mast-acts .worth{margin:0}\n"
     ".grading{display:inline-flex;align-items:center;gap:7px;padding:6px 12px;border:2px solid var(--line);"
     "background:var(--sheet);color:var(--ink);font:800 14px/1.2 var(--text);text-decoration:none;white-space:nowrap}\n"
     ".grading svg{flex:none}\n"
     "a.subj-more{display:inline-block;margin-left:16px;color:inherit}\n"
     "/* phones: the buttons get their own full-width row under the wordmark and the clock, so the clock keeps its room */\n"
     "@media (max-width:640px){\n"
     "  .mast{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:0 16px;align-items:end}\n"
     "  .mast>div:first-child{display:contents}\n"
     "  .mast .wordmark,.mast .who{grid-column:1}\n"
     "  .mast .clock{grid-column:2;grid-row:1/span 2}\n"
     "  .mast-acts{grid-column:1/-1}\n"
     "}")

once('      <button type="button" class="worth" id="worth" role="switch" aria-checked="false" data-worth hidden>'
     '<span class="worth-sw" aria-hidden="true"></span>Doar ce contează</button>\n',
     '      <div class="mast-acts">\n'
     '        <button type="button" class="worth" id="worth" role="switch" aria-checked="false" data-worth hidden>'
     '<span class="worth-sw" aria-hidden="true"></span>Doar ce contează</button>\n'
     f'        <a class="grading" href="https://cursuri.mcnu.ro/" title="Notarea la fiecare materie, pe cursuri.mcnu.ro">'
     f'Cum se dă nota{ARROW}</a>\n'
     '      </div>\n')

once("  const icsUrl = () =>",
     "  // A subject's card on cursuri.mcnu.ro; there the course ids are the codes here, in lowercase.\n"
     "  const gradeUrl = k => `https://cursuri.mcnu.ro/${SESS && !SESS.courses[k.toLowerCase()] ? '' : '#' + esc(k.toLowerCase())}`;\n"
     "  const icsUrl = () =>")

once('<button class="subj-more" type="button" data-ev="${mine[0].id}">Detalii</button></div></li>`;',
     '<button class="subj-more" type="button" data-ev="${mine[0].id}">Detalii</button>'
     '<a class="subj-more" href="${gradeUrl(k)}">Cum se dă nota</a></div></li>`;')

once("        ${e.note ? `<p class=\"dlg-note\">${esc(e.note)}</p>` : ''}\n      </div>",
     "        ${e.note ? `<p class=\"dlg-note\">${esc(e.note)}</p>` : ''}\n"
     "        <a class=\"dlg-link\" href=\"${gradeUrl(e.sub)}\">Cum se dă nota, pe cursuri.mcnu.ro</a>\n      </div>")

open(path, 'w', encoding='utf-8').write(page)
print('ok')
