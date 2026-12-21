"""Shop-Kopf am Handy (UX W22, Guti 21.12.2026): die vier Versprechen-Chips stehen auf einer Zeile
(seitlich wischbar, wie die Filter-Pills), damit die erste Schlägerkarte weiter oben beginnt.
Nur shop.html (EN/FR/DE); gift-vouchers, floky und spa-pass haben keine Chips im Kopf.
Die feste Leiste auf shop.html ist in nav.js gestrichen (Umschalter steht im Kopf).
Run from repo root: python3 tools/ux_shop_chips.py, then tools/ux_nav.py. Running it again changes nothing."""
MARK = '/* w22-chips */'
CSS = (MARK + '\n@media (max-width:760px){\n'
       '  .shop-hero .sv3-chips{flex-wrap:nowrap; overflow-x:auto; scrollbar-width:none; margin-right:-18px; padding-right:18px;}\n'
       '  .shop-hero .sv3-chips::-webkit-scrollbar{display:none;}\n'
       '  .shop-hero .sv3-chips span{flex:none; white-space:nowrap;}\n'
       '}\n')
for f in ('shop.html', 'fr/shop.html', 'de/shop.html'):
    s = open(f, encoding='utf-8').read()
    if MARK in s:
        continue
    a = s.index('<!-- shop-hero -->\n<style>\n') + len('<!-- shop-hero -->\n<style>\n')
    open(f, 'w', encoding='utf-8').write(s[:a] + CSS + s[a:])
    print('ok', f)
