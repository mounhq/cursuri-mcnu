"""orar-andrei: the "Doar ce contează" switch, which keeps only the hours worth going to.

    python3 orar_worth.py /srv/orar-andrei

The list lives in tools/orar.json as "worth" ({"AF": ["laborator", "seminar"], ...}); tools/orar.py checks it
and writes it into the page as DATA.worth (outside "version", so turning it on or editing it is not a timetable
change). The switch sits under "Grupa 252/…", is kept per phone (localStorage orar-andrei:conteaza) and filters
everything: what's next, the day, the week, the subjects. The optional is left out unless it is on the list.
"worth_maybe" (same shape) are the hours that stay in too, but tagged "Poate, dacă îți place ție".
"""
import sys
from pathlib import Path

root = Path(sys.argv[1])


def once(text, old, new):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f'expected 1x, found {n}: {old[:80]}')
    return text.replace(old, new)


# ---------------------------------------------------------------- tools/orar.json
p = root / 'tools' / 'orar.json'
t = p.read_text(encoding='utf-8')
t = once(t, '  },\n  "classes": [\n', '''  },
  "worth": { "AF": ["laborator", "seminar"], "SO": ["laborator"], "PS": ["laborator"], "SABD": ["curs"], "PF": ["laborator"] },
  "worth_maybe": { "SO": ["curs"] },
  "classes": [
''')
p.write_text(t, encoding='utf-8')

# ---------------------------------------------------------------- tools/orar.py
p = root / 'tools' / 'orar.py'
t = p.read_text(encoding='utf-8')
t = once(t, '\ndef describe(e, subjects):', '''
def build_worth(orar, subjects, key):
    """The hours worth going to, for the "Doar ce contează" switch ("worth"), and those that stay in with a
    "poate, dacă îți place ție" tag ("worth_maybe"): {"AF": ["laborator", "seminar"]} → {"AF": ["L", "S"]}."""
    out, problems = {}, []
    for code, kinds in (orar.get(key) or {}).items():
        kinds = kinds if isinstance(kinds, list) else [kinds]
        types = [TYPES.get(fold(str(k))) for k in kinds]
        if code not in subjects:
            problems.append(f'„{key}”: materia „{code}” nu e definită la „subjects” sau n-are ore.')
        elif not types or not all(types):
            problems.append(f'„{key}” la {code}: tipurile pot fi „curs”, „seminar” sau „laborator”.')
        else:
            out[code] = sorted(set(types), key='CSL'.index)
    return out, problems


def describe(e, subjects):''')
t = once(t, "    core, problems = build_core(orar)\n", """    core, problems = build_core(orar)
    worth, bad = build_worth(orar, core['subjects'], 'worth')
    maybe, bad_maybe = build_worth(orar, core['subjects'], 'worth_maybe')
    problems += bad + bad_maybe
""")
t = once(t, "        'events': core['events'],\n", "        'events': core['events'],\n        'worth': worth,\n        'worth_maybe': maybe,\n")
p.write_text(t, encoding='utf-8')

# ---------------------------------------------------------------- public/index.html
p = root / 'public' / 'index.html'
t = p.read_text(encoding='utf-8')

t = once(t, '/* Strips at the top of the sheet */', '''/* "Doar ce contează" switch */
.worth{display:inline-flex;align-items:center;gap:9px;margin:12px 0 0;padding:6px 12px 6px 8px;border:2px solid var(--line);background:var(--sheet);color:var(--ink);font:800 14px/1.2 var(--text);cursor:pointer}
.worth-sw{position:relative;flex:none;width:30px;height:16px;border:2px solid currentColor}
.worth-sw::after{content:"";position:absolute;top:2px;left:2px;width:8px;height:8px;background:currentColor;transition:transform .15s}
.worth[aria-checked="true"]{background:var(--inv);color:var(--on-inv)}
.worth[aria-checked="true"] .worth-sw{background:currentColor}
.worth[aria-checked="true"] .worth-sw::after{transform:translateX(14px);background:var(--inv)}
.worth[hidden]{display:none}
.opt-badge.mb-badge{background:transparent;color:inherit;box-shadow:inset 0 0 0 1.5px currentColor}
.hero-opt.mb-badge{box-shadow:inset 0 0 0 2px var(--on-solid);color:var(--on-solid)}
.ev-tag.mbtag{align-self:flex-start;padding:0 5px 1px;box-shadow:inset 0 0 0 1.5px currentColor;letter-spacing:.04em;text-transform:uppercase}
.worth-line button{margin-left:4px;padding:0;border:0;background:none;color:inherit;font:inherit;font-weight:800;text-decoration:underline;cursor:pointer}

/* Strips at the top of the sheet */''')

t = once(t, '      <p class="who" id="who"></p>\n', '''      <p class="who" id="who"></p>
      <button type="button" class="worth" id="worth" role="switch" aria-checked="false" data-worth hidden><span class="worth-sw" aria-hidden="true"></span>Doar ce contează</button>
''')
t = once(t, '      <p id="semiText"></p>\n', '      <p id="semiText"></p>\n      <p id="worthText"></p>\n')

t = once(t, "    shift: 0, flip: store.get('invers') === '1', day: null, board: false,\n",
         "    shift: 0, flip: store.get('invers') === '1', day: null, board: false, worth: store.get('conteaza') === '1',\n")

t = once(t, "  let EV = [];   // the hours this phone shows: everything but the optionals, plus the optional picked here (see pickEvents)\n",
         "  let EV = [];   // the hours this phone shows: everything but the optionals, plus the optional picked here (see pickEvents)\n"
         "  let MINE = []; // the same before the \"Doar ce contează\" switch\n")

t = once(t, "  function pickEvents() {\n", """  // "Doar ce contează": the hours worth going to (tools/orar.json, "worth"); with the switch on, only those stay in.
  // "worth_maybe": hours that stay in too, tagged "Poate, dacă îți place ție".
  const WORTH = DATA.worth || {};
  const MAYBE = DATA.worth_maybe || {};
  const HAS_WORTH = Object.keys(WORTH).length > 0;
  const isMaybe = e => (MAYBE[e.sub] || []).includes(e.t);
  const isWorth = e => (WORTH[e.sub] || []).includes(e.t) || isMaybe(e);
  const MAYBE_TXT = 'Poate, dacă îți place ție';
  const mbBadge = e => (e.mb ? `<span class="opt-badge mb-badge">${MAYBE_TXT}</span>` : '');
  function pickEvents() {
""")
t = once(t, """    EV = ALL.filter(e => !e.opt || (CHOICE && e.sub === CHOICE.s && (e.g === undefined || e.g === CHOICE.g)))
      .filter(e => !e.sg || !SEMI || e.sg === SEMI)
      .map((e, i) => Object.assign({}, e, { id: i }));""", """    MINE = ALL.filter(e => !e.opt || (CHOICE && e.sub === CHOICE.s && (e.g === undefined || e.g === CHOICE.g)))
      .filter(e => !e.sg || !SEMI || e.sg === SEMI);
    const on = state.worth && HAS_WORTH;
    EV = MINE.filter(e => !on || isWorth(e))
      .map((e, i) => Object.assign({}, e, { id: i }, on && isMaybe(e) ? { mb: true } : {}));""")

# Helpers that need activeIn/isClassDay, which are defined further down.
t = once(t, "  const overlaps = (x, y) => x.id !== y.id && x.d === y.d && x.a < y.b && y.a < x.b;\n", """  const overlaps = (x, y) => x.id !== y.id && x.d === y.d && x.a < y.b && y.a < x.b;
  // With the switch on: how many of the day's hours it hides.
  const skippedOn = dn => (state.worth && HAS_WORTH && isClassDay(dn)
    ? MINE.filter(e => e.d === wd(dn) && activeIn(e, weekIdx(dn)) && !isWorth(e)).length : 0);
  const KIND_THE = { C: ['cursul', 'cursurile'], S: ['seminarul', 'seminarele'], L: ['laboratorul', 'laboratoarele'] };
  // "cursurile AF, PF și SO, laboratorul SABD": the (subject, kind) pairs in a list, by kind
  const kindsText = list => ['C', 'S', 'L'].map(k => {
    const codes = ORDER.filter(s => list.some(e => e.sub === s && e.t === k)).map(s => esc(SUBJ[s].code));
    return codes.length ? `${KIND_THE[k][codes.length > 1 ? 1 : 0]} ${andList(codes)}` : '';
  }).filter(Boolean).join(', ');
""")

t = t.replace("${e.opt ? OPT_BADGE : ''}${semiBadge(e)}", "${e.opt ? OPT_BADGE : ''}${semiBadge(e)}${mbBadge(e)}")
assert t.count('${mbBadge(e)}') == 2
t = once(t, "        const tag = sgTag + (alt ?", "        const tag = sgTag + (on && e.mb ? '<span class=\"ev-tag mbtag\">poate<span class=\"pre\">, dacă îți place ție</span></span>' : '') + (alt ?")
t = once(t, """        ${e.opt ? '<span class="hero-opt opt-badge">Opțional</span>' : ''}\n""",
         """        ${e.opt ? '<span class="hero-opt opt-badge">Opțional</span>' : ''}\n        ${e.mb ? `<span class="hero-opt opt-badge mb-badge">${MAYBE_TXT}</span>` : ''}\n""")
t = once(t, "${line(e)}.${e.prof ? ` ${esc(e.prof)}.` : ''}</p>", "${line(e)}.${e.prof ? ` ${esc(e.prof)}.` : ''}${e.mb ? ` ${mbBadge(e)}` : ''}</p>")
t = once(t, "${esc([kind(e), S.optional ? 'opțional' : ''].filter(Boolean)", "${esc([kind(e), S.optional ? 'opțional' : '', e.mb ? MAYBE_TXT.toLowerCase() : ''].filter(Boolean)")
t = once(t, "    else line = today.length ? 'Gata pe azi.' : 'Azi n-ai ore.';\n",
         "    else line = today.length ? 'Gata pe azi.' : skippedOn(now.dn) ? 'Azi nu e nimic din ce contează.' : 'Azi n-ai ore.';\n")
t = once(t, "    return `${cap(DAY[wd(dn)])}: n-ai ore.`;\n",
         "    return skippedOn(dn) ? `${cap(DAY[wd(dn)])}: nimic din ce contează.` : `${cap(DAY[wd(dn)])}: n-ai ore.`;\n")

t = once(t, "    const head = weekHead(c, weekName(idx), `${fmtRange(idx)}${running ? ', în curs' : ''} ${parChip(parOf(idx), 'săptămână ' + PAR[parOf(idx)])}`);\n",
         "    const head = weekHead(c, weekName(idx), `${fmtRange(idx)}${running ? ', în curs' : ''}${state.worth && HAS_WORTH ? ', doar ce contează' : ''} ${parChip(parOf(idx), 'săptămână ' + PAR[parOf(idx)])}`);\n")

t = once(t, """    let h = `<header class="sec-head"><h2 class="sec-title">Materii</h2><p class="sec-sub">Toate orele grupei ${esc(groupName())}, pe materii.<span class="swipe-hint"> Glisează ca să le vezi pe toate.</span></p>` +""",
         """    const hidden = state.worth && HAS_WORTH ? MINE.filter(e => !isWorth(e)) : [];
    let h = `<header class="sec-head"><h2 class="sec-title">Materii</h2><p class="sec-sub">${state.worth && HAS_WORTH ? 'Doar orele care contează' : `Toate orele grupei ${esc(groupName())}`}, pe materii.<span class="swipe-hint"> Glisează ca să le vezi pe toate.</span></p>` +
      (hidden.length ? `<p class="opt-line worth-line">Lipsesc ${kindsText(hidden)}.<button type="button" data-worth>Arată tot</button></p>` : '') +""")

t = once(t, "    $('#semiText').innerHTML = ", """    const must = ALL.filter(e => isWorth(e) && !isMaybe(e)), maybe = ALL.filter(isMaybe);
    $('#worthText').innerHTML = HAS_WORTH ? `„Doar ce contează” (butonul de sus) lasă în orar doar ${kindsText(must)}: orele la care merită să vii${maybe.length ? `, plus ${kindsText(maybe)}, cu eticheta „${MAYBE_TXT.toLowerCase()}”` : ''}. Restul dispar cât timp e pornit, iar alegerea rămâne pe telefonul tău.` : '';
    $('#semiText').innerHTML = """)

t = once(t, "    document.title = `Orar ${groupName()}`;\n", """    document.title = `Orar ${groupName()}`;
    const sw = $('#worth');
    sw.hidden = !HAS_WORTH || (sessionMode(c) === 'on' && !state.board);
    sw.setAttribute('aria-checked', state.worth ? 'true' : 'false');
    sw.title = HAS_WORTH ? `Doar ${kindsText(ALL.filter(e => isWorth(e) && !isMaybe(e)))}${Object.keys(MAYBE).length ? `; poate și ${kindsText(ALL.filter(isMaybe))}` : ''}` : '';
""")

t = once(t, "    const sig = [state.shift, state.flip, state.day, state.mode, state.board, c.now.dn,",
         "    const sig = [state.shift, state.flip, state.day, state.mode, state.board, state.worth, c.now.dn,")

t = once(t, "    if (t.closest('#flip')) {", """    if (t.closest('[data-worth]')) {
      state.worth = !state.worth;
      store.set('conteaza', state.worth ? '1' : '0');
      state.day = null;
      pickEvents();
      refresh();
      refocus('#worth');
      return;
    }
    if (t.closest('#flip')) {""")

p.write_text(t, encoding='utf-8')
print('ok')
