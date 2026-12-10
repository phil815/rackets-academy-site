"""Ski &Padel (EN/FR/DE): Wochenenden auf der fertigen Seite nachführen. Stand 10.12.2026.

Die Seite selbst (Texte, Preise, Anzahlung, Storno, Bilder, FAQ) ist die Quelle und wird direkt bzw. mit
tools/ux_ski.py gepflegt. Dieses Skript ändert NUR:
  1. die Kacheln unter "1. Wochenende wählen" (buchbare Wochenenden aus CAMPS, privat reservierte aus PRIVATE),
  2. die Event-Einträge in den Google-Daten (JSON-LD id="ld-camps"), nur für die buchbaren Wochenenden.
Alles andere bleibt Byte für Byte. Idempotent: ein zweiter Lauf ändert nichts.
Das alte Vollbau-Skript liegt in tools/archiv/ und darf nicht mehr laufen.

Daten aus dem Kalender "Events - Salgesch". campId muss gleich heissen wie im Shop (Camps.gs).
Neues buchbares Wochenende: hier UND in Camps.gs eintragen.
Run from the repo root: python3 tools/build_camps.py && python3 tools/ux_nav.py"""
import json, re

CAMPS = [('ski-padel-2027-02-18', 18, 21), ('ski-padel-2027-02-25', 25, 28)]
# Von einer privaten Gruppe reserviert (echte Buchung, Guti 10.12.2026): sichtbar als ausgebucht, nicht wählbar, nicht im JSON-LD.
PRIVATE = [('ski-padel-2027-02-11', 11, 14)]

T = {
  'en': dict(file='ski-and-padel.html', mon='Feb', dlabel='Thu {a} – Sun {b} Feb 2027',
             dsub='Thursday to Sunday · 3 nights · 3 ski days', priv='Sold out · private group'),
  'fr': dict(file='fr/ski-and-padel.html', mon='fév', dlabel='Jeu {a} – dim {b} février 2027',
             dsub='Du jeudi au dimanche · 3 nuits · 3 jours de ski', priv='Complet · groupe privé'),
  'de': dict(file='de/ski-and-padel.html', mon='Feb', dlabel='Do {a}. – So {b}. Februar 2027',
             dsub='Donnerstag bis Sonntag · 3 Nächte · 3 Skitage', priv='Ausgebucht · private Gruppe'),
}


def tiles(t):
    out = ''.join(f'''
        <label class="camp-opt camp-private">
          <input type="radio" name="camp" value="{cid}" disabled>
          <span class="camp-tile camp-ticket" style="background:#f3f6f9; opacity:1;">
            <span class="camp-day" style="background:#5f6b77;"><b>{a}</b><small>{t['mon']}</small></span>
            <strong>{t['dlabel'].format(a=a, b=b)}</strong>
            <span class="camp-spots" style="color:#a93226;">{t['priv']}</span>
          </span>
        </label>''' for cid, a, b in PRIVATE)
    out += ''.join(f'''
        <label class="camp-opt">
          <input type="radio" name="camp" value="{cid}" data-label="{t['dlabel'].format(a=a, b=b)}"{' checked' if i == 0 else ''}>
          <span class="camp-tile camp-ticket">
            <span class="camp-day"><b>{a}</b><small>{t['mon']}</small></span>
            <strong>{t['dlabel'].format(a=a, b=b)}</strong>
            <span class="camp-spots">{t['dsub']}</span>
          </span>
        </label>''' for i, (cid, a, b) in enumerate(CAMPS))
    return out + '\n    '


for lang, t in T.items():
    f = t['file']
    s = open(f, encoding='utf-8').read()
    # 1. Kacheln
    m = re.search(r'(<div class="camp-dates">)(.*?)(</div>\s*<p class="camp-step">)', s, re.S)
    assert m and s.count('<div class="camp-dates">') == 1, f
    s = s[:m.start(2)] + tiles(t) + s[m.end(2):]
    # 2. JSON-LD: Event-Einträge aus dem ersten bestehenden Event als Vorlage
    m = re.search(r'(<script type="application/ld\+json" id="ld-camps">)(.*?)(</script>)', s, re.S)
    assert m, f
    ld = json.loads(m.group(2))
    events = [g for g in ld['@graph'] if g.get('@type') == 'Event']
    rest = [g for g in ld['@graph'] if g.get('@type') != 'Event']
    assert events, f
    tpl = events[0]
    new = []
    for cid, a, b in CAMPS:
        e = json.loads(json.dumps(tpl))
        e['name'] = 'Ski &Padel — ' + t['dlabel'].format(a=a, b=b)
        e['startDate'] = '2027-02-%02dT18:00:00+01:00' % a
        e['endDate'] = '2027-02-%02dT18:00:00+01:00' % b
        new.append(e)
    ld['@graph'] = new + rest
    s = s[:m.start(2)] + json.dumps(ld, ensure_ascii=False) + s[m.end(2):]
    old = open(f, encoding='utf-8').read()
    if s != old:
        open(f, 'w', encoding='utf-8').write(s)
        print(f, 'geändert')
    else:
        print(f, 'unverändert')
