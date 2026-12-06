"""German-only landing page de/padel-visp.html (target: searches «padel visp», «padel brig»). Built like build_oberwallis.py."""
import re, json, urllib.parse
PT = 'https://playtomic.com/tenant/f89dfa07-4283-453e-8be3-316f9bd060d3'
WA = 'https://wa.me/41762914369?text=' + urllib.parse.quote('Hola Philip! Ich komme aus Visp/Brig und möchte in Salgesch Padel spielen.')
MAPS = 'https://www.google.com/maps/dir/?api=1&destination=Littenstrasse+30+3970+Salgesch'
URL = 'https://www.racketsacademy.ch/de/padel-visp.html'
TITLE = 'Padel Visp & Brig – 6 Plätze ab 17 CHF, 20 Min. | Rackets Academy'
DESC = 'Padel ab Visp in 20 Min.: 4 Indoor- + 2 Outdoor-Plätze in Salgesch, ab 17 CHF p. P., Kurse auf Deutsch, Leihschläger ab 3 CHF. Täglich 07–23:30.'
FAC = [('🎾', 'Padel', '4 Plätze indoor, 2 outdoor', 'Täglich 07:00–23:30'),
       ('🏓', 'Pickleball', '3 Plätze indoor, Schlägermiete 2 CHF', 'Täglich 07:00–23:30'),
       ('🎾', 'Tennis', '2 Plätze indoor', 'Täglich 07:00–23:30'),
       ('🧖', 'Spa', '2 Saunen, Hammam, Whirlpool', 'Mo–Fr 12:00–23:00 · Sa–So 09:00–23:00'),
       ('🍕', 'Bar', 'Pizzas, Empanadas, Snacks und mehr', 'Mo–Fr 08:00–22:00 · Sa–So 10:00–18:00')]
MORE = [('🏆', 'Racketero-Turniere', 'Jede Woche — spiel gegen neue Leute aus dem ganzen Wallis.', 'racketero.html'),
        ('🎓', 'Training auf Deutsch', 'Einzel- oder Gruppentrainings, mit deutschsprachigen Coaches in Salgesch.', 'training.html'),
        ('☀️', 'Feriencamps für Kinder', '6–14 Jahre, Januar, Februar, Ostern und Sommer — online buchen.', 'kids-camp.html'),
        ('🏔️', 'Padel im Oberwallis', 'Alles für Leuk, Raron, Gampel, Naters und Umgebung.', 'padel-oberwallis.html')]
FAQ = [('Wo kann man in Visp Padel spielen?', 'In Visp selbst gibt es zwei Padelfelder in der Sportarena. Das grösste Padelzentrum im Wallis liegt 20 Minuten entfernt: die Rackets Academy in Salgesch mit 4 Indoor- und 2 Outdoor-Plätzen, Kursen, Spa und Bar; Plätze täglich 07:00–23:30.'),
       ('Wie komme ich von Visp nach Salgesch?', 'Mit dem Auto über die A9 in rund 20 Minuten, ab Brig in rund 30 Minuten. Parkplätze direkt vor der Halle. Mit dem Zug bis Leuk oder Salgesch.'),
       ('Brauche ich einen eigenen Schläger?', 'Nein. Miete einen im Club für 3, 5 oder 10 CHF (Einsteiger / Fortgeschritten / Profi), bezahlbar mit Twint.'),
       ('Gibt es Training auf Deutsch?', 'Ja, in Salgesch trainieren dich auch deutschsprachige Coaches — einzeln oder in der Gruppe.'),
       ('Was kostet Padel in Salgesch?', 'Ein 90-Minuten-Spiel indoor kostet 17 CHF pro Person Mo–Fr vor 17 Uhr und 20 CHF pro Person ab 17 Uhr und am Wochenende. Vor 17 Uhr ist es also günstiger — ideal bei Schichtarbeit, Teilzeit oder freien Nachmittagen.')]

def body():
    fac = ''.join(f'<div class="ow-fac"><span class="co2-ic">{e}</span><div><h3>{h}</h3><p>{a}</p><p class="ow-time">{b}</p></div></div>' for e, h, a, b in FAC)
    more = ''.join(f'<a class="co2-b ow-more" href="{l}"><span class="co2-ic">{e}</span><h3>{h} →</h3><p>{p}</p></a>' for e, h, p, l in MORE)
    faq = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ)
    return f'''
<section class="spa-hero co-hero" style="background-image:url('../images/photos/outdoor-visp.jpg'); background-position:center 60%;">
  <div class="spa-hero-shade"></div>
  <div class="wrap spa-hero-inner">
    <p class="spa-kicker">Padel für Visp &amp; Brig · Salgesch</p>
    <h1>Padel für Visp und Brig — 20 Minuten nach Salgesch.</h1>
    <p class="lede">Das grösste Padelzentrum im Wallis: 6 Plätze, Kurse auf Deutsch, Spa und Bar — und die beste Padel-Community im Oberwallis.</p>
    <div class="spa-chips"><span class="spa-chip">🚗 20 Min. ab Visp</span><span class="spa-chip">🚗 30 Min. ab Brig</span><span class="spa-chip">Ab 17 CHF pro Person</span><span class="spa-chip">Leihschläger ab 3 CHF</span></div>
    <div class="hero-actions">
      <a class="btn btn-green spa-cta" href="{PT}" target="_blank" rel="noopener">Platz in Salgesch buchen</a>
      <a class="btn spa-cta-ghost" href="{WA}" target="_blank" rel="noopener">WhatsApp an Philip</a>
    </div>
  </div>
</section>

<section class="co2-sec">
  <div class="wrap">
    <h2 class="co2-h">Alles an einem Ort</h2>
    <div class="ow-facs">{fac}</div>
  </div>
</section>

<section class="co2-sec ow-day">
  <div class="wrap co2-price">
    <p class="spa-kicker" style="color:var(--blue);">Tagsüber spielen</p>
    <h2 class="co2-h">Vor 17 Uhr günstiger.</h2>
    <p>Schichtarbeit, Teilzeit oder freier Nachmittag? Mo–Fr vor 17 Uhr kostet ein 90-Minuten-Spiel indoor 17 CHF pro Person (sonst 20 CHF) — und die Plätze sind frei.</p>
    <a class="btn btn-green spa-cta" href="{PT}" target="_blank" rel="noopener">Freie Plätze ansehen</a>
  </div>
</section>

<section class="co2-sec">
  <div class="wrap">
    <h2 class="co2-h">Mehr als nur spielen</h2>
    <div class="co2-bens ow-mores">{more}</div>
  </div>
</section>

<section class="co2-sec co2-proof">
  <div class="wrap">
    <h2 class="co2-h">So kommst du hin</h2>
    <div class="spa-near"><div class="spa-near-item"><strong>Visp</strong><span>≈ 20 Min.</span></div><div class="spa-near-item"><strong>Brig</strong><span>≈ 30 Min.</span></div><div class="spa-near-item"><strong>Siders</strong><span>≈ 5 Min.</span></div><div class="spa-near-item"><strong>Sitten</strong><span>≈ 18 Min.</span></div></div>
    <p class="ow-addr">📍 Littenstrasse 30, 3970 Salgesch · <a href="{MAPS}" target="_blank" rel="noopener">Route planen →</a></p>
  </div>
</section>

<section class="section-tight">
  <div class="wrap">
    <h2>Gut zu wissen</h2>
    <div class="spa-faq">{faq}</div>
  </div>
</section>

<section class="spa-final" style="background-image:url('../images/photos/visp-player.webp'); background-position:center 30%;">
  <div class="spa-hero-shade"></div>
  <div class="wrap spa-final-inner">
    <h2>Dein erstes Spiel? Einen Schläger kannst du im Club mieten.</h2>
    <p>Buch auf Playtomic oder schreib Philip: +41 76 291 43 69</p>
    <div class="hero-actions" style="justify-content:center;">
      <a class="btn btn-green spa-cta" href="{PT}" target="_blank" rel="noopener">Platz buchen</a>
      <a class="btn spa-cta-ghost" href="{WA}" target="_blank" rel="noopener">WhatsApp an Philip</a>
    </div>
  </div>
</section>

'''

s = open('de/spa-and-sauna.html').read()
a = s.index('</header>'); a = s.index('\n', s.index('</div>', a)) + 1
b = s.index('<footer')
s = s[:a] + body() + s[b:]
s = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n', '', s)
s = re.sub(r'<link rel="canonical" href="[^"]*"', '<link rel="canonical" href="' + URL + '"', s)
s = re.sub(r'<meta property="og:url" content="[^"]*"', '<meta property="og:url" content="' + URL + '"', s)
s = s.replace('<div class="lang-menu"><a href="../spa-and-sauna.html">English</a><a href="#">Deutsch</a><a href="../fr/spa-and-sauna.html">Français</a></div>',
              '<div class="lang-menu"><a href="../index.html">English</a><a href="#">Deutsch</a><a href="../fr/index.html">Français</a></div>')
s = s.replace("location.replace(n+'/'+p", "location.replace(n+'/'+'index.html'")
s = re.sub(r'<script type="application/ld\+json" id="ld-spa">.*?</script>\n', '', s, flags=re.S)
s = re.sub(r'<title>.*?</title>', '<title>' + TITLE + '</title>', s, count=1, flags=re.S)
for k in ['name="description"', 'property="og:description"']:
    s = re.sub(r'<meta ' + k + ' content="[^"]*"', '<meta ' + k + ' content="' + DESC + '"', s)
s = re.sub(r'<meta property="og:title" content="[^"]*"', '<meta property="og:title" content="' + TITLE + '"', s)
s = re.sub(r'<meta property="og:image" content="[^"]*"', '<meta property="og:image" content="https://www.racketsacademy.ch/images/photos/outdoor-visp.jpg"', s)
ld = {'@context': 'https://schema.org', '@graph': [
  {'@type': 'SportsActivityLocation', 'name': 'Rackets Academy Salgesch', 'url': URL, 'telephone': '+41772780115',
   'image': 'https://www.racketsacademy.ch/images/photos/outdoor-visp.jpg',
   'address': {'@type': 'PostalAddress', 'streetAddress': 'Littenstrasse 30', 'postalCode': '3970', 'addressLocality': 'Salgesch', 'addressRegion': 'VS', 'addressCountry': 'CH'},
   'openingHoursSpecification': [{'@type': 'OpeningHoursSpecification', 'dayOfWeek': ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'], 'opens': '07:00', 'closes': '23:30'}],
   'areaServed': ['Oberwallis', 'Salgesch', 'Leuk', 'Susten', 'Turtmann', 'Gampel-Bratsch', 'Steg-Hohtenn', 'Raron', 'Visp', 'Brig-Glis', 'Naters', 'Leukerbad', 'Siders']},
  {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}]}
s = s.replace('</head>', '<script type="application/ld+json" id="ld-visp">' + json.dumps(ld, ensure_ascii=False) + '</script>\n</head>', 1)
s = s.replace('class="active"', '')
s = s.replace('<html lang="de"', '<html lang="de-CH"') if False else s
open('de/padel-visp.html', 'w').write(s)
print('ok', len(TITLE), len(DESC))
