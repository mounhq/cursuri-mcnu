/* mcnu design system — shared runtime. No dependencies.
   - Fills [data-clock] with Bucharest HH:MM and [data-date] with a Romanian date.
   - Wires [data-theme-toggle] to flip light/dark. The choice is kept in a cookie on .mcnu.ro, so it
     follows the visitor across the services (cursuri, orar, prezenta, puncte), and in localStorage
     as a fallback (localhost, cookies off).
   The theme is applied before paint by a one-line inline script in each page's head (it reads the
   mcnu-theme cookie, then localStorage, and sets data-theme on the root element); copy it from any
   of the services' index.html. This file only handles the toggle and the clock.
   Keep markup out of this comment: orar-andrei inlines the file, and a closing script tag in here
   would end that inline block early. */
(() => {
  'use strict';
  const TZ = 'Europe/Bucharest';

  // ----- season: MCNU Christmas edition, 1 Dec – 6 Jan in Bucharest time (dark theme only, see mcnu.css).
  // Pages also set it before paint in their head script; this is the fallback.
  try {
    const p = new Intl.DateTimeFormat('en-GB', { timeZone: TZ, month: 'numeric', day: 'numeric' }).formatToParts(new Date());
    const md = Number(p.find((x) => x.type === 'month').value) * 100 + Number(p.find((x) => x.type === 'day').value);
    if (md >= 1201 || md <= 106) document.documentElement.setAttribute('data-season', 'craciun');
    else document.documentElement.removeAttribute('data-season');
  } catch (_) { /* Intl unavailable: no season */ }

  // ----- clock -----
  const clocks = document.querySelectorAll('[data-clock]');
  const dates = document.querySelectorAll('[data-date]');
  if (clocks.length || dates.length) {
    const timeFmt = new Intl.DateTimeFormat('ro-RO', { timeZone: TZ, hour: '2-digit', minute: '2-digit', hour12: false });
    const dateFmt = new Intl.DateTimeFormat('ro-RO', { timeZone: TZ, weekday: 'short', day: 'numeric', month: 'long' });
    const tick = () => {
      const now = new Date();
      const t = timeFmt.format(now);
      const d = dateFmt.format(now);
      clocks.forEach((el) => { if (el.textContent !== t) el.textContent = t; });
      dates.forEach((el) => { if (el.textContent !== d) el.textContent = d; });
    };
    tick();
    // align the next update to the top of the minute, then every minute
    const toNextMinute = (60 - new Date().getSeconds()) * 1000 + 50;
    setTimeout(() => { tick(); setInterval(tick, 60000); }, toNextMinute);
  }

  // ----- theme toggle -----
  const KEY = 'mcnu:theme';
  const COOKIE = 'mcnu-theme';
  const root = document.documentElement;
  const toggles = document.querySelectorAll('[data-theme-toggle]');
  const prefersDark = () => window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
  const current = () => root.getAttribute('data-theme') || (prefersDark() ? 'dark' : 'light');
  const label = (mode) => (mode === 'dark' ? 'Temă întunecată. Comută pe deschisă' : 'Temă deschisă. Comută pe întunecată');
  const remember = (mode) => {
    try {
      const shared = /(^|\.)mcnu\.ro$/.test(location.hostname) ? '; domain=.mcnu.ro' : '';
      document.cookie = `${COOKIE}=${mode}; path=/; max-age=31536000; samesite=lax${shared}`;
    } catch (_) { /* cookies unavailable */ }
    try { localStorage.setItem(KEY, mode); } catch (_) { /* storage unavailable */ }
  };
  const reflect = (mode) => toggles.forEach((b) => {
    b.setAttribute('aria-pressed', String(mode === 'dark'));
    b.setAttribute('title', label(mode));
  });
  toggles.forEach((btn) => btn.addEventListener('click', () => {
    const mode = current() === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', mode);
    remember(mode);
    reflect(mode);
  }));
  reflect(current());
})();
