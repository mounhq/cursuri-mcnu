"""orar-anca: partials and exams look clearly different.

    python3 orar_anca_pt_vs_exam.py /srv/orar/public/index.html

Red = parțial, dark = examen: a chip on every card ("parțial" / "examen oral"), a stripe on the card's left edge,
and the two headings carry the same colour as a key. With partials shown, the box is "Parțiale și examene".
"""
import sys
from pathlib import Path

p = Path(sys.argv[1])
t = p.read_text(encoding='utf-8')
if 'kind-chip' in t:
    raise SystemExit('already applied')


def once(old, new):
    global t
    n = t.count(old)
    if n != 1:
        raise SystemExit(f'expected 1x, found {n}: {old[:90]!r}')
    t = t.replace(old, new)


once(""".day-title.ex-h{margin-top:26px}
""", """.day-title.ex-h{margin-top:30px}
/* Parțial (red) vs examen (dark): chip, left stripe, and the headings as the key */
.kind-chip{margin-bottom:5px;padding:2px 10px 3px;border-radius:999px;font:italic 700 13px/1.3 var(--display)}
.kind-chip.is-pt{background:#E0245E;color:#fff}
.kind-chip.is-ex{background:var(--ink);color:var(--card)}
.slot.is-pt .slot-btn{border-left:7px solid #E0245E}
.slot.is-ex .slot-btn{border-left:7px solid var(--ink)}
.kind-h::before{content:"";flex:none;width:14px;height:14px;border-radius:5px;background:var(--ink)}
.kind-h.is-pt::before{background:#E0245E}
.kind-h span{flex-basis:100%;font:700 13px/1.3 var(--text);color:var(--mute)}
.hero-label.is-ex{background:#42203A;color:#fff}
""")

# exam cards
once("""      const meta = [cap(DAY[wd(x.dn)]), x.kind.toLowerCase(), x.prof].filter(Boolean).join(', ');
      return `<li class="slot${past ? ' is-past' : ''}${k === 0 && !past ? ' is-now' : ''}"><button class="slot-btn" type="button" data-exam""",
     """      const meta = [cap(DAY[wd(x.dn)]), x.prof].filter(Boolean).join(', ');
      return `<li class="slot is-ex${past ? ' is-past' : ''}${k === 0 && !past ? ' is-now' : ''}"><button class="slot-btn" type="button" data-exam""")
once("""        <span class="slot-body"><span class="slot-subj">${esc(S.name)}</span><span class="slot-meta">${esc(meta)}</span><span class="slot-meta">${esc(cap(whereOf(x)))}</span></span>""",
     """        <span class="slot-body"><span class="kind-chip is-ex">${esc(x.kind.toLowerCase())}</span><span class="slot-subj">${esc(S.name)}</span><span class="slot-meta">${esc(meta)}</span><span class="slot-meta">${esc(cap(whereOf(x)))}</span></span>""")

# partial cards
once("""      const meta = [cap(DAY[wd(p.dn)]), at ? `parțial la ${at}` : 'parțial', e && e.prof, all ? groupsText(p.g) : ''].filter(Boolean).join(', ');""",
     """      const meta = [cap(DAY[wd(p.dn)]), at ? `la ${at}` : '', e && e.prof, all ? groupsText(p.g) : ''].filter(Boolean).join(', ');""")
once("""      return `<li class="slot${past ? ' is-past' : ''}${k === 0 && !past ? ' is-now' : ''}"><button class="slot-btn" type="button"${target ?""",
     """      return `<li class="slot is-pt${past ? ' is-past' : ''}${k === 0 && !past ? ' is-now' : ''}"><button class="slot-btn" type="button"${target ?""")
once("""        <span class="slot-body"><span class="slot-subj">${esc(S.name)}</span><span class="slot-meta">${esc(meta)}</span><span class="slot-meta">${esc(where)}</span></span>""",
     """        <span class="slot-body"><span class="kind-chip is-pt">parțial</span><span class="slot-subj">${esc(S.name)}</span><span class="slot-meta">${esc(meta)}</span><span class="slot-meta">${esc(where)}</span></span>""")

# headings
once("""    return pts.length ? `<h3 class="day-title">Parțiale</h3>${partListHTML(c, pts, true)}${ptSrcNote(null)}<h3 class="day-title ex-h">Sesiunea</h3>` : '';""",
     """    return pts.length ? `${PT_H}${partListHTML(c, pts, true)}${ptSrcNote(null)}${exH()}` : '';""")
once("""      ? `<h3 class="day-title">Parțiale</h3>${partListHTML(c, pts, false)}${ptSrcNote(c.g)}<h3 class="day-title ex-h">Sesiunea</h3>${exams}`""",
     """      ? `${PT_H}${partListHTML(c, pts, false)}${ptSrcNote(c.g)}${exH()}${exams}`""")
once("""  function allPartsHTML(c) {""", """  const PT_H = '<h3 class="day-title kind-h is-pt">Parțiale<span>Teste în timpul semestrului, la curs sau la seminar.</span></h3>';
  const exH = () => `<h3 class="day-title ex-h kind-h">Examene<span>${SESS ? `În ${esc(SESS.name)}, ${fmtDate(SESS.from)} – ${fmtDate(SESS.to)}` : 'În sesiune'}.</span></h3>`;

  function allPartsHTML(c) {""")
once("""    el.innerHTML = `${GRR}<header class="sec-head"><h2 class="sec-title">Examene</h2><p class="sec-sub">${esc(sub)}</p></header>${body}`;""",
     """    el.innerHTML = `${GRR}<header class="sec-head"><h2 class="sec-title">${pts.length ? 'Parțiale și examene' : 'Examene'}</h2><p class="sec-sub">${esc(sub)}</p></header>${body}`;""")
once("""    let h = `${GRR}<header class="sec-head"><h2 class="sec-title">Examene</h2><p class="sec-sub">${pts ?""",
     """    let h = `${GRR}<header class="sec-head"><h2 class="sec-title">${pts ? 'Parțiale și examene' : 'Examene'}</h2><p class="sec-sub">${pts ?""")

# the headings now say what and when, so the box's subtitle doesn't repeat it
once("""      ? `Parțialele din semestru, apoi ${SESS ? `${SESS.name}, ${rangeOf(SESS.from, SESS.to)}` : 'sesiunea'}. Grupa ${c.g}.`""",
     """      ? `Grupa ${c.g}.`""")
once("""<p class="sec-sub">${pts ? `Parțialele din semestru, apoi ${esc(when || 'sesiunea')}. ` : when ?""",
     """<p class="sec-sub">${pts ? '' : when ?""")

# exam hero: the dark label, like the exam cards
once("""<span class="hero-label">Examen</span>""", """<span class="hero-label is-ex">Examen</span>""")

p.write_text(t, encoding='utf-8')
print('ok')
