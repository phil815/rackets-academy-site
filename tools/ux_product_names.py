#!/usr/bin/env python3
"""Produktnamen und Seitentitel der Schläger-Seiten mit dem Suchwort (Guti 1.12.2026).

Google übernimmt die Produkte in FR und EN direkt aus den Produktdaten der Seiten (JSON-LD `name`).
Dort stand nur "Wilson Endure Pro". Gesucht wird aber "raquette de padel" / "Padelschläger" / "padel racket".
Dieses Skript setzt in allen rackets/*.html (EN, FR, DE):
  - JSON-LD name:  "Wilson Endure Pro – raquette de padel, forme ronde"
  - <title>, og:title: "Wilson Endure Pro raquette de padel – tester & acheter"
Die sichtbare Überschrift (h1) bleibt gleich. Mehrfach ausführbar. build_rackets.py nutzt dieselben Funktionen.
"""
import re, json, glob, html, os

KIND = {'en': 'padel racket', 'fr': 'raquette de padel', 'de': 'Padelschläger'}
SHAPE = {'en': {'Rund': 'round shape', 'Träne': 'teardrop shape', 'Diamant': 'diamond shape'},
         'fr': {'Rund': 'forme ronde', 'Träne': "forme goutte d'eau", 'Diamant': 'forme diamant'},
         'de': {'Rund': 'runde Form', 'Träne': 'Tropfenform', 'Diamant': 'Diamantform'}}
SUFFIX = {'en': ' – test & buy', 'fr': ' – tester & acheter', 'de': ' – testen & kaufen'}
BRAND_SUFFIX = ' | Rackets Academy'
_specs = None

def shape_of(slug):
    global _specs
    if _specs is None:
        rows = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'racket_specs.json')))
        _specs = {r[0]: r[2] for r in rows[1:] if len(r) > 2}
    return _specs.get(slug, '')

def product_name(label, slug, lang):
    s = SHAPE[lang].get(shape_of(slug))
    return label + ' – ' + KIND[lang] + (', ' + s if s else '')

def page_title(label, lang):
    t = label + ' ' + KIND[lang] + SUFFIX[lang]
    return t + BRAND_SUFFIX if len(t + BRAND_SUFFIX) <= 60 else t

LD_RE = re.compile(r'(<script type="application/ld\+json" id="ld-product">)(.*?)(</script>)', re.S)

def run():
    n = 0
    for lang, pre in (('en', ''), ('fr', 'fr/'), ('de', 'de/')):
        for f in sorted(glob.glob(pre + 'rackets/*.html')):
            s = open(f).read()
            m = LD_RE.search(s)
            if not m: continue                      # Weiterleitungs-Seiten ohne Produktdaten
            ld = json.loads(m.group(2))
            slug = ld['sku']
            label = re.split(r' – (?:padel racket|raquette de padel|Padelschläger)', ld['name'])[0]
            ld['name'] = product_name(label, slug, lang)
            new = s[:m.start(2)] + json.dumps(ld, ensure_ascii=False) + s[m.end(2):]
            title = page_title(label, lang)
            new = re.sub(r'<title>.*?</title>', lambda _: '<title>' + html.escape(title, quote=False) + '</title>', new, count=1, flags=re.S)
            new = re.sub(r'<meta property="og:title" content="[^"]*"', lambda _: '<meta property="og:title" content="' + html.escape(title) + '"', new, count=1)
            if new != s:
                open(f, 'w').write(new); n += 1
    print('ux_product_names:', n, 'Seiten geändert')

if __name__ == '__main__':
    run()
