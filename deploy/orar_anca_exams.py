"""orar-anca: an "Examene" section and the winter exam session.

    python3 orar_anca_exams.py /srv/orar

- tools/exams.json (new, hand-kept): exam dates per group, from the series' exam programme.
- tools/calendar.json gets "session" (from the ASE activity chart, HS 90/24.06.2026: 25.01-13.02.2027).
- tools/orar.py applies exams.json on every run (like extras.json) and checks it.
- public/index.html: an "Examene" pane for the chosen group (session strip + list), an exams table for the
  whole series, exams on the subject cards, and after the group's last class the app switches to the session
  (the hero shows the next exam, the week timetable goes away).
"""
import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
text = {}


def load(rel):
    text[rel] = (ROOT / rel).read_text(encoding='utf-8')


def once(rel, old, new):
    n = text[rel].count(old)
    if n != 1:
        raise SystemExit(f'{rel}: expected 1x, found {n}: {old[:90]!r}')
    text[rel] = text[rel].replace(old, new)


for rel in ('tools/orar.py', 'public/index.html', 'README.md', 'tools/calendar.json'):
    load(rel)
if 'build_exams' in text['tools/orar.py']:
    raise SystemExit('already applied')

# ------------------------------------------------------------------ tools/calendar.json
once('tools/calendar.json', '  "break_name": "vacanța de iarnă",\n',
     '  "break_name": "vacanța de iarnă",\n'
     '  "session": { "from": "2027-01-25", "to": "2027-02-13", "name": "sesiunea de iarnă" },\n')
json.loads(text['tools/calendar.json'])

# ------------------------------------------------------------------ tools/exams.json
EXAMS = {
    "source": "din programarea seriei A, foaia din 6 noiembrie 2026",
    "exams": [
        {"subject": "Drept constituțional și instituții politice I", "form": "oral", "dates": [
            {"date": "2027-01-25", "groups": [711, 712, 713]},
            {"date": "2027-01-27", "groups": [714, 715]}]},
        {"subject": "Drept civil. Teoria generală", "form": "oral", "dates": [
            {"date": "2027-01-29", "groups": [711]},
            {"date": "2027-01-30", "groups": [712, 713]},
            {"date": "2027-01-31", "groups": [714, 715]}]},
        {"subject": "Drept administrativ I", "form": "scris", "dates": [
            {"date": "2027-02-04", "groups": [711, 712, 713, 714, 715]}]},
        {"subject": "Teoria generală a dreptului", "form": "oral", "dates": [
            {"date": "2027-02-10", "groups": [714, 715]},
            {"date": "2027-02-12", "groups": [711, 712, 713]}]},
    ],
}


def exams_json(cfg):
    out = ['{', f'  "source": {json.dumps(cfg["source"], ensure_ascii=False)},', '  "exams": [']
    for i, ex in enumerate(cfg['exams']):
        out.append(f'    {{ "subject": {json.dumps(ex["subject"], ensure_ascii=False)}, "form": "{ex["form"]}",')
        out.append('      "dates": [')
        for j, d in enumerate(ex['dates']):
            comma = ',' if j < len(ex['dates']) - 1 else ''
            out.append(f'        {{ "date": "{d["date"]}", "groups": {json.dumps(d["groups"])} }}{comma}')
        out.append('      ] }' + (',' if i < len(cfg['exams']) - 1 else ''))
    out += ['  ]', '}', '']
    return '\n'.join(out)


exams_text = exams_json(EXAMS)
assert json.loads(exams_text) == EXAMS

# ------------------------------------------------------------------ tools/orar.py
P = 'tools/orar.py'
once(P, """Every run also applies tools/extras.json (classes that aren't in the PDF, like an optional module or
sport) and tools/calendar.json, so edits to those show up at the next check without waiting for a new PDF.
""", """Every run also applies tools/extras.json (classes that aren't in the PDF, like an optional module or
sport), tools/exams.json (exam dates per group, copied from the faculty's exam programme) and
tools/calendar.json (weeks, holidays, the exam session), so edits to those show up at the next check
without waiting for a new PDF.
""")
once(P, "can't be read safely, the link vanished, or tools/extras.json has a mistake)",
     "can't be read safely, the link vanished, or tools/extras.json / tools/exams.json has a mistake)")
once(P, "EXTRAS = TOOLS / 'extras.json'\n", "EXTRAS = TOOLS / 'extras.json'\nEXAMS = TOOLS / 'exams.json'\n")
once(P, '''

def clashes(events, subjects, extras, group):''', '''

EXAM_FORMS = {'oral': 'Examen oral', 'scris': 'Examen scris', 'grila': 'Examen grilă'}


def build_exams(subjects, events, calendar):
    """tools/exams.json: exam dates per group, copied by hand from the faculty's exam programme.
    Subjects are named as in the timetable; the examiner defaults to whoever holds the course."""
    cfg = load_json(EXAMS, {})
    lookup = {}
    for code, s in subjects.items():
        for key in (s['name'], s.get('short'), code):
            if key:
                lookup.setdefault(fold(key).strip(), code)
    session = calendar.get('session') or {}
    try:
        first, last = dt.date.fromisoformat(session['from']), dt.date.fromisoformat(session['to'])
    except (KeyError, TypeError, ValueError):
        first = last = None
    items, problems, seen = [], [], {}
    for i, exam in enumerate(cfg.get('exams', []), 1):
        name = tidy(str(exam.get('subject') or ''))
        code = lookup.get(fold(name))
        where = f'Examenul {i} ({name or "fără nume"})'
        if code is None:
            example = next(iter(subjects.values()))['name'] if subjects else ''
            problems.append(f'{where}: materia nu apare în orar. Scrie-o ca acolo, de exemplu „{example}”.')
            continue
        form = tidy(str(exam.get('form') or ''))
        kind = EXAM_FORMS.get(fold(form), form[:1].upper() + form[1:]) if form else 'Examen'
        course = next((e for e in events if e['sub'] == code and e['t'] == 'C'), None)
        prof = tidy(str(exam.get('prof') or ''))
        if prof:
            short = full = prof
        elif course:
            short, full = course['prof'], course.get('full') or course['prof']
        else:
            short = full = ''
        dates = exam.get('dates') or []
        if not dates:
            problems.append(f'{where}: lipsește „dates”.')
        for j, slot in enumerate(dates, 1):
            at = f'{where}, data {j}'
            try:
                day = dt.date.fromisoformat(str(slot.get('date')))
            except ValueError:
                problems.append(f'{at}: „{slot.get("date")}” nu e o dată de forma 2027-01-25.')
                continue
            groups = slot.get('groups') or []
            if not groups or any(g not in GROUPS for g in groups):
                problems.append(f'{at}: grupele {groups} nu sunt dintre {", ".join(map(str, GROUPS))}.')
                continue
            if first and last and not first <= day <= last:
                problems.append(f'{at}: {day:%d.%m.%Y} e în afara sesiunii ({first:%d.%m}–{last:%d.%m.%Y}).')
            item = {'sub': code, 'date': day.isoformat(), 'g': sorted(groups), 'kind': kind, 'prof': short, 'full': full}
            if slot.get('time'):
                m = re.fullmatch(r'\\s*(\\d{1,2})[:.](\\d{2})\\s*', str(slot['time']))
                if m:
                    item['time'] = f'{int(m.group(1))}:{m.group(2)}'
                else:
                    problems.append(f'{at}: ora „{slot["time"]}” nu e de forma 9:00.')
            if slot.get('room'):
                item['room'] = tidy(str(slot['room']))
            items.append(item)
            seen.setdefault(code, []).extend(groups)
    for code, groups in seen.items():
        missing = [g for g in GROUPS if g not in groups]
        twice = sorted({g for g in groups if groups.count(g) > 1})
        if missing:
            problems.append(f'{subjects[code]["name"]}: nu are dată pentru {"grupa" if len(missing) == 1 else "grupele"} '
                            f'{", ".join(map(str, missing))}.')
        if twice:
            problems.append(f'{subjects[code]["name"]}: {"grupa" if len(twice) == 1 else "grupele"} '
                            f'{", ".join(map(str, twice))} {"apare" if len(twice) == 1 else "apar"} la două date.')
    items.sort(key=lambda x: (x['date'], len(x.get('time', '')), x.get('time', ''), x['g']))
    return {'source': tidy(str(cfg.get('source') or '')), 'items': items}, problems


def clashes(events, subjects, extras, group):''')
once(P, """    elif state.pop('extras_problems', None) is not None:
        save_json(STATE, state)

    applied = []""", """    elif state.pop('extras_problems', None) is not None:
        save_json(STATE, state)

    exams, exam_problems = build_exams(data['subjects'], data['events'], calendar)
    if exam_problems:
        code = 1
        if exam_problems != state.get('exams_problems'):
            state['exams_problems'] = exam_problems
            save_json(STATE, state)
            alert('tools/exams.json are probleme (ce se poate citi apare totuși în aplicație):\\n'
                  + '\\n'.join(f'- {p}' for p in exam_problems))
        else:
            print('tools/exams.json are în continuare probleme (deja anunțat).', file=sys.stderr)
    elif state.pop('exams_problems', None) is not None:
        save_json(STATE, state)

    applied = []""")
once(P, """    if data.get('calendar') != calendar:
        data['calendar'] = calendar
        applied.append('tools/calendar.json')
    if applied:
        write_data(data)
        print(f'Am aplicat {" și ".join(applied)}.')""", """    if data.get('calendar') != calendar:
        data['calendar'] = calendar
        applied.append('tools/calendar.json')
    if data.get('exams') != exams:
        data['exams'] = exams
        applied.append('tools/exams.json')
    if applied:
        write_data(data)
        print(f'Am aplicat {", ".join(applied[:-1]) + " și " if len(applied) > 1 else ""}{applied[-1]}.')""")
once(P, "        'extras': build_extras(subjects)[0],\n    }",
     "        'extras': build_extras(subjects)[0],\n        'exams': build_exams(subjects, events, calendar)[0],\n    }")

# ------------------------------------------------------------------ README.md
R = 'README.md'
once(R, """
## Când îți scrie
""", """
## Examene

Datele examenelor se trec de mână în `tools/exams.json`, după programarea seriei:

```json
{
  "source": "din programarea seriei A, foaia din 6 noiembrie 2026",
  "exams": [
    { "subject": "Drept administrativ I", "form": "scris",
      "dates": [ { "date": "2027-02-04", "groups": [711, 712, 713, 714, 715], "time": "9:00", "room": "0601" } ] }
  ]
}
```

- `subject` e numele materiei exact ca în aplicație, sau codul ei (`ADM`).
- `form` e `oral` sau `scris` („Examen oral”, „Examen scris”); orice alt cuvânt, de exemplu `colocviu`, apare așa cum e scris.
- `time` și `room` sunt opționale. Cât lipsesc, aplicația scrie „ora se anunță”.
- `prof` e opțional; implicit e titularul cursului din orar.
- Fiecare materie trebuie să aibă exact o dată pentru fiecare grupă, altfel îți scrie (examenele corecte apar oricum).
- `source` apare în aplicație: „Examenele sunt din programarea…”.

Perioada sesiunii e în `tools/calendar.json`, la `session` (`from`, `to`, `name`), după graficul activităților ASE. După ultima oră a grupei, aplicația trece singură pe sesiune: sus apare examenul următor, iar orarul săptămânii se ascunde. Ca orice modificare în `tools/`, apare la următoarea verificare sau imediat cu `sudo systemctl start orar-update`.

## Când îți scrie
""")
once(R, """- **`tools/extras.json` are o greșeală**, de exemplu o zi sau o oră care nu există. Orele corecte rămân în aplicație.
""", """- **`tools/extras.json` are o greșeală**, de exemplu o zi sau o oră care nu există. Orele corecte rămân în aplicație.
- **`tools/exams.json` are o problemă**: o materie care nu e în orar, o dată greșită, o grupă fără dată sau cu două.
""")

# ------------------------------------------------------------------ public/index.html
H = 'public/index.html'
once(H, """/* "Put it on your home screen" card */""", """/* Exams: the session strip, the list (reuses the day list) and the whole-series table */
.board.is-session{grid-template-columns:minmax(0,1fr)}
.sc{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:5px;margin:0 0 18px}
.sc-h{text-align:center;font:italic 600 13px/1.3 var(--display);color:var(--mute)}
.sc-d{display:flex;flex-direction:column;align-items:center;justify-content:center;min-width:0;min-height:48px;padding:5px 1px;border-radius:12px;background:color-mix(in srgb,var(--blush) 60%,transparent);font:700 16px/1 var(--display);overflow:hidden}
.sc-d i{max-width:100%;margin-top:4px;overflow:hidden;font:900 10px/1 var(--text);font-style:normal}
.sc-d.is-out{background:transparent;opacity:.4}
.sc-d.is-exam{background:var(--c);color:var(--on-pastel)}
.sc-d.is-today{box-shadow:inset 0 0 0 3px var(--berry)}
.sc-d.is-past{opacity:.5}
.ex-left small+small{margin:3px 0 0}
.ex-note{margin:12px 0 0;font-size:13px;font-weight:700;color:var(--mute)}
.xc{flex:1 1 auto;display:flex;flex-direction:column;align-items:flex-start;gap:3px;width:100%;min-width:0;margin:0;padding:8px 9px;border:2px solid var(--c);border-radius:14px;background:var(--c);color:var(--on-pastel);text-align:left;cursor:pointer}
.xc b{font:700 17px/1.05 var(--display)}
.xc span{font-weight:800;font-size:12px;line-height:1.2;opacity:.85}
.xc.is-past{opacity:.5}
.xc:active{transform:translateY(2px)}
/* "Put it on your home screen" card */""")
once(H, """        <section class="pane" id="week"></section>
        <section class="pane" id="subjects"></section>""", """        <section class="pane" id="week"></section>
        <section class="pane" id="exams" hidden></section>
        <section class="pane" id="subjects"></section>""")
once(H, """    <section class="pane" id="all" hidden></section>""", """    <section class="pane" id="all" hidden></section>
    <section class="pane" id="allExams" hidden></section>""")

once(H, """  const weekNo = dn => TEACH.indexOf(mondayOf(dn)) + 1;
""", """  const weekNo = dn => TEACH.indexOf(mondayOf(dn)) + 1;

  // Exams (tools/exams.json, per group) and the exam session (tools/calendar.json, "session").
  const EXD = DATA.exams || { source: '', items: [] };
  const SESS = CAL.session && CAL.session.from && CAL.session.to
    ? { from: iso(CAL.session.from), to: iso(CAL.session.to), name: CAL.session.name || 'sesiunea' } : null;
  const EXAMS = (EXD.items || []).filter(x => SUBJ[x.sub]).map(x => Object.assign({}, x, { dn: iso(x.date) }))
    .sort((a, b) => a.dn - b.dn || (a.time ? toMin(a.time) : 0) - (b.time ? toMin(b.time) : 0));
  EXAMS.forEach((x, i) => { x.i = i; });
  const examsOf = g => EXAMS.filter(x => x.g.includes(g));
  // Over at the end of its day, or three hours after it starts when the hour is known.
  const examPast = (x, now) => x.dn < now.dn || (x.dn === now.dn && Boolean(x.time) && now.min >= toMin(x.time) + 180);
  const sessPhase = dn => (!SESS ? '' : dn < SESS.from ? 'before' : dn <= SESS.to ? 'on' : 'after');
""")
once(H, """    return { now, g, today, cur, next, nextDn, base, shown, st: status(now.dn), lineSlot: nowLineSlot(now) };""",
     """    // After the group's last class the app is about the exam session.
    const sess = Boolean(SESS || EXAMS.length) && (now.dn > LAST || Boolean(g && !cur && !next));
    const left = g ? examsOf(g).filter(x => !examPast(x, now)).length : 0;
    return { now, g, today, cur, next, nextDn, base, shown, st: status(now.dn), lineSlot: nowLineSlot(now), sess, left };""")
once(H, """      : st === 'after' ? 'Sesiune'""", """      : st === 'after' ? sessClock(now.dn)""")
once(H, """    if (!m) {
      el.innerHTML = `<div class="hero-in"><h2 class="hero-ask">Orele s-au terminat pe ${fmtDate(LAST)}.</h2><p class="hero-note">Spor la sesiune! ♡</p></div>`;
      return;
    }""", """    if (!m) {
      if (SESS || EXAMS.length) { renderExamHero(c, el); return; }
      el.innerHTML = `<div class="hero-in"><h2 class="hero-ask">Orele s-au terminat pe ${fmtDate(LAST)}.</h2><p class="hero-note">Spor la sesiune! ♡</p></div>`;
      return;
    }""")
once(H, """            ...mine.filter(e => e.t === 'S').map(e => `<p><span class="subj-k">Seminar:</span> ${esc(line(e))}. ${esc(e.prof)}.</p>`),
          ];""", """            ...mine.filter(e => e.t === 'S').map(e => `<p><span class="subj-k">Seminar:</span> ${esc(line(e))}. ${esc(e.prof)}.</p>`),
            ...examsOf(g).filter(x => x.sub === k).map(x => `<p><span class="subj-k">Examen:</span> ${esc(`${formOf(x)}, ${DAY[wd(x.dn)]}, ${fmtDate(x.dn)}${x.time ? `, ora ${x.time}` : ''}`)}.</p>`),
          ];""")
once(H, """  function renderNews() {""", r"""  // ---- exams
  const groupsText = gs => (gs.length === GROUPS.length ? 'toată seria' : `${gs.length > 1 ? 'grupele' : 'grupa'} ${andList(gs.map(String))}`);
  const rangeOf = (a, b) => `${fmtDate(a)} – ${fullDate(b)}`;
  const deZile = n => (n >= 20 && (n % 100 === 0 || n % 100 >= 20) ? 'de zile' : 'zile');
  const formOf = x => x.kind.replace(/^examen\s*/i, '') || 'examen';
  const whereOf = x => [x.time ? `ora ${x.time}` : 'ora se anunță', x.room ? `sala ${x.room}` : ''].filter(Boolean).join(', ');
  const NO_HOURS = '<p class="ex-note">Orele și sălile nu sunt trecute încă în programare.</p>';

  function sessClock(dn) {
    const p = sessPhase(dn), mon = SESS ? mondayOf(SESS.from) : 0;
    if (p === 'on') return `Sesiunea, săpt. ${Math.floor((dn - mon) / 7) + 1} din ${Math.floor((SESS.to - mon) / 7) + 1}`;
    if (p === 'before') return `Sesiunea începe pe ${fmtDate(SESS.from, true)}`;
    return p === 'after' ? 'Sesiunea s-a terminat' : 'Sesiune';
  }

  function renderExamHero(c, el) {
    const all = examsOf(c.g), left = all.filter(x => !examPast(x, c.now)), x = left[0];
    if (!x) {
      const note = all.length
        ? `${all.length === 1 ? 'Examenul s-a terminat' : `Toate cele ${all.length} examene s-au terminat`}. Vacanță plăcută! ♡`
        : SESS ? `${cap(SESS.name)}: ${rangeOf(SESS.from, SESS.to)}. Datele examenelor apar aici când se anunță.` : 'Spor la sesiune! ♡';
      el.innerHTML = `<div class="hero-in"><h2 class="hero-ask">${all.length ? 'Gata cu examenele!&nbsp;♡' : `Orele s-au terminat pe ${fmtDate(LAST)}.`}</h2><p class="hero-note">${esc(note)}</p></div>`;
      return;
    }
    const S = SUBJ[x.sub], d = dateOf(x.dn), k = x.dn - c.now.dn, at = x.time ? `, la ${x.time}` : '';
    const when = k === 0 ? `azi${at}` : k === 1 ? `mâine${at}` : `peste ${ro(k, 'zi', 'zile')}`;
    const ctx = SESS && c.now.dn < SESS.from
      ? `Orele s-au terminat. ${cap(SESS.name)} începe ${SESS.from - c.now.dn === 1 ? 'mâine' : `${DAY[wd(SESS.from)]}, ${fmtDate(SESS.from)}`}.`
      : `${cap(SESS ? SESS.name : 'sesiunea')}: examenul ${all.indexOf(x) + 1} din ${all.length}.`;
    const mates = x.g.filter(g => g !== c.g);
    const withWho = mates.length === GROUPS.length - 1 ? 'Toată seria în aceeași zi' : mates.length ? `Împreună cu ${groupsText(mates)}` : '';
    const nx = left[1];
    const after = nx ? `Apoi: ${SUBJ[nx.sub].short}, ${DAY[wd(nx.dn)]}, ${fmtDate(nx.dn)}.` : 'E ultimul examen ✨';
    el.setAttribute('data-flag', '');
    el.style.setProperty('--c', S.c);
    el.innerHTML = `<div class="hero-in"><div class="hero-grid">
      <p class="hero-context">${esc(ctx)}</p>
      <p class="hero-head"><span class="hero-label">Examen</span><span class="hero-when">${esc(when)}</span></p>
      <p class="hero-room"><span class="hero-room-lbl">${DAY[wd(x.dn)]}</span><span class="hero-room-num is-long">${d.getUTCDate()} ${MON_S[d.getUTCMonth()]}</span></p>
      <div class="hero-info">
        <h2 class="hero-subj">${esc(S.name)}</h2>
        <p class="hero-meta">${esc([x.full ? `${x.kind} cu ${x.full}` : x.kind, whereOf(x)].join(', '))}${withWho ? `<br>${esc(withWho)}` : ''}</p>
        <button class="hero-more" type="button" data-exam="${x.i}">Detalii și celelalte grupe</button>
      </div>
      </div>
      <p class="hero-after">${esc(after)}</p>
    </div>`;
  }

  // The session's weeks, Monday to Sunday, with this group's exams on them.
  function sessStripHTML(c, list) {
    if (!SESS) return '';
    let h = `<div class="sc" aria-hidden="true">${DAY_S.map(d => `<span class="sc-h">${d}</span>`).join('')}`;
    for (let dn = mondayOf(SESS.from); dn <= mondayOf(SESS.to) + 6; dn++) {
      const x = list.find(y => y.dn === dn), out = dn < SESS.from || dn > SESS.to;
      const cls = `sc-d${out ? ' is-out' : ''}${x ? ' is-exam' : ''}${dn === c.now.dn ? ' is-today' : ''}${x && examPast(x, c.now) ? ' is-past' : ''}`;
      h += `<span class="${cls}"${x ? ` style="--c:${SUBJ[x.sub].c}"` : ''}><b>${dateOf(dn).getUTCDate()}</b>${x ? `<i>${esc(SUBJ[x.sub].code)}</i>` : ''}</span>`;
    }
    return h + '</div>';
  }

  function examListHTML(c, list) {
    return '<ol class="docket">' + list.map(x => {
      const S = SUBJ[x.sub], d = dateOf(x.dn), k = x.dn - c.now.dn, past = examPast(x, c.now);
      const left = past ? '' : k === 0 ? '<small>examen</small>azi' : k === 1 ? '<small>examen</small>mâine' : `<small>peste</small>${k}<small>${deZile(k)}</small>`;
      const meta = [cap(DAY[wd(x.dn)]), x.kind.toLowerCase(), x.prof].filter(Boolean).join(', ');
      return `<li class="slot${past ? ' is-past' : ''}${k === 0 && !past ? ' is-now' : ''}"><button class="slot-btn" type="button" data-exam="${x.i}" style="--c:${S.c}">
        <span class="slot-time"><b>${d.getUTCDate()}</b><span>${MON_S[d.getUTCMonth()]}</span></span>
        <span class="slot-body"><span class="slot-subj">${esc(S.name)}</span><span class="slot-meta">${esc(meta)}</span><span class="slot-meta">${esc(cap(whereOf(x)))}</span></span>
        ${left ? `<span class="slot-room ex-left">${left}</span>` : ''}</button></li>`;
    }).join('') + '</ol>';
  }

  function renderExams(c) {
    const el = $('#exams'), list = examsOf(c.g);
    el.hidden = !SESS && !list.length;
    if (el.hidden) return;
    const sub = `${SESS ? `${cap(SESS.name)}, ${rangeOf(SESS.from, SESS.to)}. ` : ''}Grupa ${c.g}.`;
    const body = list.length
      ? sessStripHTML(c, list) + examListHTML(c, list) + (list.every(x => !x.time) ? NO_HOURS : '')
      : '<p class="day-free">Datele examenelor nu s-au anunțat încă.</p>';
    el.innerHTML = `<header class="sec-head"><h2 class="sec-title">Examene</h2><p class="sec-sub">${esc(sub)}</p></header>${body}`;
  }

  function examCell(x, c) {
    const S = SUBJ[x.sub], d = dateOf(x.dn);
    const label = `${S.name}, ${x.kind.toLowerCase()}, ${DAY[wd(x.dn)]}, ${fmtDate(x.dn)}, ${groupsText(x.g)}`;
    return `<button class="xc${examPast(x, c.now) ? ' is-past' : ''}" type="button" data-exam="${x.i}" style="--c:${S.c}" aria-label="${esc(label)}"><span>${DAY[wd(x.dn)]}</span><b>${d.getUTCDate()} ${MON_S[d.getUTCMonth()]}</b>${x.time ? `<span>ora ${esc(x.time)}</span>` : ''}</button>`;
  }

  // Whole series: one row per subject (in exam order), one column per group.
  function renderAllExams(c) {
    const subs = [...new Set(EXAMS.map(x => x.sub))];
    let h = `<header class="sec-head"><h2 class="sec-title">Examene</h2><p class="sec-sub">${SESS ? `${esc(cap(SESS.name))}, ${rangeOf(SESS.from, SESS.to)}. ` : ''}Toată seria.<span class="swipe-hint"> Glisează tabelul ca să vezi toate grupele.</span></p></header>`;
    h += `<div class="mx-scroll"><div class="mx"><div class="mx-h mx-corner"></div>${GROUPS.map(g => `<div class="mx-h${g === state.group ? ' is-mine' : ''}">${g}</div>`).join('')}`;
    subs.forEach(k => {
      const S = SUBJ[k], xs = EXAMS.filter(x => x.sub === k);
      h += `<div class="mx-time"><b>${esc(S.code)}</b><span>${esc(formOf(xs[0]))}</span></div>`;
      GROUPS.forEach(g => {
        const x = xs.find(y => y.g.includes(g));
        h += `<div class="mx-cell${g === state.group ? ' is-mine' : ''}">${x ? examCell(x, c) : ''}</div>`;
      });
    });
    h += `</div></div><div class="legend">${subs.map(k => `<span class="lg"><i style="background:${SUBJ[k].c};border-color:${SUBJ[k].c}"></i>${esc(SUBJ[k].code)}: ${esc(SUBJ[k].short)}</span>`).join('')}</div>`;
    $('#allExams').innerHTML = h + (EXAMS.every(x => !x.time) ? NO_HOURS : '');
  }

  function openExam(i) {
    const x = EXAMS[i], S = SUBJ[x.sub], g = state.group, now = nowParts(), k = x.dn - now.dn;
    const when = examPast(x, now) ? 'A trecut' : k === 0 ? 'Azi' : k === 1 ? 'Mâine' : `Peste ${ro(k, 'zi', 'zile')}`;
    const rows = EXAMS.filter(y => y.sub === x.sub);
    const dlg = $('#dlg');
    dlg.style.setProperty('--c', S.c);
    dlg.innerHTML = `<div class="dlg-top"><p class="dlg-kind">${esc(x.kind)}</p>
      <h2 class="dlg-title" id="dlgTitle">${esc(S.name)}</h2>
      <p class="dlg-big"><span>${cap(DAY[wd(x.dn)])}, ${fullDate(x.dn)}</span><span>${esc(x.time ? `ora ${x.time}` : 'ora se anunță')}</span></p></div>
      <div class="dlg-body">
        <dl class="dlg-facts">${x.full ? `<dt>Profesor</dt><dd>${esc(x.full)}</dd>` : ''}<dt>Cine</dt><dd>${esc(cap(groupsText(x.g)))}</dd><dt>Sala</dt><dd>${esc(x.room || 'se anunță')}</dd><dt>Când</dt><dd>${esc(when)}</dd></dl>
        <h3 class="dlg-h">Pe grupe</h3>
        <div class="dlg-table-wrap"><table class="dlg-table"><thead><tr><th>Grupele</th><th>Data</th><th>Ora</th></tr></thead><tbody>
        ${rows.map(y => `<tr class="${g && y.g.includes(g) ? 'is-mine' : ''}"><td>${y.g.join(', ')}</td><td>${cap(DAY[wd(y.dn)])}, ${fmtDate(y.dn)}</td><td>${esc(y.time || '–')}</td></tr>`).join('')}
        </tbody></table></div>
        <p class="dlg-note">Datele sunt ${esc(EXD.source || 'trecute de mână')}. Dacă ceva nu se potrivește, programarea facultății are prioritate.</p>
      </div>
      <div class="dlg-foot"><button class="dlg-close" type="button">Închide</button></div>`;
    dlg.setAttribute('aria-labelledby', 'dlgTitle');
    if (typeof dlg.showModal === 'function') { if (!dlg.open) dlg.showModal(); } else dlg.setAttribute('open', '');
  }

  function renderNews() {""")
once(H, """    const mine = state.view === 'mine', hasG = Boolean(c.g);
    $('#hero').hidden = !mine;
    $('#mine').hidden = !(mine && hasG);
    $('#all').hidden = mine && hasG;
    if (mine) renderHero(c);
    if (mine && hasG) { renderDay(c); renderWeek(c); renderSubjects(c); } else renderMatrix(c);
    renderFoot();""", """    const mine = state.view === 'mine', hasG = Boolean(c.g), series = !(mine && hasG);
    $('#hero').hidden = !mine;
    $('#mine').hidden = series;
    $('#mine').classList.toggle('is-session', c.sess);
    $('#day').hidden = $('#week').hidden = c.sess;
    $('#all').hidden = !series || (c.now.dn > LAST && EXAMS.length > 0);
    $('#allExams').hidden = !series || !EXAMS.length;
    if (mine) renderHero(c);
    if (!series) {
      if (!c.sess) { renderDay(c); renderWeek(c); }
      renderExams(c);
      renderSubjects(c);
    } else {
      if (!$('#all').hidden) renderMatrix(c);
      if (EXAMS.length) renderAllExams(c);
    }
    renderFoot();""")
once(H, """c.cur && c.cur.id, c.next && c.next.id, c.nextDn, c.shown, c.lineSlot].join('|');""",
     """c.cur && c.cur.id, c.next && c.next.id, c.nextDn, c.shown, c.lineSlot, c.sess, c.left].join('|');""")
once(H, """    const b = t.closest('[data-ev]');
    if (b) openEv(Number(b.dataset.ev));""", """    const ex = t.closest('[data-exam]');
    if (ex) { openExam(Number(ex.dataset.exam)); return; }
    const b = t.closest('[data-ev]');
    if (b) openEv(Number(b.dataset.ev));""")
once(H, """${XTRA.order.length > 1 ? 'sunt adăugate' : 'e adăugat'} separat, nu vin din PDF.` : ''}`;""",
     """${XTRA.order.length > 1 ? 'sunt adăugate' : 'e adăugat'} separat, nu vin din PDF.` : ''}${EXAMS.length && EXD.source ? ` Examenele sunt ${esc(EXD.source)}.` : ''}`;""")
once(H, """iar orele se termină pe ${fmtDate(LAST)}.${free.length""",
     """iar orele se termină pe ${fmtDate(LAST)}.${SESS ? ` ${cap(SESS.name)}: ${fmtDate(SESS.from)} – ${fmtDate(SESS.to)}.` : ''}${free.length""")

# ------------------------------------------------------------------ write
for rel, t in text.items():
    (ROOT / rel).write_text(t, encoding='utf-8')
if not (ROOT / 'tools/exams.json').exists():
    (ROOT / 'tools/exams.json').write_text(exams_text, encoding='utf-8')
print('ok')
