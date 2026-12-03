#!/usr/bin/env python3
"""
Writes public/sesiune.ics from the exam dates in public/data.json (each course's "exams").

    python3 tools/ics.py

Run it before every deploy that touches exam dates. Phones subscribed to
webcal://cursuri.mcnu.ro/sesiune.ics pick the new dates up on their next refresh.

An exam is {"date": "2027-01-25", "label": "Examen scris"}, optionally with "time": "09:00"
(then it lasts "hours", 2 by default), "room" and "semigroup" ("1" or "2", when only half the group sits it).
"""

import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'public' / 'data.json'
OUT = ROOT / 'public' / 'sesiune.ics'
SITE = 'https://cursuri.mcnu.ro/'


def esc(text):
    return str(text).replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')


def fold(line):
    """RFC 5545: lines longer than 75 octets continue on the next line after a space."""
    raw, parts = line.encode('utf-8'), []
    while len(raw) > 75:
        cut = 75 if not parts else 74
        while (raw[cut] & 0xC0) == 0x80:  # don't split a UTF-8 character
            cut -= 1
        parts.append(raw[:cut])
        raw = raw[cut:]
    parts.append(raw)
    return '\r\n '.join(p.decode('utf-8') for p in parts)


def events(data, stamp):
    for sem in data['semesters']:
        for course in sem['courses']:
            for exam in course.get('exams', []):
                day = dt.date.fromisoformat(exam['date'])
                label = exam['label'] + (f' ({data["group"]}/{exam["semigroup"]})' if exam.get('semigroup') else '')
                slug = label.lower().replace(' ', '-').replace('(', '').replace(')', '').replace('/', '-')
                lines = ['BEGIN:VEVENT',
                         f'UID:{course["id"]}-{exam["date"]}-{slug}@cursuri.mcnu.ro',
                         f'DTSTAMP:{stamp}']
                if exam.get('time'):
                    start = dt.datetime.combine(day, dt.time.fromisoformat(exam['time']))
                    end = start + dt.timedelta(hours=exam.get('hours', 2))
                    lines += [f'DTSTART;TZID=Europe/Bucharest:{start:%Y%m%dT%H%M%S}',
                              f'DTEND;TZID=Europe/Bucharest:{end:%Y%m%dT%H%M%S}']
                else:
                    lines += [f'DTSTART;VALUE=DATE:{day:%Y%m%d}',
                              f'DTEND;VALUE=DATE:{day + dt.timedelta(days=1):%Y%m%d}',
                              'TRANSP:TRANSPARENT']
                lines += [f'SUMMARY:{esc(course["short"] + ": " + label)}',
                          f'DESCRIPTION:{esc(course["name"] + ". " + SITE + "#" + course["id"])}',
                          f'URL:{SITE}#{course["id"]}']
                if exam.get('room'):
                    lines.append(f'LOCATION:{esc(exam["room"])}')
                lines.append('END:VEVENT')
                yield lines


def main():
    data = json.loads(DATA.read_text(encoding='utf-8'))
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//cursuri.mcnu.ro//Sesiune 252//RO',
             'CALSCALE:GREGORIAN', 'METHOD:PUBLISH', 'X-WR-CALNAME:Sesiune 252',
             'X-WR-TIMEZONE:Europe/Bucharest', 'REFRESH-INTERVAL;VALUE=DURATION:PT12H', 'X-PUBLISHED-TTL:PT12H']
    count = 0
    for ev in events(data, stamp):
        lines += ev
        count += 1
    lines.append('END:VCALENDAR')
    OUT.write_text('\r\n'.join(fold(l) for l in lines) + '\r\n', encoding='utf-8', newline='')
    print(f'{OUT.relative_to(ROOT)}: {count} examene')
    return 0


if __name__ == '__main__':
    sys.exit(main())
