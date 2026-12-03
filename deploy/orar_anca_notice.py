"""orar-anca: a one-time note, at the top of the app, that the exams are in.

    python3 orar_anca_notice.py /srv/orar/public/index.html

Shown once to people who already had the app (a first visit marks it as seen), until the session ends.
"Vezi examenele" scrolls to the exams; either button hides it for good on that phone.
"""
import sys
from pathlib import Path

p = Path(sys.argv[1])
t = p.read_text(encoding='utf-8')
if 'data-notice' in t:
    raise SystemExit('already applied')


def once(old, new):
    global t
    n = t.count(old)
    if n != 1:
        raise SystemExit(f'expected 1x, found {n}: {old[:90]!r}')
    t = t.replace(old, new)


once(""".news-ok{margin-top:12px;""", """.notice-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.notice-actions .news-ok{margin-top:0}
.news-ok{margin-top:12px;""")
once("""    <section class="news" id="news" hidden aria-live="polite"></section>""",
     """    <section class="news" id="news" hidden aria-live="polite"></section>
    <section class="news" id="notice" hidden></section>""")
once("""  const savedMode = store.get('mod');
""", """  const savedMode = store.get('mod');
  // One-time note for people who already had the app (a first visit has nothing to be told).
  const NOTICE = 'examene-iarna-2027';
  if (!store.get('versiune')) store.set('anunt', NOTICE);
""")
once("""  function renderAll(c) {
    renderNews();""", """  function renderNotice(c) {
    const el = $('#notice');
    if (!EXAMS.length || store.get('anunt') === NOTICE || (SESS && c.now.dn > SESS.to)) { el.hidden = true; return; }
    const mine = c.g ? examsOf(c.g) : [];
    const sub = `Aveți de acum examenele în aplicație${SESS ? `: ${SESS.name}, ${rangeOf(SESS.from, SESS.to)}` : ''}.`
      + (mine.length ? ` Grupa ${c.g} are ${ro(mine.length, 'examen', 'examene')}, primul ${DAY[wd(mine[0].dn)]}, ${fmtDate(mine[0].dn)}.` : '');
    el.innerHTML = `<p class="news-title">Heeeeyyy girlieeesss! ✨</p>
      <p class="news-sub">${esc(sub)}</p>
      <div class="notice-actions"><button type="button" class="news-ok" data-notice="go">Vezi examenele</button><button type="button" class="install-no" data-notice="ok">Am văzut ♡</button></div>`;
    el.hidden = false;
  }

  function renderAll(c) {
    renderNews();
    renderNotice(c);""")
once("""    if (t.closest('[data-news-ok]'))""", """    const nt = t.closest('[data-notice]');
    if (nt) {
      store.set('anunt', NOTICE);
      $('#notice').hidden = true;
      const to = nt.dataset.notice === 'go' && $(state.view === 'mine' && state.group ? '#exams' : '#allExams');
      if (to && !to.hidden) to.scrollIntoView({ block: 'start' });
      return;
    }
    if (t.closest('[data-news-ok]'))""")
p.write_text(t, encoding='utf-8')
print('ok')
