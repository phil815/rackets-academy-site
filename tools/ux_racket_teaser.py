#!/usr/bin/env python3
"""Schläger-Hinweis auf Startseite und Training (Guti 1.12.2026): drei Schläger an Lager (Einsteiger, Allround, Power),
Link zum Schläger-Finder und zum Shop. Ziel: mehr Besucher vom Club-Teil der Website in den Shop.

- Auswahl: je der erste Schläger der Profile beg / all / pow aus der Kaufberatung (gleiche Regeln, Wilson zuerst, nur an Lager).
- Stil: Karten wie im Schläger-Finder (Präfix rt-), eigenes <style> im Block, keine Änderung an styles.css.
- Im Browser: Preis und Lager kommen live aus der Shop-App; ein ausverkaufter Schläger wird ausgeblendet.
- Idempotent: Block zwischen <!-- ux:racket-teaser --> ... <!-- /ux:racket-teaser -->.
Aus dem Hauptordner starten: python3 tools/ux_racket_teaser.py
"""
import re, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_racket_guide as G

T = {
 'en': dict(h_home='Test and buy your padel racket', h_tr='No racket of your own yet?',
            p='Test it first for 10 CHF at our club in Salgesch or Sion, credited when you buy. Bought rackets ship free in 1–2 working days, or pick them up at the club.',
            tags=['For beginners', 'All-round', 'More power'], finder='Find my racket', all='All rackets',
            spec={'Rund': 'round', 'Träne': 'teardrop', 'Diamant': 'diamond', 'Weich': 'soft', 'Mittel': 'medium', 'Hart': 'hard'}),
 'fr': dict(h_home='Teste et achète ta raquette de padel', h_tr='Pas encore de raquette à toi ?',
            p="Teste-la d'abord pour 10 CHF chez nous à Salgesch ou à Sion, déduits à l'achat. La raquette achetée part gratuitement en 1–2 jours ouvrables, ou tu la retires au club.",
            tags=['Pour débuter', 'Polyvalente', 'Plus de puissance'], finder='Trouver ma raquette', all='Toutes les raquettes',
            spec={'Rund': 'ronde', 'Träne': "goutte d'eau", 'Diamant': 'diamant', 'Weich': 'souple', 'Mittel': 'moyenne', 'Hart': 'dure'}),
 'de': dict(h_home='Padelschläger testen und kaufen', h_tr='Noch keinen eigenen Schläger?',
            p='Erst für 10 CHF bei uns in Salgesch oder Sion testen, beim Kauf angerechnet. Gekaufte Schläger verschicken wir gratis in 1–2 Werktagen, oder du holst sie im Club ab.',
            tags=['Für Einsteiger', 'Allround', 'Mehr Power'], finder='Schläger-Finder starten', all='Alle Schläger',
            spec={'Rund': 'rund', 'Träne': 'Tropfenform', 'Diamant': 'Diamant', 'Weich': 'weich', 'Mittel': 'mittel', 'Hart': 'hart'}),
}
CSS = """<style>
.rt-sec .wrap > p{margin:0 0 18px; max-width:46em;}
.rt-grid{display:grid; grid-template-columns:repeat(3,1fr); gap:14px;}
.rt-item{display:flex; flex-direction:column; gap:4px; background:#eef4fa; border-radius:20px; padding:14px; color:#0b1a2b; text-decoration:none; transition:box-shadow .15s;}
.rt-item:hover{box-shadow:0 8px 22px rgba(11,26,43,.14);}
.rt-item:focus-visible, .rt-acts a:focus-visible{outline:3px solid #0077de; outline-offset:3px;}
.rt-item img{width:100%; height:210px; object-fit:contain; background:#fff; border-radius:14px; margin-bottom:6px; padding:10px; box-sizing:border-box;}
.rt-tag{align-self:flex-start; font-size:.9rem; font-weight:700; color:#fff; background:#0077de; border-radius:999px; padding:4px 12px;}
.rt-item b{font-size:1.05rem; line-height:1.25;}
.rt-item span.rt-spec{font-size:.95rem; color:#4c5d70;}
.rt-item strong{font-size:1.15rem;}
.rt-acts{display:flex; gap:10px; flex-wrap:wrap; margin-top:18px;}
.rt-acts a{font-weight:700; font-size:1rem; border-radius:999px; padding:12px 22px; min-height:48px; box-sizing:border-box; text-decoration:none; display:inline-flex; align-items:center; justify-content:center;}
.rt-acts .rt-find{background:#0077de; color:#fff; border:2px solid #0077de;}
.rt-acts .rt-all{background:#fff; color:#0077de; border:2px solid #0077de;}
@media (max-width:760px){
  .rt-grid{grid-template-columns:1fr; gap:10px;}
  .rt-item{display:grid; grid-template-columns:96px 1fr; column-gap:12px; align-items:start; padding:12px;}
  .rt-item img{grid-row:1 / span 4; width:96px; height:96px; padding:4px; margin:0;}
  .rt-tag{justify-self:start;}
  .rt-acts a{flex:1 1 auto;}
}
@media (prefers-reduced-motion:reduce){ .rt-item{transition:none;} }
</style>
"""
JS = """<script>
(function(){var s=document.currentScript.parentNode, u=s.getAttribute('data-stock'); if(!u||!window.fetch) return;
fetch(u).then(function(r){return r.json()}).then(function(j){ if(!j||!j.ok) return;
  [].forEach.call(s.querySelectorAll('.rt-item'),function(a){var d=j.rackets[a.getAttribute('data-slug')]; if(!d) return;
    if(!d.qty){a.hidden=true; a.style.display='none'; return;} if(d.price) a.querySelector('strong').textContent=d.price+' CHF';});
}).catch(function(){});})();
</script>
"""

def block(lang, where):
    pre = '' if lang == 'en' else lang + '/'
    t = T[lang]
    shop = open(pre + 'shop.html').read()
    pk = G.picks(G.rackets(shop))
    chosen = [(tag, pk[k][0]) for tag, k in zip(t['tags'], ['beg', 'all', 'pow']) if pk.get(k)]
    cards = ''
    for tag, r in chosen:
        img = r['img']                                    # relativ zur Seite wie im Shop (gleicher Ordner)
        spec = t['spec'].get(r['shape'], r['shape']) + ' · ' + t['spec'].get(r['hard'], r['hard'])
        cards += (f'      <a class="rt-item" href="rackets/{r["slug"]}.html" data-slug="{r["slug"]}"><img src="{img}" alt="{r["label"]}" width="600" height="600" loading="lazy">'
                  f'<span class="rt-tag">{tag}</span><b>{r["label"]}</b><span class="rt-spec">{spec}</span><strong>{r["price"]} CHF</strong></a>\n')
    h = t['h_home'] if where == 'home' else t['h_tr']
    return ('<!-- ux:racket-teaser -->\n'
            f'<section class="section-tight rt-sec" data-stock="{G.stock_url(shop)}">\n' + CSS +
            f'  <div class="wrap">\n    <h2>{h}</h2>\n    <p>{t["p"]}</p>\n    <div class="rt-grid">\n{cards}    </div>\n'
            f'    <div class="rt-acts"><a class="rt-find" href="padel-racket-guide.html">{t["finder"]}</a><a class="rt-all" href="shop.html">{t["all"]}</a></div>\n  </div>\n'
            + JS + '</section>\n<!-- /ux:racket-teaser -->\n'), [r['slug'] for _, r in chosen]

OLD = re.compile(r'<!-- ux:racket-teaser -->.*?<!-- /ux:racket-teaser -->\n', re.S)

def run():
    for lang in ('en', 'fr', 'de'):
        pre = '' if lang == 'en' else lang + '/'
        for f, where, anchor in ((pre + 'index.html', 'home', '<!-- ux:prices -->'), (pre + 'training.html', 'tr', '<!-- ux:tr-after -->')):
            s = OLD.sub('', open(f).read())
            assert s.count(anchor) == 1, (f, anchor)
            b, slugs = block(lang, where)
            open(f, 'w').write(s.replace(anchor, b + anchor, 1))
            print(f, slugs)

if __name__ == '__main__':
    run()
