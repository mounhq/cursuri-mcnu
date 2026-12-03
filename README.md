# cursuri.mcnu.ro

How each course in year II, Informatică (group 252, series 25) is graded, summarized from the course sheets on cursuri.fmi.unibuc.ro, with a grade calculator.

- `public/data.json`: the summaries, written by hand from the PDFs. Each course's `fmi` entry records which platform sheet it was read from.
- `public/index.html`: the page (no build step). Calculator values stay in the visitor's localStorage.
- `tools/check.py`: runs twice a day on vps-me (`cursuri-check.timer`, user `orar`). Writes `public/status.json`, and the page then flags sheets that changed after the summary was written and new year II sheets. `CURSURI_NOTIFY` in `/srv/cursuri/.env` can point at ntfy/Discord/Telegram.

**Exam dates:** add them to the course as `"exams": [{"date": "2027-01-25", "label": "Examen scris"}]`, with optional `"time": "09:00"`, `"hours"` and `"room"`.
- They show up in the session calendar at the top of the semester, and as a date tag on the course card.
- `tools/ics.py` writes `public/sesiune.ics` from them. Run it before deploying; the deploy command below already does.
- Apple devices get a `webcal://` link that subscribes, so new dates arrive by themselves; other devices download the file once.
- **Session periods:** each semester's `session` (`from`, `to`, and `off` for free days) comes from the FMI "Structura anului universitar 2026/2027" (`calendar_source`): sem I 25.01–14.02.2027, sem II 07–27.06.2027.
- **nginx:** serves `.ics` as `text/calendar` with no-cache. The config before that change is `/home/andrei/cursuri.mcnu.ro.nginx.bak-20261029`.
- **orar-andrei.mcnu.ro reads the same dates.** Its page fetches `data.json` from here in the browser (nginx sends `Access-Control-Allow-Origin: *` on `.json`) and keeps a copy in localStorage (`orar-andrei:sesiune`) for offline.
  - 14 days before the session it shows a strip.
  - From the day after the last class until the session ends, the hero shows the next exam and the session calendar replaces the timetable.
  - Exams follow the optional and semigroup picked in the app; an exam can carry `"semigroup": "1"`.
  - The patch is `deploy/orar_session.py`; the page before it is `/home/andrei/orar-andrei-backup-20261028-semi/index.before-session.html` on vps-me.
- **orar-andrei links here for grading** (2026-11-09, `deploy/orar_grading.py`, backup `/home/andrei/orar-andrei-backup-20261109-grading/` on vps-me):
  - a "Cum se dă nota" button in its header, to this site;
  - a link on each subject card and in each class's details, to `cursuri.mcnu.ro/#<id>`.
  - So a course `id` here has to stay the orar subject code in lowercase (`af`, `so`, `net`…).
- **orar-andrei has the mcnu design system too** (2026-11-12, `deploy/orar_mcnu_ds.py`, backup `/home/andrei/orar-andrei-backup-20261112-mcnu-ds/` on vps-me):
  - it is an offline app, so `mcnu.css` and `mcnu.js` are inlined into its page and only the fonts are files (`/srv/orar-andrei/public/fonts/`);
  - its own `--accent` (a percentage) became `--subj-mix`, because `--accent` is the service's accent colour in the design system (orange there);
  - `ADV`, the widths that fit the hero's room number, are those of Plus Jakarta Sans 700; the embedded Basement Grotesque is gone;
  - to pick up a later change in `mcnu.css`: restore `index.html` from that backup and run `python3 orar_mcnu_ds.py <index.html> <puncte-mcnu/shared>` again. `tools/orar.py` only rewrites the data block, so it is unaffected.

After re-reading a changed sheet: update the course in `data.json`, copy the new `path`/`updated` from https://cursuri.fmi.unibuc.ro/api/courses into its `fmi` entry, deploy, and run the check once.

Deploy:

```bash
python3 tools/ics.py && rsync -a --delete --exclude status.json public/ vps-me:/tmp/cursuri-public/ && rsync -a tools/ vps-me:/tmp/cursuri-tools/
ssh vps-me 'sudo rsync -a --delete --exclude status.json /tmp/cursuri-public/ /srv/cursuri/public/ && sudo rsync -a /tmp/cursuri-tools/ /srv/cursuri/tools/ && sudo chown -R orar:orar /srv/cursuri && sudo systemctl start cursuri-check'
```

## Lessons

`public/<course>/<n>/index.html` is a lesson deck, served at `cursuri.mcnu.ro/<course>/<n>` (nginx adds the trailing slash). The first is `sabd/1`, "3000 sau 8000?" (2026-11-19): what an Oracle transaction sees versus `AS OF TIMESTAMP`, taught to the group.
- **One file, on the mcnu design system.** It links `/mcnu.css`, `/mcnu.js` and `/favicon.svg` from the site root, so it has the shared topline, the theme cookie and this service's rose accent. Its own tokens are `--now` (3000), `--then` (8000) and `--ok` (a right answer).
- **Deck or page.** On a screen of at least 960x540 it is a 16:9 deck: arrows or space to step, `F` fullscreen, `T` theme, `#slide-N` in the address. Anything smaller, phones included, reads the same slides as a page, which is how classmates follow along.
- **Interactive parts**, all in the page, nothing stored or sent:
  - results are a `?` until clicked or stepped to (`.peek`), so the room predicts first; `data-manual` ones are click-only;
  - a bet on slide 2, answered on the last slide (kept in memory, a reload clears it);
  - the UPDATE / ROLLBACK / COMMIT simulator (slide 5), whose three reads go back to `?` after every command;
  - the memory / redo / .dbf simulator (slide 11): UPDATE, COMMIT, checkpoint and a power cut, in any order;
  - the time slider (slide 12): an asked time rounds down to a (time, SCN) pair; a focused slider keeps the arrow keys, Esc gives them back;
  - the "how far back" table (slide 13): a row opens as a whole, its first cell is the step, `data-note` is its explanation;
  - three quick questions (`.qz`, the right option is `data-ok`).
- **Reviewed 2026-11-22.** Feedback on the first version: "cu nimic" after ROLLBACK was too categorical, why 3 s and not 2 or 11 (plus SCN and when data reaches the .dbf), and how far back the trick goes (10 days, 70 days). It became the list on slide 9, the new section "Timp" (slides 11 to 13) and the reworded quiz. Each of those slides ends with its sources (`.src`). The version before it is `archive/sabd-1.2026-11-19.html` (and `/home/andrei/cursuri-backup-20261122-sabd1/` on vps-me).
- **QR.** The one on the first slide encodes `https://cursuri.mcnu.ro/sabd/1` and opens larger on click. It is an inline SVG path made with CoreImage's `CIQRCodeGenerator`; a lesson at another address needs its own.
- **Source.** It started as a Claude artifact that only imitated the look (Google Fonts, its own clock and theme switch, no topline on phones); that file is `archive/sabd-1.artifact.html`.
- **Deploy.** The command below carries lessons along, since they live in `public/`. To publish only the lessons of one course:

```bash
rsync -a public/sabd/ vps-me:/tmp/cursuri-sabd/ && ssh vps-me 'sudo rsync -a /tmp/cursuri-sabd/ /srv/cursuri/public/sabd/ && sudo chown -R orar:orar /srv/cursuri/public/sabd'
```

## Theme

Since 2026-11-12 the page uses the **mcnu design system**, the look of mcnu.ro shared with orar-andrei, prezenta and puncte-sabd:
- `public/mcnu.css`, `public/mcnu.js` and `public/fonts/` are copies. Their source is `~/Projects/puncte-mcnu/shared/`; edit them there and run `shared/sync.sh`, never here. The deploy command above carries them along.
- The page's own stylesheet keeps the component names from the 2026-10-28 redesign. Its tokens are now the mcnu ones under those names: `--sheet` is `--raised`, `--track` is `--tile`, `--mute` is `--muted`, `--border` is `--hair`. Type is Plus Jakarta Sans, with IBM Plex Mono for small labels (tags, ticks, weekdays). `display.woff2` and Google Fonts are no longer used.
- The service's accent is a rose (`--accent`, set once per theme); it only colours the wordmark, link underlines and focus rings. Course colours still come from `data.json`.
- The theme switch in the top line is shared: the choice is a cookie on `.mcnu.ro`.
- The page before this change is `archive/index.pre-mcnu-ds.html` (and `/home/andrei/cursuri-backup-20261112-mcnu-ds/` on vps-me).
- **Rounded again since 2026-12-03**, on this site only. The brand kit made everything square (`--radius: 0px` in `mcnu.css`, which stays as it is); here the page's own stylesheet rounds its components:
  - `index.html`: `--r-xs`/`--r-sm` (4px/6px) on small labels, `--r-md` (10px) on chips, buttons, fields and segments, `--r-lg` (18px) on cards, `--r-xl` (22px) on the modal, top corners only when it is a bottom sheet;
  - `sabd/1`: its own `--radius`/`--radius-sm` in `:root`, plus an override that rounds the shared `.mc-card` and `.mc-btn` inside the lesson;
  - the square versions are `archive/index.square.2026-12-03.html` and `archive/sabd-1.square.2026-12-03.html` (and `/home/andrei/cursuri-backup-20261203-radius/` on vps-me).

From the 2026-10-28 redesign, still true:
- **Shape:** one card per course, `--r-md` (now 10px) on segments, chips, buttons and fields, `--r-lg`/`--r-xl` (18px/22px) on cards and the modal, and `--shadow-xs` under every raised surface.
- **Colour:** course colours in `data.json` are muted OKLCH pastels (chroma about 0.1). The bar fill is `--fill` of the course colour toward `--fill-base`.
- **Modals:** details (parts, formula, notes, teachers, PDF), the calculator and "Cum se citește bara" open in one `<dialog>`, which is a bottom sheet on phones.
- **Calculator:** whatever is saved in it also fills the course card's bar and shows "Media ta".
- **Backup:** the pre-redesign files are in `/home/andrei/cursuri-backup-20261028-modern/` on vps-me.
- **Archive:** two later variants were tried on 2026-10-28 and reverted the same day. They are kept in `archive/`:
  - `index.geist-slate.html`: Geist, slate/gray themes with a toggle, and a course filter select;
  - `index.icons.html` with `data.icons.json`: the same plus Lucide icons and pass-condition tiles.

Before the redesign, both cursuri.mcnu.ro and orar-andrei.mcnu.ro used the same tokens: `--strong` (how much of a course colour a solid block keeps), `--on-solid`, `--line` (borders), `--inv`/`--on-inv` (selected surfaces). Dark mode is #1C1C1A rather than pure black. `deploy/orar_calm.py` is the one-off script that moved orar-andrei to this palette on 2026-10-28; the version before it is in `/home/andrei/orar-andrei-backup-20261028/index.html` on vps-me.

## Display font

Back in use since 2026-11-30: it is the display face (titles) of the MCNU brand kit in the shared design system, as `fonts/basement-grotesque-black-ro.woff2` (see puncte-mcnu/README.md). orar-andrei got the brand through `deploy/orar_brand.py`. `display.woff2` (Basement Grotesque with added comma-below Ș/Ț, embedded base64 in orar-andrei's index.html until then) had the added ș/ț/Ș/Ț glyphs with CFF charstring widths of hmtx + nominalWidthX (765 units too wide), which showed as a gap after ș/ț on some phones. Fixed on 2026-10-28 by rewriting the charstring widths to match hmtx (`deploy/display-fixed.woff2`, `deploy/orar_font.py`). Chrome and Safari on macOS never showed the gap, since both use hmtx.
