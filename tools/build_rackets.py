"""Generates one product page per racket (EN/FR/DE) from the racket cards in shop.html.
Run from repo root:  python3 tools/build_rackets.py
Pages: rackets/<model>.html, fr/rackets/<model>.html, de/rackets/<model>.html"""
import re, os, json, html, glob, urllib.parse, datetime
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ux_product_names import product_name, page_title
from ux_racket_3d import patch as patch_3d   # 3D-Ansicht, wo ein Modell vorhanden ist
from ux_product_text import patch as patch_text   # Beschreibungstext für lieferbare Wilson-Modelle

BASE = 'https://www.racketsacademy.ch/'
WA = '41772780115'
T = {
 'en': dict(test_h='Test it first', test_p='Rent this racket for 10 CHF at our club in Salgesch or Sion and play a real match with it. If you buy it, we credit the 10 CHF to the price — completely risk-free. Test rackets stay at the club, we do not ship them.',
            facts=['Official {brand} reseller', 'From Switzerland: prices in CHF, no customs or import fees', 'Pick up in Salgesch or Sion, or free shipping by post', 'Test at the club for 10 CHF — credited when you buy', 'Returns within 30 days if new and in original packaging'],
            test_btn='Book a test on WhatsApp', back='← Back to shop', wa="Hola! I'd like to test the {label}.",
            suffix=' – test & buy', similar='You might also like', brand_suffix=' | Rackets Academy', pickup='Pick up in Salgesch or Sion (next day) · or free shipping in 1–2 working days',
            avail='New 2027 collection · in store from {day}',
            meta="{label} for {price} CHF. Ships from Switzerland in 1–2 working days, no customs. Test it at the club for 10 CHF first, credited when you buy. Pick up in Salgesch or Sion (Valais)."),
 'fr': dict(test_h="Teste-la d'abord", test_p="Loue cette raquette pour 10 CHF chez nous à Salgesch ou à Sion et joue un vrai match avec. Si tu l'achètes, on déduit les 10 CHF du prix — sans aucun risque. Les raquettes de test restent sur place, on ne les envoie pas.",
            facts=['Revendeur officiel {brand}', "Depuis la Suisse : prix en CHF, sans douane ni frais d'importation", "Retrait à Salgesch ou Sion, ou envoi gratuit par la Poste", 'Test sur place à 10 CHF — déduit si tu achètes', "Retour sous 30 jours si neuve et dans l'emballage d'origine"],
            test_btn='Réserver un test sur WhatsApp', back='← Retour à la boutique', wa="Hola ! J'aimerais tester la {label}.",
            suffix=' – tester & acheter', similar='Tu aimeras aussi', brand_suffix=' | Rackets Academy', pickup='Retrait à Salgesch ou Sion (dès le lendemain) · ou envoi gratuit en 1–2 jours ouvrables',
            avail='Nouvelle collection 2027 · en magasin dès le {day}',
            meta="{label} à {price} CHF. Envoi depuis la Suisse en 1–2 jours ouvrables, sans douane. Teste-la d'abord sur place pour 10 CHF, déduits si tu achètes. Retrait à Salgesch ou Sion (Valais)."),
 'de': dict(test_h='Erst testen', test_p='Miete dieses Racket für 10 CHF bei uns in Salgesch oder Sion und spiel damit ein echtes Match. Kaufst du es, schreiben wir dir die 10 CHF gut — ganz ohne Risiko. Testschläger gibt es nur vor Ort, wir verschicken sie nicht.',
            facts=['Offizieller {brand}-Händler', 'Aus der Schweiz: Preise in CHF, kein Zoll, keine Importgebühren', 'Abholung in Salgesch oder Sion, oder Gratis-Versand per Post', 'Test vor Ort für 10 CHF — beim Kauf angerechnet', 'Rückgabe innert 30 Tagen, wenn neu und originalverpackt'],
            test_btn='Test per WhatsApp buchen', back='← Zurück zum Shop', wa='Hola! Ich möchte das {label} testen.',
            suffix=' – testen & kaufen', similar='Das könnte dir auch gefallen', brand_suffix=' | Rackets Academy', pickup='Abholung in Salgesch oder Sion (ab dem nächsten Tag) · oder Gratis-Versand in 1–2 Werktagen',
            avail='Neue Kollektion 2027 · im Laden ab {day}',
            meta="{label} für {price} CHF. Versand aus der Schweiz in 1–2 Werktagen, kein Zoll. Erst für 10 CHF vor Ort testen, beim Kauf angerechnet. Abholung in Salgesch oder Sion (Wallis)."),
}
CARD_RE = re.compile(r'<div class="racket-card[^"]*">\n.*?\n      </div>\n', re.S)

MPN = {
  'babolat-viper-2026-technical-soft': '150179', 'babolat-viper-2026-technical': '150175', 'babolat-viper-2026-air': '150176',
  'babolat-viper-2026-counter': '150177', 'babolat-viper-2026-lebron': '150195', 'babolat-viper-soft-jl-3-1': '150196',
  'babolat-veron-2026-technical': '150183', 'babolat-veron-2026-air': '150180',
  'wilson-endure-pro': 'WR190311U2', 'wilson-endure': 'WR190411U2', 'wilson-endure-ls': 'WR190511U2',
  'wilson-blade-ls-green': 'WR203711U2', 'wilson-blade-ls-rosa': 'WR203721U2',
  'wilson-defy-white': 'WR214511U2', 'wilson-defy-ls-white': 'WR214611U2', 'wilson-defy-pro': 'WR173611U2',
  'wilson-defy': 'WR173711U2', 'wilson-defy-ls': 'WR173811U2',
  'wilson-defy-pro-v2': 'WRD00010012', 'wilson-defy-v2': 'WRD00011012', 'wilson-defy-ls-v2': 'WRD00012012',
  'wilson-bela-v3': 'WR186511U2', 'wilson-bela-v3-pro': 'WR186411U2', 'wilson-bela-v3-ls': 'WR186711U2'}

# EAN/GTIN vom Strichcode. Quelle: Shop-Sheet, Tab "Identifiers" (dieselben Codes gehen in den Google-Feed).
GTIN = {
  'siux-diablo-pro-royal-blue-2026': '8436625200389', 'siux-pegasus-pro-storm-grey-2026': '8436625200334',
  'siux-fenix-pro-2026-black-purple': '8436625200433', 'siux-trilogy-pro-2026-ash-green': '8436625200365',
  'siux-electra4-pro-grey-2026': '8436625200419',
  # Wilson (12-stellige UPC) und Babolat: am 25.11.2026 online nachgeschlagen, je zwei unabhängige Händler mit gleicher Herstellernummer
  # (zonadepadel.com, tiendapadelpoint.com).
  'babolat-viper-2026-technical-soft': '3324922283226', 'babolat-viper-2026-technical': '3324922283110', 'babolat-viper-2026-air': '3324922283127',
  'babolat-viper-2026-counter': '3324922283134', 'babolat-viper-2026-lebron': '3324922389027', 'babolat-viper-soft-jl-3-1': '3324922389034',
  'babolat-veron-2026-technical': '3324922283196', 'babolat-veron-2026-air': '3324922283165', 'wilson-endure-pro': '097512976282',
  'wilson-endure': '097512976275', 'wilson-endure-ls': '097512976268', 'wilson-defy-pro': '097512859851',
  'wilson-defy': '097512859844', 'wilson-defy-ls': '097512859837', 'wilson-bela-v3': '097512928854',
  'wilson-bela-v3-pro': '097512928861', 'wilson-bela-v3-ls': '097512928908',
  # vom Strichcode an der Halle abgelesen (Fotos Guti 25.11.2026), deckt sich mit tiendapadelpoint.com
  'wilson-blade-ls-green': '199073031810', 'wilson-blade-ls-rosa': '199073031803', 'wilson-defy-white': '199073044360', 'wilson-defy-ls-white': '199073044353'}

def day_txt(iso, lang):
    d = datetime.date.fromisoformat(iso)
    m = {'en': 'January February March April May June July August September October November December',
         'de': 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember',
         'fr': 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'}[lang].split()
    return (f'{d.day}. ' if lang == 'de' else f'{d.day} ') + m[d.month - 1]

def cards(shop):
    out = []
    for m in CARD_RE.finditer(shop):
        c = m.group(0)
        src = re.search(r"(?:onclick|data-onclick)=\"(openBuyModal\([^\"]+\))\"", c)
        if not src: continue
        call = src.group(1)
        model = re.search(r"racketModel:'([^']+)'", call).group(1)
        label = re.search(r"racketLabel:'([^']+)'", call).group(1)
        price = re.search(r'<span class="racket-price">(\d+)', c).group(1)
        img = re.search(r'<img class="racket-photo" src="([^"]+)"', c).group(1)
        btn = re.search(r'<button type="button" class="buy-btn"[^>]*>[^<]*</button>', c).group(0)
        av = re.search(r'data-available="([\d-]+)"', c)
        out.append(dict(model=model, label=label, price=price, img=img, btn=btn, sold='sold-out' in c.split('\n')[0],
                        coming='coming' in c.split('\n')[0], avail=av.group(1) if av else ''))
    return out

def build(lang):
    pre = '' if lang == 'en' else lang + '/'
    shop = open(pre + 'shop.html').read()
    t = T[lang]
    head_end = shop.index('</header>') + len('</header>')
    modal_start = shop.index('<div class="buy-modal-overlay"')
    top, bottom = shop[:head_end], shop[modal_start:]
    items = cards(shop)
    os.makedirs(pre + 'rackets', exist_ok=True)
    urls = []
    for it in items:
        slug, label, price = it['model'], it['label'].replace(' — ', ' '), it['price']
        brand = label.split(' ')[0]
        url = BASE + pre + 'rackets/' + slug + '.html'
        title = page_title(label, lang)                     # mit Suchwort (Padelschläger / raquette de padel), siehe ux_product_names.py
        meta = t['meta'].format(label=label, price=price)
        img_rel = it['img']                                   # relative to the shop page dir (base href)
        img_abs = BASE + ('' if lang == 'en' else '') + re.sub(r'^(\.\./)+', '', img_rel).split('?')[0]
        # HD-Bilder (Guti 28.10.2026): bis zu 3 Ansichten, 1000 px für die Seite, 2000 px für Google
        gal = [n for n in (1, 2, 3) if os.path.exists('images/rackets/' + slug + '-' + str(n) + '.jpg')]
        img_dir = re.sub(r'[^/]*$', '', img_rel.split('?')[0])
        gal_rel = [img_dir + slug + '-' + str(n) + '.jpg?v=5' for n in gal]
        hd_abs = [BASE + 'images/rackets/hd/' + slug + '-' + str(n) + '.jpg' for n in gal if os.path.exists('images/rackets/hd/' + slug + '-' + str(n) + '.jpg')]
        page_top = top
        page_top = re.sub(r'<title>.*?</title>', '<title>' + html.escape(title, quote=False) + '</title>', page_top, flags=re.S)
        page_top = re.sub(r'<meta name="description" content="[^"]*"', '<meta name="description" content="' + html.escape(meta) + '"', page_top)
        page_top = re.sub(r'<link rel="canonical" href="[^"]*"', '<link rel="canonical" href="' + url + '"', page_top)
        page_top = re.sub(r'<meta property="og:title" content="[^"]*"', '<meta property="og:title" content="' + html.escape(title) + '"', page_top)
        page_top = re.sub(r'<meta property="og:description" content="[^"]*"', '<meta property="og:description" content="' + html.escape(meta) + '"', page_top)
        page_top = re.sub(r'<meta property="og:url" content="[^"]*"', '<meta property="og:url" content="' + url + '"', page_top)
        page_top = re.sub(r'<meta property="og:image" content="[^"]*"', '<meta property="og:image" content="' + img_abs + '"', page_top)
        page_top = re.sub(r'<meta property="og:type" content="[^"]*"', '<meta property="og:type" content="product"', page_top)
        for l in ['en', 'fr', 'de', 'x-default']:
            lp = '' if l in ('en', 'x-default') else l + '/'
            page_top = re.sub(r'<link rel="alternate" hreflang="' + l + '" href="[^"]*"', '<link rel="alternate" hreflang="' + l + '" href="' + BASE + lp + 'rackets/' + slug + '.html"', page_top)
        # Stile für den Kopf der Shop-Seite braucht die Schläger-Seite nicht (Gegenleser 28.12. G4)
        page_top = re.sub(r'<!-- shop-hero -->\n<style>.*?</style>\n', '', page_top, flags=re.S)
        # base href so all relative links behave like on the shop page
        page_top = page_top.replace('<head>\n', '<head>\n<base href="../">\n', 1)
        page_top = page_top.replace("location.replace(n+'/'+p", "location.replace(n+'/rackets/'+p")
        # language switcher -> same racket in other languages
        page_top = re.sub(r'(<div class="lang-menu">)(.*?)(</div>)',
                          lambda m: m.group(1) + m.group(2).replace('href="#"', 'href="rackets/' + slug + '.html"').replace('shop.html', 'rackets/' + slug + '.html') + m.group(3),
                          page_top, flags=re.S)
        ld = {'@context': 'https://schema.org', '@type': 'Product', 'name': product_name(label, slug, lang), 'sku': slug,
              **({'mpn': MPN[slug]} if slug in MPN else {}),
              **({'gtin' + str(len(GTIN[slug])): GTIN[slug]} if slug in GTIN else {}),
              'brand': {'@type': 'Brand', 'name': brand}, 'image': hd_abs or img_abs, 'description': meta,
              'offers': {'@type': 'Offer', 'price': price, 'priceCurrency': 'CHF', 'url': url,
                         'availability': 'https://schema.org/' + ('OutOfStock' if it['sold'] else 'InStock'),
                         **({'availabilityStarts': it['avail']} if it['coming'] and it['avail'] else {}),
                         'itemCondition': 'https://schema.org/NewCondition',
                         # Guti 28.10.2026: Versand gratis (CH), Rückgabe 30 Tage, neu und originalverpackt
                         'hasMerchantReturnPolicy': {'@type': 'MerchantReturnPolicy', 'applicableCountry': 'CH',
                                                     'returnPolicyCategory': 'https://schema.org/MerchantReturnFiniteReturnWindow',
                                                     'merchantReturnDays': 30,
                                                     'returnMethod': ['https://schema.org/ReturnInStore', 'https://schema.org/ReturnByMail'],
                                                     'returnFees': 'https://schema.org/ReturnFeesCustomerResponsibility',
                                                     'itemCondition': 'https://schema.org/NewCondition'},
                         'shippingDetails': {'@type': 'OfferShippingDetails',
                                             'shippingRate': {'@type': 'MonetaryAmount', 'value': 0, 'currency': 'CHF'},
                                             'shippingDestination': {'@type': 'DefinedRegion', 'addressCountry': 'CH'},
                                             'deliveryTime': {'@type': 'ShippingDeliveryTime',
                                                              # Guti 26.11.2026: ganze Schweiz in 1–2 Werktagen (Bearbeitung 0–1 + Post 1 Tag), gleich wie der sichtbare Text
                                                              'handlingTime': {'@type': 'QuantitativeValue', 'minValue': 0, 'maxValue': 1, 'unitCode': 'DAY'},
                                                              'transitTime': {'@type': 'QuantitativeValue', 'minValue': 1, 'maxValue': 1, 'unitCode': 'DAY'}}},
                         'seller': {'@type': 'Organization', 'name': 'Rackets Academy'}}}
        page_top = page_top.replace('</head>', '<script type="application/ld+json" id="ld-product">' + json.dumps(ld, ensure_ascii=False) + '</script>\n</head>', 1)
        wa = 'https://wa.me/' + WA + '?text=' + urllib.parse.quote(t['wa'].format(label=label))
        same = [x for x in items if x['model'] != slug and x['model'].split('-')[0] == slug.split('-')[0] and not x['sold']]
        other = [x for x in items if x['model'] != slug and x not in same and not x['sold']]
        pick = (same + other)[:4]
        similar = ''.join('<a class="similar-card" href="rackets/' + x['model'] + '.html"><img src="' + x['img'] + '" alt="' + html.escape(x['label'].replace(' — ', ' ')) + '" loading="lazy"><span>' + html.escape(x['label'].replace(' — ', ' ')) + '</span><strong>' + x['price'] + ' CHF</strong></a>' for x in pick)
        facts = ''.join('<li>' + html.escape(f.format(brand=brand), quote=False) + '</li>' for f in t['facts'])
        body = f'''
<section class="product-page" data-product="{slug}">
  <div class="wrap">
    <a class="product-back" href="shop.html#rackets">{t['back']}</a>
    <div class="product-grid">
      <div class="racket-card product-card{' sold-out' if it['sold'] else ''}{' coming' if it['coming'] else ''}">
        <img class="racket-photo" id="product-main" src="{gal_rel[0] if gal_rel else img_rel}" alt="{html.escape(label)}">
        {('<div class="product-thumbs">' + ''.join('<button type="button" class="product-thumb' + (' active' if i == 0 else '') + '" onclick="var m=document.getElementById(\'product-main\');m.src=this.dataset.src;[].forEach.call(this.parentNode.children,function(b){b.classList.remove(\'active\')});this.classList.add(\'active\')" data-src="' + g + '"><img src="' + g + '" alt="' + html.escape(label) + ' ' + str(i + 1) + '" loading="lazy"></button>' for i, g in enumerate(gal_rel)) + '</div>') if len(gal_rel) > 1 else ''}
      </div>
      <div class="product-info">
        <p class="product-brand">{html.escape(brand)}</p>
        <h1>{html.escape(label)}</h1>
        <div class="racket-card product-buy{' sold-out' if it['sold'] else ''}{' coming' if it['coming'] else ''}">
          {('<span class="product-avail">' + t['avail'].format(day=day_txt(it['avail'], lang)) + '</span>') if it['coming'] and it['avail'] else ''}
          <span class="racket-price">{price} CHF</span>
          <span class="product-pickup">{t['pickup']}</span>
          {it['btn']}
        </div>
        <div class="product-test">
          <h2>{t['test_h']}</h2>
          <p>{t['test_p']}</p>
          <a class="btn product-test-btn" href="{wa}" target="_blank" rel="noopener">{t['test_btn']}</a>
        </div>
        <ul class="product-facts">{facts}</ul>
      </div>
    </div>
    <h2 class="similar-title">{t['similar']}</h2>
    <div class="similar-grid">{similar}</div>
  </div>
</section>

'''
        out_p = pre + 'rackets/' + slug + '.html'
        page = patch_3d(page_top + body + bottom, slug, lang)
        open(out_p, 'w').write(page)                  # erst schreiben: patch_text liest die eigene Seite (Preis, Name)
        page = patch_text(page, slug, lang)
        open(out_p, 'w').write(page)
        urls.append(url)
    return urls, items

if __name__ == '__main__':
    all_urls = []
    for lang in ['en', 'fr', 'de']:
        u, items = build(lang)
        all_urls += u
        print(lang, len(u), 'pages')
    # sitemap: keep existing, add product pages
    sm = open('sitemap.xml').read()
    d = datetime.date.today().isoformat()
    sm = re.sub(r'\s*<url><loc>[^<]*/rackets/[^<]*</loc>.*?</url>', '', sm)
    add = ''.join(f'\n  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>' for u in all_urls)
    sm = sm.replace('\n</urlset>', add + '\n</urlset>')
    open('sitemap.xml', 'w').write(sm)
