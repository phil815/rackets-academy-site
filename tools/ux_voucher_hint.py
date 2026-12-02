"""Gutschein-Hinweis auf der Startseite (Guti 2.12.2026, vor Weihnachten), EN/FR/DE.
Gleicher Aufbau wie das Banner «Neu im Padel?» direkt darüber, in Blau. Mehrfach ausführbar (Block ux:voucher-hint).
Aufruf im Website-Ordner: python3 tools/ux_gift_banner.py            (schreibt in die Seiten)
Vorschau:                 python3 ux_gift_banner.py <website> <zielordner>
Wieder entfernen:         python3 tools/ux_gift_banner.py --remove"""
import re, os, sys
T = {'en': ('Looking for a gift?', 'Give padel: gift vouchers from 20 CHF', 'For a game, a course, a private lesson or a racket. You get the voucher by email right after payment.', 'Buy a voucher →'),
     'fr': ('Un cadeau à trouver ?', 'Offre du padel : bons cadeaux dès 20 CHF', 'Pour une partie, un cours, une leçon privée ou une raquette. Tu reçois le bon par e-mail juste après le paiement.', 'Acheter un bon →'),
     'de': ('Geschenk gesucht?', 'Verschenk Padel: Gutscheine ab 20 CHF', 'Für ein Spiel, einen Kurs, eine Privatlektion oder einen Schläger. Du bekommst den Gutschein gleich nach der Zahlung per E-Mail.', 'Gutschein kaufen →')}
CSS = ('<style>.home-v2 .voucher-hint{padding:16px 0 0;}'
       '.home-v2 .voucher-hint .bb-inner{background:#0077de; color:#fff;}'
       '.home-v2 .voucher-hint h2, .home-v2 .voucher-hint p, .home-v2 .voucher-hint p.bb-kicker{color:#fff;}'
       '.home-v2 .voucher-hint .bb-btn{background:#6ffd1d; color:#0b1a2b;}</style>')
BLOCK_RE = re.compile(r'<!-- ux:voucher-hint -->.*?<!-- /ux:voucher-hint -->\n', re.S)
ANCHOR_RE = re.compile(r'(<section class="beginner-banner">.*?</section>\n)', re.S)

def patch(s, lang, remove=False):
    s = BLOCK_RE.sub('', s)
    if remove: return s
    k, h, p, b = T[lang]
    block = ('<!-- ux:voucher-hint -->\n' + CSS + '\n<section class="beginner-banner voucher-hint">\n  <div class="wrap">\n    <div class="bb-inner">\n      <div class="bb-text">\n'
             f'        <p class="bb-kicker">{k}</p>\n        <h2>{h}</h2>\n        <p>{p}</p>\n      </div>\n'
             f'      <a class="btn bb-btn" href="gift-vouchers.html">{b}</a>\n    </div>\n  </div>\n</section>\n<!-- /ux:voucher-hint -->\n')
    assert ANCHOR_RE.search(s), 'Banner «Neu im Padel?» nicht gefunden'
    return ANCHOR_RE.sub(lambda m: m.group(1) + block, s, count=1)

if __name__ == '__main__':
    remove = '--remove' in sys.argv; args = [a for a in sys.argv[1:] if not a.startswith('--')]
    src = args[0] if args else '.'; dst = args[1] if len(args) > 1 else src
    for lang, pre in [('en', ''), ('fr', 'fr/'), ('de', 'de/')]:
        for f in ['index.html']:
            s = open(os.path.join(src, pre + f)).read(); n = patch(s, lang, remove)
            if dst != src: n = n.replace('</head>', '<meta name="robots" content="noindex">\n</head>', 1)
            os.makedirs(os.path.join(dst, pre), exist_ok=True)
            if n != s or dst != src: open(os.path.join(dst, pre + f), 'w').write(n)
            print(('geändert ' if n != s else 'gleich   ') + pre + f)
