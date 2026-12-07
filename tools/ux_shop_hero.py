"""Shop-Titelbild (Guti 07.12.2026: «low res, wirkt nicht professionell, Bild vom Hauptsponsor Wilson»).
Ersetzt das Hochformat-Foto visp-player.webp im Hero von shop.html und (Guti 07.12.: «auch dort») das Siegerfoto
shop-winners.webp auf gift-vouchers.html und floky.html (je EN/FR/DE) durch das Wilson-Produktfoto
Defy Pro auf schwarzem Grund (Wilson-Bildmaterial Jan25 aus dem Drive), mit eigenem Zuschnitt für Desktop
(breit, Schläger rechts, Text links) und Handy (hoch). Seiten-CSS mit Präfix shop-hero, styles.css bleibt.
Ab 821 px gleiche Mindesthöhe auf allen drei Seiten, damit Bild und Reiter beim Wechsel nicht springen (Gegenleser R1);
am Handy nicht, sonst rutscht der Inhalt von Gutschein- und Floky-Seite nach unten.
Run from repo root: python3 tools/ux_shop_hero.py, then tools/ux_nav.py. Running it again changes nothing."""
import re
MARK = '<!-- shop-hero -->'
PAGES = [(l + n, '../' if l else '') for n in ('shop.html', 'gift-vouchers.html', 'floky.html') for l in ('', 'fr/', 'de/')]
for f, pre in PAGES:
    s = open(f).read()
    if MARK in s:
        continue
    css = (MARK + '\n<style>\n'
           '.hero.shop-hero{background:linear-gradient(90deg, rgba(11,26,43,.94) 0%, rgba(11,26,43,.72) 42%, rgba(11,26,43,0) 72%), '
           "url('" + pre + "images/photos/shop-wilson-defy-wide.webp') right center/cover no-repeat #06070a;}\n"
           '@media (min-width:1440px){.hero.shop-hero{background-size:auto, auto 100%;}}\n'
           '@media (min-width:821px) and (max-width:1439px){.hero.shop-hero{background-position:0 0, right -150px center;} .hero.shop-hero .hero-inner{max-width:52%;}}\n'
           '@media (min-width:821px) and (max-width:1099px){.hero.shop-hero{background-position:0 0, right -190px center;} .hero.shop-hero .hero-inner{max-width:47%;}}\n'
           '@media (min-width:821px){.hero.shop-hero{display:flex; flex-direction:column; justify-content:center;}}\n'
           '@media (min-width:1100px){.hero.shop-hero{min-height:480px;}}\n'
           '@media (min-width:821px) and (max-width:1099px){.hero.shop-hero{min-height:515px;}}\n'
           '@media (max-width:820px){.hero.shop-hero{background:linear-gradient(180deg, rgba(11,26,43,.62) 0%, rgba(11,26,43,.88) 100%), '
           "url('" + pre + "images/photos/shop-wilson-defy-tall.webp') center 28%/cover no-repeat #06070a;}}\n"
           '</style>\n')
    s2, n = re.subn(r'<section class="hero" style="[^"]*(?:visp-player|shop-winners)\.webp[^"]*">', '<section class="hero shop-hero">', s, count=1)
    assert n == 1, f
    s2 = s2.replace('</head>', css + '</head>', 1)
    open(f, 'w').write(s2)
    print('ok', f)
