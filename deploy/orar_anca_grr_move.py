"""orar-anca: the angry sticker goes on the exams boxes (group pane and whole-series table), not on the notice.
The notice is back to its first text (no "grrr").

    python3 orar_anca_grr_move.py /srv/orar/public/index.html
"""
import sys
from pathlib import Path

p = Path(sys.argv[1])
t = p.read_text(encoding='utf-8')


def once(old, new):
    global t
    n = t.count(old)
    if n != 1:
        raise SystemExit(f'expected 1x, found {n}: {old[:90]!r}')
    t = t.replace(old, new)


once("""#notice{position:relative}
#notice .news-title{padding-right:50px}
""", """#exams,#allExams{position:relative}
#exams .sec-head,#allExams .sec-head{padding-right:44px}
""")
once("""    el.innerHTML = `${GRR}<p class="news-title">Heeeeyyy girlieeesss!</p>""",
     """    el.innerHTML = `<p class="news-title">Heeeeyyy girlieeesss! ✨</p>""")
once("""    const sub = `Aveți de acum examenele în aplicație. Nu sunt drăguțe deloc, grrr.${SESS ? ` ${cap(SESS.name)}: ${rangeOf(SESS.from, SESS.to)}.` : ''}`""",
     """    const sub = `Aveți de acum examenele în aplicație${SESS ? `: ${SESS.name}, ${rangeOf(SESS.from, SESS.to)}` : ''}.`""")
once("""    el.innerHTML = `<header class="sec-head"><h2 class="sec-title">Examene</h2>""",
     """    el.innerHTML = `${GRR}<header class="sec-head"><h2 class="sec-title">Examene</h2>""")
once("""    let h = `<header class="sec-head"><h2 class="sec-title">Examene</h2>""",
     """    let h = `${GRR}<header class="sec-head"><h2 class="sec-title">Examene</h2>""")
if 'grrr' in t:
    raise SystemExit('grrr still in the page')
p.write_text(t, encoding='utf-8')
print('ok')
