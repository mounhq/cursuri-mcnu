"""orar-andrei: dated notes (partials, homework, questioning) and one-off hours, kept in tools/orar.json "dated".

    python3 orar_dated.py /srv/orar-andrei

- With "type", a note sticks to that subject's class on that date. orar.py checks that the group really has that
  class then: the week's parity, and a lab's semigroup, which the note then carries.
- With "time" (and optional "room"), it is an hour of its own on that date, e.g. a partial outside the timetable.
- "tag" is the short label, "test": true makes it red (partial, test, questioning), and "text" is the longer line.
The app shows them only on their date: in the day list, the week (grid and days), the hero, the class details,
and in "De ținut minte" from 7 days before. A class that "Doar ce contează" hides still shows on a date with a note.
"dated" is outside the timetable's version, and outside the hash that clears the "FMI a schimbat" warning.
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


# ---------------------------------------------------------------- tools/orar.py
py = root / 'tools' / 'orar.py'
t = py.read_text(encoding='utf-8')
if 'def build_dated' in t:
    raise SystemExit('already applied')

once('''def describe(e, subjects):''', '''def build_dated(orar, core, calendar):
    """Dated notes ("dated"): a partial, homework or questioning at one date's class ("type"), or an hour of its own on
    one date ("time", e.g. a partial outside the timetable). Returns (notes, problems)."""
    out, problems = [], []
    parity = {w.get('monday'): 1 if fold(w.get('parity') or '') == 'para' else 0 for w in calendar.get('weeks') or []}
    holidays = calendar.get('holidays') or {}
    brk = calendar.get('break') or []
    for i, item in enumerate(orar.get('dated') or [], 1):
        where = f'„dated” {i} ({item.get("subject", "?")}, {item.get("date", "?")})'
        code, tag = item.get('subject'), tidy(item.get('tag') or '')
        try:
            day = dt.date.fromisoformat(str(item.get('date') or ''))
        except ValueError:
            problems.append(f'{where}: data se scrie ca „2026-11-18”.')
            continue
        monday = (day - dt.timedelta(days=day.weekday())).isoformat()
        if code not in core['subjects']:
            problems.append(f'{where}: materia „{code}” nu e definită la „subjects” sau n-are ore.')
            continue
        if not tag:
            problems.append(f'{where}: lipsește „tag”, eticheta scurtă (de exemplu „Parțial”).')
            continue
        if monday not in parity or (len(brk) == 2 and brk[0] <= day.isoformat() <= brk[1]):
            problems.append(f'{where}: ziua nu e într-o săptămână de cursuri din tools/calendar.json.')
            continue
        note = {'dn': day.isoformat(), 'sub': code, 'tag': tag}
        if item.get('time'):
            span = parse_time(item['time'])
            if span is None:
                problems.append(f'{where}: ora se scrie ca „18-20” sau „18:00-19:50”.')
                continue
            note.update(a=span[0], b=span[1])
            if item.get('room'):
                note['room'] = tidy(item['room'])
        else:
            kind = TYPES.get(fold(item.get('type') or ''))
            if not kind:
                problems.append(f'{where}: „type” e „curs”, „seminar” sau „laborator”; sau dai „time”, pentru o oră în plus.')
                continue
            semi = tidy(str(item.get('semigroup') or ''))
            hits = [e for e in core['events'] if e['sub'] == code and e['t'] == kind and e['d'] == day.weekday()
                    and e.get('w', parity[monday]) == parity[monday] and (not semi or e.get('sg') == semi)]
            if day.isoformat() in holidays or not hits:
                problems.append(f'{where}: grupa n-are {TYPE_NAMES[kind]} la {code} în ziua aceea.')
                continue
            note['t'] = kind
            sgs = {e.get('sg') for e in hits}
            if len(sgs) == 1 and None not in sgs:  # a lab of one semigroup: the note is for that semigroup only
                note['sg'] = sgs.pop()
        if item.get('text'):
            note['text'] = tidy(item['text'])
        if item.get('test'):
            note['test'] = True
        out.append(note)
    out.sort(key=lambda n: (n['dn'], n.get('a', 0), n['sub']))
    return out, problems


def describe(e, subjects):''')

once('''    problems += bad + bad_maybe
''', '''    dated, bad_dated = build_dated(orar, core, calendar)
    problems += bad + bad_maybe + bad_dated
''')
once('''    # A new tools/orar.json means the timetable was brought up to date: the FMI warning goes away.
    orar_sha = hashlib.sha256(raw).hexdigest()''', '''    # A new tools/orar.json means the timetable was brought up to date: the FMI warning goes away.
    # Not for "dated" alone: adding a partial doesn't mean the timetable was checked against FMI.
    orar_sha = hashlib.sha256(json.dumps({k: v for k, v in orar.items() if k != 'dated'}, sort_keys=True,
                                         ensure_ascii=False).encode()).hexdigest()''')
once('''        'worth_maybe': maybe,
''', '''        'worth_maybe': maybe,
        'dated': dated,
''')
py_new = t

# ---------------------------------------------------------------- public/index.html
page = root / 'public' / 'index.html'
t = page.read_text(encoding='utf-8')
if 'note-tag' in t:
    raise SystemExit('already applied (page)')

once('''</style>
</head>''', '''/* Dated notes (tools/orar.json "dated"): partials, homework, questioning */
.note-tag{display:inline-block;padding:1px 8px 2px;border-radius:999px;box-shadow:inset 0 0 0 1.5px currentColor;font:500 11.5px/1.3 var(--font-mono);letter-spacing:.04em;text-transform:uppercase;white-space:nowrap}
.note-tag.is-test{background:var(--error);color:var(--paper);box-shadow:none}
.note-line{display:flex;flex-wrap:wrap;align-items:center;gap:4px 7px;margin-top:6px}
.note-text{font-size:13px;font-weight:600;line-height:1.3}
.ev-tag.notetag{align-self:flex-start;margin-top:2px;padding:0 6px 1px;font-size:10.5px}
.hero-dated{display:flex;flex-wrap:wrap;align-items:center;gap:6px 8px;margin:12px 0 0;font-weight:600;font-size:15px;line-height:1.35}
.hero-dated .note-tag{font-size:12.5px}
.dlg-dated{display:flex;flex-wrap:wrap;align-items:center;gap:6px 8px;margin:0 0 14px;font-weight:600;font-size:15px;line-height:1.35}
.dlg-list .note-tag{margin-right:3px;font-size:10.5px;vertical-align:1px}
.news .dated-list{margin:10px 0 0;padding:0;list-style:none}
.news .dated-list li+li{margin-top:0}
.dated-row{display:grid;gap:4px;width:100%;padding:10px 0;border:0;border-top:1px solid var(--hair);background:none;color:inherit;font:inherit;text-align:left;cursor:pointer}
.dated-head{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;font-size:14px}
.dated-what{font-size:14px;line-height:1.4;color:var(--mute)}
.dated-row:hover .dated-what{color:var(--ink)}
</style>
</head>''')

once('''    <section class="strip news" id="sessSoon" hidden></section>
''', '''    <section class="strip news" id="sessSoon" hidden></section>
    <section class="strip news dated" id="dated" hidden aria-label="De ținut minte"></section>
''')

once('''  function pickEvents() {''', r'''  // Dated notes (tools/orar.json, "dated"): a partial, homework or questioning at one date's class, or an hour of
  // its own on one date (a partial outside the timetable). They show on their date only, also with the switch on.
  const DATED = (DATA.dated || []).map(n => Object.assign({}, n, { dn: iso(n.dn) }));
  const AT_CLASS = DATED.filter(n => n.a === undefined);
  const noteFits = (n, e) => n.sub === e.sub && n.t === e.t && (!n.sg || n.sg === e.sg);
  // The note on class e on day dn (an hour of its own carries its note).
  const noteOf = (e, dn) => (e.x !== undefined ? (e.x === dn ? e.n : null) : AT_CLASS.find(n => n.dn === dn && noteFits(n, e)) || null);
  const noteChip = (n, cls) => `<span class="note-tag${n.test ? ' is-test' : ''}${cls ? ' ' + cls : ''}">${esc(n.tag)}</span>`;
  const noteHTML = (e, dn) => { const n = noteOf(e, dn); return n ? `<span class="note-line">${noteChip(n)}${n.text ? `<span class="note-text">${esc(n.text)}</span>` : ''}</span>` : ''; };
  function pickEvents() {''')

once('''    EV = MINE.filter(e => !on || isWorth(e))
      .map((e, i) => Object.assign({}, e, { id: i }, on && isMaybe(e) ? { mb: true } : {}));''', '''    // With the switch on, a class that isn't worth it still shows on the dates it has a note (a partial at the course).
    const kept = MINE.map(e => {
      if (!on || isWorth(e)) return e;
      const only = AT_CLASS.filter(n => noteFits(n, e)).map(n => n.dn);
      return only.length ? Object.assign({}, e, { only }) : null;
    }).filter(Boolean);
    const extra = DATED.filter(n => n.a !== undefined && (!SUBJ[n.sub].optional || (CHOICE && CHOICE.s === n.sub)))
      .map(n => Object.assign({ d: wd(n.dn), a: n.a, b: n.b, t: '', k: '', sub: n.sub, room: n.room || '?', x: n.dn, n }, SUBJ[n.sub].optional ? { opt: true } : {}));
    EV = kept.concat(extra)
      .map((e, i) => Object.assign({}, e, { id: i }, on && e.x === undefined && isMaybe(e) ? { mb: true } : {}));''')

once('''  const eventsOn = dn => {
    if (!isClassDay(dn)) return [];
    const idx = weekIdx(dn), d = wd(dn);
    return EV.filter(e => e.d === d && activeIn(e, idx)).sort(byTime);
  };''', '''  const eventsOn = dn => {
    if (!isClassDay(dn)) return EV.filter(e => e.x === dn).sort(byTime);
    const idx = weekIdx(dn), d = wd(dn);
    return EV.filter(e => (e.x !== undefined ? e.x === dn : e.d === d && activeIn(e, idx) && (!e.only || e.only.includes(dn)))).sort(byTime);
  };
  // The notes for this phone (its semigroup, its optional, the switch) from day `from` to day `to`, in order.
  const myDated = (from, to) => {
    const out = [];
    [...new Set(DATED.filter(n => n.dn >= from && n.dn <= to).map(n => n.dn))].sort((p, q) => p - q)
      .forEach(dn => eventsOn(dn).forEach(e => { const n = noteOf(e, dn); if (n) out.push({ e, dn, n }); }));
    return out;
  };''')

# hero
once('''    const weeks = e.w !== undefined ? parChip(e.w, `Doar în ${PARS[e.w]}`, 'hero-par') : '';''',
     '''    const weeks = e.w !== undefined ? parChip(e.w, `Doar în ${PARS[e.w]}`, 'hero-par') : '';
    const hn = noteOf(e, m.dn);''')
once('''        <p class="hero-meta">${esc([heroWho(e), span(e)].filter(Boolean).join(', '))}</p>
''', '''        <p class="hero-meta">${esc([heroWho(e), span(e)].filter(Boolean).join(', '))}</p>
        ${hn ? `<p class="hero-dated">${noteChip(hn)}${hn.text ? `<span>${esc(hn.text)}</span>` : ''}</p>` : ''}
''')
once('''<button class="hero-more" type="button" data-ev="${e.id}">Detalii</button>''',
     '''<button class="hero-more" type="button" data-ev="${e.id}" data-dn="${m.dn}">Detalii</button>''')

# day list
once('''<button class="slot-btn${alt ? ' is-alt' : ''}${e.opt ? ' is-opt' : ''}" type="button" data-ev="${e.id}" style=''',
     '''<button class="slot-btn${alt ? ' is-alt' : ''}${e.opt ? ' is-opt' : ''}" type="button" data-ev="${e.id}" data-dn="${dn}" style=''')
once('''<span class="slot-subj">${esc(S.name)}</span>${slotMeta(e)}''',
     '''<span class="slot-subj">${esc(S.name)}</span>${slotMeta(e)}${noteHTML(e, dn)}''')
once('''<button class="multi-row${live.has(e.id) ? ' is-live' : ''}${alt ? ' is-alt' : ''}${e.opt ? ' is-opt' : ''}" type="button" data-ev="${e.id}" style=''',
     '''<button class="multi-row${live.has(e.id) ? ' is-live' : ''}${alt ? ' is-alt' : ''}${e.opt ? ' is-opt' : ''}" type="button" data-ev="${e.id}" data-dn="${dn}" style=''')
once('''${meta ? `<span class="slot-meta">${esc(meta)}</span>` : ''}${e.opt ? OPT_BADGE : ''}''',
     '''${meta ? `<span class="slot-meta">${esc(meta)}</span>` : ''}${noteHTML(e, dn)}${e.opt ? OPT_BADGE : ''}''')

# week grid
once('''    const days = [0, 1, 2, 3, 4].filter(d => EV.some(e => e.d === d));''',
     '''    // Day d's column this week: the weekly classes, a class kept only for its note on that date, the hours of their own.
    const colEv = d => EV.filter(e => (e.x !== undefined ? e.x === mon + d : e.d === d && (!e.only || e.only.includes(mon + d))));
    const days = [0, 1, 2, 3, 4].filter(d => colEv(d).length);''')
once('''      const items = lanes(EV.filter(e => e.d === d).map(e => ({ e, on: open && activeIn(e, idx) })));''',
     '''      const items = lanes(colEv(d).map(e => ({ e, on: e.x !== undefined || (open && activeIn(e, idx)) })));''')
once('''        const sgTag = e.sg && !SEMI ?''', '''        const nt = on ? noteOf(e, dn) : null;
        const sgTag = (nt ? noteChip(nt, 'ev-tag notetag') : '') + (e.sg && !SEMI ?''')
once('''`<span class="ev-tag sgtag">${esc(DATA.group)}/${esc(e.sg)}</span>` : '';''',
     '''`<span class="ev-tag sgtag">${esc(DATA.group)}/${esc(e.sg)}</span>` : '');''')
once('''        const label = [S.name, kind(e).toLowerCase(),''',
     '''        const label = [S.name, nt ? nt.text || nt.tag : '', kind(e).toLowerCase(),''')
once('''<button class="${cls}" type="button" data-ev="${e.id}" style="${pos}"''',
     '''<button class="${cls}" type="button" data-ev="${e.id}" data-dn="${dn}" style="${pos}"''')

# Materii: only the weekly hours
once('''      const mine = EV.filter(e => e.sub === k).sort(''',
     '''      const mine = EV.filter(e => e.sub === k && e.x === undefined && !e.only).sort(''')

# class details, and the "De ținut minte" strip
a = t.index('  function openEv(id) {')
b = t.index('  function renderAll(c) {')
if t.count('  function openEv(id) {') != 1 or b < a:
    raise SystemExit('openEv not found once')
t = t[:a] + r'''  function openEv(id, dn) {
    const e = EV[id];
    if (!e) return;
    const S = SUBJ[e.sub], extra = e.x !== undefined, today = nowParts().dn;
    const all = EV.filter(x => x.sub === e.sub && x.x === undefined).sort((x, y) => x.d - y.d || x.a - y.a);
    const clash = extra ? eventsOn(e.x).filter(o => o.id !== e.id && o.a < e.b && e.a < o.b)
      : EV.filter(o => o.x === undefined && overlaps(e, o) && (e.w === undefined || o.w === undefined || e.w === o.w));
    const when = extra ? `${cap(DAY[e.d])}, ${fmtDate(e.x)}` : e.w === undefined ? 'În fiecare săptămână' : parChip(e.w, `Doar în ${PARS[e.w]}`);
    const here = dn != null ? noteOf(e, dn) : extra ? e.n : null, hereDn = dn != null ? dn : e.x;
    const notes = myDated(today, today + 400).filter(x => x.e.sub === e.sub && !(here && x.e.id === e.id && x.dn === hereDn));
    const at = x => (x.e.x !== undefined ? span(x.e) : `${KIND_THE[x.e.t] ? KIND_THE[x.e.t][0] : 'ora'} de la ${hm(x.e.a)}`);
    const dlg = $('#dlg');
    dlg.style.setProperty('--c', S.c);
    dlg.innerHTML = `<div class="dlg-top"><p class="dlg-kind">${esc([extra ? e.n.tag : kind(e), S.optional ? 'opțional' : '', e.mb ? MAYBE_TXT.toLowerCase() : ''].filter(Boolean).join(', ') || S.short)}</p>
      <h2 class="dlg-title" id="dlgTitle">${esc(S.name)}</h2>
      <p class="dlg-big"><span>${cap(DAY[e.d])}${extra ? ` ${fmtDate(e.x, true)}` : ''}, ${span(e)}</span>${R(e.room)}</p></div>
      <div class="dlg-body">
        ${here && (here.text || !extra) ? `<p class="dlg-dated">${noteChip(here)}${here.text ? `<span>${esc(here.text)}</span>` : ''}</p>` : ''}
        <dl class="dlg-facts">${e.prof ? `<dt>Profesor</dt><dd>${esc(e.prof)}</dd>` : ''}<dt>Sala</dt><dd>${e.room === '?' ? 'încă neanunțată' : esc(e.room)}</dd>${e.sg ? `<dt>Semigrupa</dt><dd>${esc(DATA.group)}/${esc(e.sg)}</dd>` : ''}<dt>Când</dt><dd>${when}</dd>${extra ? '' : `<dt>În orar</dt><dd>${esc(S.short)}</dd>`}</dl>
        ${clash.length ? `<p class="dlg-clash">Se suprapune cu ${andList(clash.map(o => `${esc(SUBJ[o.sub].name)} (${esc(kind(o).toLowerCase() || (o.n ? o.n.tag.toLowerCase() : 'oră'))}, ${R(o.room)})`))}.</p>` : ''}
        ${notes.length ? `<h3 class="dlg-h">De ținut minte</h3><ul class="dlg-list">${notes.map(x => `<li>${noteChip(x.n)}${cap(DAY[wd(x.dn)])}, ${fmtDate(x.dn)}, ${at(x)}${x.e.sg && !SEMI ? `, ${esc(DATA.group)}/${esc(x.e.sg)}` : ''}${x.n.text ? `: ${esc(x.n.text)}` : ''}</li>`).join('')}</ul>` : ''}
        ${all.length > (extra ? 0 : 1) ? `<h3 class="dlg-h">Toate orele la materia asta</h3><ul class="dlg-list">${all.map(x => `<li class="${x.id === e.id ? 'is-this' : ''}">${esc(cap(kind(x) || 'Oră'))}: ${DAY[x.d]} ${span(x)}, ${R(x.room)}${x.prof ? `, ${esc(x.prof)}` : ''}${x.sg && !SEMI ? `, ${esc(DATA.group)}/${esc(x.sg)}` : ''}${x.w !== undefined ? ` ${parChip(x.w, PARS[x.w])}` : ''}</li>`).join('')}</ul>` : ''}
        ${e.note ? `<p class="dlg-note">${esc(e.note)}</p>` : ''}
        <a class="dlg-link" href="${gradeUrl(e.sub)}">Cum se dă nota, pe cursuri.mcnu.ro</a>
      </div>
      <div class="dlg-foot"><button class="dlg-close" type="button">Închide</button></div>`;
    dlg.setAttribute('aria-labelledby', 'dlgTitle');
    if (typeof dlg.showModal === 'function') { if (!dlg.open) dlg.showModal(); } else dlg.setAttribute('open', '');
  }

  // "De ținut minte": the notes of the next 7 days (partials, homework...), above the timetable.
  function renderDated(c) {
    const el = $('#dated');
    const xs = sessionMode(c) === 'on' ? [] : myDated(c.now.dn, c.now.dn + 7).filter(x => x.dn > c.now.dn || x.e.b > c.now.min);
    el.hidden = !xs.length;
    if (!xs.length) return;
    el.innerHTML = `<p class="news-title">De ținut minte</p><ul class="dated-list">${xs.map(x => {
      const k = x.dn - c.now.dn, S = SUBJ[x.e.sub], own = x.e.x !== undefined;
      const day = k === 0 ? 'Azi' : k === 1 ? 'Mâine' : `${cap(DAY[wd(x.dn)])}, ${fmtDate(x.dn, true)}`;
      const what = own ? (x.e.room === '?' ? ', sala încă neanunțată' : `, sala ${esc(x.e.room)}`) : (TYPE[x.e.t] ? `, la ${TYPE[x.e.t].toLowerCase()}` : '');
      const who = x.e.sg && !SEMI ? `, ${esc(DATA.group)}/${esc(x.e.sg)}` : '';
      return `<li><button type="button" class="dated-row" data-ev="${x.e.id}" data-dn="${x.dn}"><span class="dated-head">${noteChip(x.n)}<b>${day}, ${own ? span(x.e) : hm(x.e.a)}</b></span><span class="dated-what">${esc(S.name)}${what}${who}.${x.n.text ? ` ${esc(x.n.text)}` : ''}</span></button></li>`;
    }).join('')}</ul>`;
  }

''' + t[b:]

once('''    renderOpt();
    renderHero(c);''', '''    renderOpt();
    renderDated(c);
    renderHero(c);''')
once('''    if (b) openEv(Number(b.dataset.ev));''',
     '''    if (b) openEv(Number(b.dataset.ev), b.dataset.dn ? Number(b.dataset.dn) : null);''')
page_new = t

# ---------------------------------------------------------------- README.md
readme = root / 'README.md'
t = readme.read_text(encoding='utf-8')
once('''## Săptămâni pare și impare''', '''## Parțiale, teme, ascultări

Lucrurile cu dată stau în `tools/orar.json`, la `"dated"`:

```json
"dated": [
  { "date": "2026-11-18", "subject": "PS", "type": "curs", "tag": "Parțial", "text": "Parțial din primele 6 cursuri.", "test": true },
  { "date": "2026-11-20", "subject": "SO", "time": "18-20", "tag": "Parțial", "test": true }
]
```

- Cu `type`, nota se lipește de ora materiei din ziua aceea. Scriptul verifică dacă grupa chiar are ora aia atunci (paritatea săptămânii, semigrupa) și, dacă nu, aplicația rămâne pe varianta de dinainte și primești mesaj. La un laborator pe semigrupe, nota e doar pentru semigrupa care îl are în ziua aceea; `semigroup` alege una, dacă trebuie.
- Cu `time` (și, opțional, `room`), e o oră în plus, doar în ziua aceea, de exemplu un parțial în afara orarului.
- `tag` e eticheta scurtă, iar `test: true` o face roșie (parțial, test, ascultare). `text` apare lângă oră și la detalii.

În aplicație apar doar în ziua lor: la „Azi”, în săptămână, sus în cardul mare și, cu 7 zile înainte, în „De ținut minte”. Rămân și cu „Doar ce contează” pornit. Nu intră în versiunea orarului și nu scot avertizarea „FMI a schimbat orarul”. Cele trecute pot rămâne în listă.

## Săptămâni pare și impare''')
readme_new = t

py.write_text(py_new, encoding='utf-8')
page.write_text(page_new, encoding='utf-8')
readme.write_text(readme_new, encoding='utf-8')
print('ok')
