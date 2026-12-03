"""Semigroups for orar-andrei: 252/1 and 252/2 each pick theirs, and only their labs show.

    python3 orar_semi.py /srv/orar-andrei
"""
import json, re, sys
from pathlib import Path

root = Path(sys.argv[1])


def patch(path, pairs):
    text = path.read_text(encoding='utf-8')
    for old, new, *n in pairs:
        want = n[0] if n else 1
        got = text.count(old)
        if got != want:
            raise SystemExit(f'{path.name}: expected {want}x, found {got}: {old[:80]!r}')
        text = text.replace(old, new)
    path.write_text(text, encoding='utf-8')


# ---- tools/orar.json: the group is 252; the AF lab is split by semigroup (FMI: Gr 1 = săpt. impare, Gr 2 = săpt. pare)
patch(root / 'tools/orar.json', [
    ('"group": "252/2",', '"group": "252",\n  "semigroups": ["1", "2"],'),
    ('    { "subject": "AF", "type": "laborator", "day": "marți", "time": "10-12", "room": "L.410", "prof": "Ilie D", "weeks": "pare" },',
     '    { "subject": "AF", "type": "laborator", "day": "marți", "time": "10-12", "room": "L.410", "prof": "Ilie D", "weeks": "impare", "semigroup": "1" },\n'
     '    { "subject": "AF", "type": "laborator", "day": "marți", "time": "10-12", "room": "L.410", "prof": "Ilie D", "weeks": "pare", "semigroup": "2" },'),
])
json.loads((root / 'tools/orar.json').read_text(encoding='utf-8'))

# ---- tools/orar.py: carry "semigroup" through as "sg", validate it, and name it in clashes and change notes
patch(root / 'tools/orar.py', [
    ('"""Orarul grupei 252/2 (FMI', '"""Orarul grupei 252, cu semigrupele 252/1 și 252/2 (FMI'),
    ("    problems, subjects, events = [], {}, []\n",
     "    problems, subjects, events = [], {}, []\n"
     "    semis = [tidy(str(s)) for s in orar.get('semigroups') or []]\n"),
    ("        weeks = fold(item.get('weeks') or '')\n",
     "        weeks = fold(item.get('weeks') or '')\n"
     "        semi = tidy(str(item.get('semigroup') or ''))\n"),
    ("        elif weeks and weeks not in WEEKS:\n"
     "            problems.append(f'{where}: „weeks” poate fi „pare”, „impare” sau lipsește.')\n",
     "        elif weeks and weeks not in WEEKS:\n"
     "            problems.append(f'{where}: „weeks” poate fi „pare”, „impare” sau lipsește.')\n"
     "        elif semi and semi not in semis:\n"
     "            problems.append(f'{where}: „semigroup” trebuie să fie una din „semigroups” ({\", \".join(semis) or \"nedefinite\"}).')\n"),
    ("            if weeks:\n                ev['w'] = WEEKS[weeks]\n",
     "            if weeks:\n                ev['w'] = WEEKS[weeks]\n"
     "            if semi:  # only for that semigroup (252/1 or 252/2); a class without one is for the whole group\n"
     "                ev['sg'] = semi\n"),
    ("            same_weeks = 'w' not in x or 'w' not in y or x['w'] == y['w']\n"
     "            if x['d'] == y['d'] and x['a'] < y['b'] and y['a'] < x['b'] and same_weeks:\n",
     "            same_weeks = 'w' not in x or 'w' not in y or x['w'] == y['w']\n"
     "            same_people = 'sg' not in x or 'sg' not in y or x['sg'] == y['sg']\n"
     "            if x['d'] == y['d'] and x['a'] < y['b'] and y['a'] < x['b'] and same_weeks and same_people:\n"),
    ("                         + ('' if e.get('w') is None else f', doar în săpt. {\"pare\" if e[\"w\"] else \"impare\"}')\n",
     "                         + ('' if e.get('w') is None else f', doar în săpt. {\"pare\" if e[\"w\"] else \"impare\"}')\n"
     "                         + (f', semigrupa {e[\"sg\"]}' if e.get('sg') else '')\n"),
    ("        return sorted((e['d'], e['a'], e['b'], e['room'], e.get('prof', ''), -1 if e.get('w') is None else e['w']) for e in lst)\n",
     "        return sorted((e['d'], e['a'], e['b'], e['room'], e.get('prof', ''), -1 if e.get('w') is None else e['w'], e.get('sg', '')) for e in lst)\n"),
])

# ---- public/manifest.webmanifest: the app is for the whole group now
patch(root / 'public/manifest.webmanifest', [
    ('"name": "Orar 252/2",', '"name": "Orar 252",'),
    ('FMI, grupa 252/2."', 'FMI, grupa 252."'),
])

# ---- public/index.html
page = root / 'public/index.html'
patch(page, [
    ('<title>Orar 252/2</title>', '<title>Orar 252</title>'),
    ('    <section class="strip news opt" id="opt" hidden aria-live="polite"></section>\n',
     '    <section class="strip news opt" id="semi" hidden aria-live="polite"></section>\n'
     '    <section class="strip news opt" id="opt" hidden aria-live="polite"></section>\n'),
    ('      <p id="optText"></p>\n', '      <p id="semiText"></p>\n      <p id="optText"></p>\n'),
    ('\n.ev-tag.optag{', '\n.ev-tag.sgtag{align-self:flex-start;padding:0 5px 1px;background:var(--inv);color:var(--on-inv)}\n.ev-tag.optag{'),

    # state: which semigroup, and filtering by it
    ("  // Optionals: each student picks one, and the lab's subgroup, on their own phone; only those hours go in the timetable.\n",
     "  // Semigroups: some labs alternate weeks by semigroup (252/1, 252/2). Each student says which one is theirs;\n"
     "  // until then both show, labelled.\n"
     "  const SEMIS = [...new Set(ALL.filter(e => e.sg).map(e => e.sg))].sort();\n"
     "  let SEMI = null, semiLater = false, semiSaved = false;\n"
     "  const groupName = () => (SEMI ? `${DATA.group}/${SEMI}` : DATA.group);\n\n"
     "  // Optionals: each student picks one, and the lab's subgroup, on their own phone; only those hours go in the timetable.\n"),
    ("    CHOICE = c && typeof c.s === 'string' && (!c.s || OPTS.includes(c.s)) ? { s: c.s, g: String(c.g || '') } : null;\n"
     "    EV = ALL.filter(e => !e.opt || (CHOICE && e.sub === CHOICE.s && (e.g === undefined || e.g === CHOICE.g)))\n",
     "    CHOICE = c && typeof c.s === 'string' && (!c.s || OPTS.includes(c.s)) ? { s: c.s, g: String(c.g || '') } : null;\n"
     "    const s = store.get('semigrupa');\n"
     "    SEMI = SEMIS.includes(s) ? s : null;\n"
     "    EV = ALL.filter(e => !e.opt || (CHOICE && e.sub === CHOICE.s && (e.g === undefined || e.g === CHOICE.g)))\n"
     "      .filter(e => !e.sg || !SEMI || e.sg === SEMI)\n"),
    ("  const OPT_BADGE = '<span class=\"opt-badge\">Opțional</span>';\n",
     "  const OPT_BADGE = '<span class=\"opt-badge\">Opțional</span>';\n"
     "  // Shown only while no semigroup is picked, so the two labs can be told apart.\n"
     "  const semiBadge = e => (e.sg && !SEMI ? `<span class=\"opt-badge\">${esc(DATA.group)}/${esc(e.sg)}</span>` : '');\n"),

    # where a class shows up: hero, day list, grid, subjects, details
    ("        ${e.opt ? '<span class=\"hero-opt opt-badge\">Opțional</span>' : ''}\n",
     "        ${e.opt ? '<span class=\"hero-opt opt-badge\">Opțional</span>' : ''}\n"
     "        ${e.sg && !SEMI ? `<span class=\"hero-opt opt-badge\">Semigrupa ${esc(DATA.group)}/${esc(e.sg)}</span>` : ''}\n"),
    ("<span class=\"slot-body\"><span class=\"slot-subj\">${esc(S.name)}</span>${slotMeta(e)}${e.opt ? OPT_BADGE : ''}",
     "<span class=\"slot-body\"><span class=\"slot-subj\">${esc(S.name)}</span>${slotMeta(e)}${e.opt ? OPT_BADGE : ''}${semiBadge(e)}"),
    ("${meta ? `<span class=\"slot-meta\">${esc(meta)}</span>` : ''}${e.opt ? OPT_BADGE : ''}",
     "${meta ? `<span class=\"slot-meta\">${esc(meta)}</span>` : ''}${e.opt ? OPT_BADGE : ''}${semiBadge(e)}"),
    ("        const tag = alt ? `<span class=\"ev-tag par par-${e.w}\">",
     "        const sgTag = e.sg && !SEMI ? `<span class=\"ev-tag sgtag\">${esc(DATA.group)}/${esc(e.sg)}</span>` : '';\n"
     "        const tag = sgTag + (alt ? `<span class=\"ev-tag par par-${e.w}\">"),
    ("${e.w ? 'pare' : 'impare'}</span>` : (on ? (e.opt ? '<span class=\"ev-tag optag\">opțional</span>' : '') : '<span class=\"ev-tag\">liber</span>');",
     "${e.w ? 'pare' : 'impare'}</span>` : (on ? (e.opt ? '<span class=\"ev-tag optag\">opțional</span>' : '') : '<span class=\"ev-tag\">liber</span>'));"),
    ("const label = [S.name, kind(e).toLowerCase(), `${DAY[e.d]} ${span(e)}`, `sala ${e.room}`,",
     "const label = [S.name, kind(e).toLowerCase(), e.sg && !SEMI ? `semigrupa ${DATA.group}/${e.sg}` : '', `${DAY[e.d]} ${span(e)}`, `sala ${e.room}`,"),
    ("    const line = e => `${DAY[e.d]} ${span(e)}, sala ${R(e.room)}${e.w !== undefined ? ` ${parChip(e.w, PARS[e.w])}` : ''}`;\n",
     "    const line = e => `${DAY[e.d]} ${span(e)}, sala ${R(e.room)}${e.sg && !SEMI ? `, semigrupa ${esc(DATA.group)}/${esc(e.sg)}` : ''}${e.w !== undefined ? ` ${parChip(e.w, PARS[e.w])}` : ''}`;\n"),
    ("<p class=\"sec-sub\">Toate orele grupei ${esc(DATA.group)}, pe materii.",
     "<p class=\"sec-sub\">Toate orele grupei ${esc(groupName())}, pe materii."),
    ("      (OPTS.length ? `<p class=\"opt-line\">${choiceHTML()}",
     "      (SEMIS.length ? `<p class=\"opt-line\">${semiHTML()} <button type=\"button\" class=\"opt-change\" data-semi-open>${SEMI ? 'Schimbă' : 'Alege'}</button></p>` : '') +\n"
     "      (OPTS.length ? `<p class=\"opt-line\">${choiceHTML()}"),
    ("<dt>Sala</dt><dd>${esc(e.room)}</dd><dt>Când</dt>",
     "<dt>Sala</dt><dd>${esc(e.room)}</dd>${e.sg ? `<dt>Semigrupa</dt><dd>${esc(DATA.group)}/${esc(e.sg)}</dd>` : ''}<dt>Când</dt>"),
    ("${x.w !== undefined ? ` ${parChip(x.w, PARS[x.w])}` : ''}</li>`).jo",
     "${x.sg && !SEMI ? `, ${esc(DATA.group)}/${esc(x.sg)}` : ''}${x.w !== undefined ? ` ${parChip(x.w, PARS[x.w])}` : ''}</li>`).jo"),

    # footer, title, who
    ("orarul FMI</a> pentru grupa ${esc(DATA.group)}${gen}.", "orarul FMI</a> pentru grupa ${esc(DATA.group)}${gen}."),
    ("    $('#optText').innerHTML = OPTS.length ?",
     "    $('#semiText').innerHTML = SEMIS.length ? `${semiHTML()} <button type=\"button\" data-semi-open>${SEMI ? 'Schimbă' : 'Alege'}</button>` : '';\n"
     "    $('#optText').innerHTML = OPTS.length ?"),
    ("    $('#who').innerHTML = `Grupa ${esc(DATA.group)}<span class=\"who-p\">, Informatică, anul II</span>`;\n",
     "    $('#who').innerHTML = `Grupa ${esc(groupName())}<span class=\"who-p\">, Informatică, anul II</span>`;\n"
     "    document.title = `Orar ${groupName()}`;\n"),
    ("    renderOpt();\n    renderHero(c);", "    renderSemi();\n    renderOpt();\n    renderHero(c);"),

    # banner, picker, saving
    ("  function saveChoice(s, g) {\n",
     "  // ---- semigroups: the banner, the picker, the \"your semigroup\" line\n"
     "  const semiOwn = s => ALL.filter(e => e.sg === s).sort(byTime);\n"
     "  const semiWhat = e => `${esc(kind(e) || 'Oră')} ${esc(SUBJ[e.sub].short)}: ${whenWhere(e)}${e.w !== undefined ? `, doar în ${PARS[e.w]}` : ''}`;\n"
     "  const semiHTML = () => (SEMI ? `Semigrupa ta: <b>${esc(DATA.group)}/${esc(SEMI)}</b>.` : 'Semigrupa nu e aleasă încă, așa că apar orele ambelor.');\n\n"
     "  function renderSemi() {\n"
     "    const el = $('#semi');\n"
     "    if (!SEMIS.length || semiLater || (SEMI && !semiSaved)) { el.hidden = true; return; }\n"
     "    const subjects = andList([...new Set(ALL.filter(e => e.sg).map(e => `${esc(SUBJ[e.sub].name)} (${esc((kind(e) || 'oră').toLowerCase())})`))]);\n"
     "    el.innerHTML = SEMI\n"
     "      ? `<p class=\"news-title\">Gata, ești în ${esc(groupName())}</p><p class=\"opt-sub\">Vezi doar orele semigrupei tale. ${semiOwn(SEMI).map(semiWhat).join('; ')}.</p>\n"
     "        <div class=\"opt-actions\"><button type=\"button\" class=\"btn\" data-semi-done>Bine</button><button type=\"button\" class=\"btn btn--ghost\" data-semi-open>Schimbă</button></div>`\n"
     "      : `<p class=\"news-title\">Nou: alege-ți semigrupa</p>\n"
     "        <p class=\"opt-sub\">${SEMIS.map(s => `${esc(DATA.group)}/${esc(s)}`).join(' și ')} au ore diferite la ${subjects}. Spune-i aplicației în care ești și vezi doar orele tale. Până atunci apar ale ambelor.</p>\n"
     "        <div class=\"opt-actions\"><button type=\"button\" class=\"btn\" data-semi-open>Alege semigrupa</button><button type=\"button\" class=\"btn btn--ghost\" data-semi-later>Mai târziu</button></div>`;\n"
     "    el.hidden = false;\n"
     "  }\n\n"
     "  function openSemiPicker() {\n"
     "    const dlg = $('#dlg');\n"
     "    dlg.style.setProperty('--c', '#D3D3CD');\n"
     "    const body = `<p class=\"pick-lead\">Alegerea rămâne pe telefonul tău și o poți schimba oricând.</p><div class=\"pick-list\">` +\n"
     "      SEMIS.map(s => `<button type=\"button\" class=\"pick-opt${SEMI === s ? ' is-on' : ''}\" data-semi=\"${esc(s)}\" style=\"--c:${SUBJ[semiOwn(s)[0].sub].c}\">` +\n"
     "        `<span class=\"pick-name\">${esc(DATA.group)}/${esc(s)}</span>${semiOwn(s).map(e => `<span class=\"pick-meta\">${semiWhat(e)}</span>`).join('')}</button>`).join('') +\n"
     "      `<button type=\"button\" class=\"pick-opt pick-none${!SEMI ? ' is-on' : ''}\" data-semi=\"\"><span class=\"pick-name\">Nu știu încă</span><span class=\"pick-meta\">Apar orele ambelor semigrupe.</span></button></div>`;\n"
     "    dlg.innerHTML = `<div class=\"dlg-top\"><p class=\"dlg-kind\">Grupa ${esc(DATA.group)}</p><h2 class=\"dlg-title\" id=\"dlgTitle\">În ce semigrupă ești?</h2></div>\n"
     "      <div class=\"dlg-body\">${body}</div>\n"
     "      <div class=\"dlg-foot\"><button class=\"dlg-close\" type=\"button\">Închide</button></div>`;\n"
     "    dlg.setAttribute('aria-labelledby', 'dlgTitle');\n"
     "    dlg.scrollTop = 0;\n"
     "    if (typeof dlg.showModal === 'function') { if (!dlg.open) dlg.showModal(); } else dlg.setAttribute('open', '');\n"
     "  }\n\n"
     "  function saveSemi(s) {\n"
     "    store.set('semigrupa', s);\n"
     "    pickEvents();\n"
     "    semiSaved = Boolean(SEMI);\n"
     "    if (!SEMI) semiLater = true;\n"
     "    const dlg = $('#dlg');\n"
     "    if (dlg.open) dlg.close();\n"
     "    refresh();\n"
     "    window.scrollTo({ top: 0, behavior: 'smooth' });\n"
     "  }\n\n"
     "  function saveChoice(s, g) {\n"),
    ("    if (t.closest('[data-opt-open]')) { openPicker(''); return; }\n",
     "    if (t.closest('[data-semi-open]')) { openSemiPicker(); return; }\n"
     "    if (t.closest('[data-semi-later]')) { semiLater = true; $('#semi').hidden = true; return; }\n"
     "    if (t.closest('[data-semi-done]')) { semiSaved = false; $('#semi').hidden = true; return; }\n"
     "    const sg = t.closest('[data-semi]');\n"
     "    if (sg) { saveSemi(sg.dataset.semi); return; }\n"
     "    if (t.closest('[data-opt-open]')) { openPicker(''); return; }\n"),
])
print('ok')
