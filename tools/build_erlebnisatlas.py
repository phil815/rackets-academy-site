"""Anmeldeseite für Premium-Mitglieder von Erlebnisatlas (Guti 3.12.2026):
15% auf die Padel-Platzmiete Mo–Fr vor 17:30 (ohne Feiertage) in Sion und Salgesch + ein Getränk gratis zur Buchung.
Gebaut nach dem Muster der Anniviers-Seite: Kopf, Menü und Footer werden aus {lang}/anniviers.html übernommen,
nur Kopfdaten, Stil und Inhalt sind eigen. Formular → erlebnisatlas-form.js → eigenes Apps Script «Erlebnisatlas».
Die Seite ist bewusst noindex und nicht in der Sitemap: Erlebnisatlas zeigt den Link nur eingeloggten Premium-Mitgliedern.
Bauen:  python3 tools/build_erlebnisatlas.py && python3 tools/ux_nav.py   (vom Repo-Wurzelordner)"""
import re, urllib.parse

BASE = 'https://www.racketsacademy.ch/'
HERO = 'images/photos/events-friends'
WA_NR = '41762914369'

L = {
 'de': dict(
  title='Erlebnisatlas Premium: -15% auf Padel | Rackets Academy',
  desc='Für Premium-Mitglieder von Erlebnisatlas: 15% Rabatt auf die Padel-Platzmiete in der Rackets Academy Sion und Salgesch, Montag bis Freitag vor 17:30 Uhr (ohne Feiertage), plus ein Getränk gratis.',
  locale='de_CH', tag='Für Premium-Mitglieder von Erlebnisatlas',
  h1='-15% auf Padel, unter der Woche',
  lede='Als Premium-Mitglied von Erlebnisatlas spielst du Padel in der Rackets Academy in Sion und Salgesch 15% günstiger: Montag bis Freitag vor 17:30 Uhr, ausser an Feiertagen. Dazu bekommst du ein Getränk gratis.',
  cta='Rabatt aktivieren',
  facts=[('-15%', 'auf die Padel-Platzmiete'), ('Mo–Fr', 'vor 17:30 Uhr, ohne Feiertage'), ('+1 Getränk', 'gratis zur Buchung')],
  warn_h='Wichtig: dieselbe E-Mail wie bei Playtomic',
  warn='Melde dich mit der E-Mail-Adresse an, mit der du bei Playtomic buchst. Nur so können wir den Rabatt deinem Konto zuordnen. Noch kein Playtomic-Konto? Erstell es gratis in der App, mit derselben E-Mail.',
  how='So funktioniert\'s',
  steps=[('1 · Anmelden', 'Formular unten ausfüllen, mit deiner Playtomic-E-Mail. Dauert 1 Minute.'),
         ('2 · Wir schalten frei', 'Wir hinterlegen den Rabatt in deinem Playtomic-Konto, meist innert 1–2 Arbeitstagen. Ab dann gilt er 12 Monate. Du bekommst eine Bestätigung per Mail.'),
         ('3 · Im Voraus buchen', 'Reservier deinen Padel-Platz vorher auf Playtomic, Montag bis Freitag vor 17:30 Uhr (ohne Feiertage). Der Rabatt wird automatisch abgezogen. Das Getränk bekommst du vor Ort.')],
  form_h='Rabatt aktivieren',
  form_lede='Eine Anmeldung pro Person. Der Rabatt gilt 12 Monate ab Freischaltung.',
  f_first='Vorname', f_last='Nachname', f_email='E-Mail (wie bei Playtomic)', f_phone='Telefon',
  f_loc='Wo spielst du?', locs=[('Beide', 'Sion und Salgesch'), ('Sion', 'Sion'), ('Salgesch', 'Salgesch')],
  f_lang='Sprache', f_member='Ich bin Premium-Mitglied von Erlebnisatlas.',
  ok='Danke! Wir haben deine Anmeldung erhalten und schalten deinen 15%-Rabatt in Playtomic frei, meist innert 1–2 Arbeitstagen. Eine Bestätigung kommt per Mail. Ab dann gilt der Rabatt 12 Monate.',
  ok_wa='Fast geschafft: WhatsApp hat sich mit deinen Angaben geöffnet. Bitte schick die Nachricht dort ab, erst dann ist deine Anmeldung bei uns.',
  privacy='Deine Daten verwenden wir nur, um den Rabatt freizuschalten.',
  wa_txt='Hola! Ich habe eine Frage zum Erlebnisatlas-Rabatt.', wa_link='Fragen? Schreib uns auf WhatsApp',
  where='Wo du spielst', daily='Täglich 07:00–23:30 Uhr', book='Platz buchen',
  sion='Route de Préjeux 16, 1950 Sion', salg='Littenstrasse 30, 3970 Salgesch',
  sion_sp='Padel', salg_sp='Padel'),
 'fr': dict(
  title='Erlebnisatlas Premium : -15% sur le padel | Rackets Academy',
  desc='Pour les membres Premium d\'Erlebnisatlas : 15% de réduction sur la location de terrain de padel à la Rackets Academy Sion et Salgesch, du lundi au vendredi avant 17h30 (hors jours fériés), plus une boisson offerte.',
  locale='fr_CH', tag='Pour les membres Premium d\'Erlebnisatlas',
  h1='-15% sur le padel, en semaine',
  lede='Membre Premium d\'Erlebnisatlas ? Tu joues au padel 15% moins cher à la Rackets Academy de Sion et de Salgesch, du lundi au vendredi avant 17h30, sauf les jours fériés. Et une boisson t\'est offerte.',
  cta='Activer ma réduction',
  facts=[('-15%', 'sur la location du terrain de padel'), ('Lu–Ve', 'avant 17h30, hors jours fériés'), ('+1 boisson', 'offerte avec ta réservation')],
  warn_h='Important : le même e-mail que sur Playtomic',
  warn='Inscris-toi avec l\'adresse e-mail que tu utilises pour réserver sur Playtomic. Sinon on ne peut pas lier la réduction à ton compte. Pas encore de compte Playtomic ? Crée-le gratuitement dans l\'app, avec le même e-mail.',
  how='Comment ça marche',
  steps=[('1 · Inscription', 'Remplis le formulaire ci-dessous avec ton e-mail Playtomic. Ça prend 1 minute.'),
         ('2 · On active', 'On ajoute la réduction à ton compte Playtomic, en général sous 1 à 2 jours ouvrables. Elle est ensuite valable 12 mois. Tu reçois une confirmation par e-mail.'),
         ('3 · Réserve à l\'avance', 'Réserve ton terrain de padel à l\'avance sur Playtomic, du lundi au vendredi avant 17h30 (hors jours fériés). La réduction est déduite automatiquement. La boisson, tu la reçois sur place.')],
  form_h='Activer ma réduction',
  form_lede='Une inscription par personne. La réduction est valable 12 mois dès l\'activation.',
  f_first='Prénom', f_last='Nom', f_email='E-mail (le même que sur Playtomic)', f_phone='Téléphone',
  f_loc='Où joues-tu ?', locs=[('Beide', 'Sion et Salgesch'), ('Sion', 'Sion'), ('Salgesch', 'Salgesch')],
  f_lang='Langue', f_member='Je suis membre Premium d\'Erlebnisatlas.',
  ok='Merci ! On a bien reçu ton inscription et on active ta réduction de 15% dans Playtomic, en général sous 1 à 2 jours ouvrables. Tu recevras une confirmation par e-mail. La réduction est ensuite valable 12 mois.',
  ok_wa='Presque fini : WhatsApp s\'est ouvert avec tes infos. Envoie le message là-bas, c\'est seulement à ce moment-là que ton inscription nous arrive.',
  privacy='On utilise tes données uniquement pour activer la réduction.',
  wa_txt='Hola ! J\'ai une question sur la réduction Erlebnisatlas.', wa_link='Une question ? Écris-nous sur WhatsApp',
  where='Où tu joues', daily='Tous les jours 07h00–23h30', book='Réserver un terrain',
  sion='Route de Préjeux 16, 1950 Sion', salg='Littenstrasse 30, 3970 Salgesch',
  sion_sp='Padel', salg_sp='Padel'),
 'en': dict(
  title='Erlebnisatlas Premium: 15% off padel | Rackets Academy',
  desc='For Erlebnisatlas Premium members: 15% off padel court rental at Rackets Academy Sion and Salgesch, Monday to Friday before 5:30 pm (excluding public holidays), plus a free drink.',
  locale='en_GB', tag='For Erlebnisatlas Premium members',
  h1='15% off padel on weekdays',
  lede='As an Erlebnisatlas Premium member you play padel 15% cheaper at Rackets Academy in Sion and Salgesch, Monday to Friday before 5:30 pm, except on public holidays. And you get a free drink.',
  cta='Activate my discount',
  facts=[('-15%', 'on padel court rental'), ('Mon–Fri', 'before 5:30 pm, no public holidays'), ('+1 drink', 'free with your booking')],
  warn_h='Important: use the same email as on Playtomic',
  warn='Sign up with the email address you use to book on Playtomic. Otherwise we can\'t link the discount to your account. No Playtomic account yet? Create one for free in the app, with the same email.',
  how='How it works',
  steps=[('1 · Sign up', 'Fill in the form below with your Playtomic email. Takes 1 minute.'),
         ('2 · We activate it', 'We add the discount to your Playtomic account, usually within 1–2 working days. It is then valid for 12 months. You get a confirmation by email.'),
         ('3 · Book ahead', 'Book your padel court in advance on Playtomic, Monday to Friday before 5:30 pm (excluding public holidays). The discount is applied automatically. You get your drink on site.')],
  form_h='Activate my discount',
  form_lede='One sign-up per person. The discount is valid for 12 months from activation.',
  f_first='First name', f_last='Last name', f_email='Email (same as on Playtomic)', f_phone='Phone',
  f_loc='Where do you play?', locs=[('Beide', 'Sion and Salgesch'), ('Sion', 'Sion'), ('Salgesch', 'Salgesch')],
  f_lang='Language', f_member='I am an Erlebnisatlas Premium member.',
  ok='Thanks! We\'ve received your sign-up and will activate your 15% discount in Playtomic, usually within 1–2 working days. You\'ll get a confirmation by email. The discount is then valid for 12 months.',
  ok_wa='Almost done: WhatsApp has opened with your details. Please send the message there, only then does your sign-up reach us.',
  privacy='We only use your data to activate the discount.',
  wa_txt='Hola! I have a question about the Erlebnisatlas discount.', wa_link='Questions? Message us on WhatsApp',
  where='Where you play', daily='Daily 7:00 am–11:30 pm', book='Book a court',
  sion='Route de Préjeux 16, 1950 Sion', salg='Littenstrasse 30, 3970 Salgesch',
  sion_sp='Padel', salg_sp='Padel'),
}
LANGS = [('de', 'Deutsch'), ('fr', 'Français'), ('en', 'English')]

STYLE = '''<style>
.cform{display:grid;grid-template-columns:1fr 1fr;gap:12px;text-align:left;margin-top:8px}
.cform label{display:flex;flex-direction:column;gap:5px;font-size:.85rem;font-weight:700;color:var(--blue-dark)}
.cform[hidden]{display:none}
.cform .full{grid-column:1/-1}
.cform input,.cform select{font:inherit;font-weight:400;font-size:1rem;padding:12px 14px;border:2px solid #d6e6f6;border-radius:14px;background:#fff;color:var(--ink)}
.cform input:focus,.cform select:focus{outline:none;border-color:var(--blue)}
.cform label.check{flex-direction:row;align-items:flex-start;gap:10px;font-weight:600;font-size:.95rem;color:var(--ink)}
.cform label.check input{width:22px;height:22px;padding:0;margin:1px 0 0;flex:none;accent-color:var(--blue)}
.cform button{grid-column:1/-1;justify-self:center;border:0;cursor:pointer;margin-top:6px}
.cform .hp{position:absolute;left:-5000px}
.cform-note{font-size:.8rem;color:#5d7084;margin-top:12px}
.cform-ok{background:#eaffd9;border-radius:18px;padding:22px;font-weight:600;color:var(--ink)}
.v2 .ea-hero{position:relative;background:linear-gradient(170deg,rgba(11,26,43,.62) 0%,rgba(0,119,222,.55) 100%),url('%(hero)s.webp') center 38%/cover}
@media(max-width:700px){.v2 .ea-hero{background-image:linear-gradient(170deg,rgba(11,26,43,.62) 0%,rgba(0,119,222,.6) 100%),url('%(hero)s.jpg') !important}}
.ea-tag{display:inline-block;background:#fff;color:#0b1a2b;font-weight:700;font-size:.9rem;padding:7px 14px;border-radius:999px}
.ea-hero h1{margin-top:16px}
.ea-facts{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:-40px auto 0;max-width:760px;position:relative;z-index:2}
.ea-facts div{background:#fff;border-radius:18px;padding:18px 12px;text-align:center;border-top:4px solid var(--blue,#0077de);box-shadow:0 14px 32px rgba(11,26,43,.12)}
.ea-facts b{display:block;font-size:clamp(1.3rem,3.4vw,1.9rem);color:var(--blue-dark);font-weight:800;line-height:1.1}
.ea-facts span{font-size:.85rem;color:#4a5d72}
.ea-warn{max-width:760px;margin:22px auto 0;background:#e8f3ff;border-left:5px solid var(--blue,#0077de);border-radius:14px;padding:16px 18px}
.ea-warn h2{font-size:1.05rem;margin:0 0 6px;color:var(--blue-dark)}
.ea-warn p{margin:0;color:var(--ink)}
.ea-steps .card h3{color:var(--blue-dark)}
.ea-places{display:grid;grid-template-columns:1fr 1fr;gap:16px;max-width:760px;margin:0 auto}
.ea-places .card p{margin:.3em 0}
.ea-places .tag{font-size:.85rem;font-weight:700;color:var(--blue)}
@media(max-width:560px){.cform,.ea-places{grid-template-columns:1fr}.ea-facts{gap:8px;margin-top:-30px}.ea-facts div{padding:14px 6px}.ea-facts span{font-size:.75rem}}
</style>'''


def body(lang, t, pre):
    facts = ''.join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in t['facts'])
    steps = ''.join(f'<div class="card"><h3>{h}</h3><p>{p}</p></div>' for h, p in t['steps'])
    locs = ''.join(f'<option value="{v}">{n}</option>' for v, n in t['locs'])
    langs = ''.join(f'<option value="{v}"{" selected" if v == lang else ""}>{n}</option>' for v, n in LANGS)
    wa = f'https://wa.me/{WA_NR}?text=' + urllib.parse.quote(t['wa_txt'])
    return f'''
<section class="hero ea-hero">
  <span class="ball b1"></span><span class="ball b2"></span>
  <div class="wrap hero-inner">
    <span class="ea-tag">{t['tag']}</span>
    <h1>{t['h1']}</h1>
    <p class="lede">{t['lede']}</p>
    <div class="hero-actions" style="display:flex;gap:14px;flex-wrap:wrap;"><a class="btn btn-green" href="#apply">{t['cta']}</a></div>
  </div>
</section>
<div class="wrap">
  <div class="ea-facts">{facts}</div>
  <div class="ea-warn"><h2>{t['warn_h']}</h2><p>{t['warn']}</p></div>
</div>

<section class="section-tight ea-steps">
  <div class="wrap">
    <h2 style="text-align:center;">{t['how']}</h2>
    <div class="grid-3">{steps}</div>
  </div>
</section>

<section id="apply" class="section-tight" style="background:var(--paper);">
  <div class="wrap" style="max-width:640px; text-align:center;">
    <h2>{t['form_h']}</h2>
    <p class="section-lede" style="margin-left:auto; margin-right:auto;">{t['form_lede']}</p>
    <form id="erlebnisatlas-form" class="cform" novalidate>
      <label>{t['f_first']}<input name="first_name" required autocomplete="given-name"></label>
      <label>{t['f_last']}<input name="last_name" required autocomplete="family-name"></label>
      <label class="full">{t['f_email']}<input name="email" type="email" required autocomplete="email"></label>
      <label class="full">{t['f_phone']}<input name="phone" type="tel" required autocomplete="tel" placeholder="+41 79 …"></label>
      <label>{t['f_loc']}<select name="location" required>{locs}</select></label>
      <label>{t['f_lang']}<select name="lang" required>{langs}</select></label>
      <label class="full check"><input type="checkbox" name="premium" value="ja" required>{t['f_member']}</label>
      <input type="hidden" name="source">
      <input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
      <button class="btn btn-green" type="submit">{t['cta']}</button>
    </form>
    <p id="erlebnisatlas-form-ok" class="cform-ok" hidden>{t['ok']}</p>
    <p id="erlebnisatlas-form-wa" class="cform-ok" hidden>{t['ok_wa']}</p>
    <p class="cform-note">{t['privacy']}<br><a href="{wa}" target="_blank" rel="noopener" style="text-decoration:underline;">{t['wa_link']}</a></p>
  </div>
</section>

<section class="section-tight">
  <div class="wrap">
    <h2 style="text-align:center;">{t['where']}</h2>
    <div class="ea-places"><div class="card"><h3>Sion</h3><p class="tag">{t['sion_sp']}</p><p>{t['sion']}</p><p>{t['daily']}</p></div><div class="card"><h3>Salgesch</h3><p class="tag">{t['salg_sp']}</p><p>{t['salg']}</p><p>{t['daily']}</p></div></div>
    <p style="text-align:center;margin-top:22px;"><a class="btn btn-green" href="book.html" data-pick="court">{t['book']}</a></p>
  </div>
</section>
<script src="{pre}erlebnisatlas-form.js?v=3" defer></script>

'''


def build(lang):
    t = L[lang]
    pre = '' if lang == 'en' else '../'
    src = ('' if lang == 'en' else lang + '/') + 'anniviers.html'
    out = ('' if lang == 'en' else lang + '/') + 'erlebnisatlas.html'
    s = open(src, encoding='utf-8').read()
    url = BASE + out
    # Inhalt zwischen Header und Footer ersetzen
    a = s.index('</header>\n</div>\n') + len('</header>\n</div>\n')
    b = s.index('<footer>')
    s = s[:a] + body(lang, t, pre) + s[b:]
    # Stil
    s = re.sub(r'<style>.*?</style>', lambda m: STYLE.replace('%(hero)s', BASE + HERO), s, count=1, flags=re.S)
    # Kopfdaten
    s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % t['title'], s, count=1)
    s = re.sub(r'(<meta (?:name|property)="(?:description|og:description)" content=")[^"]*"', lambda m: m.group(1) + t['desc'] + '"', s)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*"', lambda m: m.group(1) + t['title'] + '"', s)
    s = re.sub(r'(<meta property="og:image" content=")[^"]*"', lambda m: m.group(1) + BASE + HERO + '.jpg"', s)
    s = s.replace('anniviers.html', 'erlebnisatlas.html')
    if 'name="robots"' not in s:
        s = s.replace('<link rel="canonical"', '<meta name="robots" content="noindex">\n<link rel="canonical"', 1)
    assert 'anniviers' not in s.lower(), (out, [m.start() for m in re.finditer('anniviers', s.lower())][:3])
    open(out, 'w', encoding='utf-8').write(s)
    print('geschrieben:', out)


if __name__ == '__main__':
    for lang in L:
        build(lang)
