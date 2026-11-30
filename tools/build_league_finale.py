#!/usr/bin/env python3
"""Finale Rivella League (29.11.2026): Programm + Preise auf rivella-league.html (EN/FR/DE).

Setzt den Block zwischen <!-- finale:start --> und <!-- finale:end --> direkt vor das Live-Widget.
Erneut laufen lassen ersetzt den Block. Aufruf im Repo-Root: python3 tools/build_league_finale.py
"""
import re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Programm (Update 28.11.2026 nachmittags: A5, A11, A20, Match 18/19/20 heute gespielt;
# alle übrigen Spiele; vor 10:00 nur 2 Plätze, danach 3; alles ab 10:00 auf 3 Plätzen, A17 11:15; Match 23 nur wenn Damian/Nicola Match 14 gewinnen). Namen eingetragen, wo schon bekannt.
# (Zeit, [Zelle]) Zelle: ('p', Plätze, Art, Team1, Team2) mit Art '' / 'f' (Final 17/18) / 'gf' (grosser Final)
#                        ('m', Match, Runde, Team1, Team2, hervorheben?)   ('e',) = Platz frei
# W:/L: vor einem Match = Sieger/Verlierer dieses Matches (wird pro Sprache übersetzt)
SCHEDULE = [
    ('10:00', [('m', 'A11', ('', '17–24'), 'Mario / Ricardo', 'Rafael / Pedro', False),
               ('m', 'A19', ('semi', '21–24'), 'Theo / Laurent', 'Fabio / David', False),
               ('m', '14', ('semi', '9–12'), 'Tiago / Alex', 'Damian / Nicola🔄 (Allen)', False)]),
    ('11:15', [('m', 'A17', ('semi', '17–20'), 'Johnny / Cristhian', 'Cyril🔄 / Maxime', True),
               ('m', 'A21', ('semi', '25–28'), 'Sebastiano / Nolan🔄', 'Noam / Kevin', False),
               ('m', 'A22', ('semi', '25–28'), 'Karim / Keynan', 'Nuno / Elio', False)]),
    ('12:30', [('m', '23', ('semi', '9–12'), 'Damian🔄 / Nicola (François)', 'Lucien / Pablo', False),
               ('m', 'A18', ('semi', '17–20'), 'W:A11', 'Kilian / Ruben', False),
               ('m', 'A20', ('semi', '21–24'), 'L:A11', 'Thomas / Mathieu', False)]),
    ('13:45', [('p', '5/6', '', 'Maxime🔄 / Cyril', 'Jonathan / Arnaud'), ('p', '7/8', '', 'David / Yohan', 'Steven / Patrick'), ('p', '25/26', '', 'W:A21', 'W:A22')]),
    ('15:00', [('p', '9/10', '', 'W:14', 'W:23'), ('p', '21/22', '', 'W:A19', 'W:A20'), ('p', '23/24', '', 'L:A19', 'L:A20')]),
    ('16:15', [('p', '17/18', 'f', 'W:A17', 'W:A18'), ('p', '19/20', '', 'L:A17', 'L:A18'), ('p', '3/4', '', 'Phil / Patrick🔄', 'Benjamin / Pablo')]),
    ('17:30', [('p', '1/2', 'gf', 'Aude / Alexandre', 'Loic / Michelle'), ('p', '11/12', '', 'L:14', 'L:23'), ('p', '27/28', '', 'L:A21', 'L:A22')]),
]
CEREMONY_TIME = '18:45'
COURTS = ['Estrella Galicia', 'Decathlon', 'Powerade']  # Spalten von links nach rechts
IMG_VER = '17'
# Preise pro Spieler (wie Instagram-Carousel 22.11.2026)
PLAYTOMIC = {r: 60 - 2 * i for i, r in enumerate(range(3, 17))}   # 60 .. 34
TRAINING = {r: 33 - i for i, r in enumerate(range(17, 26))}        # 33 .. 25
SPA = range(26, 33)

T = {
 'en': dict(
   h2='Grand final · Sunday 29 November',
   lede='Salgesch · from 10:00 · every position is played out on court. Spectators welcome! Schedule updated on 28.11 so every open match can still be played.',
   perks=['Free for players', '1 bifana + 1 Rivella on us', 'A prize + a surprise for every player', 'Grand final at 17:30, prize ceremony + apéro at 18:45'],
   sched='Schedule', rules='3 full sets · be there 20 min before your match · 15 min late = walkover',
   place='Place', final='Final', gfinal='Grand final', ceremony='Prize ceremony + apéro',
   prizes='Prizes (per player)', every='At every place: + a surprise + a Rivella',
   p1='Babolat Viper racket', p2='Babolat Veron racket',
   pt='Playtomic credit', tr='Training voucher', spa='Spa entry',
   r3='3rd–16th', r17='17th–25th', r26='26th–32nd', from_to='CHF {a} to {b}', spa_txt='Spa entry',
   all='See the prize for every place', match='Match', semi='Semi', W='Winner', L='Loser', vs='vs',
   note2='Every team that shows up plays; absent teams move to the bottom, everyone else moves up one place. Damian/Nicola and Cyril/Maxime play for 2 teams; if they would face themselves, no match. 🔄 = substitute · Places 13–16 and 29–32: no match (absent / walkover)', ord=lambda r: f'{r}{"th" if 10<=r%100<=20 else {1:"st",2:"nd",3:"rd"}.get(r%10,"th")}'),
 'fr': dict(
   h2='Grande finale · dimanche 29 novembre',
   lede='Salgesch · dès 10:00 · chaque place se joue sur le terrain. Public bienvenu ! Programme mis à jour le 28.11 pour que tous les matchs encore ouverts puissent se jouer.',
   perks=['Gratuit pour les joueurs', '1 bifana + 1 Rivella offerts', 'Un prix + une surprise pour chaque joueur', 'Grande finale à 17h30, remise des prix + apéro à 18h45'],
   sched='Programme', rules='3 sets complets · sois là 20 min avant ton match · 15 min de retard = WO',
   place='Place', final='Finale', gfinal='Grande finale', ceremony='Remise des prix + apéro',
   prizes='Les prix (par joueur)', every='À chaque place : + une surprise + un Rivella',
   p1='Raquette Babolat Viper', p2='Raquette Babolat Veron',
   pt='Crédit Playtomic', tr='Bon entraînement', spa='Entrée spa',
   r3='3e–16e', r17='17e–25e', r26='26e–32e', from_to='CHF {a} à {b}', spa_txt='Entrée spa',
   all='Voir le prix de chaque place', match='Match', semi='Demi', W='Vainqueur', L='Perdant', vs='vs',
   note2="Chaque équipe présente joue ; les équipes absentes passent en fin de classement, les autres montent d'une place. Damian/Nicola et Cyril/Maxime jouent pour 2 équipes ; s'ils se retrouvent face à eux-mêmes, pas de match. 🔄 = remplaçant · Places 13–16 et 29–32 : pas de match (absents / WO)", ord=lambda r: f'{r}{"er" if r==1 else "e"}'),
 'de': dict(
   h2='Grosser Final · Sonntag, 29. November',
   lede='Salgesch · ab 10:00 · jeder Platz wird auf dem Court ausgespielt. Zuschauer willkommen! Programm am 28.11. angepasst, damit alle offenen Spiele noch gespielt werden können.',
   perks=['Gratis für Spieler', '1 Bifana + 1 Rivella offeriert', 'Ein Preis + eine Überraschung für jeden Spieler', 'Grosser Final um 17:30, Siegerehrung + Apéro um 18:45'],
   sched='Programm', rules='3 volle Sätze · 20 Min vor deinem Spiel da sein · 15 Min zu spät = WO',
   place='Platz', final='Final', gfinal='Grosser Final', ceremony='Siegerehrung + Apéro',
   prizes='Preise (pro Spieler)', every='Auf jedem Platz: + eine Überraschung + ein Rivella',
   p1='Schläger Babolat Viper', p2='Schläger Babolat Veron',
   pt='Playtomic-Guthaben', tr='Trainingsgutschein', spa='Spa-Eintritt',
   r3='3.–16.', r17='17.–25.', r26='26.–32.', from_to='CHF {a} bis {b}', spa_txt='Spa-Eintritt',
   all='Preis für jeden Platz anzeigen', match='Spiel', semi='Halbfinal', W='Sieger', L='Verlierer', vs='vs',
   note2='Jedes anwesende Team spielt; abwesende Teams rutschen ans Ende, alle anderen rücken einen Platz auf. Damian/Nicola und Cyril/Maxime spielen für 2 Teams; träfen sie auf sich selbst, entfällt das Spiel. 🔄 = Ersatzspieler · Plätze 13–16 und 29–32: kein Spiel (abwesend / WO)', ord=lambda r: f'{r}.'),
}

def block(lang):
    t = T[lang]
    def team(x):
        if x[:2] in ('W:', 'L:'):
            return f'<span class="o">{t[x[0]]} {x[2:]}</span>'
        return x
    rows = ['<div class="fn-row fn-courts"><div class="fn-t"></div><div class="fn-gs">' + ''.join(f'<div>{c}</div>' for c in COURTS) + '</div></div>']
    for time, games in SCHEDULE:
        cells = []
        for g in games:
            if g[0] == 'e':
                cells.append('<div class="fn-g e"></div>')
            elif g[0] == 'p':
                _, pl, kind, a, b = g
                lab = {'': t['place'], 'f': t['final'], 'gf': '🏆 ' + t['gfinal']}[kind]
                cells.append(f'<div class="fn-g {kind}"><small>{lab}</small><b>{pl}</b><i>{team(a)}<br>{t["vs"]} {team(b)}</i></div>')
            else:
                _, no, (rnd, rng), a, b, hi = g
                lab = f'{t["match"]} {no} · ' + (f'{t["semi"]} ' if rnd else '') + rng
                cells.append(f'<div class="fn-g m{" hi" if hi else ""}"><small>{lab}</small><i>{team(a)}<br>{t["vs"]} {team(b)}</i></div>')
        rows.append(f'<div class="fn-row"><div class="fn-t">{time}</div><div class="fn-gs">{"".join(cells)}</div></div>')
    rows.append(f'<div class="fn-row"><div class="fn-t">{CEREMONY_TIME}</div><div class="fn-gs"><div class="fn-g cer"><b>{t["ceremony"]} 🥂</b></div></div></div>')

    full = []
    for r in range(1, 33):
        if r == 1: v, c = t['p1'], 'k1'
        elif r == 2: v, c = t['p2'], 'k1'
        elif r in PLAYTOMIC: v, c = f'{t["pt"]} CHF {PLAYTOMIC[r]}.–', 'k2'
        elif r in TRAINING: v, c = f'{t["tr"]} CHF {TRAINING[r]}.–', 'k3'
        else: v, c = t['spa_txt'], 'k4'
        full.append(f'<li class="{c}"><span>{t["ord"](r)}</span>{v}</li>')

    perks = ''.join(f'<li>{p}</li>' for p in t['perks'])
    return f'''<!-- finale:start -->
<section class="section-tight fn">
  <div class="wrap">
    <h2>{t["h2"]}</h2>
    <p class="fn-lede">{t["lede"]}</p>
    <ul class="fn-perks">{perks}</ul>
    <div class="fn-cols">
      <div class="fn-box">
        <h3>{t["sched"]}</h3>
        {"".join(rows)}
        <p class="fn-note">{t["note2"]}<br>{t["rules"]}</p>
        <a class="fn-img" href="/images/league/rrl-programme-dimanche.png?v={IMG_VER}" target="_blank" rel="noopener"><img src="/images/league/rrl-programme-dimanche.png?v={IMG_VER}" alt="{t["sched"]} · 29.11" loading="lazy"></a>
      </div>
      <div class="fn-box">
        <h3>{t["prizes"]}</h3>
        <div class="fn-p k1"><span>{t["ord"](1)}</span><b>{t["p1"]}</b></div>
        <div class="fn-p k1 b"><span>{t["ord"](2)}</span><b>{t["p2"]}</b></div>
        <div class="fn-p k2"><span>{t["r3"]}</span><b>{t["pt"]}</b><em>{t["from_to"].format(a=60, b=34)}</em></div>
        <div class="fn-p k3"><span>{t["r17"]}</span><b>{t["tr"]}</b><em>{t["from_to"].format(a=33, b=25)}</em></div>
        <div class="fn-p k4"><span>{t["r26"]}</span><b>{t["spa"]}</b></div>
        <p class="fn-every">🎁 🥤 {t["every"]}</p>
        <details class="fn-all"><summary>{t["all"]}</summary><ul>{"".join(full)}</ul></details>
      </div>
    </div>
  </div>
</section>
<!-- finale:end -->
'''

for lang, path in [('en', 'rivella-league.html'), ('fr', 'fr/rivella-league.html'), ('de', 'de/rivella-league.html')]:
    p = ROOT / path
    s = p.read_text(encoding='utf-8')
    s = re.sub(r'<!-- finale:start -->.*?<!-- finale:end -->\n', '', s, flags=re.S)
    anchor = '<section class="section-tight">\n  <div id="league"></div>'
    assert anchor in s, path
    s = s.replace(anchor, block(lang) + '\n' + anchor)
    s = re.sub(r'league\.css\?v=\d+', 'league.css?v=5', s)
    p.write_text(s, encoding='utf-8')
    print('ok', path)
