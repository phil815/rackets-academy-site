import sys
# DE -> (FR, EN); longest strings first
M=[
("Spa-Gutscheine und die 10+1 Karte gelten 24 Monate. Abos bezahlst du einmal, sie beginnen mit der ersten Buchung (eine Spa-Zeit pro Tag). Nach dem Kauf bekommst du per E-Mail einen persönlichen Link: Damit buchst du hier auf der Website, ohne App. Stornieren bis 24 Std. vorher, den Türcode schicken wir dir 24 Std. vor dem Termin per E-Mail.",
 "Les bons spa et la carte 10+1 sont valables 24 mois. Les abos se paient en une fois et commencent à la première réservation (un créneau spa par jour). Après l’achat, tu reçois par e-mail un lien personnel : avec lui, tu réserves ici sur le site, sans app. Annulation jusqu’à 24 h avant, on t’envoie le code de la porte par e-mail 24 h avant ton créneau.",
 "Spa vouchers and the 10+1 card are valid for 24 months. Memberships are paid once and start with the first booking (one spa time per day). After buying, you get a personal link by email: with it you book right here on the website, no app. Cancel up to 24 hours before; we email you the door code 24 hours before your time."),
("Ein Gutschein gilt für eine Person und ein Spiel zu jeder Zeit, auch abends und am Wochenende (Wert 20 CHF). Du bekommst ihn per E-Mail, eingelöst wird er als Code bei der Buchung in Playtomic.",
 "Un bon vaut pour une personne et une partie à n’importe quelle heure, soirs et week-ends compris (valeur 20 CHF). Tu le reçois par e-mail ; il s’utilise comme code lors de la réservation sur Playtomic.",
 "One voucher covers one person for one game at any time, evenings and weekends included (worth 20 CHF). You get it by email; it is redeemed as a code when booking in Playtomic."),
("Kurs-Gutscheine sind Playtomic-Codes für eine Trainingslektion mit unseren Coaches. Privatlektion: 60 Minuten, eine Person mit einem unserer Coaches, vor 17 Uhr 90 CHF, ab 17 Uhr 100 CHF.",
 "Les bons cours sont des codes Playtomic pour une séance d’entraînement avec nos coachs. Cours privé : 60 minutes, une personne avec l’un de nos coachs, 90 CHF avant 17h, 100 CHF dès 17h.",
 "Class vouchers are Playtomic codes for one coaching session with our coaches. Private lesson: 60 minutes, one person with one of our coaches, 90 CHF before 5pm, 100 CHF from 5pm."),
("Die beschenkte Person wählt ihr Modell selbst und kann es vorher testen. Einlösbar an der Theke in Salgesch oder Sion, 2 Jahre gültig.",
 "La personne choisit elle-même son modèle et peut le tester avant. Valable au comptoir à Salgesch ou Sion, pendant 2 ans.",
 "The recipient picks the model and can test it first. Redeemable at the counter in Salgesch or Sion, valid for 2 years."),
("So funktionieren die Gutscheine","Comment fonctionnent les bons","How the vouchers work"),
("<b>Padel spielen:</b>","<b>Jouer au padel :</b>","<b>Play padel:</b>"),("<b>Spa:</b>","<b>Spa :</b>","<b>Spa:</b>"),("<b>Coaching:</b>","<b>Coaching :</b>","<b>Coaching:</b>"),("<b>Schläger:</b>","<b>Raquettes :</b>","<b>Rackets:</b>"),
("(dein Spa-Pass-Link kommt hierhin)","(ton lien spa pass arrivera ici)","(your spa pass link will be sent here)"),
("(optional, steht in der Mail mit dem Spa-Pass)","(optionnel, figure dans l’e-mail avec le spa pass)","(optional, shown in the spa pass email)"),
(" CHF einmalig"," CHF en une fois"," CHF paid once"),
("'× Privatlektion 60 Min. · '","'× Cours privé 60 min · '","'× Private lesson 60 min · '"),
("'× Kurs-Gutschein '","'× Bon cours '","'× Class voucher '"),
("' Min.'","' min'","' min'"),
("' Gutscheine'","' bons'","' vouchers'"),("' Gutschein'","' bon'","' voucher'"),
("Privat-Spa-Gutschein · bis 8 Personen, 2 Std.","Bon spa privatif · jusqu’à 8 personnes, 2 h","Private spa voucher · up to 8 people, 2 h"),
("Spa-Gutschein · 1 Person, 2 Std.","Bon spa · 1 personne, 2 h","Spa voucher · 1 person, 2 h"),
("Spa-Gutschein · 2 Personen, 2 Std.","Bon spa · 2 personnes, 2 h","Spa voucher · 2 people, 2 h"),
("Spa-Abo 12 Monate","Abo spa 12 mois","Spa pass 12 months"),("Spa-Abo 6 Monate","Abo spa 6 mois","Spa pass 6 months"),
("Spa-Abo 3 Monate","Abo spa 3 mois","Spa pass 3 months"),("Spa-Abo 1 Monat","Abo spa 1 mois","Spa pass 1 month"),
("Abo 12 Monate","Abo 12 mois","12-month pass"),("Abo 6 Monate","Abo 6 mois","6-month pass"),
("Abo 3 Monate","Abo 3 mois","3-month pass"),("Abo 1 Monat","Abo 1 mois","1-month pass"),
("Spa 10+1 Karte","Carte spa 10+1","Spa 10+1 card"),("10+1 Karte","Carte 10+1","10+1 card"),
("Padel-Gutschein · 11 Spiele","Bon padel · 11 parties","Padel voucher · 11 games"),
("Padel-Gutschein · 23 Spiele","Bon padel · 23 parties","Padel voucher · 23 games"),
("Padel-Gutschein · 5 Spiele","Bon padel · 5 parties","Padel voucher · 5 games"),
("Padel-Gutschein · 1 Spiel","Bon padel · 1 partie","Padel voucher · 1 game"),
("3 Spiele gratis","3 parties offertes","3 games free"),("1 Spiel gratis","1 partie offerte","1 game free"),
("11 Spiele","11 parties","11 games"),("23 Spiele","23 parties","23 games"),("5 Spiele","5 parties","5 games"),
(">1 Spiel<",">1 partie<",">1 game<"),
("5 % Rabatt","5 % de rabais","5% off"),("5 Codes à 20 CHF","5 codes de 20 CHF","5 codes worth 20 CHF"),("1 Code à 20 CHF","1 code de 20 CHF","1 code worth 20 CHF"),("Wert 105 CHF","Valeur 105 CHF","Worth 105 CHF"),
("für 10 bezahlen","10 payées","pay for 10"),("für 20 bezahlen","20 payées","pay for 20"),
("Am beliebtesten","Le plus choisi","Most popular"),("Bester Wert","Meilleure valeur","Best value"),
("Spa für 1","Spa pour 1","Spa for 1"),("Spa für 2","Spa pour 2","Spa for 2"),
("bis 8 Personen, 2 Std.","jusqu’à 8 personnes, 2 h","up to 8 people, 2 h"),
("2 Personen, 2 Std.","2 personnes, 2 h","2 people, 2 h"),("1 Person, 2 Std.","1 personne, 2 h","1 person, 2 h"),
("Privat-Spa","Spa privatif","Private spa"),("ab 15 CHF p. P.","dès 15 CHF par pers.","from 15 CHF per person"),
("11 Eintritte à 2 Std.","11 entrées de 2 h","11 visits of 2 h"),("1 Eintritt gratis","1 entrée offerte","1 visit free"),
("unbegrenzt Spa","spa illimité","unlimited spa"),("/ Monat","/ mois","/ month"),
("spare 13 %","économise 13 %","save 13%"),("spare 33 %","économise 33 %","save 33%"),("spare 47 %","économise 47 %","save 47%"),
("Kurs 60 Min.","Cours 60 min","Class 60 min"),("Kurs 90 Min.","Cours 90 min","Class 90 min"),
("1 Kurslektion","1 cours collectif","1 group class"),("50 % mehr Zeit","50 % de temps en plus","50% more time"),
("60 Min., vor 17 Uhr","60 min, avant 17h","60 min, before 5 pm"),("60 Min., ab 17 Uhr","60 min, dès 17h","60 min, from 5 pm"),
("'Vor 17 Uhr'","'Avant 17h'","'Before 5 pm'"),("'Ab 17 Uhr'","'Dès 17h'","'From 5 pm'"),
("Privatlektion","Cours privé","Private lesson"),
("Racket-Gutschein","Bon raquette","Racket voucher"),("Guthaben im Shop","Crédit au shop","Shop credit"),
("Betrag 50–1000 CHF","Montant 50–1000 CHF","Amount 50–1000 CHF"),("Betrag in CHF","Montant en CHF","Amount in CHF"),
('aria-label="Anzahl"','aria-label="Quantité"','aria-label="Quantity"'),
("Jetzt kaufen","Acheter","Buy Now"),
("Padel spielen","Jouer au padel","Play padel"),(">Schläger<",">Raquettes<",">Rackets<"),('alt="Schläger"','alt="Raquettes"','alt="Rackets"'),
("Kategorie","Catégorie","Category"),(">Alle<",">Tous<",">All<"),("Sortieren","Trier par","Sort by"),
("Empfohlen","Recommandé","Recommended"),("Preis aufsteigend","Prix croissant","Price: low to high"),("Preis absteigend","Prix décroissant","Price: high to low"),
("Farbstufen: weiss < hellblau < blau < navy","Farbstufen: weiss < hellblau < blau < navy","Farbstufen: weiss < hellblau < blau < navy"),
]
lang=sys.argv[1]; src=open(sys.argv[2]).read(); dst=sys.argv[3]
a=src.index('<section id="vouchers"'); b=src.index('</section>',src.index('</script>',a))+len('</section>')
sec=src[a:b]; i=1 if lang=='fr' else 2
for row in M: sec=sec.replace(row[0],row[i])
if lang=='en': sec=sec.replace('../images/','images/')
d=open(dst).read()
a2=d.index('<section id="vouchers"'); b2=d.index('</section>',a2)+len('</section>')
open(dst,'w').write(d[:a2]+sec+d[b2:])
# leftover German check
import re
txt=re.sub(r'<style>.*?</style>','',sec,flags=re.S)
for w in ['Spiel','Gutschein','Monat','Person','Std.','Uhr','Kurs','bezahlen','Betrag','gratis','Anzahl','kaufen','Wert ','spare','für']:
    if w in txt and not (w=='gratis' and lang!='de'): print('LEFT',lang,w)
