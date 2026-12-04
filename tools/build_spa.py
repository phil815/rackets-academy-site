"""Rebuilds the main content of spa-and-sauna.html (EN/FR/DE)."""
import re, urllib.parse, html
PT = 'https://playtomic.com/clubs/rackets-academy-salgesch'
WA = 'https://wa.me/41772780115?text='
T = {
'en': dict(
  title='Sauna & Spa near Sierre and Sion, Valais · Salgesch',
  desc='Spa between Sierre and Sion: sauna, hammam & jacuzzi in Salgesch – 5 min from Sierre, 18 min from Sion. From 25 CHF, private spa 120 CHF. Open daily.',
  kicker='Grey outside? Warm inside.', h1='Sauna & spa near Sierre and Sion',
  lede='Finnish sauna, bio-sauna, hammam and jacuzzi right next to our courts — your escape after the slopes, on foggy autumn days or after your match.',
  chips=['From 25 CHF', 'Mon–Fri 12–23 · Sat–Sun 9–23', 'Book in 1 minute'],
  cta='Book your spa time', cta2='Private spa for your group',
  moments_h='Made for days like these',
  moments=[('⛷️','After the slopes','Heavy legs after skiing? 80 °C in the Finnish sauna and the bubbles of the jacuzzi loosen everything up.'),
           ('🌫️','Grey autumn days','When the fog sits in the valley, bring the warmth in: an evening of sweating, steaming and switching off.'),
           ('🎾','After your match','The spa is right next to the courts. Shower, sauna, jacuzzi — the best recovery there is.')],
  inside_h="What's waiting for you",
  gallery=[('spa-sauna','Finnish sauna · 80 °C'),('spa-biosauna','Bio-sauna · 48 °C'),('spa-hammam','Hammam'),('spa-area','Jacuzzi'),('spa-footbath','Foot baths'),('spa-relax','Relaxation room'),('spa-shower','Hot & cold rain shower'),('spa-sauna-area','Sauna area')],
  facilities=['Finnish sauna · 80 °C','Bio-sauna · 48 °C, 65 % humidity','Hammam (steam bath)','Jacuzzi','Two foot baths','Relaxation room','Hot & cold rain shower'],
  ritual_h='Your spa ritual', ritual_sub='Our tip for the perfect evening — repeat 2–3 rounds.',
  ritual=[('Warm up','Start gently in the bio-sauna at 48 °C or the hammam.'),('Heat','Move on to the Finnish sauna at 80 °C for 8–12 minutes.'),('Cool down','Cold rain shower and a warm foot bath.'),('Relax','Jacuzzi, then lie back in the relaxation room.')],
  private_h='Private spa for your group', private_p='Book the whole spa for 2 hours for up to 8 people — 120 CHF, that is from 15 CHF per person. Perfect for birthdays, team evenings or a girls’ night after skiing.',
  private_cta='Request private spa', private_wa='Hola! I would like to book the private spa (2h, max 8 people). Date: ',
  prices_h='Prices & memberships', scroll='↔ Scroll to see all prices',
  rows=[('1 entry','25 CHF'),('Private spa 2h (max 8 people)','120 CHF'),('10+1 entries','250 CHF'),('1 month','150 CHF'),('3 months','130 CHF / month'),('6 months','100 CHF / month'),('12 months','80 CHF / month')],
  prices_note='Single entries: book them here without an app, or on Playtomic. 10+1 packs are booked on Playtomic. Monthly, quarterly and yearly memberships are set up at the club — message us on WhatsApp.',
  member_cta='Membership on WhatsApp', member_wa='Hola! I am interested in a spa membership.',
  near_h='Just around the corner', near_p='Our spa is in Salgesch, right between Sierre and the Leuk region — quick to reach after a ski day or from anywhere in Central Valais.',
  near=[('Sierre','≈ 5 min'),('Crans-Montana','≈ 20 min'),('Sion','≈ 18 min'),('Leuk','≈ 10 min')],
  faq_h='Good to know',
  faq=[('Is there a sauna near Crans-Montana?','Yes — our spa in Salgesch is about 20 minutes by car from Crans-Montana. Ideal after a day on the slopes: Finnish sauna, bio-sauna, hammam and jacuzzi from 25 CHF.'),
       ('Where can I go to the sauna near Sierre or Sion?','Rackets Academy Spa is in Salgesch, about 5 minutes from Sierre and 18 minutes from Sion. Open Mon–Fri 12:00–23:00 and weekends 9:00–23:00. Book your entry here without an app, or on Playtomic.'),
       ('Is there a spa in Sion?','Our spa is in Salgesch, about 18 minutes by car from Sion — sauna, bio-sauna, hammam and jacuzzi from 25 CHF. Our padel centre in Sion has no spa.'),
       ('Can I book the spa privately?','Yes. You can privatise the whole spa for 2 hours for up to 8 people for 120 CHF — perfect for birthdays or team evenings.')],
  final_h='Your warm-up is waiting.', final_p='Mon–Fri 12:00–23:00 · Sat–Sun 9:00–23:00 · Littenstrasse 30, 3970 Salgesch'),
'fr': dict(
  title='Sauna & spa Sierre – près de Sion, Valais · hammam & jacuzzi',
  desc='Spa entre Sierre et Sion : sauna, hammam et jacuzzi à Salgesch – 5 min de Sierre, 18 min de Sion. Dès 25 CHF, spa privé 120 CHF. Ouvert 7j/7.',
  kicker='Gris dehors ? Chaud dedans.', h1='Sauna & spa près de Sierre et Sion',
  lede='Sauna finlandais, bio-sauna, hammam et jacuzzi juste à côté de nos terrains — ton refuge après les pistes, les jours de brouillard ou après ton match.',
  chips=['Dès 25 CHF', 'Lun–ven 12–23h · sam–dim 9–23h', 'Réservé en 1 minute'],
  cta='Réserver mon spa', cta2='Spa privé pour ton groupe',
  moments_h='Fait pour des jours comme ça',
  moments=[('⛷️','Après les pistes','Les jambes lourdes après le ski ? 80 °C au sauna finlandais et les bulles du jacuzzi détendent tout.'),
           ('🌫️',"Journées grises d'automne","Quand le brouillard reste dans la vallée, fais entrer la chaleur : une soirée pour transpirer, se détendre et décrocher."),
           ('🎾','Après ton match','Le spa est juste à côté des terrains. Douche, sauna, jacuzzi — la meilleure récupération qui soit.')],
  inside_h="Ce qui t'attend",
  gallery=[('spa-sauna','Sauna finlandais · 80 °C'),('spa-biosauna','Bio-sauna · 48 °C'),('spa-hammam','Hammam'),('spa-area','Jacuzzi'),('spa-footbath','Bains de pieds'),('spa-relax','Salle de repos'),('spa-shower','Douche pluie chaude & froide'),('spa-sauna-area','Espace sauna')],
  facilities=['Sauna finlandais · 80 °C','Bio-sauna · 48 °C, 65 % d’humidité','Hammam (bain de vapeur)','Jacuzzi','Deux bains de pieds','Salle de repos','Douche pluie chaude & froide'],
  ritual_h='Ton rituel spa', ritual_sub='Notre conseil pour une soirée parfaite — à répéter 2–3 fois.',
  ritual=[('Se réchauffer','Commence en douceur au bio-sauna à 48 °C ou au hammam.'),('Transpirer','Passe au sauna finlandais à 80 °C pendant 8–12 minutes.'),('Se rafraîchir','Douche pluie froide et bain de pieds chaud.'),('Se détendre','Jacuzzi, puis repos dans la salle de relaxation.')],
  private_h='Spa privé pour ton groupe', private_p="Réserve tout le spa pendant 2 heures pour 8 personnes max — 120 CHF, soit dès 15 CHF par personne. Idéal pour un anniversaire, une soirée d'équipe ou entre amies après le ski.",
  private_cta='Demander le spa privé', private_wa="Hola ! J'aimerais réserver le spa privé (2h, 8 personnes max). Date : ",
  prices_h='Prix & abonnements', scroll='↔ Faire défiler pour voir tous les prix',
  rows=[('1 entrée','25 CHF'),('Spa privé 2h (8 pers. max)','120 CHF'),('10+1 entrées','250 CHF'),('1 mois','150 CHF'),('3 mois','130 CHF / mois'),('6 mois','100 CHF / mois'),('12 mois','80 CHF / mois')],
  prices_note="Entrées simples : réserve-les ici sans app, ou sur Playtomic. Les packs 10+1 se réservent sur Playtomic. Les abonnements mensuels, trimestriels et annuels se font au club — écris-nous sur WhatsApp.",
  member_cta='Abonnement via WhatsApp', member_wa="Hola ! Je suis intéressé(e) par un abonnement spa.",
  near_h='Tout près de chez toi', near_p="Notre spa se trouve à Salgesch, entre Sierre et la région de Loèche — vite accessible après une journée de ski ou depuis tout le Valais central.",
  near=[('Sierre','≈ 5 min'),('Crans-Montana','≈ 20 min'),('Sion','≈ 18 min'),('Loèche','≈ 10 min')],
  faq_h='Bon à savoir',
  faq=[('Y a-t-il un sauna près de Crans-Montana ?',"Oui — notre spa à Salgesch est à environ 20 minutes en voiture de Crans-Montana. Idéal après les pistes : sauna finlandais, bio-sauna, hammam et jacuzzi dès 25 CHF."),
       ('Où aller au sauna près de Sierre ou de Sion ?',"Le spa de la Rackets Academy est à Salgesch, à environ 5 minutes de Sierre et 18 minutes de Sion. Ouvert en semaine de 12h à 23h et le week-end de 9h à 23h. Réserve ton entrée ici sans app, ou sur Playtomic."),
       ('Y a-t-il un spa à Sion ?',"Notre spa se trouve à Salgesch, à environ 18 minutes de Sion en voiture — sauna, bio-sauna, hammam et jacuzzi dès 25 CHF. Notre centre de padel à Sion n’a pas de spa."),
       ('Peut-on privatiser le spa ?',"Oui. Tu peux privatiser tout le spa pendant 2 heures pour 8 personnes max pour 120 CHF — idéal pour un anniversaire ou une soirée d'équipe.")],
  final_h="Ta pause chaleur t'attend.", final_p='Lun–ven 12h–23h · sam–dim 9h–23h · Littenstrasse 30, 3970 Salgesch'),
'de': dict(
  title='Sauna & Spa Siders · Wallis – Salgesch, nahe Sitten & Visp',
  desc='Spa im Wallis: Sauna, Hammam & Jacuzzi in Salgesch – 5 Min. von Siders, 20 Min. von Visp und Sitten. Ab 25 CHF, Privat-Spa 120 CHF. Täglich offen.',
  kicker='Grau draussen? Warm drinnen.', h1='Sauna & Spa bei Siders im Wallis',
  lede='Finnische Sauna, Bio-Sauna, Hammam und Jacuzzi direkt neben unseren Plätzen — dein Rückzugsort nach der Piste, an nebligen Herbsttagen oder nach dem Match.',
  chips=['Ab 25 CHF', 'Mo–Fr 12–23 · Sa–So 9–23 Uhr', 'In 1 Minute gebucht'],
  cta='Spa-Zeit buchen', cta2='Privat-Spa für deine Gruppe',
  moments_h='Gemacht für Tage wie diese',
  moments=[('⛷️','Nach der Piste','Schwere Beine vom Skifahren? 80 °C in der finnischen Sauna und die Blubberblasen im Jacuzzi lockern alles.'),
           ('🌫️','Graue Herbsttage','Wenn der Nebel im Tal hängt, hol dir die Wärme rein: ein Abend zum Schwitzen, Dampfen und Abschalten.'),
           ('🎾','Nach dem Match','Das Spa liegt direkt neben den Plätzen. Dusche, Sauna, Jacuzzi — bessere Regeneration gibt es nicht.')],
  inside_h='Das erwartet dich',
  gallery=[('spa-sauna','Finnische Sauna · 80 °C'),('spa-biosauna','Bio-Sauna · 48 °C'),('spa-hammam','Hammam'),('spa-area','Jacuzzi'),('spa-footbath','Fussbäder'),('spa-relax','Ruheraum'),('spa-shower','Warm-kalte Regendusche'),('spa-sauna-area','Saunabereich')],
  facilities=['Finnische Sauna · 80 °C','Bio-Sauna · 48 °C, 65 % Luftfeuchtigkeit','Hammam (Dampfbad)','Jacuzzi','Zwei Fussbäder','Ruheraum','Warm-kalte Regendusche'],
  ritual_h='Dein Spa-Ritual', ritual_sub='Unser Tipp für den perfekten Abend — 2–3 Runden wiederholen.',
  ritual=[('Aufwärmen','Sanft starten in der Bio-Sauna bei 48 °C oder im Hammam.'),('Schwitzen','Weiter in die finnische Sauna bei 80 °C für 8–12 Minuten.'),('Abkühlen','Kalte Regendusche und ein warmes Fussbad.'),('Entspannen','Jacuzzi, danach zurücklehnen im Ruheraum.')],
  private_h='Privat-Spa für deine Gruppe', private_p='Buch das ganze Spa für 2 Stunden für bis zu 8 Personen — 120 CHF, also ab 15 CHF pro Person. Perfekt für Geburtstage, Team-Abende oder den Mädelsabend nach dem Skitag.',
  private_cta='Privat-Spa anfragen', private_wa='Hola! Ich möchte das Privat-Spa buchen (2 Std., max. 8 Personen). Datum: ',
  prices_h='Preise & Abos', scroll='↔ Wischen für alle Preise',
  rows=[('1 Eintritt','25 CHF'),('Privat-Spa 2 Std. (max. 8 Pers.)','120 CHF'),('10+1 Eintritte','250 CHF'),('1 Monat','150 CHF'),('3 Monate','130 CHF / Monat'),('6 Monate','100 CHF / Monat'),('12 Monate','80 CHF / Monat')],
  prices_note='Einzeleintritte buchst du hier ohne App oder auf Playtomic. 10+1-Pakete bucht ihr auf Playtomic. Monats-, Quartals- und Jahresabos richten wir im Club ein — schreib uns auf WhatsApp.',
  member_cta='Abo per WhatsApp', member_wa='Hola! Ich interessiere mich für ein Spa-Abo.',
  near_h='Gleich um die Ecke', near_p='Unser Spa liegt in Salgesch, zwischen Siders und der Region Leuk — schnell erreichbar nach dem Skitag oder aus dem ganzen Mittelwallis.',
  near=[('Siders (Sierre)','≈ 5 Min.'),('Crans-Montana','≈ 20 Min.'),('Sitten (Sion)','≈ 18 Min.'),('Leuk','≈ 10 Min.')],
  faq_h='Gut zu wissen',
  faq=[('Gibt es eine Sauna in der Nähe von Crans-Montana?','Ja — unser Spa in Salgesch liegt rund 20 Autominuten von Crans-Montana entfernt. Ideal nach dem Skitag: finnische Sauna, Bio-Sauna, Hammam und Jacuzzi ab 25 CHF.'),
       ('Wo gibt es eine Sauna bei Siders oder Sitten?','Das Spa der Rackets Academy liegt in Salgesch, rund 5 Minuten von Siders und 18 Minuten von Sitten. Mo–Fr 12–23 Uhr und am Wochenende 9–23 Uhr geöffnet. Eintritt hier ohne App oder auf Playtomic buchen.'),
       ('Gibt es ein Spa in Sitten (Sion)?','Unser Spa liegt in Salgesch, rund 18 Autominuten von Sitten — Sauna, Bio-Sauna, Hammam und Jacuzzi ab 25 CHF. Unser Padelcenter in Sitten hat kein Spa.'),
       ('Kann man das Spa privat mieten?','Ja. Du kannst das ganze Spa für 2 Stunden für bis zu 8 Personen für 120 CHF mieten — perfekt für Geburtstage oder Team-Abende.')],
  final_h='Deine Aufwärmrunde wartet.', final_p='Mo–Fr 12–23 · Sa–So 9–23 Uhr · Littenstrasse 30, 3970 Salgesch'),
}

# Spa ohne App (Gutis Entscheide 03./04.12.2026): Formular id=buy-modal-form -> Shop-Apps-Script (formType=spa, Spa.gs)
# -> SumUp-Zahlung im Formular (nav.js) -> Mail an Person und Team; Team trägt von Hand in Playtomic ein und bestätigt.
# Preise pro Person wie Playtomic (04.12.2026): 60 Min 15, 120 Min 25, 180 Min 35 CHF (auch in spa-form.js und Spa.gs).
SHOP = 'https://script.google.com/macros/s/AKfycbwLWTwsILcSkAHe9FSKjicU1pUk5s3nxSnS4PQ2Tws2RVejiHjBltJJ8gKpmIe3JLRe/exec'
DUR = [(60, 15), (120, 25), (180, 35)]
F = {
'en': dict(h='Book your spa time — no app needed', lede='Pick a day, time and duration and pay online. We enter your booking for you and confirm the time personally.',
  name='Your name', email='E-mail', email_hint='(your confirmation goes here)', phone='Mobile', phone_hint='(optional)',
  date='Date', time='Start time', time_pick='Choose a date first', dur='Duration', min='min', pp='per person', people='Number of people', loc='Location', loc_v='Salgesch · Littenstrasse 30',
  total='Total', notice_h='You pay now, we confirm the time.', notice='We enter your time and confirm it within 24 hours (weekends: next working day). If it is already full, we suggest another time or refund you.',
  group='5 or more people for 2 hours? The private spa (2 h, up to 8 people) costs 120 CHF in total.',
  btn='Continue to payment', pt='Already on Playtomic? Book directly there, confirmed instantly →', privacy='Secure payment via SumUp. We only use your details for this booking.'),
'fr': dict(h='Réserve ton créneau spa — sans app', lede='Choisis le jour, l’heure et la durée, et paie en ligne. On saisit la réservation pour toi et on te confirme l’horaire personnellement.',
  name='Ton nom', email='E-mail', email_hint='(ta confirmation arrive ici)', phone='Mobile', phone_hint='(facultatif)',
  date='Date', time='Heure d’arrivée', time_pick='Choisis d’abord une date', dur='Durée', min='min', pp='par personne', people='Nombre de personnes', loc='Site', loc_v='Salgesch · Littenstrasse 30',
  total='Total', notice_h='Tu paies maintenant, on confirme l’horaire.', notice='On saisit ton créneau et on te le confirme sous 24 heures (le week-end : le jour ouvrable suivant). S’il est déjà complet, on te propose un autre horaire ou on te rembourse.',
  group='5 personnes ou plus pour 2 heures ? Le spa privé (2 h, jusqu’à 8 personnes) coûte 120 CHF au total.',
  btn='Continuer vers le paiement', pt='Déjà sur Playtomic ? Réserve directement, confirmé tout de suite →', privacy='Paiement sécurisé via SumUp. Tes données servent uniquement à cette réservation.'),
'de': dict(h='Spa-Zeit buchen — ohne App', lede='Wähl Tag, Uhrzeit und Dauer und bezahl online. Wir tragen die Buchung für dich ein und bestätigen dir die Zeit persönlich.',
  name='Dein Name', email='E-Mail', email_hint='(hierhin kommt deine Bestätigung)', phone='Handy', phone_hint='(freiwillig)',
  date='Datum', time='Startzeit', time_pick='Zuerst Datum wählen', dur='Dauer', min='Min.', pp='pro Person', people='Anzahl Personen', loc='Standort', loc_v='Salgesch · Littenstrasse 30',
  total='Total', notice_h='Du bezahlst jetzt, wir bestätigen die Zeit.', notice='Wir tragen deine Zeit ein und bestätigen sie dir innert 24 Stunden (am Wochenende: am nächsten Werktag). Ist sie schon voll, schlagen wir dir eine andere Zeit vor oder erstatten dir den Betrag zurück.',
  group='Ab 5 Personen für 2 Stunden? Das Privat-Spa (2 Std., bis 8 Personen) kostet 120 CHF für alle zusammen.',
  btn='Weiter zur Zahlung', pt='Schon auf Playtomic? Dort direkt buchen, sofort bestätigt →', privacy='Sichere Zahlung über SumUp. Deine Angaben brauchen wir nur für diese Buchung.'),
}
STYLE = """<style id="spa-form-style">
.spa-req{background:var(--paper,#f4f8fc)}
.spa-req .wrap{max-width:640px;text-align:center}
.cform{display:grid;grid-template-columns:1fr 1fr;gap:12px;text-align:left;margin-top:8px}
.cform label{display:flex;flex-direction:column;gap:5px;font-size:.85rem;font-weight:700;color:var(--blue-dark)}
.cform[hidden]{display:none}
.cform .full{grid-column:1/-1}
.cform input,.cform select{font:inherit;font-weight:400;font-size:1rem;padding:12px 14px;border:2px solid #d6e6f6;border-radius:14px;background:#fff;color:var(--ink);min-height:50px}
.cform input:focus,.cform select:focus{outline:none;border-color:var(--blue)}
.cform input[readonly]{background:#eef4fa;color:#4a5d72}
.cform .opt{font-weight:400;opacity:.7}
.spa-sum{grid-column:1/-1;margin:4px 0 0;font-size:1.05rem;color:var(--ink)}
.spa-sum b{color:var(--blue-dark);font-size:1.25rem}
.spa-sum span{color:#5d7084;font-size:.9rem}
.spa-pay .pay-pane{text-align:left;max-width:480px;margin:0 auto}
.cform button{grid-column:1/-1;justify-self:center;border:0;cursor:pointer;margin-top:6px;font-family:inherit}
.cform .hp{position:absolute;left:-5000px}
.spa-notice{grid-column:1/-1;background:#e8f3ff;border-left:5px solid var(--blue,#0077de);border-radius:14px;padding:14px 16px;font-size:.95rem;color:var(--ink)}
.spa-notice strong{display:block;color:var(--blue-dark);margin-bottom:4px}
.spa-group{grid-column:1/-1;font-size:.9rem;font-weight:600;color:var(--blue-dark)}
.spa-group[hidden]{display:none}
.spa-group a{text-decoration:underline}
.cform-note{font-size:.8rem;color:#5d7084;margin-top:12px}
.cform-ok{background:#eaffd9;border-radius:18px;padding:22px;font-weight:600;color:var(--ink)}
.spa-pt{display:inline-block;margin-top:16px;font-weight:700;color:var(--blue);text-decoration:underline}
@media(max-width:560px){.cform{grid-template-columns:1fr}}
</style>"""

def body(t, pre, f):
    import os
    img = lambda n: pre + 'images/spa/' + n + ('.webp' if os.path.exists('images/spa/' + n + '.webp') else '.jpg')
    chips = ''.join(f'<span class="spa-chip">{c}</span>' for c in t['chips'])
    moments = ''.join(f'<div class="spa-moment"><span class="spa-emoji">{e}</span><h3>{h}</h3><p>{p}</p></div>' for e, h, p in t['moments'])
    gal = ''.join(f'<figure class="spa-shot"><img src="{img(n + "-sm")}" srcset="{img(n + "-sm")} 700w, {img(n)} 1400w" sizes="(max-width:760px) 100vw, 50vw" alt="{c}" loading="lazy"><figcaption>{c}</figcaption></figure>' for n, c in t['gallery'])
    fac = ''.join(f'<li>{x}</li>' for x in t['facilities'])
    rit = ''.join(f'<li><span class="spa-step">{i+1}</span><div><strong>{h}</strong><p>{p}</p></div></li>' for i, (h, p) in enumerate(t['ritual']))
    rows = ''.join(f'<tr><td class="lead">{a}</td><td>{b}</td></tr>' for a, b in t['rows'])
    near = ''.join(f'<div class="spa-near-item"><strong>{c}</strong><span>{d}</span></div>' for c, d in t['near'])
    faq = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in t['faq'])
    pwa = WA + urllib.parse.quote(t['private_wa']); mwa = WA + urllib.parse.quote(t['member_wa'])
    ppl = ''.join(f'<option value="{i}"{" selected" if i == 2 else ""}>{i}</option>' for i in range(1, 9))
    durs = ''.join(f'<option value="{m}"{" selected" if m == 120 else ""}>{m} {f["min"]} · {c} CHF {f["pp"]}</option>' for m, c in DUR)
    return f'''
<section class="spa-hero" style="background-image:url('{img("spa-jacuzzi")}');">
  <div class="spa-hero-shade"></div>
  <div class="wrap spa-hero-inner">
    <p class="spa-kicker">{t['kicker']}</p>
    <h1>{t['h1']}</h1>
    <p class="lede">{t['lede']}</p>
    <div class="spa-chips">{chips}</div>
    <div class="hero-actions">
      <a class="btn btn-green spa-cta" href="#anfrage">{t['cta']}</a>
      <a class="btn spa-cta-ghost" href="#private">{t['cta2']}</a>
    </div>
  </div>
</section>

<section class="section-tight">
  <div class="wrap">
    <h2>{t['moments_h']}</h2>
    <div class="spa-moments">{moments}</div>
  </div>
</section>

<section class="section-tight">
  <div class="wrap">
    <h2>{t['inside_h']}</h2>
    <div class="spa-gallery">{gal}</div>
    <ul class="spa-facilities">{fac}</ul>
  </div>
</section>

<section class="section-tight spa-ritual-wrap">
  <div class="wrap">
    <h2>{t['ritual_h']}</h2>
    <p class="section-lede">{t['ritual_sub']}</p>
    <ol class="spa-ritual">{rit}</ol>
  </div>
</section>

<section class="section-tight" id="private">
  <div class="wrap">
    <div class="spa-private">
      <img src="{img('spa-relax-sm')}" alt="{t['gallery'][5][1]}" loading="lazy">
      <div>
        <h2>{t['private_h']}</h2>
        <p>{t['private_p']}</p>
        <a class="btn btn-green" href="{pwa}" target="_blank" rel="noopener">{t['private_cta']}</a>
      </div>
    </div>
  </div>
</section>

<section class="section-tight">
  <div class="wrap">
    <h2>{t['prices_h']}</h2>
    <div class="pill-box">
      <div class="scroll-hint">{t['scroll']}</div>
      <div class="price-table-wrap">
      <table class="price-table">{rows}</table>
      </div>
    </div>
    <p style="text-align:center; margin-top:20px; font-size:0.88rem; color:#045bab;">{t['prices_note']}</p>
    <div class="hero-actions" style="justify-content:center; margin-top:14px;">
      <a class="btn btn-green" href="#anfrage">{t['cta']}</a>
      <a class="btn" style="background:#fff; color:var(--blue); border:2px solid var(--blue);" href="{PT}" target="_blank" rel="noopener">Playtomic</a>
      <a class="btn" style="background:var(--blue); color:#fff;" href="{mwa}" target="_blank" rel="noopener">{t['member_cta']}</a>
    </div>
  </div>
</section>

<section class="section-tight spa-req" id="anfrage">
  <div class="wrap">
    <h2>{f['h']}</h2>
    <p class="section-lede" style="margin-left:auto; margin-right:auto;">{f['lede']}</p>
    <div class="spa-pay">
    <form id="buy-modal-form" class="cform" method="POST" action="{SHOP}" target="_blank">
      <input type="hidden" name="formType" value="spa">
      <label class="full">{f['name']}<input name="buyerName" required maxlength="80" autocomplete="name"></label>
      <label>{f['email']} <span class="opt">{f['email_hint']}</span><input name="buyerEmail" type="email" required autocomplete="email"></label>
      <label>{f['phone']} <span class="opt">{f['phone_hint']}</span><input name="phone" type="tel" autocomplete="tel" placeholder="+41 79 …"></label>
      <label>{f['date']}<input name="date" type="date" required></label>
      <label>{f['dur']}<select name="duration" required>{durs}</select></label>
      <label>{f['time']}<select name="time" required><option value="">{f['time_pick']}</option></select></label>
      <label>{f['people']}<select name="people" required>{ppl}</select></label>
      <label class="full">{f['loc']}<input value="{f['loc_v']}" readonly tabindex="-1"></label>
      <p class="spa-group" hidden><a href="#private">{f['group']}</a></p>
      <p class="spa-sum full">{f['total']} <b id="spa-total">50 CHF</b> <span id="spa-calc">(2 × 25 CHF)</span></p>
      <div class="spa-notice"><strong>{f['notice_h']}</strong>{f['notice']}</div>
      <input type="hidden" name="source">
      <button class="btn btn-green" type="submit">{f['btn']}</button>
    </form>
    </div>
    <a class="spa-pt" href="{PT}" target="_blank" rel="noopener">{f['pt']}</a>
    <p class="cform-note">{f['privacy']}</p>
  </div>
</section>
<script src="{pre}spa-form.js?v=2" defer></script>

<section class="section-tight">
  <div class="wrap">
    <h2>{t['near_h']}</h2>
    <p class="section-lede">{t['near_p']}</p>
    <div class="spa-near">{near}</div>
  </div>
</section>

<section class="section-tight">
  <div class="wrap">
    <h2>{t['faq_h']}</h2>
    <div class="spa-faq">{faq}</div>
  </div>
</section>

<section class="spa-final" style="background-image:url('{img("spa-sauna")}');">
  <div class="spa-hero-shade"></div>
  <div class="wrap spa-final-inner">
    <h2>{t['final_h']}</h2>
    <p>{t['final_p']}</p>
    <a class="btn btn-green spa-cta" href="#anfrage">{t['cta']}</a>
  </div>
</section>

'''
for lang, t in T.items():
    f = ('' if lang == 'en' else lang + '/') + 'spa-and-sauna.html'
    pre = '' if lang == 'en' else '../'
    s = open(f).read()
    a = s.index('</header>'); a = s.index('\n', s.index('</div>', a)) + 1
    b = s.index('<footer')
    s = s[:a] + body(t, pre, F[lang]) + s[b:]
    s = re.sub(r'<title>.*?</title>', '<title>' + html.escape(t['title'], quote=False) + '</title>', s, count=1, flags=re.S)
    for k in ['name="description"', 'property="og:description"']:
        s = re.sub(r'<meta ' + k + ' content="[^"]*"', '<meta ' + k + ' content="' + html.escape(t['desc']) + '"', s)
    s = re.sub(r'<meta property="og:title" content="[^"]*"', '<meta property="og:title" content="' + html.escape(t['title']) + '"', s)
    s = re.sub(r'<meta property="og:image" content="[^"]*"', '<meta property="og:image" content="https://www.racketsacademy.ch/images/spa/spa-jacuzzi.jpg"', s)
    import json
    ld = {'@context': 'https://schema.org', '@graph': [
      {'@type': 'DaySpa', 'name': 'Rackets Academy Spa & Sauna', 'url': 'https://www.racketsacademy.ch/' + ('' if lang == 'en' else lang + '/') + 'spa-and-sauna.html',
       'image': 'https://www.racketsacademy.ch/images/spa/spa-jacuzzi.webp', 'telephone': '+41772780115', 'priceRange': 'CHF 25–120',
       'address': {'@type': 'PostalAddress', 'streetAddress': 'Littenstrasse 30', 'postalCode': '3970', 'addressLocality': 'Salgesch', 'addressRegion': 'VS', 'addressCountry': 'CH'},
       'openingHoursSpecification': [{'@type': 'OpeningHoursSpecification', 'dayOfWeek': ['Monday','Tuesday','Wednesday','Thursday','Friday'], 'opens': '12:00', 'closes': '23:00'}, {'@type': 'OpeningHoursSpecification', 'dayOfWeek': ['Saturday','Sunday'], 'opens': '09:00', 'closes': '23:00'}],
       'areaServed': ['Salgesch', 'Sierre', 'Siders', 'Sion', 'Sitten', 'Crans-Montana', 'Leuk', 'Valais', 'Wallis'],
       'amenityFeature': [{'@type': 'LocationFeatureSpecification', 'name': x, 'value': True} for x in t['facilities']]},
      {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in t['faq']]}]}
    s = re.sub(r'<script type="application/ld\+json" id="ld-spa">.*?</script>\n', '', s, flags=re.S)
    s = re.sub(r'<style id="spa-form-style">.*?</style>\n', '', s, flags=re.S)
    s = s.replace('</head>', STYLE + '\n</head>', 1)
    s = s.replace('</head>', '<script type="application/ld+json" id="ld-spa">' + json.dumps(ld, ensure_ascii=False) + '</script>\n</head>', 1)
    open(f, 'w').write(s); print(f, len(t['title']), len(t['desc']))
