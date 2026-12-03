"""orar-anca: the exams notice gets angry, because exams are not cute.

    python3 orar_anca_notice_grr.py /srv/orar/public/index.html

A grumpy sticker (frowning face, anger vein that throbs, a shake every few seconds) on the notice's corner,
and the text says it. Motion stops under prefers-reduced-motion (the page's global rule).
"""
import sys
from pathlib import Path

p = Path(sys.argv[1])
t = p.read_text(encoding='utf-8')
if 'class="grr"' in t:
    raise SystemExit('already applied')


def once(old, new):
    global t
    n = t.count(old)
    if n != 1:
        raise SystemExit(f'expected 1x, found {n}: {old[:90]!r}')
    t = t.replace(old, new)


once(""".notice-actions .news-ok{margin-top:0}
""", """.notice-actions .news-ok{margin-top:0}
#notice{position:relative}
#notice .news-title{padding-right:50px}
.grr{position:absolute;top:-12px;right:-8px;width:68px;height:68px;overflow:visible;transform-origin:50% 60%;animation:grr 3.2s ease-in-out infinite}
.grr-vein{transform-box:fill-box;transform-origin:center;animation:throb .9s ease-in-out infinite}
@keyframes grr{0%,22%,100%{transform:rotate(0)}4%{transform:rotate(-11deg)}8%{transform:rotate(10deg)}12%{transform:rotate(-8deg)}16%{transform:rotate(6deg)}20%{transform:rotate(-3deg)}}
@keyframes throb{0%,100%{transform:scale(1)}50%{transform:scale(1.3)}}
""")
once("""  function renderNotice(c) {""", """  const GRR = `<svg class="grr" viewBox="0 0 64 64" aria-hidden="true" focusable="false">
    <circle cx="30" cy="36" r="23" fill="#FF7A93" stroke="#42203A" stroke-width="2.5"/>
    <ellipse cx="16" cy="45" rx="4.5" ry="2.6" fill="#C8306E" opacity=".4"/><ellipse cx="44" cy="45" rx="4.5" ry="2.6" fill="#C8306E" opacity=".4"/>
    <path d="M14 26l11 6M46 26l-11 6" stroke="#42203A" stroke-width="3.6" stroke-linecap="round"/>
    <circle cx="23" cy="38" r="2.7" fill="#42203A"/><circle cx="37" cy="38" r="2.7" fill="#42203A"/>
    <path d="M22 51q8-7 16 0" fill="none" stroke="#42203A" stroke-width="3.2" stroke-linecap="round"/>
    <g class="grr-vein" fill="none" stroke="#E0245E" stroke-width="3.2" stroke-linecap="round"><path d="M47 9q4 0 4-4M55 5q0 4 4 4M59 13q-4 0-4 4M51 17q0-4-4-4"/></g>
  </svg>`;

  function renderNotice(c) {""")
once("""    const sub = `Aveți de acum examenele în aplicație${SESS ? `: ${SESS.name}, ${rangeOf(SESS.from, SESS.to)}` : ''}.`""",
     """    const sub = `Aveți de acum examenele în aplicație. Nu sunt drăguțe deloc, grrr.${SESS ? ` ${cap(SESS.name)}: ${rangeOf(SESS.from, SESS.to)}.` : ''}`""")
once("""    el.innerHTML = `<p class="news-title">Heeeeyyy girlieeesss! ✨</p>""",
     """    el.innerHTML = `${GRR}<p class="news-title">Heeeeyyy girlieeesss!</p>""")
p.write_text(t, encoding='utf-8')
print('ok')
