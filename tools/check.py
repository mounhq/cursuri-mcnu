#!/usr/bin/env python3
"""
Watches cursuri.fmi.unibuc.ro for the course sheets summarized in public/data.json.

    python3 tools/check.py

Writes public/status.json, which the page reads:
  changes  sheets that were re-uploaded or edited after the summary was written (keyed by course id)
  new      year II Informatică sheets for series 25 (or for every series) that the page doesn't cover yet

The summaries themselves are written by hand in public/data.json. After updating one, copy the new
"path" and "updated" from the platform into its "fmi" entry and the warning goes away on the next run.

CURSURI_NOTIFY can be a Discord webhook, a Telegram sendMessage URL or an ntfy topic; it gets one
message per new finding.
"""

import datetime as dt
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'public' / 'data.json'
STATUS = ROOT / 'public' / 'status.json'
API = 'https://cursuri.fmi.unibuc.ro/api/courses'
INFORMATICA_IF = '2db2db6f-ec42-4a2c-b68f-d0255f9d8a73'
SERIES = 5  # 252 is in series 25
USER_AGENT = 'cursuri.mcnu.ro (checks course sheets twice a day)'
NOTIFY_URL = os.environ.get('CURSURI_NOTIFY', '').strip()


def load_json(path, default):
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return default


def write_atomic(path, data):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    os.replace(tmp, path)


def notify(text):
    """Message to Discord / Telegram / ntfy, whichever CURSURI_NOTIFY points at. Never breaks the run."""
    if not NOTIFY_URL:
        return
    try:
        if '/api/webhooks/' in NOTIFY_URL:
            body, kind = json.dumps({'content': text[:1900]}).encode(), 'application/json'
        elif 'api.telegram.org' in NOTIFY_URL:
            chat = urllib.parse.parse_qs(urllib.parse.urlparse(NOTIFY_URL).query).get('chat_id', [''])[0]
            body, kind = json.dumps({'chat_id': chat, 'text': text[:4000]}).encode(), 'application/json'
        else:
            body, kind = text.encode('utf-8'), 'text/plain; charset=utf-8'
        req = urllib.request.Request(NOTIFY_URL, data=body, method='POST',
                                     headers={'Content-Type': kind, 'User-Agent': USER_AGENT, 'Title': 'Cursuri'})
        urllib.request.urlopen(req, timeout=20).read()
    except Exception as err:
        print(f'Notificarea nu a plecat: {err}', file=sys.stderr)


def main():
    data = load_json(DATA, None)
    if not data:
        print('public/data.json lipsește sau nu e JSON valid.', file=sys.stderr)
        return 1
    req = urllib.request.Request(API, headers={'User-Agent': USER_AGENT, 'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as r:
        courses = json.load(r)
    by_id = {c['id']: c for c in courses}

    tracked, changes = set(), {}
    for sem in data['semesters']:
        for course in sem['courses']:
            for ref in course.get('fmi', []):
                tracked.add(ref['id'])
                live = by_id.get(ref['id'])
                if not live or not live.get('curriculumPath'):
                    continue  # pulled from the platform; the summary stays as it was
                if live['curriculumPath'] != ref['path'] or live.get('curriculumUpdatedAt') != ref['updated']:
                    changes[course['id']] = {'name': course['name'], 'path': live['curriculumPath'],
                                             'updated': live.get('curriculumUpdatedAt')}
    ignored = {x['id'] for x in data.get('ignored', [])}

    new = []
    for c in courses:
        spec = c.get('specialization') or {}
        series = c.get('series')
        if (spec.get('id') == INFORMATICA_IF and c.get('year') == 2 and c.get('curriculumPath')
                and (series is None or series.get('number') == SERIES)
                and c['id'] not in tracked and c['id'] not in ignored):
            user = c.get('user') or {}
            teacher = ' '.join(x for x in (user.get('firstName'), user.get('lastName')) if x).strip().title()
            new.append({'id': c['id'], 'name': c['name'].strip(), 'teacher': teacher,
                        'semester': c.get('semester'), 'path': c['curriculumPath']})

    old = load_json(STATUS, {})
    status = {'checked_at': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'),
              'changes': changes, 'new': new}
    write_atomic(STATUS, status)

    lines = []
    for cid, ch in changes.items():
        if old.get('changes', {}).get(cid) != ch:
            lines.append(f'Fișa s-a schimbat: {ch["name"]}')
    seen = {x['id'] for x in old.get('new', [])}
    lines += [f'Fișă nouă pentru anul II: {x["name"]} ({x["teacher"]})' for x in new if x['id'] not in seen]
    if lines:
        print('\n'.join(lines))
        notify('Cursuri: ' + '\n'.join(lines) + '\nhttps://cursuri.mcnu.ro/')
    else:
        print(f'Nimic nou ({len(changes)} fișe schimbate, {len(new)} fișe noi, deja semnalate).')
    return 0


if __name__ == '__main__':
    sys.exit(main())
