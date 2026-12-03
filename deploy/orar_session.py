"""orar-andrei in the exam session: the exam dates from cursuri.mcnu.ro, on their own once the session is near.

    python3 orar_session.py /srv/orar-andrei/public/index.html

- 14 days before the session: a strip with the first exam and a button for the calendar.
- From the day after the last class until the session ends: the hero shows the next exam, and the session
  calendar takes the place of the timetable (which stays one button away).
Dates are read in the browser from https://cursuri.mcnu.ro/data.json (CORS open on that site) and kept in
localStorage, so the phone still has them offline. The optional and the semigroup picked in the app apply.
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


CSS = """/* Exam session: dates from cursuri.mcnu.ro */
.sc{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:2px;background:var(--grid);border:2px solid var(--line)}
.sc>*{min-width:0;background:var(--sheet)}
.sc-h{padding:7px 4px 6px;font-weight:800;font-size:13px;text-align:center}
.sc-d{display:flex;flex-direction:column;gap:4px;min-height:84px;padding:6px}
.sc-d.is-we{background:repeating-linear-gradient(135deg,transparent 0 6px,var(--hatch) 6px 8px),var(--sheet)}
.sc-d.is-out{background:var(--grid)}
.sc-d.is-out>*{visibility:hidden}
.sc-d.is-past>*{opacity:.42}
.sc-d.is-today{box-shadow:inset 0 0 0 3px var(--ink)}
.sc-n{font:400 20px/1 var(--display);letter-spacing:-.02em}
.sc-n small{margin-left:4px;font:800 11px/1 var(--text);letter-spacing:0;color:var(--mute)}
.sc-off{font-weight:800;font-size:11px;color:var(--mute)}
.sc-x{position:relative;display:block;width:100%;padding:4px 5px 5px 9px;border:0;text-align:left;background:color-mix(in oklch,var(--c) var(--strong),var(--sheet));color:var(--on-solid);font:800 12px/1.15 var(--text);font-stretch:82%;cursor:pointer}
.sc-x::before{content:"";position:absolute;top:0;bottom:0;left:0;width:4px;background:color-mix(in oklch,var(--c) var(--accent),var(--on-solid))}
.sc-x b{display:block;font:400 14px/1 var(--display);letter-spacing:-.01em;color:color-mix(in oklch,var(--c) var(--accent),var(--on-solid))}
.sc-x span{display:block;margin-top:2px}
.sess-list{margin-top:16px}
.sess-note{margin:12px 0 0;color:var(--mute);font-weight:500;font-size:14px}
.sess-note a{color:var(--ink);font-weight:700}
.sess-tools{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
.dlg-pass{margin:0;padding:0 0 0 18px;font-size:14px}
.dlg-pass li+li{margin-top:4px}
.dlg-link{display:inline-block;margin:16px 0 6px;font-weight:800;font-size:14px}
.dlg .sc-d{min-height:64px}
@media (max-width:640px){
  .sc-d,.dlg .sc-d{min-height:58px;padding:4px}
  .sc-n{font-size:16px}
  .sc-n small{display:block;margin:2px 0 0;font-size:10px}
  .sc-x{padding:3px 3px 3px 7px}
  .sc-x::before{width:3px}
  .sc-x span{display:none}
  .sc-x b{font-size:12px}
}

/* Board */"""
once("/* Board */", CSS)

once('    <section class="strip news opt" id="opt" hidden aria-live="polite"></section>\n',
     '    <section class="strip news opt" id="opt" hidden aria-live="polite"></section>\n'
     '    <section class="strip news" id="sessSoon" hidden></section>\n')
once('    <section class="hero" id="hero"></section>\n',
     '    <section class="hero" id="hero"></section>\n'
     '    <section class="pane" id="sess" hidden></section>\n')

JS = r"""  const semiBadge = e => (e.sg && !SEMI ? `<span class="opt-badge">${esc(DATA.group)}/${esc(e.sg)}</span>` : '');

  // ---- exam session: the dates are kept on cursuri.mcnu.ro (data.json); the phone keeps the last copy for offline
  const SESS_URL = 'https://cursuri.mcnu.ro/data.json';
  const SESS_SOON = 14;   // days before the session when the strip shows up
  let SESS = null;        // { from, to, off: {dn: name}, exams: [...], courses: {id: {name, pass}}, source }
  const toMin = t => { const [h, m] = String(t).split(':').map(Number); return h * 60 + (m || 0); };
  function readSession(data) {
    const sem = ((data && data.semesters) || []).find(s => s.n === (CAL.semester === 'II' ? 2 : 1));
    if (!sem || !sem.session) return null;
    const exams = [], courses = {}, off = {};
    sem.courses.forEach(c => {
      const sub = Object.keys(SUBJ).find(k => k.toLowerCase() === c.id);
      if (!sub) return;
      courses[c.id] = { name: c.name, pass: (c.pass || []).map(p => (typeof p === 'string' ? p : [p.t, p.v].filter(Boolean).join(' '))) };
      (c.exams || []).forEach(x => exams.push({ dn: iso(x.date), sub, id: c.id, label: x.label, time: x.time || '', room: x.room || '', hours: x.hours || 2, sg: x.semigroup || '' }));
    });
    Object.entries(sem.session.off || {}).forEach(([d, name]) => { off[iso(d)] = name; });
    return { from: iso(sem.session.from), to: iso(sem.session.to), off, exams, courses, source: data.calendar_source || '' };
  }
  const slimSession = data => ({ calendar_source: data.calendar_source, semesters: (data.semesters || []).map(s => ({ n: s.n, session: s.session, courses: s.courses.map(c => ({ id: c.id, name: c.name, pass: c.pass, exams: c.exams })) })) });
  try { SESS = readSession(JSON.parse(store.get('sesiune') || 'null')); } catch (_) { SESS = null; }
  fetch(SESS_URL, { cache: 'no-cache' })
    .then(r => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
    .then(data => { store.set('sesiune', JSON.stringify(slimSession(data))); SESS = readSession(data); refresh(); })
    .catch(() => { /* offline: the saved copy stays */ });

  // The exams of this phone's student: their optional (all of them until one is picked) and their semigroup.
  const myExams = () => (SESS ? SESS.exams : [])
    .filter(x => (!SUBJ[x.sub].optional || !CHOICE || CHOICE.s === x.sub) && (!x.sg || !SEMI || x.sg === SEMI))
    .sort((x, y) => x.dn - y.dn || toMin(x.time || '0') - toMin(y.time || '0'));
  const examPast = (x, now) => x.dn < now.dn || (x.dn === now.dn && x.time !== '' && now.min >= toMin(x.time) + x.hours * 60);
  const icsUrl = () => (/iPhone|iPad|Macintosh/.test(navigator.userAgent) ? 'webcal://' : 'https://') + 'cursuri.mcnu.ro/sesiune.ics';
  const rangeDn = (a, b) => { const x = dateOf(a), y = dateOf(b); return x.getUTCMonth() === y.getUTCMonth() ? `${x.getUTCDate()}–${fmtDate(b)}` : `${fmtDate(a)} – ${fmtDate(b)}`; };
"""
once("  const semiBadge = e => (e.sg && !SEMI ? `<span class=\"opt-badge\">${esc(DATA.group)}/${esc(e.sg)}</span>` : '');\n", JS)

# Mode, hero, calendar, dialogs: after the class hero.
JS2 = r"""  // '' (nothing), 'soon' (strip, while classes still run) or 'on' (classes over, until the session ends)
  function sessionMode(c) {
    if (!SESS || c.now.dn > SESS.to) return '';
    if (c.now.dn >= SESS.from || c.st === 'after') return 'on';
    return c.now.dn >= SESS.from - SESS_SOON ? 'soon' : '';
  }

  function renderExamHero(c, el) {
    const all = myExams(), left = all.filter(x => !examPast(x, c.now)), x = left[0];
    if (!x) {
      el.innerHTML = `<div class="hero-in"><h2 class="hero-ask">${all.length ? 'Gata cu examenele anunțate' : 'Sesiunea'}</h2><p class="hero-note">${all.length ? 'Dacă se mai anunță ceva, apare aici.' : 'Nicio dată de examen anunțată încă. Datele apar aici singure, când se anunță.'}</p></div>`;
      return;
    }
    const S = SUBJ[x.sub], k = x.dn - c.now.dn, d = dateOf(x.dn), at = x.time ? `, la ${x.time}` : '';
    el.setAttribute('data-flag', '');
    el.style.setProperty('--c', S.c);
    const when = k === 0 ? `azi${at}` : k === 1 ? `mâine${at}` : `${DAY[wd(x.dn)]}, ${fmtDate(x.dn)}, peste ${ro(k, 'zi', 'zile')}`;
    const ctx = c.now.dn < SESS.from ? `Orele s-au terminat. Sesiunea începe ${DAY[wd(SESS.from)]}, ${fmtDate(SESS.from)}.` : `Sesiunea, ${rangeDn(SESS.from, SESS.to)}. Examenul ${all.indexOf(x) + 1} din ${all.length} anunțate.`;
    const big = x.room || String(d.getUTCDate());
    const meta = [`${cap(DAY[wd(x.dn)])}, ${fmtDate(x.dn)}`, x.time ? `ora ${x.time}` : 'ora încă neanunțată', x.room ? '' : 'sala încă neanunțată'].filter(Boolean).join(', ');
    const next = left[1];
    const after = next ? `Apoi: ${esc(SUBJ[next.sub].short)}, ${esc(next.label.toLowerCase())}, ${DAY[wd(next.dn)]}, ${fmtDate(next.dn)}.` : 'După el, niciun alt examen anunțat.';
    el.innerHTML = `<div class="hero-in"><div class="hero-grid">
      <p class="hero-context">${esc(ctx)}</p>
      <p class="hero-head"><span class="hero-label">${esc(x.label)}</span><span class="hero-when" id="examWhen">${esc(when)}</span></p>
      <p class="hero-room"><span class="hero-room-lbl">${x.room ? 'sala' : MON_S[d.getUTCMonth()]}</span><span class="hero-room-num" style="--w:${roomWidth(big).toFixed(3)}">${esc(big)}</span></p>
      <div class="hero-info">
        <h2 class="hero-subj">${esc(S.name)}</h2>
        <p class="hero-meta">${esc(meta)}</p>
        ${S.optional ? '<span class="hero-opt opt-badge">Opțional</span>' : ''}
        ${x.sg && !SEMI ? `<span class="hero-opt opt-badge">Semigrupa ${esc(DATA.group)}/${esc(x.sg)}</span>` : ''}
        <button class="hero-more" type="button" data-exam="${all.indexOf(x)}">Detalii</button>
      </div>
      </div></div><p class="hero-after">${after}</p>`;
  }

  // The session's weeks, Monday to Sunday, then the same exams as a list.
  function sessionBody(c) {
    const xs = myExams();
    let h = '<div class="sc" aria-hidden="true">' + DAY_S.map(d => `<span class="sc-h">${d}</span>`).join('');
    for (let dn = mondayOf(SESS.from); dn <= mondayOf(SESS.to) + 6; dn++) {
      const d = dateOf(dn);
      const cls = ['sc-d', wd(dn) > 4 ? 'is-we' : '', dn < SESS.from || dn > SESS.to ? 'is-out' : '', dn < c.now.dn ? 'is-past' : '', dn === c.now.dn ? 'is-today' : ''].filter(Boolean).join(' ');
      const month = dn === SESS.from || d.getUTCDate() === 1 ? `<small>${MON_S[d.getUTCMonth()]}</small>` : '';
      const chips = xs.map((x, i) => (x.dn === dn ? `<button type="button" class="sc-x" data-exam="${i}" tabindex="-1" style="--c:${SUBJ[x.sub].c}"><b>${esc(SUBJ[x.sub].code)}</b><span>${esc(x.label)}</span></button>` : '')).join('');
      h += `<div class="${cls}"><span class="sc-n">${d.getUTCDate()}${month}</span>${SESS.off[dn] ? '<span class="sc-off">liber</span>' : ''}${chips}</div>`;
    }
    h += '</div>';
    if (xs.length) {
      h += '<ol class="docket sess-list">' + xs.map((x, i) => {
        const S = SUBJ[x.sub], d = dateOf(x.dn), k = x.dn - c.now.dn, past = examPast(x, c.now);
        const meta = [x.label, x.time ? `ora ${x.time}` : '', x.room ? `sala ${x.room}` : ''].filter(Boolean).join(', ');
        const left = past ? ['', 'gata'] : k === 0 ? ['', 'azi'] : k === 1 ? ['', 'mâine'] : ['zile', String(k)];
        return `<li class="slot${past ? ' is-past' : ''}${k === 0 && !past ? ' is-now' : ''}"><button class="slot-btn${S.optional ? ' is-opt' : ''}" type="button" data-exam="${i}" style="--c:${S.c}">
          <span class="slot-time"><b>${d.getUTCDate()}</b><span>${MON_S[d.getUTCMonth()]}, ${DAY_S[wd(x.dn)]}</span></span>
          <span class="slot-body"><span class="slot-subj">${esc(S.name)}</span><span class="slot-meta">${esc(meta)}</span>${S.optional ? OPT_BADGE : ''}${x.sg && !SEMI ? `<span class="opt-badge">${esc(DATA.group)}/${esc(x.sg)}</span>` : ''}</span>
          <span class="slot-room"><small>${left[0]}</small>${left[1]}</span></button></li>`;
      }).join('') + '</ol>';
    }
    const mine = Object.keys(SUBJ).filter(k => !SUBJ[k].optional || !CHOICE || CHOICE.s === k).length;
    const dated = new Set(xs.map(x => x.sub)).size;
    h += `<p class="sess-note">${dated ? `Date anunțate pentru ${ro(dated, 'materie', 'materii')} din ${mine}.` : 'Nicio dată anunțată încă.'} Restul apar aici singure, când se anunță. <a href="https://cursuri.mcnu.ro/">Cum se dă nota la fiecare materie</a></p>`;
    return h;
  }

  function renderSession(c) {
    const mode = sessionMode(c), pane = $('#sess'), soon = $('#sessSoon');
    pane.hidden = mode !== 'on';
    soon.hidden = mode !== 'soon';
    $('#mine').hidden = mode === 'on' && !state.board;
    if (mode === 'on') {
      pane.innerHTML = `<header class="sec-head"><h2 class="sec-title">Sesiunea</h2><p class="sec-sub">${rangeDn(SESS.from, SESS.to)}${SESS.source ? `, după <a href="${esc(SESS.source)}">calendarul FMI</a>` : ''}</p>
        <div class="sess-tools">${myExams().length ? `<a class="btn btn--ghost" href="${icsUrl()}">Adaugă în calendar</a>` : ''}<button type="button" class="btn btn--ghost" data-board aria-expanded="${state.board}">${state.board ? 'Ascunde orarul' : 'Arată orarul'}</button></div></header>` + sessionBody(c);
    } else if (mode === 'soon') {
      const k = SESS.from - c.now.dn, first = myExams().find(x => !examPast(x, c.now));
      soon.innerHTML = `<p class="news-title">Sesiunea începe ${k === 1 ? 'mâine' : `peste ${ro(k, 'zi', 'zile')}`}</p>
        <p class="opt-sub">${rangeDn(SESS.from, SESS.to)}.${first ? ` Primul examen: ${esc(SUBJ[first.sub].name)}, ${esc(first.label.toLowerCase())}, ${DAY[wd(first.dn)]}, ${fmtDate(first.dn)}.` : ' Nicio dată de examen anunțată încă.'}</p>
        <div class="opt-actions"><button type="button" class="btn" data-sess-open>Vezi calendarul</button>${first ? `<a class="btn btn--ghost" href="${icsUrl()}">Adaugă în calendar</a>` : ''}</div>`;
    }
  }

  function showDlg(color, html) {
    const dlg = $('#dlg');
    dlg.style.setProperty('--c', color);
    dlg.innerHTML = html;
    dlg.setAttribute('aria-labelledby', 'dlgTitle');
    dlg.scrollTop = 0;
    if (typeof dlg.showModal === 'function') { if (!dlg.open) dlg.showModal(); } else dlg.setAttribute('open', '');
  }

  function openSession() {
    showDlg('#D3D3CD', `<div class="dlg-top"><p class="dlg-kind">${rangeDn(SESS.from, SESS.to)}</p><h2 class="dlg-title" id="dlgTitle">Sesiunea</h2></div>
      <div class="dlg-body">${sessionBody(compute())}</div>
      <div class="dlg-foot"><button class="dlg-close" type="button">Închide</button></div>`);
  }

  function openExam(i) {
    const c = compute(), x = myExams()[i];
    if (!x) return;
    const S = SUBJ[x.sub], k = x.dn - c.now.dn, course = SESS.courses[x.id] || { pass: [] };
    const when = examPast(x, c.now) ? 'a trecut' : k === 0 ? 'azi' : k === 1 ? 'mâine' : `peste ${ro(k, 'zi', 'zile')}`;
    showDlg(S.c, `<div class="dlg-top"><p class="dlg-kind">${esc(x.label)}${S.optional ? ', opțional' : ''}</p>
      <h2 class="dlg-title" id="dlgTitle">${esc(S.name)}</h2>
      <p class="dlg-big"><span>${cap(DAY[wd(x.dn)])}, ${fmtDate(x.dn)}</span>${x.time ? esc(x.time) : ''}</p></div>
      <div class="dlg-body">
        <dl class="dlg-facts"><dt>Când</dt><dd>${when}</dd><dt>Ora</dt><dd>${x.time ? esc(x.time) : 'încă neanunțată'}</dd><dt>Sala</dt><dd>${x.room ? esc(x.room) : 'încă neanunțată'}</dd>${x.sg ? `<dt>Semigrupa</dt><dd>${esc(DATA.group)}/${esc(x.sg)}</dd>` : ''}</dl>
        ${course.pass.length ? `<h3 class="dlg-h">Ca să treci</h3><ul class="dlg-pass">${course.pass.map(t => `<li>${esc(t)}</li>`).join('')}</ul>` : ''}
        <a class="dlg-link" href="https://cursuri.mcnu.ro/#${esc(x.id)}">Cum se dă nota, pe cursuri.mcnu.ro</a>
      </div>
      <div class="dlg-foot"><button class="dlg-close" type="button">Închide</button></div>`);
  }

  function slotMeta(e) {"""
once("  function slotMeta(e) {", JS2)

once("""  function renderHero(c) {
    const el = $('#hero');
    el.removeAttribute('data-flag');
    el.style.removeProperty('--c');
""", """  function renderHero(c) {
    const el = $('#hero');
    el.removeAttribute('data-flag');
    el.style.removeProperty('--c');
    if (sessionMode(c) === 'on') { renderExamHero(c, el); return; }
""")
once("    renderHero(c);\n    renderDay(c);\n", "    renderHero(c);\n    renderSession(c);\n    renderDay(c);\n")
once("    shift: 0, flip: store.get('invers') === '1', day: null,\n", "    shift: 0, flip: store.get('invers') === '1', day: null, board: false,\n")
once("    const sig = [state.shift, state.flip, state.day, state.mode, c.now.dn,",
     "    const sig = [state.shift, state.flip, state.day, state.mode, state.board, c.now.dn,")
once("""Ora afișată e ora României.`;""",
     """${SESS ? ` Sesiunea ține ${rangeDn(SESS.from, SESS.to)}; atunci orarul arată examenele.` : ''} Ora afișată e ora României.`;""")
once("""    if (t.closest('.dlg-close')) { $('#dlg').close(); return; }
""", """    if (t.closest('.dlg-close')) { $('#dlg').close(); return; }
    if (t.closest('[data-board]')) { state.board = !state.board; refresh(); refocus('[data-board]'); return; }
    if (t.closest('[data-sess-open]')) { openSession(); return; }
    const ex = t.closest('[data-exam]');
    if (ex) { openExam(Number(ex.dataset.exam)); return; }
""")

open(path, 'w', encoding='utf-8').write(page)
print('ok')
