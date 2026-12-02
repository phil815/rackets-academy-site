"""Favicon (Symbol im Browser-Tab und in den Google-Suchtreffern) auf allen Seiten (Guti 2.12.2026).
Vorher hatte die Website kein Favicon (ausser den versteckten P424-Seiten mit eigenem 🎾-Symbol), darum zeigte Google eine Weltkugel.
Die P424-Seiten (padel4ever/) behalten ihr eigenes Symbol und werden übersprungen.
Quelle: Drive «Brand – Rackets Academy / 00_Logo / Rackets_Academy_Logo_transparent-R_canva.png» (weisses R auf Blau, 4000 px).
Dateien im Wurzelordner: favicon.ico (16/32/48), icon-192.png, apple-touch-icon.png (180); erzeugt aus der Logo-Datei auf weissem Grund
(das R ist in der Datei durchsichtig, ohne weissen Grund wird es schwarz).
Google-Hilfe «favicon-in-search»: quadratisch, Verweis im <head> der Startseite, Datei für Google abrufbar (robots.txt).
Idempotent. Wird von ux_nav.py aufgerufen (läuft nach jedem build_*.py), lässt sich auch allein starten:
    python3 tools/ux_favicon.py      (vom Repo-Wurzelordner)"""
import re, glob

BLOCK = ('<link rel="icon" href="/favicon.ico" sizes="48x48">\n'
         '<link rel="icon" href="/icon-192.png" type="image/png" sizes="192x192">\n'
         '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n')
OLD_RE = re.compile(r'<link rel="(?:shortcut )?icon"(?:[^>"]|"[^"]*")*>\n?|<link rel="apple-touch-icon"(?:[^>"]|"[^"]*")*>\n?')   # Anführungszeichen-Inhalte dürfen > enthalten (data:-SVG)

def patch(s):
    if '</head>' not in s: return s
    s = OLD_RE.sub('', s)
    # fester Platz gleich nach <meta charset> (sonst nach <head>), damit andere Skripte, die vor </head> einfügen, die Reihenfolge nicht verschieben
    m = re.search(r'<meta charset[^>]*>\n?', s) or re.search(r'<head[^>]*>\n?', s)
    if not m: return s
    at = m.end()
    return s[:at] + ('' if s[at - 1:at] == '\n' else '\n') + BLOCK + s[at:]

def skip(f):
    return f.startswith(('miatuya', 'uploads')) or '/padel4ever/' in '/' + f

def fix(path):
    s = open(path, encoding='utf-8').read()
    n = patch(s)
    if n != s: open(path, 'w', encoding='utf-8').write(n)
    return n != s

if __name__ == '__main__':
    n = 0
    for f in glob.glob('*.html') + glob.glob('*/*.html') + glob.glob('*/*/*.html'):
        if skip(f): continue
        n += fix(f)
    print('pages changed:', n)
