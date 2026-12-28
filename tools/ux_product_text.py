"""Beschreibungstext auf Schläger-Seiten (Guti 2.12.2026): «Für wen», «So spielt er sich», Vergleich in der Modellreihe, häufige Fragen (auch als FAQ-Daten für Google).
Lieferbare Modelle von Wilson, Siux und Babolat (Guti 2.12.: Siux zuerst, dann Wilson, dann Babolat), dazu angekündigte Siux 2027 mit Liefertermin; EN/FR/DE.
Ausverkaufte Modelle bekommen keinen Text (erscheinen aber in den Vergleichstabellen). Nichts ist erfunden: Form, Gewicht, Fläche, Kern, Härte, Niveau, Balance aus tools/racket_specs.json,
Preis und Lager live aus der Shop-App (Rückfall: Preis auf der Seite). Die Sätze zum Spielgefühl sind allgemein aus Form, Härte und Balance abgeleitet.
Aufruf:  python3 tools/ux_product_text.py     (mehrfach ausführbar; nach Preis- oder Lageränderung neu laufen lassen, die Preise in der Vergleichstabelle sind fest)
Stile stehen nur in diesen Seiten, styles.css bleibt unberührt."""
import re, os, json, html, urllib.request

FAMILIES = [('Endure', ['wilson-endure-pro', 'wilson-endure', 'wilson-endure-ls']),
            ('Defy', ['wilson-defy-pro-v2', 'wilson-defy-v2', 'wilson-defy-pro', 'wilson-defy', 'wilson-defy-white', 'wilson-defy-ls-v2', 'wilson-defy-ls', 'wilson-defy-ls-white']),   # V2 seit 3.12.2026
            ('Blade LS', ['wilson-blade-ls-green', 'wilson-blade-ls-rosa']),
            ('Bela v3', ['wilson-bela-v3-pro', 'wilson-bela-v3', 'wilson-bela-v3-ls']),
            # Siux: eine Tabelle über die ganze Marke (wenige Modelle je Linie, Kollektion 2027 kommt dazu)
            ('Siux', ['siux-fenix-pro-2026-black-purple', 'siux-fenix-pro-black-2027', 'siux-electra4-pro-grey-2026', 'siux-electra-elite-2027',
                      'siux-trilogy-pro-2026-ash-green', 'siux-pegasus-pro-storm-grey-2026', 'siux-pegasus-pro-black-2027', 'siux-diablo-pro-royal-blue-2026',
                      'siux-obsidian-elite-2027', 'siux-valkiria-elite-2027']),
            ('Viper', ['babolat-viper-2026-technical', 'babolat-viper-2026-technical-soft', 'babolat-viper-2026-air', 'babolat-viper-2026-counter',
                       'babolat-viper-2026-lebron', 'babolat-viper-soft-jl-3-1']),
            ('Veron', ['babolat-veron-2026-technical', 'babolat-veron-2026-air'])]
BRANDS = ('Wilson', 'Siux', 'Babolat')
MONTHS = {'de': 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember'.split(),
          'fr': 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split(),
          'en': 'January February March April May June July August September October November December'.split()}
# Kern-Bezeichnungen in racket_specs.json teils deutsch: für FR/EN übersetzen
CORE_TR = {'fr': [('mittlere Dichte', 'densité moyenne'), ('mittel-hart', 'mi-dure')],
           'en': [('mittlere Dichte', 'medium density'), ('mittel-hart', 'medium-hard')], 'de': []}
LEVEL_RANK = {'Amateur': 0, 'Fortgeschritten': 1, 'Profi': 2}
HARD_RANK = {'Weich': 0, 'Mittel': 1, 'Hart': 2}

T = {
 'de': dict(
   aud={'Amateur': 'Einsteiger und Gelegenheitsspieler', 'Fortgeschritten': 'alle, die regelmässig spielen', 'Profi': 'Turnier- und sehr geübte Spieler'},
   role={'Rund': 'ein Kontrollschläger', 'Träne': 'ein Allrounder', 'Diamant': 'ein Power-Schläger'},
   shape={'Rund': 'Runde Form', 'Träne': 'Tropfenform', 'Diamant': 'Diamantform'},
   hardadj={'Hart': 'harte', 'Mittel': 'mittelharte', 'Weich': 'weiche'},
   hardval={'Hart': 'hart', 'Mittel': 'mittel', 'Weich': 'weich'},
   promise={'Rund': 'gebaut für genaues Platzieren und sichere Abwehr.', 'Träne': 'sicher von hinten, mit Druck am Netz.', 'Diamant': 'gebaut für Smash und Volley.'},
   intro='Der {s} ist {role} von {brand} für {aud}. {shape}, {hardadj} Schlagfläche aus {face}: {promise}',
   h_who='Für wen ist der {n}?', h_play='So spielt er sich', h_fam='Welcher {fam} passt zu dir?', h_faq='Häufige Fragen',
   p2={'Profi': 'Wenn du erst seit Kurzem spielst, ist er vermutlich zu direkt. Dann schau dir den {alt} an oder mach unsere {guide}.',
       'Profi0': 'Wenn du erst seit Kurzem spielst, ist er vermutlich zu direkt. Dann mach unsere {guide}.',
       'Fortgeschritten': 'Unsicher, ob er zu dir passt? Teste ihn für 10 CHF in der Halle oder mach unsere {guide}.',
       'Amateur': 'Ein guter erster eigener Schläger, leicht zu führen. Unsicher? Teste ihn für 10 CHF in der Halle oder mach unsere {guide}.'},
   guide='Kaufberatung',
   b_shape={'Rund': '<strong>Runde Form:</strong> der Treffpunkt liegt in der Mitte und ist gross. Das gibt Sicherheit in der Abwehr und am Netz.',
            'Träne': '<strong>Tropfenform:</strong> der Treffpunkt liegt etwas höher als bei runden Schlägern. Ein Mittelweg: Kontrolle von hinten, mehr Druck bei Volley und Smash.',
            'Diamant': '<strong>Diamantform:</strong> der Treffpunkt liegt oben im Kopf. Das bringt am meisten Druck bei Smash und Volley, verzeiht aber weniger, wenn du den Ball nicht sauber triffst.'},
   b_hard={'Hart': '<strong>Harte Schlagfläche ({face}):</strong> präzise und direkt bei schnellen Bällen. Bei langsamen Bällen musst du selbst mehr Schwung mitbringen als mit einem weichen Schläger.',
           'Mittel': '<strong>Mittelharte Schlagfläche ({face}):</strong> der Ball kommt gut vom Schläger und bleibt trotzdem kontrollierbar. Passt zu den meisten Spielweisen.',
           'Weich': '<strong>Weiche Schlagfläche ({face}):</strong> der Ball springt auch bei langsamen Schlägen leicht ab. Bei sehr harten Schlägen ist sie weniger präzis als eine harte Fläche.'},
   b_bal={'Mittel': '<strong>Balance in der Mitte:</strong> wendig am Netz, mit genug Gewicht im Kopf für den Smash.',
          'Grifflastig': '<strong>Gewicht eher im Griff:</strong> leicht zu führen und schnell am Netz.',
          'Kopflastig': '<strong>Gewicht eher im Kopf:</strong> mehr Wucht im Smash, dafür etwas träger am Netz.'},
   b_core='<strong>Kern {core}, {weight} g.</strong>',
   same='Den {fam} gibt es in mehreren Farben, technisch sind sie gleich. Auch erhältlich:',
   th=['Modell', 'Für wen', 'Härte', 'Gewicht', 'Preis'], sold='zurzeit ausverkauft',
   faq=[('Kann ich den {s} vor dem Kauf testen?', 'Ja. Du mietest ihn für 10 CHF in Salgesch oder Sion und spielst ein echtes Match damit. Kaufst du ihn danach, rechnen wir dir die 10 CHF an.'),
        ('Wie schnell ist er bei mir?', 'Wir verschicken ihn innert 1–2 Werktagen aus der Schweiz, per Post, gratis. Oder du holst ihn ab dem nächsten Tag in Salgesch oder Sion ab.'),
        ('Kann ich ihn zurückgeben?', 'Ja, innert 30 Tagen, wenn er neu und originalverpackt ist.')],
   q_beg='Ist der {s} für Einsteiger geeignet?',
   a_beg={'pro': 'Eher nicht. Die harte Schlagfläche belohnt saubere Technik. Für den Einstieg passt ein weicherer, leichterer Schläger besser{alt}.',
          'easy': 'Ja. Er ist leicht zu spielen und passt gut als erster eigener Schläger.',
          'mid': 'Wenn du regelmässig spielst, ja. Für die allerersten Stunden ist ein weicherer Schläger einfacher. Am besten testest du ihn zuerst.',
          'softmid': 'Die weiche Schlagfläche verzeiht viel und macht ihn leicht zu spielen. Gebaut ist er für alle, die regelmässig spielen. Am besten testest du ihn zuerst.'},
   alt_eg=', zum Beispiel der {alt}', face=lambda f: f),
 'fr': dict(
   aud={'Amateur': 'les débutants et les joueurs occasionnels', 'Fortgeschritten': 'celles et ceux qui jouent régulièrement', 'Profi': 'les joueurs de tournoi et très confirmés'},
   role={'Rund': 'une raquette de contrôle', 'Träne': 'une raquette polyvalente', 'Diamant': 'une raquette de puissance'},
   shape={'Rund': 'Forme ronde', 'Träne': "Forme goutte d'eau", 'Diamant': 'Forme diamant'},
   hardadj={'Hart': 'dure', 'Mittel': 'de dureté moyenne', 'Weich': 'souple'},
   hardval={'Hart': 'dure', 'Mittel': 'moyenne', 'Weich': 'souple'},
   promise={'Rund': 'faite pour placer la balle avec précision et défendre en sécurité.', 'Träne': 'sûre du fond, avec de la puissance au filet.', 'Diamant': 'faite pour le smash et la volée.'},
   intro='{La}{s} est {role} de {brand} pour {aud}. {shape}, surface {hardadj} en {face} : {promise}',
   h_who='Pour qui est la {n} ?', h_play='Comment elle se joue', h_fam='Quelle {fam} te convient ?', h_faq='Questions fréquentes',
   p2={'Profi': "Si tu joues depuis peu, elle est probablement trop directe. Regarde plutôt {la_alt}{alt} ou suis notre {guide}.",
       'Profi0': "Si tu joues depuis peu, elle est probablement trop directe. Suis plutôt notre {guide}.",
       'Fortgeschritten': "Tu hésites ? Teste-la pour 10 CHF au club ou suis notre {guide}.",
       'Amateur': "Une bonne première raquette, facile à manier. Tu hésites ? Teste-la pour 10 CHF au club ou suis notre {guide}."},
   guide='guide pour choisir ta raquette',
   b_shape={'Rund': "<strong>Forme ronde :</strong> la zone de frappe est au centre et large. Ça donne de la sécurité en défense et au filet.",
            'Träne': "<strong>Forme goutte d'eau :</strong> la zone de frappe est un peu plus haute que sur une raquette ronde. Un compromis : du contrôle du fond, plus de puissance à la volée et au smash.",
            'Diamant': "<strong>Forme diamant :</strong> la zone de frappe est en haut du tamis. C'est là qu'il y a le plus de puissance au smash et à la volée, mais elle pardonne moins quand tu ne centres pas la balle."},
   b_hard={'Hart': "<strong>Surface dure ({face}) :</strong> précise et directe sur les balles rapides. Sur les balles lentes, c'est à toi de mettre plus d'élan qu'avec une raquette souple.",
           'Mittel': "<strong>Surface de dureté moyenne ({face}) :</strong> la balle sort bien et reste facile à contrôler. Convient à la plupart des styles de jeu.",
           'Weich': "<strong>Surface souple ({face}) :</strong> la balle part facilement, même sur les coups lents. Sur les frappes très fortes, elle est moins précise qu'une surface dure."},
   b_bal={'Mittel': '<strong>Équilibre au centre :</strong> maniable au filet, avec assez de poids en tête pour le smash.',
          'Grifflastig': '<strong>Poids plutôt vers le manche :</strong> facile à manier et rapide au filet.',
          'Kopflastig': '<strong>Poids plutôt en tête :</strong> plus de force au smash, un peu moins vive au filet.'},
   b_core='<strong>Noyau {core}, {weight} g.</strong>',
   same='La {fam} existe en plusieurs couleurs, techniquement identiques. Aussi disponible :',
   th=['Modèle', 'Pour qui', 'Dureté', 'Poids', 'Prix'], sold='épuisée pour le moment',
   faq=[("Est-ce que je peux tester {la}{s} avant d'acheter ?", "Oui. Tu la loues pour 10 CHF à Salgesch ou à Sion et tu joues un vrai match avec. Si tu l'achètes ensuite, on déduit les 10 CHF du prix."),
        ('En combien de temps je la reçois ?', 'On l\'envoie dans les 1–2 jours ouvrables depuis la Suisse, par la Poste, gratuitement. Ou tu la retires dès le lendemain à Salgesch ou à Sion.'),
        ('Est-ce que je peux la retourner ?', "Oui, sous 30 jours, si elle est neuve et dans son emballage d'origine.")],
   q_beg='Est-ce que {la}{s} convient aux débutants ?',
   a_beg={'pro': 'Plutôt non. La surface dure récompense une technique propre. Pour débuter, une raquette plus souple et plus légère convient mieux{alt}.',
          'easy': 'Oui. Elle est facile à jouer et convient bien comme première raquette.',
          'mid': "Si tu joues régulièrement, oui. Pour les toutes premières heures, une raquette plus souple est plus facile. Le mieux est de la tester d'abord.",
          'softmid': "La surface souple pardonne beaucoup et la rend facile à jouer. Elle est faite pour celles et ceux qui jouent régulièrement. Le mieux est de la tester d'abord."},
   alt_eg=', par exemple {la_alt}{alt}', face=lambda f: re.sub(r'Carbon (?=\d|UD)', 'carbone ', f.replace('Carbon/Fiberglas', 'carbone/fibre de verre')).replace('Fiberglas', 'fibre de verre')),
 'en': dict(
   aud={'Amateur': 'beginners and occasional players', 'Fortgeschritten': 'regular players', 'Profi': 'tournament and very experienced players'},
   role={'Rund': 'a control racket', 'Träne': 'an all-round racket', 'Diamant': 'a power racket'},
   shape={'Rund': 'Round shape', 'Träne': 'Teardrop shape', 'Diamant': 'Diamond shape'},
   hardadj={'Hart': 'hard', 'Mittel': 'medium', 'Weich': 'soft'},
   hardval={'Hart': 'hard', 'Mittel': 'medium', 'Weich': 'soft'},
   promise={'Rund': 'built for precise placement and safe defence.', 'Träne': 'safe from the back, with punch at the net.', 'Diamant': 'built for smashes and volleys.'},
   intro='The {s} is {role} from {brand} for {aud}. {shape}, {hardadj} {face} face: {promise}',
   h_who='Who is the {n} for?', h_play='How it plays', h_fam='Which {fam} suits you?', h_faq='Common questions',
   p2={'Profi': 'If you have only been playing for a short while, it is probably too direct. Have a look at the {alt} or try our {guide}.',
       'Profi0': 'If you have only been playing for a short while, it is probably too direct. Try our {guide} instead.',
       'Fortgeschritten': 'Not sure it suits you? Test it for 10 CHF at the club or try our {guide}.',
       'Amateur': 'A good first racket of your own, easy to handle. Not sure? Test it for 10 CHF at the club or try our {guide}.'},
   guide='racket guide',
   b_shape={'Rund': '<strong>Round shape:</strong> the sweet spot sits in the middle and is large. That gives you safety in defence and at the net.',
            'Träne': '<strong>Teardrop shape:</strong> the sweet spot sits a little higher than on a round racket. A middle way: control from the back, more punch on volleys and smashes.',
            'Diamant': '<strong>Diamond shape:</strong> the sweet spot sits high in the head. That gives the most punch on smashes and volleys, but it forgives less when you miss the centre.'},
   b_hard={'Hart': '<strong>Hard face ({face}):</strong> precise and direct on fast balls. On slow balls you need to bring more swing yourself than with a soft racket.',
           'Mittel': '<strong>Medium face ({face}):</strong> the ball comes off well and stays easy to control. Suits most playing styles.',
           'Weich': '<strong>Soft face ({face}):</strong> the ball comes off easily, even on slow shots. On very hard hits it is less precise than a hard face.'},
   b_bal={'Mittel': '<strong>Even balance:</strong> quick at the net, with enough weight in the head for the smash.',
          'Grifflastig': '<strong>Weight towards the handle:</strong> easy to handle and quick at the net.',
          'Kopflastig': '<strong>Weight towards the head:</strong> more force in the smash, a little slower at the net.'},
   b_core='<strong>{core} core, {weight} g.</strong>',
   same='The {fam} comes in several colours, technically identical. Also available:',
   th=['Model', 'Who for', 'Hard\u00adness', 'Weight', 'Price'], sold='sold out for now',
   faq=[('Can I test the {s} before I buy?', 'Yes. Rent it for 10 CHF in Salgesch or Sion and play a real match with it. If you buy it afterwards, we credit the 10 CHF to the price.'),
        ('How fast will I get it?', 'We ship it within 1–2 working days from Switzerland by post, free of charge. Or pick it up in Salgesch or Sion from the next day.'),
        ('Can I return it?', 'Yes, within 30 days if it is new and in its original packaging.')],
   q_beg='Is the {s} suitable for beginners?',
   a_beg={'pro': 'Rather not. The hard face rewards clean technique. To start, a softer, lighter racket suits better{alt}.',
          'easy': 'Yes. It is easy to play and works well as a first racket of your own.',
          'mid': 'If you play regularly, yes. For your very first hours a softer racket is easier. Best to test it first.',
          'softmid': 'The soft face is forgiving and makes it easy to play. It is built for regular players. Best to test it first.'},
   alt_eg=', for example the {alt}', face=lambda f: f.replace('Fiberglas', 'fibreglass')),
}

# Angekündigte Modelle (Klasse «coming» und data-available auf der Seite)
T['de'].update(coming='{p} CHF, ab {d}', day=lambda d, m: f'{d}. {m}',
               q_when='Ab wann gibt es den {s}?', a_when='Er ist ab {d} in der Halle. Danach verschicken wir ihn aus der Schweiz, per Post, gratis, in 1–2 Werktagen, oder du holst ihn in Salgesch oder Sion ab.',
               test_at='für 10 CHF in der Halle', test_at_from='ab {d} für 10 CHF in der Halle', test_yes='Ja, ab {d}.')
T['fr'].update(coming='{p} CHF, dès le {d}', day=lambda d, m: f'{d} {m}',
               q_when='À partir de quand {la}{s} est-elle disponible ?', a_when='Elle est au club dès le {d}. Ensuite, on l\'envoie depuis la Suisse, par la Poste, gratuitement, en 1–2 jours ouvrables, ou tu la retires à Salgesch ou à Sion.',
               test_at='pour 10 CHF au club', test_at_from='dès le {d} pour 10 CHF au club', test_yes='Oui, dès le {d}.')
T['en'].update(coming='{p} CHF, from {d}', day=lambda d, m: f'{d} {m}',
               q_when='When is the {s} available?', a_when='It is at the club from {d}. After that we ship it from Switzerland by post, free of charge, in 1–2 working days, or pick it up in Salgesch or Sion.',
               test_at='for 10 CHF at the club', test_at_from='from {d} for 10 CHF at the club', test_yes='Yes, from {d}.')

# Ausnahme je Modell (Guti 28.12.2026): Defy LS V2 ist kopflastig, aber mit 355 g der leichteste der drei V2 und von Wilson als wendig beschrieben, also nicht «träger am Netz».
# Ändern sich die Gewichte der V2 in racket_specs.json, diesen Satz mitprüfen.
BAL_EXTRA = {'wilson-defy-ls-v2': {
    'de': '<strong>Gewicht eher im Kopf:</strong> mehr Wucht im Smash. Mit 355 g ist er der leichteste der drei neuen Defy.',
    'fr': "<strong>Poids plutôt en tête :</strong> plus de force au smash. Avec 355 g, c'est la plus légère des trois nouvelles Defy.",
    'en': '<strong>Weight towards the head:</strong> more force in the smash. At 355 g it is the lightest of the three new Defy rackets.'}}

CSS = """<style id="ptext-css">
.ptext{max-width:820px; margin:44px 0 8px; color:#0b1a2b;}
.ptext h2{font-size:1.45rem; color:var(--blue-dark); margin:34px 0 10px;}
.ptext p, .ptext li{font-size:1.02rem; line-height:1.6;}
.ptext ul{padding-left:20px; margin:8px 0;}
.ptext li{margin:6px 0;}
.ptext p a{color:var(--blue); font-weight:700; text-decoration:underline;}
.ptext-scroll{overflow-x:auto;}
.ptext-table{width:100%; border-collapse:collapse; margin:12px 0 4px; font-size:.98rem; background:#fff; border-radius:14px; overflow:hidden;}
.ptext-table th, .ptext-table td{padding:11px 12px; text-align:left; border-bottom:1px solid #e1ecf7; vertical-align:top;}
.ptext-table thead th{background:#eef4fa; color:var(--blue-dark);}
.ptext-table tr.is-this td{background:#f3f9ff; font-weight:700;}
.ptext-table a{color:var(--blue); font-weight:700;}
.ptext details{background:#fff; border:2px solid #e1ecf7; border-radius:14px; padding:4px 16px; margin:10px 0;}
.ptext summary{cursor:pointer; font-weight:700; padding:12px 0; min-height:44px; box-sizing:border-box;}
.ptext details p{margin:0 0 14px;}
@media (max-width:560px){ .ptext-table{font-size:.86rem;} .ptext-table th, .ptext-table td{padding:9px 6px; hyphens:auto; overflow-wrap:break-word;} .ptext-table th:nth-child(4), .ptext-table td:nth-child(4){display:none;} }
@media (max-width:400px){ .ptext-table{font-size:.8rem;} .ptext-table th, .ptext-table td{padding:8px 4px;} }
</style>
"""

_specs = _stock = None
def specs():
    global _specs
    if _specs is None:
        rows = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'racket_specs.json')))
        _specs = {r[0]: dict(zip(['id', 'name', 'shape', 'weight', 'face', 'core', 'hard', 'level', 'bal'], r)) for r in rows[1:]}
    return _specs

def stock():
    """Live-Preis und Bestand aus der Shop-App; {} wenn nicht erreichbar."""
    global _stock
    if _stock is None:
        _stock = {}
        try:
            m = re.search(r'action="(https://script\.google\.com/[^"]+)"', open('shop.html').read())
            j = json.loads(urllib.request.urlopen(m.group(1) + '?action=stock', timeout=40).read().decode('utf-8'))
            if j.get('ok'): _stock = j['rackets']
        except Exception as e:
            print('Lager nicht erreichbar, nehme die Angaben der Seiten:', e)
    return _stock

def page_info(slug, lang):
    p = ('' if lang == 'en' else lang + '/') + 'rackets/' + slug + '.html'
    if not os.path.exists(p): return None
    s = open(p).read()
    if '<h1>' not in s: return None                  # Weiterleitungsseite (z. B. wilson-bela-pro.html)
    name = html.unescape(re.search(r'<h1>(.*?)</h1>', s).group(1))
    price = re.search(r'product-buy[^>]*>.*?<span class="racket-price">(\d+)', s, re.S).group(1)
    sold = bool(re.search(r'class="racket-card product-buy[^"]*(sold-out|coming)', s))
    live = stock().get(slug)
    if live: price, sold = str(live.get('price') or price), not (live.get('qty') or 0) > 0
    # angekündigt: Seite trägt «coming» und einen Termin in der Zukunft -> nicht ausverkauft, sondern «ab Datum»
    coming = None
    av = re.search(r'data-available="(\d{4})-(\d\d)-(\d\d)"', s)
    if re.search(r'class="racket-card product-buy[^"]*coming', s) and av and sold:
        import datetime
        dt = datetime.date(int(av.group(1)), int(av.group(2)), int(av.group(3)))
        if dt > datetime.date.today():
            coming = T[lang]['day'](dt.day, MONTHS[lang][dt.month - 1]); sold = False
    brand = name.split(' ')[0] if name.split(' ')[0] in BRANDS else ''
    return dict(slug=slug, name=name, short=re.sub(r'^(%s) ' % '|'.join(BRANDS), '', name), price=price, sold=sold, coming=coming, brand=brand)

def tr_core(c, lang):
    for a, b in CORE_TR[lang]: c = c.replace(a, b)
    return c

def strip(s):
    s = re.sub(r'<style id="ptext-css">.*?</style>\n', '', s, flags=re.S)
    s = re.sub(r'<script type="application/ld\+json" id="ld-faq">.*?</script>\n', '', s, flags=re.S)
    return re.sub(r'    <!-- ux:product-text -->.*?<!-- /ux:product-text -->\n', '', s, flags=re.S)

def patch(s, slug, lang):
    s = strip(s)
    sp = specs().get(slug); fam = next((f for f in FAMILIES if slug in f[1]), None)
    me = page_info(slug, lang)
    if not sp or not fam or not me or me['sold'] or '    <h2 class="similar-title">' not in s: return s
    t = T[lang]; e = lambda x: html.escape(x, quote=False)
    art = lambda name, cap=False: (("L'" if cap else "l'") if name[:1].lower() in 'aeiouhéè' else ('La ' if cap else 'la ')) if lang == 'fr' else ''
    link = lambda m: f'<a href="rackets/{m["slug"]}.html">{e(m["short"])}</a>'
    members = [dict(page_info(x, lang), **specs()[x]) for x in fam[1] if x in specs() and page_info(x, lang)]
    others = [m for m in members if m['slug'] != slug]
    face = t['face'](sp['face']).replace(' (', ', ').replace(')', '')
    # Alternative für Einsteiger: lieferbar, tieferes Niveau oder weicher, dann das leichteste
    easier = sorted([m for m in others if not m['sold'] and not m['coming'] and LEVEL_RANK[m['level']] < LEVEL_RANK[sp['level']]
                     and HARD_RANK[m['hard']] < HARD_RANK[sp['hard']]],   # Text sagt «weicher»: muss stimmen (Gegenleser 2.12.)
                    key=lambda m: (LEVEL_RANK[m['level']], m['weight']))
    alt = easier[0] if easier else None
    guide = f'<a href="padel-racket-guide.html">{t["guide"]}</a>'
    intro = t['intro'].format(La=art(me['short'], True), s=e(me['short']), brand=me['brand'], role=t['role'][sp['shape']], aud=t['aud'][sp['level']], shape=t['shape'][sp['shape']],
                              hardadj=t['hardadj'][sp['hard']], face=e(face), promise=t['promise'][sp['shape']])
    key = sp['level'] if sp['level'] != 'Profi' or alt else 'Profi0'
    p2 = t['p2'][key].format(alt=link(alt) if alt else '', la_alt=art(alt['short']) if alt else '', guide=guide)
    if me['coming']:   # Test erst ab Liefertermin
        p2 = p2.replace(t['test_at'], t['test_at_from'].format(d=me['coming']))
    bullets = [t['b_shape'][sp['shape']], t['b_hard'][sp['hard']].format(face=e(face)), BAL_EXTRA.get(slug, {}).get(lang) or t['b_bal'][sp['bal']],
               t['b_core'].format(core=e(tr_core(sp['core'], lang)), weight=sp['weight'])]
    out = [f'<h2>{t["h_who"].format(n=e(me["name"]))}</h2>', f'<p>{intro}</p>', f'<p>{p2}</p>',
           f'<h2>{t["h_play"]}</h2>', '<ul>' + ''.join(f'<li>{b}</li>' for b in bullets) + '</ul>']
    if others:
        out.append(f'<h2>{t["h_fam"].format(fam=fam[0])}</h2>')
        if len({(m['shape'], m['hard'], m['weight'], m['level']) for m in members}) == 1:
            out.append(f'<p>{t["same"].format(fam=fam[0])} ' + ', '.join(link(m) for m in others) + '.</p>')
        else:
            rows = ''
            for m in members:
                cap = t['aud'][m['level']]; cap = cap[0].upper() + cap[1:]
                nm = e(m['short']) if m['slug'] == slug else link(m)
                pr = t['sold'] if m['sold'] else t['coming'].format(p=m['price'], d=m['coming']) if m['coming'] else m['price'] + ' CHF'
                rows += (f'<tr class="is-this">' if m['slug'] == slug else '<tr>') + f'<td>{nm}</td><td>{cap}</td><td>{t["hardval"][m["hard"]]}</td><td>{m["weight"]} g</td><td>{pr}</td></tr>'
            out.append('<div class="ptext-scroll"><table class="ptext-table"><thead><tr>' + ''.join(f'<th>{h}</th>' for h in t['th']) + f'</tr></thead><tbody>{rows}</tbody></table></div>')
    kind = 'pro' if sp['level'] == 'Profi' else 'easy' if sp['level'] == 'Amateur' else 'softmid' if sp['hard'] == 'Weich' else 'mid'
    faq = [(q.format(s=me['short'], la=art(me['short'])), a) for q, a in t['faq']]
    if me['coming']:   # Test erst ab Termin; Lieferfrage durch «Ab wann?» ersetzen
        faq[0] = (faq[0][0], re.sub(r'^(Ja|Oui|Yes)\.', t['test_yes'].format(d=me['coming']), faq[0][1]))
        faq[1] = (t['q_when'].format(s=me['short'], la=art(me['short'])), t['a_when'].format(d=me['coming']))
    faq.append((t['q_beg'].format(s=me['short'], la=art(me['short'])), t['a_beg'][kind].format(alt=t['alt_eg'].format(alt=alt['short'], la_alt=art(alt['short'])) if alt else '')))
    out.append(f'<h2>{t["h_faq"]}</h2>')
    out += [f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq]
    block = '    <!-- ux:product-text -->\n    <div class="ptext">\n      ' + '\n      '.join(out) + '\n    </div>\n    <!-- /ux:product-text -->\n'
    ld = {'@context': 'https://schema.org', '@type': 'FAQPage',
          'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}
    s = s.replace('    <h2 class="similar-title">', block + '    <h2 class="similar-title">', 1)
    head = CSS + '<script type="application/ld+json" id="ld-faq">' + json.dumps(ld, ensure_ascii=False) + '</script>\n'
    at = '<style id="r3d-css">' if '<style id="r3d-css">' in s else '</head>'   # feste Reihenfolge, damit ux_racket_3d.py und dieses Skript sich nicht gegenseitig umstellen
    return s.replace(at, head + at, 1)

if __name__ == '__main__':
    n = 0
    for _, slugs in FAMILIES:
        for slug in slugs:
            for lang in ['en', 'fr', 'de']:
                p = ('' if lang == 'en' else lang + '/') + 'rackets/' + slug + '.html'
                if not os.path.exists(p): continue
                old = open(p).read(); new = patch(old, slug, lang)
                if new != old: open(p, 'w').write(new); n += 1
                print(('mit Text  ' if 'ux:product-text' in new else 'ohne Text ') + p)
    print(n, 'Seiten geändert')
