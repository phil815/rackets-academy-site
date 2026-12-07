"""3D-Ansicht auf Schläger-Seiten (Guti 1.12.2026, Test).
Erscheint auf jeder Produktseite, für die images/rackets/3d/<modell>.json existiert (EN/FR/DE).
Modell erzeugen:  python tools/build_racket3d.py images/rackets/hd/<modell>-1.jpg images/rackets/3d <modell>
                  Hinten anders gestaltet (z. B. babolat-viper-2026-lebron): Rückseitenfoto als 4. Argument, z. B. images/rackets/hd/<modell>-3.jpg
Einbauen:         python3 tools/ux_racket_3d.py      (mehrfach ausführbar; build_rackets.py ruft patch() selbst auf)
Lädt erst auf Klick (racket3d.js, ohne Fremdbibliothek). Stile nur auf diesen Seiten, styles.css bleibt unberührt."""
import re, os, glob, html

V = '4'   # hochzählen, wenn racket3d.js oder ein Modell geändert wird
T3D = {'en': ('View in 3D', 'Drag to rotate', 'Zoom', '3D view of the {l}'),
       'fr': ('Voir en 3D', 'Fais glisser pour tourner', 'Zoom', 'Vue 3D de la {l}'),
       'de': ('In 3D ansehen', 'Ziehen zum Drehen', 'Zoom', '3D-Ansicht des {l}')}
CSS = """<style id="r3d-css">
.r3d-stage{position:relative;}
.r3d{position:absolute; inset:0; border-radius:18px; background:var(--white); overflow:hidden;}
.r3d[hidden]{display:none;}
.r3d canvas{width:100%; height:100%; display:block; touch-action:pan-y; cursor:grab; outline-offset:-3px;}
.r3d canvas:active{cursor:grabbing;}
.r3d::after{content:""; position:absolute; left:28%; right:28%; bottom:3.5%; height:3%; border-radius:50%; background:radial-gradient(closest-side, rgba(11,26,43,.20), rgba(11,26,43,0)); pointer-events:none;}
.r3d-hint{position:absolute; left:12px; bottom:14px; padding:7px 14px; border-radius:999px; background:rgba(11,26,43,.82); color:#fff; font-size:14px; font-weight:600; white-space:nowrap; pointer-events:none; transition:opacity .4s;}
.r3d-used .r3d-hint{opacity:0;}
.r3d-zoom{position:absolute; right:12px; top:12px; width:44px; height:44px; border-radius:50%; border:2px solid #e1ecf7; background:#fff; color:var(--blue); font-size:26px; line-height:1; font-weight:600; cursor:pointer;}
.r3d-open{position:absolute; right:12px; bottom:12px; display:inline-flex; align-items:center; gap:8px; min-height:44px; padding:0 16px; border-radius:999px; border:0; background:var(--blue); color:#fff; font:inherit; font-size:15px; font-weight:700; cursor:pointer; box-shadow:0 4px 14px rgba(0,119,222,.28);}
.r3d-open svg{width:20px; height:20px;}
.r3d-open[hidden], .r3d-thumb[hidden]{display:none;}
@media (max-width:600px){ .r3d-zoom{top:auto; bottom:68px;} }   /* Handy: Versand-Schild oben deckte den Zoom-Knopf ab (Gegenleser 6.12.) */
.product-thumb.r3d-thumb{display:flex; align-items:center; justify-content:center; color:var(--blue); font-weight:800; font-size:18px;}
</style>
"""
ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12c0 2.2-4 4-9 4s-9-1.8-9-4 4-4 9-4"/><path d="M17 5l3 3-3 3"/></svg>'
JS = """<script id="r3d-js">
(function(){
  var open=document.querySelector('.r3d-open'), box=document.getElementById('r3d'), thumbs=document.querySelector('.product-thumbs'), t3=document.querySelector('.r3d-thumb'), api=null, loading=null;
  if(!open||!box) return;
  try{ if(!document.createElement('canvas').getContext('webgl')) throw 0; }catch(e){ open.hidden=true; if(t3) t3.hidden=true; return; }
  function show(){
    box.hidden=false; open.hidden=true;
    if(thumbs){ [].forEach.call(thumbs.children,function(b){b.classList.remove('active')}); if(t3) t3.classList.add('active'); }
    if(api){ api.show(); return; }
    if(!loading){
      if(typeof gtag==='function') gtag('event','view_3d',{item_id:box.dataset.model});
      loading=new Promise(function(ok,no){ var s=document.createElement('script'); s.src=box.dataset.lib; s.onload=ok; s.onerror=no; document.head.appendChild(s); })
        .then(function(){ return Racket3D.mount(box,{mesh:box.dataset.mesh,tex:box.dataset.tex}); })
        .then(function(a){ api=a; window.__r3d=a; })
        .catch(function(){ hide(); open.hidden=true; if(t3) t3.hidden=true; });
    }
  }
  function hide(){ box.hidden=true; open.hidden=false; }
  open.addEventListener('click',show);
  if(t3) t3.addEventListener('click',show);
  if(thumbs) thumbs.addEventListener('click',function(e){ var b=e.target.closest('.product-thumb'); if(b&&b!==t3) hide(); },true);
  box.querySelector('.r3d-zoom').addEventListener('click',function(){ if(api){ this.textContent=api.zoom()?'\\u2212':'+'; box.classList.add('r3d-used'); } });
})();
</script>
"""
IMG_RE = re.compile(r'<img class="racket-photo" id="product-main"[^>]*>')

def strip(s):
    """Entfernt einen früheren Einbau (damit das Skript mehrfach laufen kann)."""
    s = re.sub(r'<style id="r3d-css">.*?</style>\n', '', s, flags=re.S)
    s = re.sub(r'<script id="r3d-js">.*?</script>\n', '', s, flags=re.S)
    s = re.sub(r'<div class="r3d-stage">(<img class="racket-photo" id="product-main"[^>]*>).*?<button type="button" class="r3d-open">.*?</button></div>', r'\1', s, flags=re.S)
    s = re.sub(r'<button type="button" class="product-thumb r3d-thumb"[^>]*>3D</button>', '', s)
    return s

def patch(s, slug, lang, root='.'):
    s = strip(s)
    if not os.path.exists(os.path.join(root, 'images/rackets/3d', slug + '.json')): return s
    m = IMG_RE.search(s)
    if not m or '<div class="product-thumbs">' not in s: return s
    btn, hint, zoom, aria = T3D[lang]
    label = html.unescape(re.search(r'<h1>(.*?)</h1>', s).group(1))
    up = re.match(r'(.*?)images/rackets/', re.search(r'src="([^"]+)"', m.group(0)).group(1)).group(1)   # '' (EN) oder '../'
    a = up + 'images/rackets/3d/' + slug
    stage = ('<div class="r3d-stage">' + m.group(0) +
             f'<div class="r3d" id="r3d" hidden data-model="{slug}" data-lib="{up}racket3d.js?v={V}" data-mesh="{a}.json?v={V}" data-tex="{a}.webp?v={V}">'
             f'<canvas tabindex="0" role="img" aria-label="{html.escape(aria.format(l=label))}"></canvas><span class="r3d-hint">{hint}</span>'
             f'<button type="button" class="r3d-zoom" aria-label="{zoom}">+</button></div>'
             f'<button type="button" class="r3d-open">{ICON}{btn}</button></div>')
    s = s.replace(m.group(0), stage, 1)
    i = s.index('<div class="product-thumbs">'); j = s.index('</div>', i)
    s = s[:j] + f'<button type="button" class="product-thumb r3d-thumb" aria-label="{btn}">3D</button>' + s[j:]
    s = s.replace('</head>', CSS + '</head>', 1)
    k = s.index('</section>', s.index('<section class="product-page"')) + len('</section>\n')
    return s[:k] + JS + s[k:]

if __name__ == '__main__':
    n = 0
    for f in sorted(glob.glob('images/rackets/3d/*.json')):
        slug = os.path.basename(f)[:-5]
        for lang in ['en', 'fr', 'de']:
            p = ('' if lang == 'en' else lang + '/') + 'rackets/' + slug + '.html'
            if not os.path.exists(p): continue
            old = open(p).read(); new = patch(old, slug, lang)
            if new != old: open(p, 'w').write(new); n += 1
            print(('geändert ' if new != old else 'gleich   ') + p)
    print(n, 'Seiten geändert')
