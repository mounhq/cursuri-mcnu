"""Swap the embedded display font in orar-andrei for the one with consistent ș/ț widths.

    python3 orar_font.py /srv/orar-andrei/public/index.html fixed.woff2
"""
import base64, re, sys
path, font = sys.argv[1], sys.argv[2]
page = open(path, encoding='utf-8').read()
new = base64.b64encode(open(font, 'rb').read()).decode()
page, n = re.subn(r'(src:url\(data:font/woff2;base64,)[A-Za-z0-9+/=]+(\))', lambda m: m.group(1) + new + m.group(2), page, count=1)
if n != 1:
    raise SystemExit('embedded font not found')
open(path, 'w', encoding='utf-8').write(page)
print('ok')
