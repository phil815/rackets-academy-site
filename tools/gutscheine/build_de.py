import sys
P='../images/'
IMG={'padel':P+'photos/padel-player.jpg','spa':P+'spa/spa-area.jpg','coach':P+'coaching/coaching-3.jpg','racket':P+'rackets/wilson-bela-v3-1.jpg'}
T=[]  # cat, tier, name, sub, price, unit, anchor, gain, badge, onclick, sortprice
def t(*a): T.append(a)
t('padel','','1 Spiel','1 Code à 20 CHF',20,'','','','',"gvPadel(this)",20)
t('padel','low','5 Spiele','5 Codes à 20 CHF',95,'','100','5 % Rabatt','',"gvBuy('voucher',{title:'Padel-Gutschein · 5 Spiele',price:95,qty:5})",95)
t('padel','mid','11 Spiele','für 10 bezahlen',200,'','220','1 Spiel gratis','Empfohlen',"gvBuy('voucher',{title:'Padel-Gutschein · 11 Spiele',price:200,qty:10})",200)
t('padel','top','23 Spiele','für 20 bezahlen',400,'','460','3 Spiele gratis','Bester Wert',"gvBuy('voucher',{title:'Padel-Gutschein · 23 Spiele',price:400,qty:20})",400)
t('spa','','Spa für 1','1 Person, 2 Std.',25,'','','','',"gvBuy('spavoucher',{title:'Spa-Gutschein · 1 Person, 2 Std.',price:25,qty:1,duration:'1'})",25)
t('spa','mid','Spa für 2','2 Personen, 2 Std.',50,'','','','Empfohlen',"gvBuy('spavoucher',{title:'Spa-Gutschein · 2 Personen, 2 Std.',price:50,qty:2,duration:'2'})",50)
t('spa','top','Privat-Spa','bis 8 Personen, 2 Std.',120,'','','ab 15 CHF p. P.','Premium',"gvBuy('spavoucher',{title:'Privat-Spa-Gutschein · bis 8 Personen, 2 Std.',price:120,qty:8,duration:'private'})",120)
t('spa','low','10+1 Karte','11 Eintritte à 2 Std.',250,'','275','1 Eintritt gratis','',"gvBuy('spapass',{title:'Spa 10+1 Karte',price:250,qty:11,duration:'10+1'})",250)
t('spa','','Abo 1 Monat','unbegrenzt Spa',150,'/ Monat','','','',"gvBuy('spapass',{title:'Spa-Abo 1 Monat',price:150,qty:1,duration:'m1'})",150)
t('spa','low','Abo 3 Monate','unbegrenzt Spa · 390 CHF einmalig',130,'/ Monat','150','spare 13 %','',"gvBuy('spapass',{title:'Spa-Abo 3 Monate',price:390,qty:3,duration:'m3'})",390)
t('spa','mid','Abo 6 Monate','unbegrenzt Spa · 600 CHF einmalig',100,'/ Monat','150','spare 33 %','Empfohlen',"gvBuy('spapass',{title:'Spa-Abo 6 Monate',price:600,qty:6,duration:'m6'})",600)
t('spa','top','Abo 12 Monate','unbegrenzt Spa · 960 CHF einmalig',80,'/ Monat','150','spare 47 %','Bester Wert',"gvBuy('spapass',{title:'Spa-Abo 12 Monate',price:960,qty:12,duration:'m12'})",960)
t('coach','','Kurs 60 Min.','1 Kurslektion',40,'','','','',"gvLesson(this,'60',40)",40)
t('coach','mid','Kurs 90 Min.','1 Kurslektion',50,'','','50 % mehr Zeit','Empfohlen',"gvLesson(this,'90',50)",50)
t('coach','low','Privatlektion','60 Min., vor 17 Uhr',90,'','','','',"gvPrivate(this,'day',90,'Vor 17 Uhr')",90)
t('coach','top','Privatlektion','60 Min., ab 17 Uhr',100,'','','','Premium',"gvPrivate(this,'evening',100,'Ab 17 Uhr')",100)
t('racket','','Racket-Gutschein','Guthaben im Shop',100,'','','','',"gvRacket(100)",100)
t('racket','mid','Racket-Gutschein','Guthaben im Shop',200,'','','','Empfohlen',"gvRacket(200)",200)
t('racket','top','Racket-Gutschein','Guthaben im Shop',300,'','','','Premium',"gvRacket(300)",300)
t('racket','low','Racket-Gutschein','Betrag 50–1000 CHF','custom','','','','',"gvRacketCustom(this)",50)
CATLBL={'padel':'Padel spielen','spa':'Spa','coach':'Coaching','racket':'Schläger'}
QTY='<select class="gv-q" aria-label="Anzahl"><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option><option>10</option></select>'
# Padel-Einzelspiel: nur 1–4, ab 5 gelten die Paketkacheln (Shop: 5 = 95 CHF, 10 = 200 CHF + 1 gratis)
QTY_PADEL='<select class="gv-q" aria-label="Anzahl"><option>1</option><option>2</option><option>3</option><option>4</option></select>'
cards=[]
for i,(cat,tier,name,sub,price,unit,anchor,gain,badge,oc,sp) in enumerate(T):
    b=f'<span class="gv-badge">{badge}</span>' if badge else ''
    if price=='custom':
        pr='<span class="racket-price"><input type="number" class="gv-amt" min="50" max="1000" step="10" inputmode="numeric" placeholder="150" aria-label="Betrag in CHF"> CHF</span>'
    else:
        pr=f'<span class="racket-price">{price} CHF{(" <small>"+unit+"</small>") if unit else ""}</span>'
    an=f'<span class="gv-anchor">{"<s>"+anchor+" CHF</s> " if anchor else ""}{"<b>"+gain+"</b>" if gain else ""}</span>'
    q=QTY if cat=='coach' else QTY_PADEL if oc=='gvPadel(this)' else ''
    img=IMG[cat]; st=' style="object-fit:contain;background:#fff;padding:8px 0;"' if cat=='racket' else ''
    cards.append(f'''  <div class="racket-card product-card gv-card {tier}" data-cat="{cat}" data-pos="{i}" data-price="{sp}">{b}
    <img class="racket-photo" src="{img}" alt="{CATLBL[cat]}" loading="lazy"{st}>
    <span class="sv3-brand">{CATLBL[cat]}</span>
    <span class="racket-model">{name}</span>
    <span class="racket-variant">{sub}</span>
    {pr}
    {an}{q}
    <button type="button" class="buy-btn" onclick="{oc}">Jetzt kaufen</button>
  </div>''')
INFO='<div class="gv-info" id="gv-info" style="max-width:760px;margin:30px auto 0;font-size:.95rem;line-height:1.55;">\n  <h2 style="font-size:1.25rem;margin:0 0 10px;">So funktionieren die Gutscheine</h2>\n  <p data-cat="padel"><b>Padel spielen:</b> Ein Gutschein gilt für eine Person und ein Spiel zu jeder Zeit, auch abends und am Wochenende (Wert 20 CHF). Du bekommst ihn per E-Mail, eingelöst wird er als Code bei der Buchung in Playtomic.</p>\n  <p data-cat="spa"><b>Spa:</b> Spa-Gutscheine und die 10+1 Karte gelten 24 Monate. Abos bezahlst du einmal, sie beginnen mit der ersten Buchung (eine Spa-Zeit pro Tag). Nach dem Kauf bekommst du per E-Mail einen persönlichen Link: Damit buchst du hier auf der Website, ohne App. Stornieren bis 24 Std. vorher, den Türcode schicken wir dir 24 Std. vor dem Termin per E-Mail.</p>\n  <p data-cat="coach"><b>Coaching:</b> Kurs-Gutscheine sind Playtomic-Codes für eine Trainingslektion mit unseren Coaches. Privatlektion: 60 Minuten, eine Person mit einem unserer Coaches, vor 17 Uhr 90 CHF, ab 17 Uhr 100 CHF.</p>\n  <p data-cat="racket"><b>Schläger:</b> Die beschenkte Person wählt ihr Modell selbst und kann es vorher testen. Einlösbar an der Theke in Salgesch oder Sion, 2 Jahre gültig.</p>\n</div>'
CSS=open(sys.argv[1]).read()
BAR='''<div class="sv3-bar" id="gv-bar">
  <div class="sv3-group"><p class="sv3-label">Kategorie</p><div class="sv3-pills">
    <button type="button" class="sv3-pill" data-cat="*" aria-pressed="true">Alle</button><button type="button" class="sv3-pill" data-cat="padel" aria-pressed="false">Padel spielen</button><button type="button" class="sv3-pill" data-cat="spa" aria-pressed="false">Spa</button><button type="button" class="sv3-pill" data-cat="coach" aria-pressed="false">Coaching</button><button type="button" class="sv3-pill" data-cat="racket" aria-pressed="false">Schläger</button>
  </div></div>
  <div class="sv3-group sv3-sort"><p class="sv3-label">Sortieren</p><select id="gv-sort" aria-label="Sortieren"><option value="rec">Empfohlen</option><option value="up">Preis aufsteigend</option><option value="down">Preis absteigend</option></select></div>
</div>
<p class="sv3-count" id="gv-count"></p>'''
JS='''<script>
function gvBuy(type, o) { openBuyModal(type, o);
  var spa = /^spa/.test(type), en = document.getElementById('modal-email-note'), gn = document.querySelector('#modal-gift-wrap span');
  if (gn && !gn.dataset.orig) gn.dataset.orig = gn.textContent;
  if (en && spa) en.textContent = '(dein Spa-Pass-Link kommt hierhin)';
  if (gn) gn.textContent = spa ? '(optional, steht in der Mail mit dem Spa-Pass)' : gn.dataset.orig;
  if (spa) { var l = document.getElementById('modal-location'); l.value = 'Salgesch'; (l.closest('label') || l.parentNode).style.display = 'none'; } }
function gvQ(b) { var s = b.parentNode.querySelector('.gv-q'); return s ? (+s.value || 1) : 1; }
function gvRestore() { var gn = document.querySelector('#modal-gift-wrap span'); if (gn && gn.dataset.orig) gn.textContent = gn.dataset.orig; }
function gvPadel(b) { var q = gvQ(b); gvBuy('voucher', { title: q === 1 ? 'Padel-Gutschein · 1 Spiel' : q + '× Padel-Gutschein · 1 Spiel', price: q * 20, qty: q }); }
function gvLesson(b, d, p) { gvRestore(); var q = gvQ(b); openBuyModal('lesson', { title: q + '× Kurs-Gutschein ' + d + ' Min.', price: q * p, qty: q, duration: d }); }
function gvPrivate(b, v, p, l) { gvRestore(); var q = gvQ(b); openBuyModal('private', { title: q + '× Privatlektion 60 Min. · ' + l, price: q * p, qty: q, duration: v }); }
function gvRacket(v) { gvRestore(); openBuyModal('racketvoucher', { title: 'Racket-Gutschein · ' + v + ' CHF', price: v }); }
function gvRacketCustom(b) { var i = b.parentNode.querySelector('.gv-amt'); var v = Math.round(+i.value);
  if (v >= 50 && v <= 1000) gvRacket(v); else { i.focus(); i.reportValidity && i.reportValidity(); } }
(function () {
  var grid = document.getElementById('gv-grid'), cards = [].slice.call(grid.children), cat = '*';
  var m = location.hash.match(/^#(padel|spa|coach|racket)$/); if (m) cat = m[1];
  var info = [].slice.call(document.querySelectorAll('#gv-info [data-cat]'));
  function draw() {
    var s = document.getElementById('gv-sort').value, n = 0;
    cards.slice().sort(function (a, b) {
      if (s === 'up') return a.dataset.price - b.dataset.price;
      if (s === 'down') return b.dataset.price - a.dataset.price;
      return a.dataset.pos - b.dataset.pos;
    }).forEach(function (c) { var on = cat === '*' || c.dataset.cat === cat; c.classList.toggle('sv3-hide', !on); if (on) n++; grid.appendChild(c); });
    info.forEach(function (p) { p.hidden = !(cat === '*' || p.dataset.cat === cat); });
    document.getElementById('gv-count').textContent = n + (n === 1 ? ' Gutschein' : ' Gutscheine');
    document.querySelectorAll('#gv-bar .sv3-pill').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.cat === cat ? 'true' : 'false'); });
  }
  document.querySelectorAll('#gv-bar .sv3-pill').forEach(function (b) { b.addEventListener('click', function () { cat = b.dataset.cat; draw(); }); });
  document.getElementById('gv-sort').addEventListener('change', draw);
  draw();
})();
</script>'''
sec='<section id="vouchers" class="shop-panel active gv" style="padding-top:4px;">\n'+CSS+'\n  <div class="wrap">\n'+BAR+'\n<div class="racket-grid gv-grid" id="gv-grid">\n'+'\n'.join(cards)+'\n</div>\n'+INFO+'\n  </div>\n'+JS+'\n</section>'
p=sys.argv[2]; s=open(p).read()
a=s.index('<section id="vouchers"'); b=s.index('</section>',s.index('</script>',a))+len('</section>')
open(p,'w').write(s[:a]+sec+s[b:])
