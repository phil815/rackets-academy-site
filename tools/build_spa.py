"""Rebuilds the main content of spa-and-sauna.html (EN/FR/DE)."""
import re, urllib.parse, html
PT = 'https://playtomic.com/clubs/rackets-academy-salgesch'
WA = 'https://wa.me/41772780115?text='
T = {
'en': dict(
  title='Sauna & Spa near Sierre and Sion, Valais · Salgesch',
  desc='Spa between Sierre and Sion: sauna, hammam & jacuzzi in Salgesch – 5 min from Sierre, 18 min from Sion. From 15 CHF, private spa 120 CHF. Open daily.',
  kicker='Grey outside? Warm inside.', h1='Sauna & spa near Sierre and Sion',
  lede='Finnish sauna, bio-sauna, hammam and jacuzzi right next to our courts — your escape after the slopes, on foggy autumn days or after your match.',
  chips=['From 15 CHF', 'Mon–Fri 12–23 · Sat–Sun 9–23', 'Book in 1 minute'],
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
  rows=[('1 hour per person','15 CHF'),('2 hours per person','25 CHF'),('3 hours per person','35 CHF'),('Private spa 2h (max 8 people)','120 CHF'),('10+1 entries','250 CHF'),('1 month','150 CHF'),('3 months','130 CHF / month'),('6 months','100 CHF / month'),('12 months','80 CHF / month')],
  prices_note='Single entries: book them here without an app, or on Playtomic. The 10+1 card and the 1, 3, 6 and 12 month memberships you buy online: you get your personal spa pass by email and book with it right here, no app, door code straight on your screen.',
  pass_cta='Buy card or membership', pass_have='Already have a spa pass?', pass_go='Go to your pass\u00a0→', wa_q='Questions about memberships? Message us on WhatsApp',
  member_cta='Membership on WhatsApp', member_wa='Hola! I am interested in a spa membership.',
  near_h='Just around the corner', near_p='Our spa is in Salgesch, right between Sierre and the Leuk region — quick to reach after a ski day or from anywhere in Central Valais.',
  near=[('Sierre','≈ 5 min'),('Crans-Montana','≈ 20 min'),('Sion','≈ 18 min'),('Leuk','≈ 10 min')],
  faq_h='Good to know',
  faq=[('Is there a sauna near Crans-Montana?','Yes — our spa in Salgesch is about 20 minutes by car from Crans-Montana. Ideal after a day on the slopes: Finnish sauna, bio-sauna, hammam and jacuzzi from 15 CHF.'),
       ('Where can I go to the sauna near Sierre or Sion?','Rackets Academy Spa is in Salgesch, about 5 minutes from Sierre and 18 minutes from Sion. Open Mon–Fri 12:00–23:00 and weekends 9:00–23:00. Book your entry here without an app, or on Playtomic.'),
       ('Is there a spa in Sion?','Our spa is in Salgesch, about 18 minutes by car from Sion — sauna, bio-sauna, hammam and jacuzzi from 15 CHF. Our padel centre in Sion has no spa.'),
       ('Can I book the spa privately?','Yes. You can privatise the whole spa for 2 hours for up to 8 people for 120 CHF — perfect for birthdays or team evenings.'),
       ('Swimsuit or not?',"As you like: with or without a swimsuit. The sauna has 8 places, so please respect the choice of others. Important: always sit on a towel."),
       ('Do I need to bring a towel?',"Yes, please bring your own towel. Forgot it? You can rent one on site for 5 CHF."),
       ('Can children come?',"Not during normal spa hours. Children come only with their parents, in the privatised spa."),
       ('Can I bring my own drinks?',"Please don’t bring your own drinks, glass bottles or cans. You’ll find drinks at our bar.")],
  final_h='Your warm-up is waiting.', final_p='Mon–Fri 12:00–23:00 · Sat–Sun 9:00–23:00 · Littenstrasse 30, 3970 Salgesch'),
'fr': dict(
  title='Sauna & spa Sierre – près de Sion, Valais · hammam & jacuzzi',
  desc='Spa entre Sierre et Sion : sauna, hammam et jacuzzi à Salgesch – 5 min de Sierre, 18 min de Sion. Dès 15 CHF, spa privé 120 CHF. Ouvert 7j/7.',
  kicker='Gris dehors ? Chaud dedans.', h1='Sauna & spa près de Sierre et Sion',
  lede='Sauna finlandais, bio-sauna, hammam et jacuzzi juste à côté de nos terrains — ton refuge après les pistes, les jours de brouillard ou après ton match.',
  chips=['Dès 15 CHF', 'Lun–ven 12–23h · sam–dim 9–23h', 'Réservé en 1 minute'],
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
  rows=[('1 heure par personne','15 CHF'),('2 heures par personne','25 CHF'),('3 heures par personne','35 CHF'),('Spa privé 2h (8 pers. max)','120 CHF'),('10+1 entrées','250 CHF'),('1 mois','150 CHF'),('3 mois','130 CHF / mois'),('6 mois','100 CHF / mois'),('12 mois','80 CHF / mois')],
  prices_note="Entrées simples : réserve-les ici sans app, ou sur Playtomic. La carte 10+1 et les abonnements de 1, 3, 6 et 12 mois s’achètent en ligne : tu reçois ton spa pass personnel par e-mail et tu réserves directement ici, sans app, avec le code de la porte tout de suite à l’écran.",
  pass_cta='Acheter carte ou abo', pass_have='Tu as déjà un spa pass ?', pass_go='Vers ton pass\u00a0→', wa_q='Des questions sur les abos ? Écris-nous sur WhatsApp',
  member_cta='Abonnement via WhatsApp', member_wa="Hola ! Je suis intéressé(e) par un abonnement spa.",
  near_h='Tout près de chez toi', near_p="Notre spa se trouve à Salgesch, entre Sierre et la région de Loèche — vite accessible après une journée de ski ou depuis tout le Valais central.",
  near=[('Sierre','≈ 5 min'),('Crans-Montana','≈ 20 min'),('Sion','≈ 18 min'),('Loèche','≈ 10 min')],
  faq_h='Bon à savoir',
  faq=[('Y a-t-il un sauna près de Crans-Montana ?',"Oui — notre spa à Salgesch est à environ 20 minutes en voiture de Crans-Montana. Idéal après les pistes : sauna finlandais, bio-sauna, hammam et jacuzzi dès 15 CHF."),
       ('Où aller au sauna près de Sierre ou de Sion ?',"Le spa de la Rackets Academy est à Salgesch, à environ 5 minutes de Sierre et 18 minutes de Sion. Ouvert en semaine de 12h à 23h et le week-end de 9h à 23h. Réserve ton entrée ici sans app, ou sur Playtomic."),
       ('Y a-t-il un spa à Sion ?',"Notre spa se trouve à Salgesch, à environ 18 minutes de Sion en voiture — sauna, bio-sauna, hammam et jacuzzi dès 15 CHF. Notre centre de padel à Sion n’a pas de spa."),
       ('Peut-on privatiser le spa ?',"Oui. Tu peux privatiser tout le spa pendant 2 heures pour 8 personnes max pour 120 CHF — idéal pour un anniversaire ou une soirée d'équipe."),
       ('Maillot de bain ou sans ?',"Comme tu préfères : avec ou sans maillot. Le sauna compte 8 places, alors respecte le choix des autres. Important : assieds-toi toujours sur une serviette."),
       ('Faut-il apporter une serviette ?',"Oui, apporte ta serviette. Tu l’as oubliée ? Tu peux en louer une sur place pour 5 CHF."),
       ('Les enfants peuvent-ils venir ?',"Pas pendant les heures normales du spa. Les enfants viennent uniquement avec leurs parents, dans le spa privatisé."),
       ('Puis-je apporter mes boissons ?',"Merci de ne pas apporter tes propres boissons, ni bouteilles en verre ou canettes. Tu trouves des boissons à notre bar.")],
  final_h="Ta pause chaleur t'attend.", final_p='Lun–ven 12h–23h · sam–dim 9h–23h · Littenstrasse 30, 3970 Salgesch'),
'de': dict(
  title='Sauna & Spa Siders · Wallis – Salgesch, nahe Sitten & Visp',
  desc='Spa im Wallis: Sauna, Hammam & Jacuzzi in Salgesch – 5 Min. von Siders, 20 Min. von Visp und Sitten. Ab 15 CHF, Privat-Spa 120 CHF. Täglich offen.',
  kicker='Grau draussen? Warm drinnen.', h1='Sauna & Spa bei Siders im Wallis',
  lede='Finnische Sauna, Bio-Sauna, Hammam und Jacuzzi direkt neben unseren Plätzen — dein Rückzugsort nach der Piste, an nebligen Herbsttagen oder nach dem Match.',
  chips=['Ab 15 CHF', 'Mo–Fr 12–23 · Sa–So 9–23 Uhr', 'In 1 Minute gebucht'],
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
  rows=[('1 Std. pro Person','15 CHF'),('2 Std. pro Person','25 CHF'),('3 Std. pro Person','35 CHF'),('Privat-Spa 2 Std. (max. 8 Pers.)','120 CHF'),('10+1 Eintritte','250 CHF'),('1 Monat','150 CHF'),('3 Monate','130 CHF / Monat'),('6 Monate','100 CHF / Monat'),('12 Monate','80 CHF / Monat')],
  prices_note='Einzeleintritte buchst du hier ohne App oder auf Playtomic. Die 10+1 Karte und die Abos für 1, 3, 6 und 12 Monate kaufst du online: Du bekommst deinen persönlichen Spa-Pass per E-Mail und buchst damit direkt hier, ohne App, mit dem Türcode gleich auf dem Bildschirm.',
  pass_cta='Karte oder Abo kaufen', pass_have='Du hast schon einen Spa-Pass?', pass_go='Zu deinem Pass\u00a0→', wa_q='Fragen zum Abo? Schreib uns auf WhatsApp',
  member_cta='Abo per WhatsApp', member_wa='Hola! Ich interessiere mich für ein Spa-Abo.',
  near_h='Gleich um die Ecke', near_p='Unser Spa liegt in Salgesch, zwischen Siders und der Region Leuk — schnell erreichbar nach dem Skitag oder aus dem ganzen Mittelwallis.',
  near=[('Siders (Sierre)','≈ 5 Min.'),('Crans-Montana','≈ 20 Min.'),('Sitten (Sion)','≈ 18 Min.'),('Leuk','≈ 10 Min.')],
  faq_h='Gut zu wissen',
  faq=[('Gibt es eine Sauna in der Nähe von Crans-Montana?','Ja — unser Spa in Salgesch liegt rund 20 Autominuten von Crans-Montana entfernt. Ideal nach dem Skitag: finnische Sauna, Bio-Sauna, Hammam und Jacuzzi ab 15 CHF.'),
       ('Wo gibt es eine Sauna bei Siders oder Sitten?','Das Spa der Rackets Academy liegt in Salgesch, rund 5 Minuten von Siders und 18 Minuten von Sitten. Mo–Fr 12–23 Uhr und am Wochenende 9–23 Uhr geöffnet. Eintritt hier ohne App oder auf Playtomic buchen.'),
       ('Gibt es ein Spa in Sitten (Sion)?','Unser Spa liegt in Salgesch, rund 18 Autominuten von Sitten — Sauna, Bio-Sauna, Hammam und Jacuzzi ab 15 CHF. Unser Padelcenter in Sitten hat kein Spa.'),
       ('Kann man das Spa privat mieten?','Ja. Du kannst das ganze Spa für 2 Stunden für bis zu 8 Personen für 120 CHF mieten — perfekt für Geburtstage oder Team-Abende.'),
       ('Mit Badekleid oder ohne?',"Wie du magst: mit oder ohne Badekleid. Die Sauna hat 8 Plätze, also respektiere bitte die Wahl der anderen. Wichtig: immer auf einem Handtuch sitzen."),
       ('Muss ich ein Handtuch mitbringen?',"Ja, bring bitte dein eigenes Handtuch mit. Vergessen? Vor Ort kannst du eins für 5 CHF mieten."),
       ('Dürfen Kinder mit?',"Im normalen Spa-Betrieb nicht. Kinder kommen nur mit ihren Eltern ins Privat-Spa."),
       ('Darf ich eigene Getränke mitnehmen?',"Bitte keine eigenen Getränke, keine Glasflaschen und keine Dosen. Getränke gibt es bei uns an der Bar.")],
  final_h='Deine Aufwärmrunde wartet.', final_p='Mo–Fr 12–23 · Sa–So 9–23 Uhr · Littenstrasse 30, 3970 Salgesch'),
}

# Spa ohne App (Gutis Entscheide 03./04.12.2026): Formular id=buy-modal-form -> Shop-Apps-Script (formType=spa, Spa.gs)
# -> SumUp-Zahlung im Formular (nav.js) -> Mail an Person und Team; Team trägt innert 2 Std. in Playtomic ein (Gutis Entscheid 04.12.: wirkt wie direkte Buchung,
#    frühester Slot jetzt + 2 Std., Buchungen 21–8 Uhr ab 10 Uhr; Playtomic schickt Bestätigung, RA-Mail den Türcode).
# Preise pro Person wie Playtomic (04.12.2026): 60 Min 15, 120 Min 25, 180 Min 35 CHF (auch in spa-form.js und Spa.gs).
SHOP = 'https://script.google.com/macros/s/AKfycbwLWTwsILcSkAHe9FSKjicU1pUk5s3nxSnS4PQ2Tws2RVejiHjBltJJ8gKpmIe3JLRe/exec'
DUR = [(60, 15), (120, 25), (180, 35)]
F = {
'en': dict(h='Book your spa time', lede='Choose duration, day and time, pay online, done. No account, no app.',
  name='Your name', email='E-mail', email_hint='(for your booking and door code)', phone='Mobile', phone_hint='(if we need to reach you)',
  date='Day', time='Start time', dur='Duration', min='min', hr='h', people='People', today='Today', tomorrow='Tomorrow',
  first='Bookable from 2 hours ahead.', nodays='No times left today, choose another day.',
  pick='Choose a start time', total='Total',
  next_h='What happens after you pay', next=['Within a few minutes: an e-mail from us with your booking.', 'Then: your booking confirmation from Playtomic.', 'And an e-mail from Rackets Academy with the code for the door.'],
  group='5 or more people for 2 hours? The private spa (2 h, up to 8 people) costs 120 CHF in total.',
  btn='Book and pay', pt='Prefer the Playtomic app? Book there →', privacy='Secure payment via SumUp. We only use your details for this booking.'),
'fr': dict(h='Réserve ton créneau spa', lede='Choisis la durée, le jour et l’heure, paie en ligne, c’est fait. Sans compte, sans app.',
  name='Ton nom', email='E-mail', email_hint='(pour ta réservation et le code de la porte)', phone='Mobile', phone_hint='(si on doit te joindre)',
  date='Jour', time='Heure d’arrivée', dur='Durée', min='min', hr='h', people='Personnes', today='Aujourd’hui', tomorrow='Demain',
  first='Réservable à partir de 2 heures à l’avance.', nodays='Plus d’horaire libre aujourd’hui, choisis un autre jour.',
  pick='Choisis une heure', total='Total',
  next_h='Ce qui se passe après le paiement', next=['Dans les minutes qui suivent : un e-mail de notre part avec ta réservation.', 'Ensuite : ta confirmation de réservation de Playtomic.', 'Et un e-mail de la Rackets Academy avec le code de la porte.'],
  group='5 personnes ou plus pour 2 heures ? Le spa privé (2 h, jusqu’à 8 personnes) coûte 120 CHF au total.',
  btn='Réserver et payer', pt='Tu préfères l’app Playtomic ? Réserve là-bas →', privacy='Paiement sécurisé via SumUp. Tes données servent uniquement à cette réservation.'),
'de': dict(h='Spa-Zeit buchen', lede='Dauer, Tag und Zeit wählen, online bezahlen, fertig. Ohne Konto, ohne App.',
  name='Dein Name', email='E-Mail', email_hint='(für Buchung und Türcode)', phone='Handy', phone_hint='(falls wir dich erreichen müssen)',
  date='Tag', time='Startzeit', dur='Dauer', min='Min.', hr='Std.', people='Personen', today='Heute', tomorrow='Morgen',
  first='Buchbar ab 2 Stunden im Voraus.', nodays='Heute ist keine Zeit mehr frei, wähl einen anderen Tag.',
  pick='Wähl eine Startzeit', total='Total',
  next_h='So geht’s nach dem Bezahlen', next=['In den nächsten Minuten: eine E-Mail von uns mit deiner Buchung.', 'Danach: deine Buchungsbestätigung von Playtomic.', 'Und eine E-Mail von der Rackets Academy mit dem Code für die Tür.'],
  group='Ab 5 Personen für 2 Stunden? Das Privat-Spa (2 Std., bis 8 Personen) kostet 120 CHF für alle zusammen.',
  btn='Buchen und bezahlen', pt='Lieber mit der Playtomic-App? Dort buchen →', privacy='Sichere Zahlung über SumUp. Deine Angaben brauchen wir nur für diese Buchung.'),
}
STYLE = """<style id="spa-form-style">
.spa-req{background:var(--paper,#f4f8fc)}
.spa-req .wrap{max-width:640px;text-align:center}
.cform{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:12px;text-align:left;margin-top:8px}
.cform label{display:flex;flex-direction:column;gap:5px;font-size:.85rem;font-weight:700;color:var(--blue-dark)}
.cform[hidden]{display:none}
.cform .full{grid-column:1/-1}
.cform input,.cform select{font:inherit;font-weight:400;font-size:1rem;padding:12px 14px;border:2px solid #d6e6f6;border-radius:14px;background:#fff;color:var(--ink);min-height:50px}
.cform input:focus,.cform select:focus{outline:none;border-color:var(--blue)}
.cform input[readonly]{background:#eef4fa;color:#4a5d72}
.cform .opt{font-weight:400;color:#4a5d72}
.spa-sum{grid-column:1/-1;margin:4px 0 0;font-size:1.05rem;color:var(--ink)}
.spa-sum b{color:var(--blue-dark);font-size:1.25rem}
.spa-sum span{color:#5d7084;font-size:.9rem}
.spa-pay .pay-pane{text-align:left;max-width:480px;margin:0 auto}
.cform button{grid-column:1/-1;justify-self:center;border:0;cursor:pointer;margin-top:6px;font-family:inherit}
.cform .hp{position:absolute;left:-5000px}
.sb-step{grid-column:1/-1;min-width:0;display:flex;flex-direction:column;gap:8px}
.sb-lbl{font-size:.85rem;font-weight:700;color:var(--blue-dark)}
.sb-chips{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.sb-days{display:flex;gap:8px;overflow-x:auto;padding:2px 2px 8px;scroll-snap-type:x proximity;-webkit-overflow-scrolling:touch}
.sb-times{display:grid;grid-template-columns:repeat(auto-fill,minmax(78px,1fr));gap:8px}
.cform .sb-chip{all:unset;box-sizing:border-box;cursor:pointer;text-align:center;background:#fff;border:2px solid #d6e6f6;border-radius:14px;padding:10px 8px;font-family:inherit;font-weight:700;font-size:1rem;color:var(--ink);line-height:1.2;min-height:48px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px}
.cform .sb-chip small{font-weight:400;font-size:.8rem;color:#4a5d72}
.cform .sb-chip:hover{border-color:var(--blue)}
.cform .sb-chip:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
.cform .sb-chip[aria-checked="true"]{background:var(--blue,#0077de);border-color:var(--blue,#0077de);color:#fff}
.cform .sb-chip[aria-checked="true"] small{color:#e6f1fc}
.sb-days .sb-chip{flex:0 0 72px;scroll-snap-align:start}
.sb-days .sb-chip b{font-size:1.3rem}
.sb-first,.sb-empty{margin:0;font-size:.85rem;color:#5d7084}
.sb-stepper{display:flex;align-items:center;gap:14px}
.cform .sb-stepper button{all:unset;cursor:pointer;width:48px;height:48px;border-radius:50%;border:2px solid #d6e6f6;background:#fff;text-align:center;font-size:1.5rem;line-height:44px;color:var(--blue-dark);margin:0}
.cform .sb-stepper button:disabled{opacity:.35;cursor:default}
.sb-stepper output{font-size:1.4rem;font-weight:700;min-width:1.5em;text-align:center;color:var(--ink)}
.sb-next{grid-column:1/-1;background:#fff;border:2px solid #d6e6f6;border-radius:16px;padding:14px 18px;font-size:.95rem;color:var(--ink)}
.sb-next strong{display:block;color:var(--blue-dark);margin-bottom:6px}
.sb-next ol{margin:0;padding-left:1.2em;display:grid;gap:4px}
.sb-err{grid-column:1/-1;color:#c0392b;font-weight:700;margin:0}
.spa-group{grid-column:1/-1;font-size:.9rem;font-weight:600;color:var(--blue-dark)}
.spa-group[hidden]{display:none}
.spa-group a{text-decoration:underline}
.cform-note{font-size:.8rem;color:#5d7084;margin-top:12px}
.cform-ok{background:#eaffd9;border-radius:18px;padding:22px;font-weight:600;color:var(--ink)}
.spa-pt{display:inline-block;margin-top:16px;font-weight:700;color:var(--blue-dark);text-decoration:underline}
@media(max-width:560px){.cform{grid-template-columns:minmax(0,1fr)}}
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
    durs = ''.join(f'<button type="button" class="sb-chip" role="radio" aria-checked="{"true" if m == 120 else "false"}" data-v="{m}">{m // 60} {f["hr"]}<small>{c} CHF</small></button>' for m, c in DUR)
    nxt = ''.join(f'<li>{x}</li>' for x in f['next'])
    return f'''
<section class="spa-hero" style="background-image:url('{img("spa-jacuzzi")}');">
  <div class="spa-hero-shade"></div>
  <div class="wrap spa-hero-inner">
    <p class="spa-kicker">{t['kicker']}</p>
    <h1>{t['h1']}</h1>
    <p class="lede">{t['lede']}</p>
    <div class="spa-chips">{chips}</div>
    <div class="hero-actions">
      <a class="btn btn-green spa-cta" href="#book">{t['cta']}</a>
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
      <a class="btn btn-green" href="#book">{t['cta']}</a>
      <a class="btn" style="background:#fff; color:var(--blue); border:2px solid var(--blue);" href="{PT}" target="_blank" rel="noopener">Playtomic</a>
      <a class="btn" style="background:var(--blue); color:#fff;" href="gift-vouchers.html#spa">{t['pass_cta']}</a>
    </div>
    <p style="text-align:center; margin-top:14px; font-size:0.88rem;">{t['pass_have']} <a href="spa-pass.html" style="color:var(--blue); font-weight:700;">{t['pass_go']}</a><br><a href="{mwa}" target="_blank" rel="noopener" style="color:#045bab;">{t['wa_q']}</a></p>
  </div>
</section>

<section class="section-tight spa-req" id="book">
  <div class="wrap">
    <h2>{f['h']}</h2>
    <div class="spa-pay">
    <form id="buy-modal-form" class="cform" method="POST" action="{SHOP}" target="_blank" novalidate>
      <input type="hidden" name="formType" value="spa">
      <input type="hidden" name="lang" value="{f['lc']}">
      <input type="hidden" name="duration" value="120"><input type="hidden" name="date"><input type="hidden" name="time"><input type="hidden" name="people" value="2">
      <div class="sb-step"><span class="sb-lbl" id="sb-l-dur">{f['dur']}</span><div class="sb-chips" role="radiogroup" aria-labelledby="sb-l-dur">{durs}</div></div>
      <div class="sb-step"><span class="sb-lbl" id="sb-l-day">{f['date']}</span><div class="sb-days" role="radiogroup" aria-labelledby="sb-l-day" data-today="{f['today']}" data-tomorrow="{f['tomorrow']}"></div></div>
      <div class="sb-step"><span class="sb-lbl" id="sb-l-time">{f['time']}</span><div class="sb-times" role="radiogroup" aria-labelledby="sb-l-time"></div><p class="sb-empty" hidden>{f['nodays']}</p></div>
      <div class="sb-step"><span class="sb-lbl" id="sb-l-ppl">{f['people']}</span><div class="sb-stepper" aria-labelledby="sb-l-ppl"><button type="button" data-d="-1" aria-label="−1">−</button><output id="spa-people" aria-live="polite">2</output><button type="button" data-d="1" aria-label="+1">+</button></div></div>
      <label class="full">{f['name']}<input name="buyerName" required maxlength="80" autocomplete="name"></label>
      <label>{f['email']} <span class="opt">{f['email_hint']}</span><input name="buyerEmail" type="email" required autocomplete="email"></label>
      <label>{f['phone']} <span class="opt">{f['phone_hint']}</span><input name="phone" type="tel" required minlength="9" autocomplete="tel" placeholder="+41 79 …"></label>
      <p class="spa-group" hidden><a href="#private">{f['group']}</a></p>
      <p class="spa-sum full">Spa Salgesch, Littenstrasse 30<br><span id="spa-when">{f['pick']}</span><br>{f['total']} <b id="spa-total">50 CHF</b> <span id="spa-calc">(2 × 25 CHF)</span></p>
      <div class="sb-next"><strong>{f['next_h']}</strong><ol>{nxt}</ol></div>
      <p class="sb-err" hidden data-pick="{f['pick']}"></p>
      <input type="hidden" name="source">
      <button class="btn btn-green" type="submit">{f['btn']}</button>
    </form>
    </div>
    <a class="spa-pt" href="{PT}" target="_blank" rel="noopener">{f['pt']}</a>
    <p class="cform-note">{f['privacy']}</p>
  </div>
</section>
<script src="{pre}spa-form.js?v=6" defer></script>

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
    <a class="btn btn-green spa-cta" href="#book">{t['cta']}</a>
  </div>
</section>

'''
for _k in F: F[_k]['lc'] = _k   # Sprache fürs Formular (Fallback ohne JS, Gegenleser G8)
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
       'image': 'https://www.racketsacademy.ch/images/spa/spa-jacuzzi.webp', 'telephone': '+41772780115', 'priceRange': 'CHF 15–120',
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
