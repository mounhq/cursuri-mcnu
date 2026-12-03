"""orar-anca: partials (tests during the semester), next to the exams.

    python3 orar_anca_partials.py /srv/orar

They are hand-kept in tools/exams.json, "partials": subject, date, "at" (curs/seminar, optional) and the groups
(a course partial defaults to the whole series). orar.py checks each one falls on a day that group has that class.
The app lists them in the Examene box, tags the class with a red "parțial" (day list, week grid, whole series,
hero), and a day whose partial could be at either of two classes gets a note instead of a guess.
"""
import sys
from pathlib import Path

root = Path(sys.argv[1])
t = ''


def once(old, new):
    global t
    n = t.count(old)
    if n != 1:
        raise SystemExit(f'expected 1x, found {n}: {old[:90]!r}')
    t = t.replace(old, new)


# ---- tools/orar.py
py = root / 'tools' / 'orar.py'
t = py.read_text(encoding='utf-8')
if 'def build_partials' in t:
    raise SystemExit('already applied')
once("""tools/exams.json (exam dates per group, copied from the faculty's exam programme) and""",
     """tools/exams.json (exam dates per group, copied from the faculty's exam programme, and the partials) and""")
once("""def build_exams(subjects, events, calendar):""", """PART_AT = {'curs': 'C', 'seminar': 'S'}


def build_partials(cfg, lookup, subjects, events, calendar):
    \"\"\"tools/exams.json "partials": tests during the semester, held at a class (the course, or a group's seminar).
    "at" (curs/seminar) is optional; each must fall on a day that group has a class of that subject.\"\"\"
    mondays = set()
    for w in calendar.get('weeks') or []:
        try:
            mondays.add(dt.date.fromisoformat(w))
        except (TypeError, ValueError):
            pass
    try:
        last_day = dt.date.fromisoformat(calendar.get('last_day') or '')
    except (TypeError, ValueError):
        last_day = None
    holidays = calendar.get('holidays') or {}
    items, problems = [], []
    for i, part in enumerate(cfg.get('partials') or [], 1):
        name = tidy(str(part.get('subject') or ''))
        code = lookup.get(fold(name))
        where = f'Parțialul {i} ({name or "fără nume"})'
        if code is None:
            problems.append(f'{where}: materia nu apare în orar.')
            continue
        try:
            day = dt.date.fromisoformat(str(part.get('date')))
        except ValueError:
            problems.append(f'{where}: „{part.get("date")}” nu e o dată de forma 2026-11-16.')
            continue
        at = fold(tidy(str(part.get('at') or '')))
        if at and at not in PART_AT:
            problems.append(f'{where}: „at” poate fi „curs” sau „seminar”, nu „{part.get("at")}”.')
            continue
        t = PART_AT.get(at)
        groups = part.get('groups') or (GROUPS if t == 'C' else [])
        if not groups:
            problems.append(f'{where}: lipsește „groups” (la un parțial de seminar, a cui grupă e).')
            continue
        if any(g not in GROUPS for g in groups):
            problems.append(f'{where}: grupele {groups} nu sunt dintre {", ".join(map(str, GROUPS))}.')
            continue
        monday = day - dt.timedelta(days=day.weekday())
        if day.weekday() > 4 or monday not in mondays or (last_day and day > last_day) or day.isoformat() in holidays:
            problems.append(f'{where}: pe {day:%d.%m.%Y} nu sunt ore.')
        else:
            what = {'C': 'curs', 'S': 'seminar'}.get(t, 'oră')
            short = subjects[code].get('short') or subjects[code]['name']
            for g in groups:
                if not any(e['sub'] == code and e['d'] == day.weekday() and (e['g'] == 'all' or g in e['g'])
                           and t in (None, e['t']) for e in events):
                    problems.append(f'{where}: grupa {g} n-are {what} de {short} {DAY_NAMES[day.weekday()]}.')
        item = {'sub': code, 'date': day.isoformat(), 'g': sorted(groups)}
        if t:
            item['t'] = t
        items.append(item)
    items.sort(key=lambda x: (x['date'], x['g']))
    return items, problems


def build_exams(subjects, events, calendar):""")
once("""    items.sort(key=lambda x: (x['date'], len(x.get('time', '')), x.get('time', ''), x['g']))
    return {'source': tidy(str(cfg.get('source') or '')), 'items': items}, problems""",
     """    items.sort(key=lambda x: (x['date'], len(x.get('time', '')), x.get('time', ''), x['g']))
    out = {'source': tidy(str(cfg.get('source') or '')), 'items': items}
    partials, part_problems = build_partials(cfg, lookup, subjects, events, calendar)
    problems += part_problems
    if partials:
        out['partials'] = partials
        out['partials_source'] = tidy(str(cfg.get('partials_source') or ''))
    return out, problems""")
py_new = t

# ---- public/index.html
page = root / 'public' / 'index.html'
t = page.read_text(encoding='utf-8')
if 'pt-chip' in t:
    raise SystemExit('already applied')

once(""".ex-note{margin:12px 0 0;font-size:13px;font-weight:700;color:var(--mute)}
""", """.ex-note{margin:12px 0 0;font-size:13px;font-weight:700;color:var(--mute)}
.day-title.ex-h{margin-top:26px}
/* Partials: a red "parțial" on the class, a note for a day whose class isn't certain */
.slot-chips{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:5px}
.slot-chips .slot-now{margin-bottom:0}
.pt-chip{padding:2px 10px 3px;border-radius:999px;background:#E0245E;color:#fff;font:italic 700 13px/1.3 var(--display)}
.ev-pt{align-self:flex-start;max-width:100%;padding:1px 6px 2px;border-radius:999px;background:#E0245E;color:#fff;font:900 10.5px/1.2 var(--text);overflow:hidden;text-overflow:clip;white-space:nowrap}
@container (max-width:540px){.ev-pt{padding:1px 4px 2px;font-size:9px;letter-spacing:-.2px}}
.hero-label.is-pt{background:#E0245E;color:#fff}
.pt-note{margin:0 0 12px;padding:9px 13px;border-left:5px solid #E0245E;border-radius:12px;background:color-mix(in srgb,#E0245E 11%,var(--card));font-size:14px;font-weight:800;line-height:1.4}
.dp.has-pt{position:relative}
.dp.has-pt::after{content:"";position:absolute;top:5px;right:6px;width:9px;height:9px;border-radius:50%;background:#E0245E;box-shadow:0 0 0 2px var(--card)}
.dp.has-pt.is-sel::after{box-shadow:0 0 0 2px var(--berry)}
.wk-dh.has-pt .wk-ddate{box-shadow:0 0 0 2px #E0245E}
""")

once("""  const sessPhase = dn => (!SESS ? '' : dn < SESS.from ? 'before' : dn <= SESS.to ? 'on' : 'after');
""", """  const sessPhase = dn => (!SESS ? '' : dn < SESS.from ? 'before' : dn <= SESS.to ? 'on' : 'after');
  // Partials (tests during the semester, tools/exams.json "partials"): on a class day, at the course or a group's seminar.
  const PTD = { source: EXD.partials_source || '', items: EXD.partials || [] };
  const PARTS = PTD.items.filter(p => SUBJ[p.sub]).map(p => Object.assign({}, p, { dn: iso(p.date) })).sort((a, b) => a.dn - b.dn);
  const partsOf = g => PARTS.filter(p => p.g.includes(g));
""")

once("""  const status = dn => dn < START ? 'before'""", """  // The class a partial is at, for group g: that day's course or seminar of the subject (any week, if the
  // alternation says otherwise). Not told which, with two such classes that day, it stays open.
  const tName = e => (e.t === 'C' ? 'curs' : 'seminar');
  function ptClasses(p, g) {
    const fit = e => !e.x && e.sub === p.sub && (!p.t || e.t === p.t);
    const on = eventsOn(g, p.dn).filter(fit);
    return on.length ? on : EV.filter(e => e.d === wd(p.dn) && inG(e, g) && fit(e)).sort((a, b) => a.s - b.s);
  }
  const ptAt = (p, g) => { const es = ptClasses(p, g); return es.length === 1 ? es[0] : null; };
  function ptIds(dn, groups) {
    const ids = new Set();
    PARTS.forEach(p => { if (p.dn === dn) groups.forEach(g => { const e = p.g.includes(g) && ptAt(p, g); if (e) ids.add(e.id); }); });
    return ids;
  }
  const ptDay = (dn, g) => PARTS.some(p => p.dn === dn && p.g.includes(g));
  const ptG = (p, g) => (g && p.g.includes(g) ? g : p.g[0]);
  const ptPast = (p, g, now) => { if (p.dn !== now.dn) return p.dn < now.dn; const e = ptAt(p, g); return Boolean(e) && now.min >= SL[e.s][1]; };
  const ptOpen = (p, g) => { const es = ptClasses(p, g); return es.length > 1 ? `la ${es.map(e => `${tName(e)} (${SLOTS[e.s][0]})`).join(' sau la ')}, nu se știe încă` : ''; };
  const ptNote = (g, dn) => PARTS.filter(p => p.dn === dn && p.g.includes(g) && !ptAt(p, g))
    .map(p => `<p class="pt-note">📝 Parțial la ${esc(SUBJ[p.sub].short)}${ptOpen(p, g) ? `: ${esc(ptOpen(p, g))}` : ''}.</p>`).join('');
  const status = dn => dn < START ? 'before'""")

# hero: the class has a partial
once("""    const e = m.ev, S = SUBJ[e.sub];
    el.setAttribute('data-flag', '');""", """    const e = m.ev, S = SUBJ[e.sub], pt = ptIds(e === c.cur ? c.now.dn : c.nextDn, [c.g]).has(e.id);
    el.setAttribute('data-flag', '');""")
once("""<span class="hero-label">${m.label}</span>""", """<span class="hero-label${pt ? ' is-pt' : ''}">${pt ? 'Parțial' : m.label}</span>""")

once("""        ? `Apoi, la ${SLOTS[next.s][0]}: ${SUBJ[next.sub].short}, sala ${next.room}.`""",
     """        ? `Apoi, la ${SLOTS[next.s][0]}: ${ptIds(now.dn, [c.g]).has(next.id) ? 'parțial la ' : ''}${SUBJ[next.sub].short}, sala ${next.room}.`""")

# day list
once("""  function listHTML(list, dn, c) {
    const { now } = c;""", """  function listHTML(list, dn, c) {
    const { now } = c, pts = c.g ? ptIds(dn, [c.g]) : new Set();""")
once("""<span class="slot-body">${live ? '<span class="slot-now">acum</span>' : ''}<span class="slot-subj">""",
     """<span class="slot-body">${live || pts.has(e.id) ? `<span class="slot-chips">${live ? '<span class="slot-now">acum</span>' : ''}${pts.has(e.id) ? '<span class="pt-chip">parțial</span>' : ''}</span>` : ''}<span class="slot-subj">""")
once("""<p class="sec-sub">${sub}</p></header>` + listHTML(list, dn, c);""",
     """<p class="sec-sub">${sub}</p></header>` + ptNote(g, dn) + listHTML(list, dn, c);""")

# week grid and the whole series
once("""    const cls = `ev ${e.t === 'C' ? 'is-course' : 'is-sem'}${o.off ? ' is-off' : ''}${o.now ? ' is-now' : ''}`;""",
     """    const cls = `ev ${e.t === 'C' ? 'is-course' : 'is-sem'}${o.off ? ' is-off' : ''}${o.now ? ' is-now' : ''}${o.pt ? ' is-pt' : ''}`;""")
once("""`sala ${e.room}`, o.off ? 'nu în săptămâna afișată' : ''].filter(Boolean).join(', ');""",
     """`sala ${e.room}`, o.off ? 'nu în săptămâna afișată' : '', o.pt ? 'parțial' : ''].filter(Boolean).join(', ');""")
once("""<b class="ev-room">${esc(e.room)}</b></span><span class="ev-name">""",
     """<b class="ev-room">${esc(e.room)}</b></span>${o.pt ? '<span class="ev-pt">parțial</span>' : ''}<span class="ev-name">""")
once("""  function cellHTML(here, p, holiday, curId) {
    if (!here.length) return '';
    if (!here.some(e => e.w !== undefined)) return here.map(e => evBtn(e, { off: holiday, now: e.id === curId })).join('');""",
     """  function cellHTML(here, p, holiday, curId, pts) {
    const pt = e => Boolean(pts && pts.has(e.id)) && !holiday;
    if (!here.length) return '';
    if (!here.some(e => e.w !== undefined)) return here.map(e => evBtn(e, { off: holiday, now: e.id === curId, pt: pt(e) })).join('');""")
once("""      return evBtn(e, { off: !on, alt: !holiday, now: on && e.id === curId });""",
     """      return evBtn(e, { off: !on, alt: !holiday, now: on && e.id === curId, pt: pt(e) });""")
once("""      h += `<div class="wk-dh${dn === c.now.dn ? ' is-today' : ''}" style""",
     """      h += `<div class="wk-dh${dn === c.now.dn ? ' is-today' : ''}${ptDay(dn, g) && isClassDay(dn) ? ' has-pt' : ''}" style""")
once("""${cellHTML(here, p, hol, curId)}${line}""", """${cellHTML(here, p, hol, curId, ptIds(dn, [g]))}${line}""")
once("""      const dn = mon + d, hol = HOLI[dn];
""", """      const dn = mon + d, hol = HOLI[dn], pts = ptIds(dn, GROUPS);
""")
once("""cellHTML(courses, p, Boolean(hol), -1)""", """cellHTML(courses, p, Boolean(hol), -1, pts)""")
once("""cellHTML(here.filter(e => inG(e, g)), p, Boolean(hol), -1)""", """cellHTML(here.filter(e => inG(e, g)), p, Boolean(hol), -1, pts)""")

# day picker (phones)
once("""      const dn = mon + d, n = eventsOn(g, dn).length;
      return `<button type="button" class="dp${d === sel ? ' is-sel' : ''}${dn === c.now.dn ? ' is-today' : ''}${n ? '' : ' is-free'}" data-day="${d}" aria-pressed="${d === sel}" aria-label="${cap(DAY[d])}, ${fmtDate(dn)}, ${n ? ro(n, 'oră', 'ore') : 'liber'}">""",
     """      const dn = mon + d, n = eventsOn(g, dn).length, pt = n > 0 && ptDay(dn, g);
      return `<button type="button" class="dp${d === sel ? ' is-sel' : ''}${dn === c.now.dn ? ' is-today' : ''}${n ? '' : ' is-free'}${pt ? ' has-pt' : ''}" data-day="${d}" aria-pressed="${d === sel}" aria-label="${cap(DAY[d])}, ${fmtDate(dn)}, ${n ? ro(n, 'oră', 'ore') : 'liber'}${pt ? ', parțial' : ''}">""")
once("""      ${list.length ? listHTML(list, dn, c) : `<p class="day-free">${free}</p>`}`;""",
     """      ${list.length ? ptNote(g, dn) + listHTML(list, dn, c) : `<p class="day-free">${free}</p>`}`;""")

# subject cards
once("""            ...examsOf(g).filter(x => x.sub === k).map(""",
     """            ...partsOf(g).filter(p => p.sub === k && !ptPast(p, g, c.now)).map(p => `<p><span class="subj-k">Parțial:</span> ${esc(ptLine(p, g))}.</p>`),
            ...examsOf(g).filter(x => x.sub === k).map(""")

# footer
once("""${EXAMS.length && EXD.source ? ` Examenele sunt ${esc(EXD.source)}.` : ''}`;""",
     """${EXAMS.length && EXD.source ? ` Examenele sunt ${esc(EXD.source)}.` : ''}${PARTS.length && PTD.source ? ` Parțialele sunt ${esc(PTD.source)}.` : ''}`;""")

# the Examene box: partials first, then the session
once("""  function renderExams(c) {
    const el = $('#exams'), list = examsOf(c.g);
    el.hidden = !SESS && !list.length;
    if (el.hidden) return;
    const sub = `${SESS ? `${cap(SESS.name)}, ${rangeOf(SESS.from, SESS.to)}. ` : ''}Grupa ${c.g}.`;
    const body = list.length
      ? sessStripHTML(c, list) + examListHTML(c, list) + (list.every(x => !x.time) ? NO_HOURS : '')
      : '<p class="day-free">Datele examenelor nu s-au anunțat încă.</p>';
    el.innerHTML""", """  function ptLine(p, g) {
    const e = ptAt(p, g), open = ptOpen(p, g);
    return `${DAY[wd(p.dn)]}, ${fmtDate(p.dn)}${e ? `, la ${tName(e)}, ora ${SLOTS[e.s][0]}` : open ? `, ${open}` : p.t ? `, la ${p.t === 'C' ? 'curs' : 'seminar'}` : ''}`;
  }

  // Shown while one of them is still ahead (past ones stay, faded).
  const partsShown = (c, list) => (list.some(p => !ptPast(p, ptG(p, c.g), c.now)) ? list : []);

  function partListHTML(c, list, all) {
    return '<ol class="docket">' + list.map(p => {
      const g = ptG(p, c.g), S = SUBJ[p.sub], d = dateOf(p.dn), k = p.dn - c.now.dn, past = ptPast(p, g, c.now);
      const e = ptAt(p, g), es = ptClasses(p, g), open = ptOpen(p, g), target = e || es[0];
      const at = e ? tName(e) : p.t ? (p.t === 'C' ? 'curs' : 'seminar') : '';
      const meta = [cap(DAY[wd(p.dn)]), at ? `parțial la ${at}` : 'parțial', e && e.prof, all ? groupsText(p.g) : ''].filter(Boolean).join(', ');
      const where = e ? `Ora ${SLOTS[e.s][0]}, sala ${e.room}` : open ? cap(open) : 'Ora nu e sigură';
      const left = past ? '' : k === 0 ? '<small>parțial</small>azi' : k === 1 ? '<small>parțial</small>mâine' : `<small>peste</small>${k}<small>${deZile(k)}</small>`;
      return `<li class="slot${past ? ' is-past' : ''}${k === 0 && !past ? ' is-now' : ''}"><button class="slot-btn" type="button"${target ? ` data-ev="${target.id}"` : ''} style="--c:${S.c}">
        <span class="slot-time"><b>${d.getUTCDate()}</b><span>${MON_S[d.getUTCMonth()]}</span></span>
        <span class="slot-body"><span class="slot-subj">${esc(S.name)}</span><span class="slot-meta">${esc(meta)}</span><span class="slot-meta">${esc(where)}</span></span>
        ${left ? `<span class="slot-room ex-left">${left}</span>` : ''}</button></li>`;
    }).join('') + '</ol>';
  }

  function ptSrcNote(g) {
    const semGroups = [...new Set(PARTS.filter(p => p.t !== 'C').flatMap(p => p.g))].sort();
    const missing = g ? semGroups.length && !semGroups.includes(g) && `Cele de la seminarele grupei ${g} nu sunt trecute încă.`
      : semGroups.length && semGroups.length < GROUPS.length && `Cele de la seminar sunt trecute doar pentru ${groupsText(semGroups)}.`;
    const txt = [PTD.source ? `Parțialele sunt ${PTD.source}.` : '', missing || ''].filter(Boolean).join(' ');
    return txt ? `<p class="ex-note">${esc(txt)}</p>` : '';
  }

  function allPartsHTML(c) {
    const pts = partsShown(c, PARTS);
    return pts.length ? `<h3 class="day-title">Parțiale</h3>${partListHTML(c, pts, true)}${ptSrcNote(null)}<h3 class="day-title ex-h">Sesiunea</h3>` : '';
  }

  function renderExams(c) {
    const el = $('#exams'), list = examsOf(c.g), pts = partsShown(c, partsOf(c.g));
    el.hidden = !SESS && !list.length && !pts.length;
    if (el.hidden) return;
    const sub = pts.length
      ? `Parțialele din semestru, apoi ${SESS ? `${SESS.name}, ${rangeOf(SESS.from, SESS.to)}` : 'sesiunea'}. Grupa ${c.g}.`
      : `${SESS ? `${cap(SESS.name)}, ${rangeOf(SESS.from, SESS.to)}. ` : ''}Grupa ${c.g}.`;
    const exams = list.length
      ? sessStripHTML(c, list) + examListHTML(c, list) + (list.every(x => !x.time) ? NO_HOURS : '')
      : '<p class="day-free">Datele examenelor nu s-au anunțat încă.</p>';
    const body = pts.length
      ? `<h3 class="day-title">Parțiale</h3>${partListHTML(c, pts, false)}${ptSrcNote(c.g)}<h3 class="day-title ex-h">Sesiunea</h3>${exams}`
      : exams;
    el.innerHTML""")
once("""    let h = `${GRR}<header class="sec-head"><h2 class="sec-title">Examene</h2><p class="sec-sub">${SESS ? `${esc(cap(SESS.name))}, ${rangeOf(SESS.from, SESS.to)}. ` : ''}Toată seria.<span class="swipe-hint"> Glisează tabelul ca să vezi toate grupele.</span></p></header>`;""",
     """    const pts = allPartsHTML(c), when = SESS ? `${SESS.name}, ${rangeOf(SESS.from, SESS.to)}` : '';
    let h = `${GRR}<header class="sec-head"><h2 class="sec-title">Examene</h2><p class="sec-sub">${pts ? `Parțialele din semestru, apoi ${esc(when || 'sesiunea')}. ` : when ? `${esc(cap(when))}. ` : ''}Toată seria.<span class="swipe-hint"> Glisează tabelul ca să vezi toate grupele.</span></p></header>${pts}`;""")

# the notice mentions them too
once("""      + (mine.length ? ` Grupa ${c.g} are ${ro(mine.length, 'examen', 'examene')}, primul ${DAY[wd(mine[0].dn)]}, ${fmtDate(mine[0].dn)}.` : '');""",
     """      + (mine.length ? ` Grupa ${c.g} are ${ro(mine.length, 'examen', 'examene')}, primul ${DAY[wd(mine[0].dn)]}, ${fmtDate(mine[0].dn)}.` : '')
      + ((ps => (ps.length ? ` Și ${ps.length === 1 ? 'un parțial,' : `${ro(ps.length, 'parțial', 'parțiale')}, primul`} ${DAY[wd(ps[0].dn)]}, ${fmtDate(ps[0].dn)}, la ${SUBJ[ps[0].sub].short}.` : ''))(
        c.g ? partsOf(c.g).filter(p => !ptPast(p, c.g, c.now)) : []));""")

py.write_text(py_new, encoding='utf-8')
page.write_text(t, encoding='utf-8')
print('ok')
