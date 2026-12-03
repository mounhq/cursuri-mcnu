"""orar-andrei install banner on laptops: say "laptop" instead of "phone", and explain Safari's Add to Dock on a Mac.

    python3 orar_install.py /srv/orar-andrei/public/index.html
"""
import sys

path = sys.argv[1]
page = open(path, encoding='utf-8').read()


def once(old, new):
    global page
    n = page.count(old)
    if n != 1:
        raise SystemExit(f'expected 1x, found {n}: {old[:80]}')
    page = page.replace(old, new)


once('<p class="install-title">Pune orarul pe ecranul telefonului</p>',
     '<p class="install-title" id="installTitle">Pune orarul pe ecranul telefonului</p>')
once("  const android = /Android/.test(ua);\n",
     "  const android = /Android/.test(ua);\n"
     "  // Safari on a Mac (Sonoma or newer) puts any site in the Dock as an app, but never fires beforeinstallprompt.\n"
     "  const macSafari = !iOS && /Macintosh/.test(ua) && /Safari\\//.test(ua) && !/Chrome|Chromium|CriOS|Edg|OPR|Firefox/.test(ua);\n"
     "  const laptop = !iOS && !android;\n"
     "  const title = document.getElementById('installTitle');\n")
once("    if (!box || standalone() || get() === 'nu') return;\n",
     "    if (!box || standalone() || get() === 'nu') return;\n"
     "    if (laptop) title.textContent = 'Pune orarul pe laptop';\n")
once("    if (mode === 'prompt') { how.textContent = 'Apare ca o aplicație, cu iconița ei, și merge și fără internet.'; go.hidden = false; }\n",
     "    if (mode === 'prompt') {\n"
     "      how.textContent = laptop ? 'Se deschide într-o fereastră a lui, din Dock sau din bara de activități, și merge și fără internet.'\n"
     "        : 'Apare ca o aplicație, cu iconița ei, și merge și fără internet.';\n"
     "      go.hidden = false;\n"
     "    }\n"
     "    else if (mode === 'mac') { how.textContent = 'În Safari, din meniul Fișier alege „Adaugă în Dock”. Orarul se deschide apoi din Dock, ca o aplicație, și merge și fără internet.'; go.hidden = true; }\n")
once("  if (iOS) show('ios');\n", "  if (iOS) show('ios');\n  else if (macSafari) show('mac');\n")
open(path, 'w', encoding='utf-8').write(page)
print('ok')
