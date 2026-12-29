document.addEventListener('DOMContentLoaded', function () {
  var btn = document.querySelector('.nav-toggle');
  var links = document.querySelector('.navlinks');
  if (btn && links) {
    // Handy-Menü: genau in den sichtbaren Bereich einpassen (über der festen Buchungsleiste),
    // damit auch die letzten Punkte erreichbar sind; Platz für den Cookie-Hinweis lassen.
    var fit = function () {
      links.style.maxHeight = links.style.minHeight = links.style.paddingBottom = '';
      if (!links.classList.contains('open') || getComputedStyle(links).position !== 'absolute') return;
      var vh = window.visualViewport ? window.visualViewport.height : window.innerHeight;
      var bar = document.querySelector('.sticky-book');
      var bh = bar && getComputedStyle(bar).display !== 'none' ? bar.offsetHeight : 0;
      var h = Math.max(220, Math.round(vh - links.getBoundingClientRect().top - bh));
      links.style.maxHeight = links.style.minHeight = h + 'px';
      var cb = document.getElementById('serve-banner');
      if (cb && cb.offsetHeight && getComputedStyle(cb).display !== 'none') links.style.paddingBottom = (cb.offsetHeight + 36) + 'px';
    };
    var setOpen = function (open) {
      links.classList.toggle('open', open);
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      fit();
    };
    btn.addEventListener('click', function () { setOpen(!links.classList.contains('open')); });
    links.querySelectorAll('a').forEach(function (a) {
      a.addEventListener('click', function () { setOpen(false); });
    });
    window.addEventListener('resize', fit);
    if (window.visualViewport) window.visualViewport.addEventListener('resize', fit);
    document.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('#serve-banner')) setTimeout(fit, 300); });
  }

  document.querySelectorAll('.lang-switch').forEach(function (langSwitch) {
    var langBtn = langSwitch.querySelector('button');
    langBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      langSwitch.classList.toggle('open');
    });
    document.addEventListener('click', function () {
      langSwitch.classList.remove('open');
    });
  });
});

// "Before you book" info modal — shown once per session on primary booking links
document.addEventListener('DOMContentLoaded', function () {
  var triggers = document.querySelectorAll('[data-book-modal]');
  if (!triggers.length) return;

  var BL = (document.documentElement.lang || 'en').slice(0, 2);
  var BM = {
    en: { h: 'Good to know before you book', r: '<strong>No racket?</strong> Rent one at the club for 3, 5 or 10 CHF (beginner / intermediate / pro), pay with Twint.', b: '<strong>Need balls?</strong> Available to buy on-site.', c: '<strong>Plans change?</strong> Free cancellation up to 24 h before, right in the app.', go: 'Continue to Playtomic', x: 'Close' },
    fr: { h: 'Bon à savoir avant de réserver', r: '<strong>Pas de raquette ?</strong> Loue-la au club pour 3, 5 ou 10 CHF (débutant / intermédiaire / pro), paiement par Twint.', b: '<strong>Besoin de balles ?</strong> En vente sur place.', c: '<strong>Un imprévu ?</strong> Annulation gratuite jusqu\'à 24 h avant, directement dans l\'app.', go: 'Continuer vers Playtomic', x: 'Fermer' },
    de: { h: 'Gut zu wissen vor dem Buchen', r: '<strong>Kein Schläger?</strong> Miete einen im Club für 3, 5 oder 10 CHF (Einsteiger / Fortgeschritten / Pro), bezahlt wird mit Twint.', b: '<strong>Bälle nötig?</strong> Gibt es vor Ort zu kaufen.', c: '<strong>Etwas dazwischengekommen?</strong> Kostenlos stornieren bis 24 h vorher, direkt in der App.', go: 'Weiter zu Playtomic', x: 'Schliessen' }
  }[BL] || null;
  if (!BM) return;
  var modal = document.createElement('div');
  modal.className = 'book-modal-overlay';
  modal.innerHTML =
    '<div class="book-modal">' +
      '<button class="book-modal-close" aria-label="' + BM.x + '">×</button>' +
      '<h3>' + BM.h + '</h3>' +
      '<ul><li>' + BM.r + '</li><li>' + BM.b + '</li><li>' + BM.c + '</li></ul>' +
      '<a href="#" class="btn btn-green book-modal-continue" target="_blank" rel="noopener">' + BM.go + '</a>' +
    '</div>';
  document.body.appendChild(modal);

  var continueBtn = modal.querySelector('.book-modal-continue');
  var closeBtn = modal.querySelector('.book-modal-close');
  var pendingHref = null;

  triggers.forEach(function (el) {
    el.addEventListener('click', function (e) {
      if (sessionStorage.getItem('ra_book_modal_seen')) return; // don't nag repeat visitors
      e.preventDefault();
      pendingHref = el.getAttribute('href');
      continueBtn.setAttribute('href', pendingHref);
      modal.classList.add('open');
    });
  });

  function closeModal(){ modal.classList.remove('open'); }
  closeBtn.addEventListener('click', closeModal);
  modal.addEventListener('click', function(e){ if(e.target === modal) closeModal(); });
  continueBtn.addEventListener('click', function(){
    sessionStorage.setItem('ra_book_modal_seen', '1');
    closeModal();
  });
});

// Shop forms — real submission to the Apps Script backend (SumUp checkout,
// voucher code pull / racket stock, email fulfillment). The form POSTs
// directly (real page navigation, not fetch) so there's no CORS issue —
// the Apps Script response redirects the browser to SumUp's hosted payment page.

// Shop category bubbles: show only the chosen panel (Vouchers or Rackets).
function showShopPanel(id) {
  // Online-shop behaviour (UX F6): every category is visible by default,
  // the chips just filter. id === 'all' shows everything.
  document.querySelectorAll('.shop-panel').forEach(function (panel) {
    panel.classList.toggle('active', id === 'all' || panel.id === id);
  });
  document.querySelectorAll('.shop-bubble').forEach(function (bubble) {
    bubble.classList.toggle('active', bubble.id === 'bubble-' + id);
  });
  var bar = document.querySelector('.shop-bubbles');
  if (bar) bar.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

document.addEventListener('DOMContentLoaded', function () {
  var bar = document.querySelector('.shop-bubbles');
  if (!bar) return;
  var L = (document.documentElement.lang || 'en').slice(0, 2);
  var X = {
    en: { all: 'All products', allr: 'All', u200: 'Up to 200 CHF', test: 'Test it · 10 CHF' },
    fr: { all: 'Tout le shop', allr: 'Toutes', u200: "Jusqu'à 200 CHF", test: 'Teste-la · 10 CHF' },
    de: { all: 'Alle Produkte', allr: 'Alle', u200: 'Bis 200 CHF', test: 'Testen · 10 CHF' }
  }[L] || { all: 'All', allr: 'All', u200: '≤ 200 CHF', test: 'Test · 10 CHF' };
  bar.classList.add('as-chips');
  var all = document.createElement('button');
  all.type = 'button'; all.className = 'shop-bubble'; all.id = 'bubble-all'; all.textContent = X.all;
  all.addEventListener('click', function () { showShopPanel('all'); });
  bar.insertBefore(all, bar.firstChild);
  document.querySelectorAll('.shop-panel').forEach(function (p) { p.classList.add('active'); });
  all.classList.add('active');

  // Racket filters (brand / price) + "test it" badge (UX F16)
  var rk = document.getElementById('rackets');
  if (!rk) return;
  var brand = '';
  rk.querySelectorAll('.racket-brand-heading, .racket-grid').forEach(function (el) {
    if (el.classList.contains('racket-brand-heading')) { brand = el.textContent.trim(); return; }
    el.setAttribute('data-brand', brand);
    el.querySelectorAll('.racket-card').forEach(function (c) {
      c.setAttribute('data-brand', brand);
      var pr = parseInt((c.querySelector('.racket-price') || {}).textContent, 10) || 0;
      c.setAttribute('data-price', pr);
      var a = c.querySelector('.racket-link');
      if (a && !c.querySelector('.racket-test')) {
        var t = document.createElement('a'); t.className = 'racket-test'; t.href = a.getAttribute('href'); t.textContent = X.test;
        c.insertBefore(t, c.querySelector('.racket-model'));
      }
    });
  });
  var brands = [];
  rk.querySelectorAll('.racket-brand-heading').forEach(function (h) { var b = h.textContent.trim(); if (brands.indexOf(b) < 0) brands.push(b); });
  var f = document.createElement('div'); f.className = 'racket-filter';
  var opts = [['*', X.allr]].concat(brands.map(function (b) { return [b, b]; })).concat([['u200', X.u200]]);
  opts.forEach(function (o, i) {
    var b = document.createElement('button'); b.type = 'button'; b.textContent = o[1]; b.setAttribute('aria-pressed', i === 0 ? 'true' : 'false');
    b.addEventListener('click', function () {
      f.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      rk.querySelectorAll('.racket-card').forEach(function (c) {
        var ok = o[0] === '*' || (o[0] === 'u200' ? +c.getAttribute('data-price') <= 200 : c.getAttribute('data-brand') === o[0]);
        c.style.display = ok ? '' : 'none';
      });
      rk.querySelectorAll('.racket-grid').forEach(function (g) {
        var any = [].some.call(g.querySelectorAll('.racket-card'), function (c) { return c.style.display !== 'none'; });
        g.style.display = any ? '' : 'none';
        var h = g.previousElementSibling;
        if (h && h.classList.contains('racket-brand-heading')) h.style.display = any ? '' : 'none';
      });
    });
    f.appendChild(b);
  });
  var first = rk.querySelector('.racket-brand-heading');
  if (first) first.parentNode.insertBefore(f, first);
});

// Shared "Buy Now" modal for both vouchers and rackets.
function openBuyModal(type, opts) {
  var oldPane = document.querySelector('#buy-modal-overlay .pay-pane');
  if (oldPane) oldPane.remove();
  var bf = document.getElementById('buy-modal-form');
  if (bf) { bf.style.display = ''; var bb = bf.querySelector('button[type="submit"]'); if (bb && bb.dataset.label) { bb.disabled = false; bb.textContent = bb.dataset.label; } }
  document.getElementById('modal-formType').value = type;
  document.getElementById('buy-modal-title').textContent = opts.title || '';
  document.getElementById('buy-modal-price').textContent = (opts.price || '') + ' CHF';
  document.getElementById('modal-price').value = opts.price || '';
  document.getElementById('modal-qty').value = opts.qty || '';
  document.getElementById('modal-racketModel').value = opts.racketModel || '';
  document.getElementById('modal-racketLabel').value = opts.racketLabel || '';

  var locationSelect = document.getElementById('modal-location');
  locationSelect.name = type === 'racket' ? 'pickupLocation' : 'location';
  var durEl = document.getElementById('modal-duration');
  if (durEl) durEl.value = opts.duration || '';

  var giftWrap = document.getElementById('modal-gift-wrap');
  if (giftWrap) giftWrap.style.display = type === 'racket' ? 'none' : '';
  raShipSetup(type === 'racket', Number(opts.price) || 0);
  raPhoneSetup(type === 'spapass' || type === 'spavoucher');
  var locWrap = locationSelect.closest('label') || locationSelect.parentNode;
  if (locWrap) locWrap.style.display = type === 'racketvoucher' ? 'none' : '';
  locationSelect.disabled = type === 'racketvoucher';

  var emailNote = document.getElementById('modal-email-note');
  if (emailNote) {
    emailNote.textContent = type !== 'racket'
      ? emailNote.getAttribute('data-voucher')
      : emailNote.getAttribute('data-racket');
  }

  document.getElementById('buy-modal-overlay').classList.add('open');
}

// Rackets: Abholung oder Versand per Post (gratis, seit 27.11.2026). Die Felder werden in den Kauf-Dialog eingefügt,
// damit nicht jede Seite einzeln angepasst werden muss; der Server rechnet den Preis selbst.
// free shipping since 2026-11 (tools/ux_free_shipping.py)
var RA_SHIP_CHF = 0;
function raShipSetup(isRacket, base) {
  var form = document.getElementById('buy-modal-form');
  var loc = document.getElementById('modal-location');
  if (!form || !loc) return;
  var L = (document.documentElement.lang || 'en').slice(0, 2);
  var T = {
    de: { how: 'Wie willst du dein Racket?', pick: 'Abholung in der Academy (gratis)', ship: 'Versand per Post (gratis)', street: 'Strasse und Nr.', zip: 'PLZ', city: 'Ort', note: 'Versand in der Schweiz, innert 1–2 Werktagen mit A-Post. Rückgabe innert 30 Tagen, wenn neu und originalverpackt.' },
    fr: { how: 'Comment veux-tu ta raquette ?', pick: 'Retrait à l\'Academy (gratuit)', ship: 'Envoi par la Poste (gratuit)', street: 'Rue et n°', zip: 'NPA', city: 'Localité', note: 'Envoi en Suisse, sous 1–2 jours ouvrables en Courrier A. Retour sous 30 jours si neuve et dans l\'emballage d\'origine.' },
    en: { how: 'How do you want your racket?', pick: 'Pick up at the academy (free)', ship: 'Shipping by post (free)', street: 'Street and no.', zip: 'Postcode', city: 'Town', note: 'Shipping within Switzerland, within 1–2 working days by A-Post. Returns within 30 days if new and in original packaging.' }
  }[L] || null;
  if (!T) return;
  var box = document.getElementById('modal-ship');
  if (!box) {
    box = document.createElement('div');
    box.id = 'modal-ship';
    box.innerHTML =
      '<div class="shop-field"><span>' + T.how + '</span>' +
      '<label style="display:flex;gap:10px;align-items:center;justify-content:flex-start;text-align:left;font-weight:400;margin:6px 0;"><input type="radio" style="width:auto;flex:0 0 auto;margin:0;" name="delivery" value="pickup" checked> ' + T.pick + '</label>' +
      '<label style="display:flex;gap:10px;align-items:center;justify-content:flex-start;text-align:left;font-weight:400;margin:6px 0;"><input type="radio" style="width:auto;flex:0 0 auto;margin:0;" name="delivery" value="shipping"> ' + T.ship + '</label></div>' +
      '<div id="modal-ship-addr" style="display:none;">' +
      '<label class="shop-field">' + T.street + '<input type="text" name="shipStreet" autocomplete="address-line1"></label>' +
      '<div style="display:grid;grid-template-columns:1fr 2fr;gap:10px;">' +
      '<label class="shop-field">' + T.zip + '<input type="text" name="shipZip" inputmode="numeric" pattern="[0-9]{4}" maxlength="4" autocomplete="postal-code"></label>' +
      '<label class="shop-field">' + T.city + '<input type="text" name="shipCity" autocomplete="address-level2"></label></div></div>' +
      '<p style="font-size:13px;opacity:.75;margin:0 0 12px;">' + T.note + '</p>';
    var locLabel = loc.closest('label') || loc.parentNode;
    locLabel.parentNode.insertBefore(box, locLabel);
    box.addEventListener('change', function () { raShipToggle(); });
  }
  box.dataset.base = base;
  box.style.display = isRacket ? '' : 'none';
  var pick = box.querySelector('input[value="pickup"]');
  if (pick) pick.checked = true;
  box.querySelectorAll('input').forEach(function (i) { i.disabled = !isRacket; });
  raShipToggle();
}
// Spa-Pass (13.12.2026): Handynummer freiwillig. Geht der Link verloren, schickt das Team ihn per WhatsApp (Seite spa-pass.html, «Link vergessen?»).
function raPhoneSetup(on) {
  var form = document.getElementById('buy-modal-form');
  var mail = form && form.querySelector('input[name="buyerEmail"]');
  if (!mail) return;
  var L = (document.documentElement.lang || 'en').slice(0, 2);
  var T = {
    de: { label: 'Deine Handynummer', note: '(optional: verlierst du den Link, schicken wir ihn dir per WhatsApp)' },
    fr: { label: 'Ton numéro de portable', note: '(optionnel : si tu perds le lien, on te le renvoie par WhatsApp)' },
    en: { label: 'Your mobile number', note: '(optional: if you lose the link, we send it to you on WhatsApp)' }
  }[L] || null;
  if (!T) return;
  var box = document.getElementById('modal-phone');
  if (!box) {
    box = document.createElement('label');
    box.id = 'modal-phone';
    box.className = 'shop-field';
    box.innerHTML = T.label + ' <span style="font-weight:400; opacity:.7;">' + T.note + '</span>' +
      '<input type="tel" name="buyerPhone" inputmode="tel" autocomplete="tel" maxlength="25" placeholder="+41 79 …">';
    var mailLabel = mail.closest('label') || mail.parentNode;
    mailLabel.parentNode.insertBefore(box, mailLabel.nextSibling);
  }
  box.style.display = on ? '' : 'none';
  var inp = box.querySelector('input');
  if (inp) { inp.disabled = !on; if (!on) inp.value = ''; }
}
function raShipToggle() {
  var box = document.getElementById('modal-ship');
  if (!box) return;
  var on = box.style.display !== 'none';
  var ship = on && !!box.querySelector('input[value="shipping"]:checked');
  var addr = document.getElementById('modal-ship-addr');
  if (addr) addr.style.display = ship ? '' : 'none';
  box.querySelectorAll('#modal-ship-addr input').forEach(function (i) { i.required = ship; i.disabled = !ship; });
  var loc = document.getElementById('modal-location');
  var locLabel = loc && (loc.closest('label') || loc.parentNode);
  if (locLabel) locLabel.style.display = ship ? 'none' : '';
  if (loc) loc.required = !ship;
  var base = Number(box.dataset.base) || 0;
  var priceEl = document.getElementById('buy-modal-price');
  if (on && priceEl && base) priceEl.textContent = (base + (ship ? RA_SHIP_CHF : 0)) + ' CHF';
}

function openVoucherModal() {
  var checked = document.querySelector('#voucher-options input[name="bundle"]:checked');
  if (!checked) return;
  var qty = checked.getAttribute('data-qty');
  var price = checked.getAttribute('data-price');
  var VL = { en: 'Gift Voucher', fr: 'Bon cadeau', de: 'Geschenkgutschein' }[(document.documentElement.lang || 'en').slice(0, 2)] || 'Gift Voucher';
  openBuyModal('voucher', {
    title: qty + '× ' + VL,
    price: price,
    qty: qty
  });
}

// Racket-Gutschein (Guti 13.11.2026): 100 / 150 / 200 CHF oder freier Betrag 50–1000, für beide Standorte.
document.addEventListener('change', function (e) {
  if (e.target && e.target.name === 'rvoucher') {
    var w = document.getElementById('rvoucher-custom-wrap');
    if (w) w.style.display = e.target.value === 'custom' ? '' : 'none';
  }
});
function openRacketVoucherModal() {
  var checked = document.querySelector('#rvoucher-options input[name="rvoucher"]:checked');
  if (!checked) return;
  var amt = checked.value;
  if (amt === 'custom') {
    var inp = document.getElementById('rvoucher-custom');
    amt = Math.round(Number(inp && inp.value));
    if (!(amt >= 50 && amt <= 1000)) { if (inp) { inp.focus(); inp.reportValidity && inp.reportValidity(); } return; }
  }
  var RL = { en: 'Racket Voucher', fr: 'Bon raquette', de: 'Racket-Gutschein' }[(document.documentElement.lang || 'en').slice(0, 2)] || 'Racket Voucher';
  openBuyModal('racketvoucher', { title: RL + ' ' + amt + ' CHF', price: amt });
}

function openLessonModal() {
  var checked = document.querySelector('#lesson-options input[name="lesson"]:checked');
  if (!checked) return;
  var qty = parseInt((document.getElementById('lesson-qty') || {}).value || '1', 10);
  var dur = checked.value, price = qty * Number(checked.getAttribute('data-price'));
  var LL = { en: 'Coaching Voucher', fr: 'Bon de cours', de: 'Kurs-Gutschein' }[(document.documentElement.lang || 'en').slice(0, 2)] || 'Coaching Voucher';
  openBuyModal('lesson', { title: qty + '× ' + LL + ' ' + dur + ' Min', price: price, qty: qty, duration: dur });
}

document.addEventListener('DOMContentLoaded', function () {
  var overlay = document.getElementById('buy-modal-overlay');
  if (overlay) {
    var closeBtn = document.getElementById('buy-modal-close');
    if (closeBtn) closeBtn.addEventListener('click', function () {
      overlay.classList.remove('open');
    });
    overlay.addEventListener('click', function (e) {
      if (e.target === overlay) overlay.classList.remove('open');
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') overlay.classList.remove('open');
    });
  }

});

// "Next event" badges + events agenda — reads live from the public Google
// Calendars (Events - Salgesch / Events - Sion). Badges match keywords against
// event titles, e.g. <span data-next-event="Racketero"></span>.
// <div data-agenda="8"></div> renders the next public events; only titles that
// match AGENDA below are shown, so internal entries (team events, cleaning…)
// never appear on the site.
(function () {
  var L = (document.documentElement.lang || 'en').slice(0, 2);
  var LOC = { en: 'en-GB', fr: 'fr-CH', de: 'de-CH' }[L] || 'en-GB';
  var TXT = {
    en: { next: 'Next: ', none: 'Next date announced soon', empty: 'New dates coming soon — follow us on Instagram.' },
    fr: { next: 'Prochaine date : ', none: 'Prochaine date annoncée bientôt', empty: 'Nouvelles dates bientôt — suis-nous sur Instagram.' },
    de: { next: 'Nächstes Datum: ', none: 'Nächstes Datum folgt bald', empty: 'Neue Daten folgen bald — folg uns auf Instagram.' }
  }[L] || {};
  var WA = 'https://wa.me/41772780115?text=';
  // keyword(s) in calendar title → label + link per language (first match wins)
  var AGENDA = [
    { k: ['24h'], l: { en: 'P424 · 24h padel tournament', fr: 'P424 · tournoi de padel 24 h', de: 'P424 · 24-Std.-Padelturnier' }, h: 'padel4ever/' },
    { k: ['amazonia', 'dine'], l: { en: 'Padel +Dine powered by Instinct Amazonia', fr: 'Padel +Dine powered by Instinct Amazonia', de: 'Padel +Dine powered by Instinct Amazonia' }, h: 'padel-dine.html' },
    { k: ['ski'], l: { en: 'Ski &Padel weekend', fr: 'Week-end Ski &Padel', de: 'Ski &Padel Wochenende' }, h: 'ski-and-padel.html' },
    { k: ['rackemix'], l: { en: 'Rackemix', fr: 'Rackemix', de: 'Rackemix' }, h: 'events.html' },
    { k: ['racketero - beginner'], l: { en: 'Racketero · Beginner', fr: 'Racketero · Débutants', de: 'Racketero · Einsteiger' }, h: 'events.html' },
    { k: ['racketero - intermediate'], l: { en: 'Racketero · Intermediate', fr: 'Racketero · Intermédiaires', de: 'Racketero · Fortgeschrittene' }, h: 'events.html' },
    { k: ['racketero'], l: { en: 'Racketero', fr: 'Racketero', de: 'Racketero' }, h: 'events.html' },
    { k: ['pickleball'], l: { en: 'Pickleball Mix & Match', fr: 'Pickleball Mix & Match', de: 'Pickleball Mix & Match' }, h: 'pickleball.html' },
    { k: ['padel initiation', 'initiation'], l: { en: 'Padel initiation · beginners (Sion)', fr: 'Initiation au padel · débutants (Sion)', de: 'Padel-Einführung · Einsteiger (Sion)' }, h: 'training.html' },
    { k: ['level-session', 'level session'], l: { en: 'Coaching · Playtomic level session (Sion)', fr: 'Coaching · séance de niveau Playtomic (Sion)', de: 'Coaching · Playtomic Level-Session (Sion)' }, h: 'training.html' },
    { k: ['paella'], l: { en: 'Padel+Paella', fr: 'Padel+Paella', de: 'Padel+Paella' }, h: 'events.html' },
    { k: ['wine'], l: { en: 'Padel+Wine', fr: 'Padel+Wine', de: 'Padel+Wine' }, h: 'events.html' },
    { k: ['beer'], l: { en: 'Padel+Beer', fr: 'Padel+Beer', de: 'Padel+Beer' }, h: 'events.html' },
    { k: ['fitness'], l: { en: 'Padel+Fitness', fr: 'Padel+Fitness', de: 'Padel+Fitness' }, h: 'events.html' },
    { k: ['rivella'], l: { en: 'Rivella League Final', fr: 'Finale de la Rivella League', de: 'Rivella League Finale' }, h: 'rivella-league.html' },
    { k: ['swisstennis', 'hyundai'], l: null, h: 'events.html' },
    { k: ['veyras tennis tournament kids'], l: { en: 'TC Veyras · Kids tennis tournament', fr: 'TC Veyras · Tournoi de tennis enfants', de: 'TC Veyras · Kinder-Tennisturnier' }, wa: 'TC Veyras', n: '41795885483' },
    { k: ['veyras'], l: { en: 'TC Veyras · Doubles tennis tournament', fr: 'TC Veyras · Tournoi de tennis en double', de: 'TC Veyras · Doppel-Tennisturnier' }, wa: 'TC Veyras', n: '41795885483' }
  ];
  var WA_MSG = { en: 'Hola! I am interested in {e}. Please keep me posted.', fr: 'Hola ! Je suis intéressé·e par {e}. Tenez-moi au courant.', de: 'Hola! Ich interessiere mich für {e}. Haltet mich auf dem Laufenden.' };

  var API_KEY = 'AIzaSyDm1T-ofSLpJVzfpMOzhp7LLzMK1Pg9vpM';
  var CALENDARS = [
    'c_06fae67e3da9afefbea72735459e8b237c81650b84fff9332d50ddaa66509191@group.calendar.google.com', // Events - Salgesch
    'c_3ef252ff359c72bd0187f71d11f948958588fceca659a6d89ae3888ee6710d68@group.calendar.google.com'  // Events - Sion
  ];

  function start(ev) { var s = ev.start.dateTime || ev.start.date; return s.length === 10 ? new Date(s + 'T12:00:00') : new Date(s); }
  function end(ev) { if (!ev.end) return null; var s = ev.end.dateTime || ev.end.date; return s.length === 10 ? new Date(new Date(s + 'T12:00:00').getTime() - 864e5) : new Date(s); }
  function fullDate(d) { var t = d.toLocaleDateString(LOC, { weekday: 'long', day: 'numeric', month: 'long' }); return t.charAt(0).toUpperCase() + t.slice(1); }
  function shortDate(d) { return d.toLocaleDateString(LOC, { weekday: 'short', day: 'numeric', month: 'short' }); }
  function esc(x) { return String(x).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function find(title) {
    var t = (title || '').toLowerCase();
    for (var i = 0; i < AGENDA.length; i++) if (AGENDA[i].k.some(function (k) { return t.indexOf(k) > -1; })) return AGENDA[i];
    return null;
  }

  document.addEventListener('DOMContentLoaded', function () {
    var badges = document.querySelectorAll('[data-next-event]');
    var agendas = document.querySelectorAll('[data-agenda]');
    if ((!badges.length && !agendas.length) || !API_KEY) return;

    var now = new Date().toISOString();
    var future = new Date(Date.now() + 1000 * 60 * 60 * 24 * 300).toISOString(); // ~10-month window

    var timeout = new Promise(function (resolve) { setTimeout(function () { resolve([]); }, 6000); });

    Promise.race([
      Promise.all(CALENDARS.map(function (calId) {
        var url = 'https://www.googleapis.com/calendar/v3/calendars/' + encodeURIComponent(calId) +
          '/events?key=' + API_KEY + '&timeMin=' + now + '&timeMax=' + future +
          '&singleEvents=true&orderBy=startTime&maxResults=250';
        return fetch(url).then(function (r) {
          if (!r.ok) { console.warn('Calendar fetch failed for', calId, r.status); return { items: [] }; }
          return r.json();
        }).catch(function (err) { console.warn('Calendar fetch error for', calId, err); return { items: [] }; });
      })),
      timeout
    ]).then(function (results) {
      var all = (results || []).flatMap(function (r) { return r.items || []; })
        .filter(function (ev) { return ev.status !== 'cancelled' && ev.start; })
        .filter(function (ev, i, arr) { var k = (ev.summary || '') + '|' + (ev.start.dateTime || ev.start.date); return arr.findIndex(function (x) { return (x.summary || '') + '|' + (x.start.dateTime || x.start.date) === k; }) === i; })
        .sort(function (a, b) { return start(a) - start(b); });

      badges.forEach(function (el) {
        var keywords = el.getAttribute('data-next-event').toLowerCase().split(',').map(function (k) { return k.trim(); });
        var match = all.filter(function (ev) {
          var title = (ev.summary || '').toLowerCase();
          return keywords.some(function (k) { return title.indexOf(k) > -1; });
        })[0];
        if (match) {
          el.textContent = (TXT.next || 'Next: ') + fullDate(start(match));
          el.classList.add('next-event-badge');
        } else {
          el.textContent = TXT.none || 'Ask us for the next date';
          el.classList.add('next-event-badge', 'next-event-badge--empty');
        }
      });

      agendas.forEach(function (box) {
        var max = parseInt(box.getAttribute('data-agenda'), 10) || 8;
        var perSeries = {}, rows = [];
        all.forEach(function (ev) {
          if (rows.length >= max) return;
          var m = find(ev.summary); if (!m) return;
          var key = m.k[0]; perSeries[key] = (perSeries[key] || 0) + 1;
          if (perSeries[key] > 2) return; // keep weekly series from flooding the list
          var label = m.l ? (m.l[L] || m.l.en) : (ev.summary || '').replace(/swisstennis/i, 'Swiss Tennis');
          var href = m.h || ((m.n ? 'https://wa.me/' + m.n + '?text=' : WA) + encodeURIComponent((WA_MSG[L] || WA_MSG.en).replace('{e}', label)));
          var s = start(ev), e = end(ev);
          var when = shortDate(s) + (e && e.toDateString() !== s.toDateString() ? ' – ' + shortDate(e) : '');
          rows.push('<a class="ev-row" href="' + esc(href) + '"' + (m.h ? '' : ' target="_blank" rel="noopener"') + '><span class="ev-when">' + esc(when) + '</span><span class="ev-what">' + esc(label) + '</span><span class="ev-go">→</span></a>');
        });
        box.innerHTML = rows.length ? rows.join('') : '<p class="ev-empty">' + esc(TXT.empty || '') + '</p>';
      });
    });
  });
})();

// ------------------------------------------------------------------
// Location picker (Salgesch / Sion), sticky mobile booking bar,
// remembered language choice. Added Sep 2026.
// ------------------------------------------------------------------
(function () {
  var L = (document.documentElement.lang || 'en').slice(0, 2);
  var T = {
    en: { title: 'Where do you want to play?', court: 'Book a court', course: 'Courses', sub: 'Pick your location', close: 'Close', sa: 'Padel · Pickleball · Tennis · Spa · free parking', si: 'Padel · parking on site', tip: 'Racket rental 3–10 CHF · free cancellation up to 24 h before' },
    fr: { title: 'Où veux-tu jouer ?', court: 'Réserver', course: 'Cours', sub: 'Choisis ton lieu', close: 'Fermer', sa: 'Padel · Pickleball · Tennis · Spa · parking gratuit', si: 'Padel · parking sur place', tip: "Location de raquette 3–10 CHF · annulation gratuite jusqu'à 24 h avant" },
    de: { title: 'Wo möchtest du spielen?', court: 'Platz buchen', course: 'Kurse', sub: 'Wähle deinen Standort', close: 'Schliessen', sa: 'Padel · Pickleball · Tennis · Spa · Gratis-Parkplätze', si: 'Padel · Parkplätze vor Ort', tip: 'Schlägermiete 3–10 CHF · kostenlos stornieren bis 24 h vorher' }
  }[L] || null;
  if (!T) return;
  // Texte des Buchungsblocks im Fenster (gleich wie auf der Startseite, siehe tools/ux_home_v2.py)
  var B = {
    en: { h: 'Book a court', wo: 'Where', was: 'What', wann: 'When', d0: 'Today', d1: 'Tomorrow', we: 'Weekend', lead: 'Free padel courts', parts: 'Morning|Afternoon|Evening', one: '1 court free', n: '{n} courts free', full: 'Fully booked', asof: 'As of {t}', cta: 'See free slots', note: 'You book securely on Playtomic', sion: 'Pickleball and tennis are in Salgesch', ctaSpa: 'Book spa time', noteSpa: 'Spa in Salgesch · from 15 CHF · no app needed' },
    fr: { h: 'Réserver un court', wo: 'Où', was: 'Quoi', wann: 'Quand', d0: "Aujourd'hui", d1: 'Demain', we: 'Week-end', lead: 'Courts de padel libres', parts: 'Matin|Après-midi|Soir', one: '1 court libre', n: '{n} courts libres', full: 'Complet', asof: 'État à {t}', cta: 'Voir les créneaux libres', note: 'Tu réserves en toute sécurité sur Playtomic', sion: 'Pickleball et tennis sont à Salgesch', ctaSpa: 'Réserver le spa', noteSpa: 'Spa à Salgesch · dès 15 CHF · sans app' },
    de: { h: 'Platz buchen', wo: 'Wo', was: 'Was', wann: 'Wann', d0: 'Heute', d1: 'Morgen', we: 'Wochenende', lead: 'Freie Padel-Plätze', parts: 'Vormittag|Nachmittag|Abend', one: '1 Platz frei', n: '{n} Plätze frei', full: 'Ausgebucht', asof: 'Stand {t}', cta: 'Freie Zeiten ansehen', note: 'Du buchst sicher über Playtomic', sion: 'Pickleball und Tennis gibt es in Salgesch', ctaSpa: 'Spa-Zeit buchen', noteSpa: 'Spa in Salgesch · ab 15 CHF · ohne App' }
  }[L];
  // Web-App «Free slots» (Apps Script). Dieselbe Adresse wie FREE_URL in tools/ux_home_v2.py.
  var FREE_URL = 'https://script.google.com/macros/s/AKfycbyhaXT98MOSUwf7W7f09CfWK21OaJP3MDpi2dZMk09LLelhNF_Hp5gKe68cpekoxryCEA/exec';
  var SPA_PAGE = '/' + (L === 'en' ? '' : L + '/') + 'spa-and-sauna.html';
  var CLUBS = { salgesch: 'https://playtomic.com/clubs/rackets-academy-salgesch', sion: 'https://playtomic.com/clubs/rackets-academy-sion' };

  // Buchungsblock: baut aus Standort, Sport und Tag den Playtomic-Link und zeigt freie Padel-Plätze.
  // Wird von der Startseite und der Seite «Platz buchen» (home-v2.js) und vom Buchungsfenster unten benutzt.
  function bookCard(card, opts) {
    opts = opts || {};
    var cta = card.querySelector('.hv2-cta');
    var note = card.querySelector('.hv2-note');
    var state = { club: opts.club || 'salgesch', sport: opts.sport || 'PADEL', day: '0' };
    function pad(n) { return (n < 10 ? '0' : '') + n; }
    function dateFor(day) {
      var d = new Date();
      if (day === '1') d.setDate(d.getDate() + 1);
      if (day === 'we') {               // nächster Samstag; am Wochenende selbst: heute
        var w = d.getDay();             // 0 = Sonntag, 6 = Samstag
        if (w !== 0 && w !== 6) d.setDate(d.getDate() + (6 - w));
      }
      return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
    }
    var free = card.querySelector('.hv2-free');
    var freeUrl = card.getAttribute('data-free-url') || '';
    var run = 0;
    function loadFree() {
      if (!free) return;
      var mine = ++run;
      free.hidden = true;                               // nie die Zahlen einer früheren Auswahl stehen lassen
      if (!freeUrl || state.sport !== 'PADEL' || !window.fetch) return;
      fetch(freeUrl + '?club=' + state.club + '&date=' + dateFor(state.day))
        .then(function (r) { return r.json(); })
        .then(function (d) {
          if (mine !== run) return;                     // inzwischen wurde etwas anderes gewählt
          if (!d || !d.ok || !d.parts) return;
          var names = free.dataset.parts.split('|');
          var keys = ['morning', 'afternoon', 'evening'];
          var html = '';
          d.parts.forEach(function (p) {
            var i = keys.indexOf(p.key);
            if (i < 0 || p.past) return;
            var n = Number(p.courts) || 0;
            var txt = n === 0 ? free.dataset.full : (n === 1 ? free.dataset.one : free.dataset.n.replace('{n}', n));
            html += '<span class="hv2-part' + (n === 0 ? ' hv2-part-full' : '') + '"><b>' + names[i] + '</b> ' + txt + '</span>';
          });
          if (!html) return;
          free.innerHTML = '<p class="hv2-free-lead">' + free.dataset.lead + '</p><div class="hv2-parts">' + html +
            '</div><p class="hv2-free-asof">' + free.dataset.asof.replace('{t}', String(d.updated || '').replace(/[^0-9:]/g, '')) + '</p>';
          free.hidden = false;
        })
        .catch(function () {});
    }
    function render() {
      var sionOnly = state.club === 'sion';
      if (sionOnly && state.sport !== 'PADEL') state.sport = 'PADEL';   // Pickleball und Tennis nur in Salgesch
      card.querySelectorAll('.hv2-pill').forEach(function (b) {
        var on = (b.dataset.club && b.dataset.club === state.club) ||
                 (b.dataset.sport && b.dataset.sport === state.sport) ||
                 (b.dataset.day && b.dataset.day === state.day);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
        if (b.dataset.sport && b.dataset.sport !== 'PADEL') b.disabled = sionOnly;
      });
      var spa = state.sport === 'SPA';   // Spa (nur Salgesch): führt zum Spa-Formular mit gewähltem Tag (Gutis OK 04.12.2026)
      if (spa) {
        cta.href = SPA_PAGE + '?date=' + dateFor(state.day) + '&src=bookcard#book';
        cta.removeAttribute('target'); cta.removeAttribute('rel');
      } else {
        cta.href = CLUBS[state.club] + '?date=' + dateFor(state.day) + '&sport=' + state.sport;
        cta.target = '_blank'; cta.rel = 'noopener';
      }
      if (cta.dataset.std) cta.textContent = spa ? cta.dataset.spa : cta.dataset.std;
      if (note) note.textContent = spa ? (note.dataset.spa || '') : (sionOnly ? note.dataset.sion : note.dataset.std);
      var tip = card.parentNode && card.parentNode.querySelector('.loc-tip');   // Schlägermiete/Storno passt nicht zum Spa
      if (tip) tip.hidden = spa;
      if (opts.onChange) opts.onChange(state);
      loadFree();
    }
    card.addEventListener('click', function (e) {
      var b = e.target.closest && e.target.closest('.hv2-pill');
      if (!b || b.disabled) return;
      if (b.dataset.club) state.club = b.dataset.club;
      if (b.dataset.sport) state.sport = b.dataset.sport;
      if (b.dataset.day) state.day = b.dataset.day;
      render();
    });
    render();
    return { set: function (o) { if (o.club) state.club = o.club; if (o.sport) state.sport = o.sport; state.day = '0'; render(); } };
  }
  window.raBookCard = bookCard;

  // Buchungsfenster: derselbe Block wie auf der Startseite, hinter jedem «Platz buchen» (Gutis OK 27.11.2026).
  var bookApi = null, bookOpener = null;
  function openBook(opener) {
    var onPage = document.querySelector('main [data-hv2-book], section [data-hv2-book]');
    if (onPage) {                         // Startseite und «Platz buchen»: der Block steht schon da
      onPage.scrollIntoView({ behavior: 'smooth', block: 'center' });
      var p = onPage.querySelector('.hv2-pill');
      if (p) setTimeout(function () { try { p.focus({ preventScroll: true }); } catch (err) {} }, 400);
      return;
    }
    var last = null;
    try { last = localStorage.getItem('ra_loc'); } catch (err) {}
    var path = location.pathname, q = (location.search.match(/sport=([A-Z]+)/) || [])[1];
    var sport = /tennis/.test(path) || q === 'TENNIS' ? 'TENNIS' : (/pickleball/.test(path) || q === 'PICKLEBALL' ? 'PICKLEBALL' : 'PADEL');
    var club = sport === 'PADEL' && last === 'si' ? 'sion' : 'salgesch';
    var ov = document.getElementById('book-picker');
    if (!ov) {
      var pill = function (attr, label) { return '<button type="button" class="hv2-pill" aria-pressed="false" ' + attr + '>' + label + '</button>'; };
      ov = document.createElement('div');
      ov.id = 'book-picker';
      ov.setAttribute('role', 'dialog');
      ov.setAttribute('aria-modal', 'true');
      ov.setAttribute('aria-labelledby', 'bk-title');
      ov.innerHTML =
        '<div class="bk-sheet">' +
          '<button type="button" class="loc-close" aria-label="' + T.close + '">×</button>' +
          '<h3 id="bk-title">' + B.h + '</h3>' +
          '<div class="hv2-card" data-hv2-book data-free-url="' + FREE_URL + '">' +
            '<div class="hv2-group"><p class="hv2-label" id="bk-wo">' + B.wo + '</p><div class="hv2-pills" role="group" aria-labelledby="bk-wo">' + pill('data-club="salgesch"', 'Salgesch') + pill('data-club="sion"', 'Sion') + '</div><p class="bk-info"></p></div>' +
            '<div class="hv2-group"><p class="hv2-label" id="bk-was">' + B.was + '</p><div class="hv2-pills" role="group" aria-labelledby="bk-was">' + pill('data-sport="PADEL"', 'Padel') + pill('data-sport="PICKLEBALL"', 'Pickleball') + pill('data-sport="TENNIS"', 'Tennis') + pill('data-sport="SPA"', 'Spa') + '</div></div>' +
            '<div class="hv2-group"><p class="hv2-label" id="bk-wann">' + B.wann + '</p><div class="hv2-pills" role="group" aria-labelledby="bk-wann">' + pill('data-day="0"', B.d0) + pill('data-day="1"', B.d1) + pill('data-day="we"', B.we) + '</div></div>' +
            '<div class="hv2-free" hidden aria-live="polite" data-lead="' + B.lead + '" data-parts="' + B.parts + '" data-one="' + B.one + '" data-n="' + B.n + '" data-full="' + B.full + '" data-asof="' + B.asof + '"></div>' +
            '<div class="hv2-go"><a class="btn btn-green hv2-cta" href="' + CLUBS.salgesch + '?sport=PADEL" target="_blank" rel="noopener" data-std="' + B.cta + '" data-spa="' + B.ctaSpa + '">' + B.cta + '</a><p class="hv2-note" data-std="' + B.note + '" data-sion="' + B.sion + '" data-spa="' + B.noteSpa + '">' + B.note + '</p></div>' +
          '</div>' +
          '<p class="loc-tip">' + T.tip + '</p>' +
        '</div>';
      document.body.appendChild(ov);
      var info = ov.querySelector('.bk-info');
      var close = function () { ov.classList.remove('open'); if (bookOpener && bookOpener.focus) { try { bookOpener.focus(); } catch (err) {} } };
      bookApi = bookCard(ov.querySelector('[data-hv2-book]'), {
        club: club, sport: sport,
        onChange: function (st) {
          info.textContent = st.club === 'sion' ? T.si : T.sa;
          try { localStorage.setItem('ra_loc', st.club === 'sion' ? 'si' : 'sa'); } catch (err) {}
        }
      });
      ov.addEventListener('click', function (e) {
        if (e.target === ov || e.target.closest('.loc-close')) close();
        if (e.target.closest('.hv2-cta')) setTimeout(function () { ov.classList.remove('open'); }, 300);
      });
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && ov.classList.contains('open')) close(); });
    } else {
      bookApi.set({ club: club, sport: sport });
    }
    bookOpener = opener || null;
    ov.classList.add('open');
    var c = ov.querySelector('.loc-close');
    if (c) { try { c.focus({ preventScroll: true }); } catch (err) {} }
  }
  window.openBookPicker = openBook;

  var URLS = {
    court: { sa: 'https://playtomic.com/tenant/f89dfa07-4283-453e-8be3-316f9bd060d3', si: 'https://playtomic.com/tenant/c2ce2a9e-ab52-4191-bf7f-0c0aa70a2701' },
    academy: { sa: 'https://tinyurl.com/Academy-Salgesch', si: 'https://tinyurl.com/Academy-Sion' }
  };

  function openPicker(kind) {
    var u = URLS[kind] || URLS.court;
    var ov = document.getElementById('loc-picker');
    if (!ov) {
      ov = document.createElement('div');
      ov.id = 'loc-picker';
      ov.setAttribute('role', 'dialog');
      ov.setAttribute('aria-modal', 'true');
      ov.innerHTML =
        '<div class="loc-sheet">' +
          '<button type="button" class="loc-close" aria-label="' + T.close + '">×</button>' +
          '<p class="loc-sub">' + T.sub + '</p>' +
          '<h3>' + T.title + '</h3>' +
          '<a class="loc-btn" data-loc="sa" target="_blank" rel="noopener"><strong>Salgesch</strong><span>' + T.sa + '</span></a>' +
          '<a class="loc-btn" data-loc="si" target="_blank" rel="noopener"><strong>Sion</strong><span>' + T.si + '</span></a>' +
          '<p class="loc-tip">' + T.tip + '</p>' +
        '</div>';
      document.body.appendChild(ov);
      ov.addEventListener('click', function (e) {
        if (e.target === ov || e.target.closest('.loc-close')) ov.classList.remove('open');
        var b = e.target.closest('.loc-btn');
        if (b) {
          try { localStorage.setItem('ra_loc', b.getAttribute('data-loc')); } catch (err) {}
          setTimeout(function () { ov.classList.remove('open'); }, 300);
        }
      });
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape') ov.classList.remove('open'); });
    }
    ov.querySelector('[data-loc="sa"]').href = u.sa;
    ov.querySelector('[data-loc="si"]').href = u.si;
    var last = null;
    try { last = localStorage.getItem('ra_loc'); } catch (err) {}
    ov.querySelectorAll('.loc-btn').forEach(function (b) { b.classList.toggle('last', b.getAttribute('data-loc') === last); });
    ov.classList.add('open');
  }
  window.openLocationPicker = openPicker;

  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('[data-pick]');
    if (!a) return;
    e.preventDefault();
    var kind = a.getAttribute('data-pick');
    if (kind === 'court') openBook(a); else openPicker(kind);   // Kurse (academy) behalten das Standort-Fenster
  });

  // remember explicit language choice (used by the auto-language redirect)
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('.lang-menu a');
    if (!a) return;
    var h = a.getAttribute('href') || '';
    var lang = h === '#' ? L : (/(^|\/)fr\//.test(h) ? 'fr' : (/(^|\/)de\//.test(h) ? 'de' : 'en'));
    try { localStorage.setItem('ra_lang', lang); } catch (err) {}
  });

  // sticky booking bar (mobile only, via CSS)
  document.addEventListener('DOMContentLoaded', function () {
    if (document.querySelector('.sticky-book')) return;
    var bar = document.createElement('div');
    bar.className = 'sticky-book';
    bar.innerHTML =
      '<button type="button" class="sb-court" data-pick="court">' + T.court + '</button>' +
      '<a class="sb-course" href="training.html">' + T.course + '</a>';
    if (/padel-dine/.test(location.pathname)) {
      var TK = { en: 'Keep me posted', fr: 'Me tenir au courant', de: 'Vormerken lassen' }[L] || 'Keep me posted';
      bar.innerHTML = '<a class="sb-court" href="#tk-book">' + TK + '</a>';
    } else if (/ski-and-padel/.test(location.pathname)) {
      var SK = { en: 'Choose your weekend', fr: 'Choisir mon week-end', de: 'Wochenende wählen' }[L] || 'Choose your weekend';
      bar.innerHTML = '<a class="sb-court" href="#camp-book">' + SK + '</a>';
      // Im Buchungsblock: Leiste zeigt den Buchungsknopf mit Total statt «Wochenende wählen»;
      // ist der echte Knopf selbst sichtbar, verschwindet die Leiste (sonst stünden zwei gleiche Knöpfe da).
      (function () {
        var sec = document.getElementById('camp-book'), go = document.getElementById('camp-go'), tot = document.getElementById('camp-sum-total');
        if (!sec || !go || !tot || !window.IntersectionObserver) return;
        var inSec = false, goVis = false, link = bar.firstChild;
        function upd() {
          var m = (tot.textContent || '').match(/[\d'’]+ CHF/);
          link.textContent = inSec ? go.textContent + (m ? ' · ' + m[0] : '') : SK;
          bar.classList.toggle('sb-off', goVis);
        }
        link.addEventListener('click', function (e) { if (inSec && !go.disabled) { e.preventDefault(); go.click(); } });
        new IntersectionObserver(function (en) { inSec = en[0].isIntersecting; upd(); }, { rootMargin: '-45% 0px -45% 0px' }).observe(sec);
        new IntersectionObserver(function (en) { goVis = en[0].isIntersecting; upd(); }, { rootMargin: '0px 0px -80px 0px' }).observe(go);
        sec.addEventListener('change', function () { setTimeout(upd, 0); });
      })();
    } else if (/\/rackets\//.test(location.pathname)) {
      var buy = document.querySelector('.buy-btn'), tst = document.querySelector('.product-test-btn');
      var RB = { en: ['Buy', 'Test · 10 CHF'], fr: ['Acheter', 'Tester · 10 CHF'], de: ['Kaufen', 'Testen · 10 CHF'] }[L] || ['Buy', 'Test'];
      // Ausverkauft (Kaufknopf gesperrt): kein Kaufknopf in der Leiste, nur «Testen» (Guti 29.12.2026).
      // Bestand und Preis kommen erst nach dem Laden aus dem Sheet, darum bei jeder Änderung am Kaufknopf neu zeichnen.
      var rbar = bar;
      var draw = function () {
        var canBuy = buy && !buy.disabled;
        var pr = canBuy && (buy.getAttribute('onclick') || '').match(/price:(\d+)/);
        rbar.innerHTML = (canBuy ? '<button type="button" class="sb-court">' + RB[0] + (pr ? ' · ' + pr[1] + ' CHF' : '') + '</button>' : '') +
          (tst ? '<a class="sb-course" href="' + tst.getAttribute('href') + '" target="_blank" rel="noopener">' + RB[1] + '</a>' : '');
        if (canBuy) rbar.firstChild.addEventListener('click', function () { buy.click(); });
      };
      draw();
      if (buy && window.MutationObserver) new MutationObserver(draw).observe(buy, { attributes: true, attributeFilter: ['disabled', 'onclick'] });
      // UX W25 (Guti 29.12.2026): Leiste erst zeigen, wenn der Kaufknopf der Seite nach oben aus dem Bild gescrollt ist
      // (sonst steht die Kaufaktion doppelt da und die Leiste verdeckt die Vorschaufotos).
      if (buy && window.IntersectionObserver) {
        rbar.classList.add('sb-off');
        new IntersectionObserver(function (en) {
          var e = en[en.length - 1], off = e.isIntersecting || e.boundingClientRect.top > 80;
          rbar.classList.toggle('sb-off', off);
          document.body.classList.toggle('has-sticky-book', !off);
        }, { rootMargin: '-80px 0px 100000px 0px' }).observe(buy);
      }
    } else if (/shop\.html/.test(location.pathname)) {
      // Shop (UX W22, Guti 21.12.2026): keine feste Leiste, der Umschalter Schläger / Gutscheine / Floky steht im Seitenkopf.
      bar = null;
    } else if (/kids-camp/.test(location.pathname)) {
      bar.innerHTML = '<a class="sb-court" href="#dates">' + ({ en: 'Reserve a spot', fr: 'Réserver une place', de: 'Platz reservieren' }[L] || 'Reserve') + '</a>';
    } else if (/kids-birthday/.test(location.pathname)) {
      bar.innerHTML = '<a class="sb-court" href="#inquiry">' + ({ en: 'Request a birthday', fr: 'Demander un anniversaire', de: 'Geburtstag anfragen' }[L] || 'Request') + '</a>';
    } else if (/company-events/.test(location.pathname)) {
      bar.innerHTML = '<a class="sb-court" href="#inquiry">' + ({ en: 'Request an offer', fr: 'Demander une offre', de: 'Offerte anfragen' }[L] || 'Request') + '</a>';
    } else if (/\/company(\.html)?$/.test(location.pathname)) {
      // Firmen-Übersicht (UX W23): gleiche Aktion wie auf company-events, führt direkt zum Anfrageformular.
      bar.innerHTML = '<a class="sb-court" href="company-events.html#inquiry">' + ({ en: 'Request a company event', fr: "Demander un événement d'entreprise", de: 'Firmenevent anfragen' }[L] || 'Request a company event') + '</a>';
    } else if (/training\.html/.test(location.pathname)) {
      var TR = { en: ['Intro course', 'Memberships'], fr: ["Cours d'initiation", 'Abonnements'], de: ['Einführungskurs', 'Abos'] }[L] || ['Intro', 'Plans'];
      bar.innerHTML = '<a class="sb-court" href="https://tinyurl.com/Academy-Sion" target="_blank" rel="noopener">' + TR[0] + '</a><a class="sb-course" href="#plans">' + TR[1] + '</a>';
    } else if (/spa-and-sauna/.test(location.pathname)) {
      var SP = { en: 'Book spa', fr: 'Réserver le spa', de: 'Spa buchen' }[L] || 'Book spa';
      bar.innerHTML = '<a class="sb-court" href="https://playtomic.com/clubs/rackets-academy-salgesch" target="_blank" rel="noopener">' + SP + '</a>' +
        '<a class="sb-course" href="#private">' + ({ en: 'Private spa', fr: 'Spa privé', de: 'Privat-Spa' }[L] || 'Private spa') + '</a>';
    }
    if (bar) {
      document.body.appendChild(bar);
      document.body.classList.add('has-sticky-book');
    }

    // event pages: top banner promotes the event instead of court booking
    var EV = null;
    if (/padel-dine/.test(location.pathname)) EV = {
      en: ['Padel +Dine · next date: TBD · Salgesch', 'Keep me posted →'],
      fr: ['Padel +Dine · prochaine date : TBD · Salgesch', 'Me tenir au courant →'],
      de: ['Padel +Dine · nächstes Datum: TBD · Salgesch', 'Vormerken lassen →'], h: '#tk-book' };
    else if (/ski-and-padel/.test(location.pathname)) EV = {
      en: ['Ski &Padel · February 2027 · 12 places per weekend', 'Choose your weekend →'],
      fr: ['Ski &Padel · février 2027 · 12 places par week-end', 'Choisir mon week-end →'],
      de: ['Ski &Padel · Februar 2027 · 12 Plätze pro Wochenende', 'Wochenende wählen →'], h: '#camp-book' };
    var track = EV && document.querySelector('.promo-track');
    if (track) {
      var tx = EV[L] || EV.en, one = '<span>' + tx[0] + ' — <a href="' + EV.h + '">' + tx[1] + '</a></span>';
      track.innerHTML = one + one + one;
    }
  });
})();

// ------------------------------------------------------------------
// Meta Pixel — measures which Instagram/Facebook ads lead to bookings.
// Loads ONLY after cookie consent ("In · accept").
// ------------------------------------------------------------------
var RA_PIXEL_ID = '1826093361488124';
function raPixelLoad() {
  if (!RA_PIXEL_ID || window.fbq) return;
  try { if (localStorage.getItem('ra_consent') !== 'granted') return; } catch (e) { return; }
  !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?
  n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;
  n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;
  t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,
  document,'script','https://connect.facebook.net/en_US/fbevents.js');
  fbq('init', RA_PIXEL_ID);
  fbq('track', 'PageView');
}
function raPixel(name, params, custom, eventId) {
  if (typeof window.fbq !== 'function') return;
  if (eventId) fbq(custom ? 'trackCustom' : 'track', name, params || {}, { eventID: String(eventId) });
  else fbq(custom ? 'trackCustom' : 'track', name, params || {});
}
raPixelLoad();
// RACKETS+ sign-up: click on the WhatsApp join link counts as a lead (Meta pixel; GA4 event rackets_plus_signup is sent in the page head).
document.addEventListener('click', function (e) {
  var a = e.target.closest && e.target.closest('a[href*="tinyurl.com/RA-Plus"]');
  if (a) raPixel('Lead', { content_name: 'rackets_plus' });
}, true);

// Value + product of a checkout form (hidden "price" field; camp/shop/ticket forms).
function raCheckoutParams(f) {
  var p = { currency: 'CHF' };
  var price = f && f.querySelector('[name="price"]');
  var v = price ? parseFloat(String(price.value).replace(/[^0-9.]/g, '')) : NaN;
  if (v > 0) p.value = v;
  var id = f && (f.querySelector('[name="campId"]') || f.querySelector('[name="racketModel"]') || f.querySelector('[name="formType"]'));
  if (id && id.value) p.content_name = id.value;
  var pkg = f && f.querySelector('[name="campPackage"]');
  if (pkg && pkg.value) p.content_category = pkg.value;
  return p;
}
// Texte nach erfolgreicher Zahlung (Widget im Formular und Rückkehr von der SumUp-/Bankseite).
// Spa: eigener Text mit Playtomic-Bestätigung und Türcode (Gutis Entscheid 04.12.2026).
var RA_PAID_TXT = {
  en: { checking: 'Checking your payment…', failOk: 'The payment did not go through', failText: 'Your bank or SumUp declined the payment, so nothing was booked. Please try again or use another card.', waitOk: 'We are still checking your payment', waitText: 'As soon as it is confirmed, you will get an email from us.', ok: 'Payment successful! 🎾', text: 'Thank you! You will receive a confirmation by email within a few minutes.',
        spaOk: 'Your spa time is booked ✓', spaText: 'Thank you! You will get an email from us with your booking within a few minutes, then your booking confirmation from Playtomic and an email from us with the door code.',
        hint: 'No email? Please check your spam folder or message us on <a href="https://wa.me/41772780115" target="_blank" rel="noopener">WhatsApp</a>.', close: 'OK' },
  fr: { checking: 'Vérification du paiement…', failOk: 'Le paiement n’a pas abouti', failText: 'Ta banque ou SumUp a refusé le paiement, rien n’a donc été réservé. Réessaie ou utilise une autre carte.', waitOk: 'Nous vérifions encore ton paiement', waitText: 'Dès qu’il est confirmé, tu reçois un e-mail de notre part.', ok: 'Paiement réussi ! 🎾', text: 'Merci ! Tu recevras une confirmation par e-mail dans quelques minutes.',
        spaOk: 'Ton moment spa est réservé ✓', spaText: 'Merci ! Tu reçois dans les minutes qui suivent un e-mail de notre part avec ta réservation, puis ta confirmation de réservation Playtomic et un e-mail de notre part avec le code de la porte.',
        hint: 'Pas d’e-mail ? Regarde dans tes spams ou écris-nous sur <a href="https://wa.me/41772780115" target="_blank" rel="noopener">WhatsApp</a>.', close: 'OK' },
  de: { checking: 'Zahlung wird geprüft…', failOk: 'Die Zahlung hat nicht geklappt', failText: 'Deine Bank oder SumUp hat die Zahlung abgelehnt, darum ist nichts gebucht. Bitte versuch es nochmal oder nimm eine andere Karte.', waitOk: 'Wir prüfen deine Zahlung noch', waitText: 'Sobald sie bestätigt ist, bekommst du eine E-Mail von uns.', ok: 'Zahlung erfolgreich! 🎾', text: 'Danke! Du bekommst in wenigen Minuten eine Bestätigung per E-Mail.',
        spaOk: 'Deine Spa-Zeit ist gebucht ✓', spaText: 'Danke! Du bekommst in den nächsten Minuten eine E-Mail von uns mit deiner Buchung, danach die Buchungsbestätigung von Playtomic und eine E-Mail von uns mit dem Code für die Tür.',
        hint: 'Keine E-Mail? Schau bitte im Spam-Ordner nach oder schreib uns auf <a href="https://wa.me/41772780115" target="_blank" rel="noopener">WhatsApp</a>.', close: 'OK' }
};
function raPaidHtml(spa) {
  var T = RA_PAID_TXT[(document.documentElement.lang || 'en').slice(0, 2)] || RA_PAID_TXT.en;
  return '<div class="pay-done"><h3>' + (spa ? T.spaOk : T.ok) + '</h3><p>' + (spa ? T.spaText : T.text) +
    '</p><p class="pay-hint">' + T.hint + '</p></div>';
}
// Back from the SumUp payment page / bank check (3-D Secure): ...?paid=<ref>&amount=<CHF>.
// SumUp kommt auch nach ABGELEHNTER Zahlung hierher zurück (Testkauf Spa 04.12.2026). Darum erst beim Shop
// nachfragen (Return.gs, ?action=status) und nur bei PAID «erfolgreich» zeigen und den Kauf zählen.
var RA_SHOP_URL = 'https://script.google.com/macros/s/AKfycbwLWTwsILcSkAHe9FSKjicU1pUk5s3nxSnS4PQ2Tws2RVejiHjBltJJ8gKpmIe3JLRe/exec';
(function () {
  try {
    var q = new URLSearchParams(location.search), ref = q.get('paid'), amount = parseFloat(q.get('amount')) || 0;
    if (!ref) return;
    q.delete('paid'); q.delete('amount'); q.delete('checkout_id');
    history.replaceState(null, '', location.pathname + (q.toString() ? '?' + q : '') + location.hash);
    var key = 'ra_paid_' + ref;
    if (localStorage.getItem(key)) return;   // schon gezeigt und gezählt
    var T = RA_PAID_TXT[(document.documentElement.lang || 'en').slice(0, 2)] || RA_PAID_TXT.en;
    var spa = /spa-and-sauna/.test(location.pathname), box, tries = 0;
    function card(html) {
      if (!box || !box.isConnected) {   // auch nach «OK» während der Prüfung das Ergebnis wieder zeigen (Gegenleser G2)
        box = document.createElement('div');
        box.className = 'paid-overlay'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true');
        box.addEventListener('click', function (e) { if (e.target === box || e.target.className === 'paid-close') box.remove(); });
        document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && box) box.remove(); });
        document.body.appendChild(box);
      }
      box.innerHTML = '<div class="paid-card">' + html + '<button type="button" class="paid-close">' + T.close + '</button></div>';
      box.querySelector('.paid-close').focus();
    }
    function done(status) {
      if (status === 'PAID') {
        card(raPaidHtml(spa));
        raPixel('Purchase', { value: amount, currency: 'CHF' }, false, ref);
        if (typeof gtag === 'function') gtag('event', 'purchase', { value: amount, currency: 'CHF', transaction_id: ref });
        localStorage.setItem(key, '1');
      } else if (status === 'FAILED') {
        card('<div class="pay-done"><h3>' + T.failOk + '</h3><p>' + T.failText + '</p></div>');
        localStorage.setItem(key, '1');
      } else card('<div class="pay-done"><h3>' + T.waitOk + '</h3><p>' + T.waitText + '</p><p class="pay-hint">' + T.hint + '</p></div>');
    }
    function check() {
      fetch(RA_SHOP_URL + '?action=status&ref=' + encodeURIComponent(ref))
        .then(function (r) { return r.json(); })
        .then(function (j) {
          var s = j && j.ok ? j.status : 'UNKNOWN';
          if (s === 'PENDING' && ++tries < 5) return setTimeout(check, 3000);   // SumUp noch nicht fertig
          done(s);
        })
        .catch(function () { if (++tries < 5) setTimeout(check, 3000); else done('UNKNOWN'); });
    }
    var start = function () { card('<div class="pay-done"><h3>' + T.checking + '</h3></div>'); check(); };
    if (document.body) start(); else document.addEventListener('DOMContentLoaded', start);
  } catch (e) {}
})();
document.addEventListener('click', function (e) {
  var a = e.target.closest && e.target.closest('a[href]');
  if (!a) return;
  var h = a.href;
  if (/playtomic\.com/.test(h)) raPixel('PlaytomicClick', { link: h }, true);
  else if (/wa\.me|whatsapp\.com/.test(h)) raPixel('Contact', { method: 'whatsapp' });
  else if (/tinyurl\.com\/RA-Plus/i.test(h)) raPixel('Lead', { content_name: 'Rackets+' });
}, true);
document.addEventListener('submit', function (e) {
  var f = e.target;
  if (f && /script\.google/.test(f.action || '')) raPixel('InitiateCheckout', raCheckoutParams(f));
}, true);

// ------------------------------------------------------------------
// Cookie consent — "Your serve" (Google Consent Mode v2)
// ------------------------------------------------------------------
(function () {
  var L = (document.documentElement.lang || 'en').slice(0, 2);
  var T = {
    en: { s: 'Cookies for our stats and to measure our ads on Meta and Google. We never sell your data.', t: 'Your serve', p: 'We use cookies for visitor stats and to measure our ads on Instagram & Facebook (Meta) and Google. We never sell your data. The ball is in your court.', yes: 'In · accept', no: 'Out · decline', more: 'Privacy', set: 'Cookie settings' },
    fr: { s: 'Cookies pour nos stats et pour mesurer nos pubs Meta et Google. On ne vend jamais tes données.', t: 'À toi de servir', p: 'On utilise des cookies pour nos statistiques et pour mesurer nos pubs sur Instagram & Facebook (Meta) et Google. On ne vend jamais tes données. La balle est dans ton camp.', yes: 'In · accepter', no: 'Out · refuser', more: 'Confidentialité', set: 'Paramètres cookies' },
    de: { s: 'Cookies für unsere Statistik und um unsere Werbung auf Meta und Google zu messen. Wir verkaufen deine Daten nie.', t: 'Dein Aufschlag', p: 'Wir nutzen Cookies für Besucherstatistiken und um unsere Werbung auf Instagram & Facebook (Meta) und Google zu messen. Wir verkaufen deine Daten nie. Der Ball liegt bei dir.', yes: 'In · annehmen', no: 'Out · ablehnen', more: 'Datenschutz', set: 'Cookie-Einstellungen' }
  }[L] || null;
  if (!T) return;
  function get() { try { return localStorage.getItem('ra_consent'); } catch (e) { return null; } }
  function choose(v) {
    try { localStorage.setItem('ra_consent', v); } catch (e) {}
    if (typeof gtag === 'function') gtag('consent', 'update', { analytics_storage: v, ad_storage: v, ad_user_data: v });
    if (v === 'granted') raPixelLoad();
    var el = document.getElementById('serve-banner');
    document.body.classList.remove('consent-open');
    if (el) { el.classList.add('hit-' + (v === 'granted' ? 'in' : 'out')); setTimeout(function () { el.remove(); }, 650); }
  }
  function show() {
    if (document.getElementById('serve-banner')) return;
    var el = document.createElement('div');
    el.id = 'serve-banner';
    el.setAttribute('role', 'dialog');
    el.setAttribute('aria-label', T.t);
    el.innerHTML =
      '<div class="sv-court" aria-hidden="true"><span class="sv-net"></span><span class="sv-ball"></span></div>' +
      '<div class="sv-body">' +
        '<p class="sv-title">' + T.t + ' <span aria-hidden="true">🎾</span></p>' +
        '<p class="sv-text"><span class="sv-long">' + T.p + '</span><span class="sv-short">' + T.s + '</span> <a href="privacy-policy.html">' + T.more + '</a></p>' +
        '<div class="sv-btns">' +
          '<button type="button" class="sv-no">' + T.no + '</button>' +
          '<button type="button" class="sv-yes">' + T.yes + '</button>' +
        '</div>' +
      '</div>';
    document.body.appendChild(el);
    document.body.classList.add('consent-open');
    el.querySelector('.sv-yes').addEventListener('click', function () { choose('granted'); });
    el.querySelector('.sv-no').addEventListener('click', function () { choose('denied'); });
  }
  window.openCookieSettings = show;
  document.addEventListener('DOMContentLoaded', function () {
    var fb = document.querySelector('.footer-bottom');
    if (fb && !fb.querySelector('.cookie-settings')) {
      var s = document.createElement('span');
      s.innerHTML = '<a href="#" class="cookie-settings">' + T.set + '</a>';
      fb.appendChild(s);
      s.firstChild.addEventListener('click', function (e) { e.preventDefault(); show(); });
    }
    if (!get()) setTimeout(show, 900);
  });
})();

// ------------------------------------------------------------------
// Shop checkout: Apps Script creates the SumUp checkout and returns JSON
// {ok,id,url}; payment then happens in the SumUp card widget inside our
// modal (pop-up). Fallback: SumUp hosted payment page.
// ------------------------------------------------------------------
(function () {
  var L = (document.documentElement.lang || 'en').slice(0, 2);
  var M = {
    en: { wait: 'Preparing secure payment, a few seconds…', err: 'Something went wrong. Please try again or message us on WhatsApp.', secure: 'Secure payment via SumUp', alt: 'Pay on the SumUp page instead', ok: 'Payment successful! 🎾', okText: 'Thank you! You will receive a confirmation by email within a few minutes.', fail: 'The payment did not go through. Please check your details or try another card.', loc: 'en-GB' },
    fr: { wait: 'Préparation du paiement sécurisé, quelques secondes…', err: 'Un problème est survenu. Réessaie ou écris-nous sur WhatsApp.', secure: 'Paiement sécurisé via SumUp', alt: 'Payer plutôt sur la page SumUp', ok: 'Paiement réussi ! 🎾', okText: 'Merci ! Tu recevras une confirmation par e-mail dans quelques minutes.', fail: "Le paiement n'a pas abouti. Vérifie tes données ou essaie une autre carte.", loc: 'fr-CH' },
    de: { wait: 'Sichere Zahlung wird vorbereitet, ein paar Sekunden…', err: 'Da ist etwas schiefgelaufen. Bitte versuch es nochmal oder schreib uns auf WhatsApp.', secure: 'Sichere Zahlung über SumUp', alt: 'Stattdessen auf der SumUp-Seite bezahlen', ok: 'Zahlung erfolgreich! 🎾', okText: 'Danke! Du bekommst in wenigen Minuten eine Bestätigung per E-Mail.', fail: 'Die Zahlung hat nicht geklappt. Bitte prüf deine Angaben oder versuch eine andere Karte.', loc: 'de-CH' }
  }[L] || null;
  if (!M) return;
  var SDK = 'https://gateway.sumup.com/gateway/ecom/card/v2/sdk.js';
  // Google Pay im SumUp-Kartenfeld (09.12.2026). Händler-Nummer aus der Google Pay & Wallet Console.
  // 12.12.2026: Google hat die Website freigegeben (Konsole «Active»), Gutis Ja: für alle eingeschaltet.
  var GPAY = { merchantId: 'BCR2DN6D7LW237SV', merchantName: 'Rackets Academy' }, GPAY_LIVE = true;
  function gpayOn() {
    // 10.12.2026: Wo Apple Pay geht (Safari auf iPhone/Mac), kein Google Pay. Im Test mit Google Pay fehlte Apple Pay (Gutis Screenshot); Ursache bei SumUp nicht belegt.
    try { if (window.ApplePaySession && window.ApplePaySession.canMakePayments()) return false; } catch (x) {}
    if (GPAY_LIVE) return true;
    try {
      if (/google-pay-demo-mode|gpay-test/.test(location.hash)) localStorage.setItem('ra_gpay', '1');
      return localStorage.getItem('ra_gpay') === '1';
    } catch (x) { return false; }
  }

  // 10.12.2026: Das SumUp-Zahlungsfeld wird schon geladen, sobald jemand das Formular anfasst (spart Zeit beim Bezahlen).
  var sdkTag = null, sdkWait = [];
  function loadSdk(cb, fail) {
    if (window.SumUpCard) return cb();
    var done = false, t = setTimeout(function () { if (!done) { done = true; fail(); } }, 8000);
    sdkWait.push(function (ok) { if (done) return; done = true; clearTimeout(t); ok && window.SumUpCard ? cb() : fail(); });
    if (sdkTag) return;
    sdkTag = document.createElement('script');
    sdkTag.src = SDK;
    sdkTag.onload = function () { var w = sdkWait; sdkWait = []; w.forEach(function (f) { f(true); }); };
    sdkTag.onerror = function () { var w = sdkWait; sdkWait = []; sdkTag = null; w.forEach(function (f) { f(false); }); };
    document.head.appendChild(sdkTag);
  }
  function preloadSdk(e) {
    var f = e.target && e.target.closest && e.target.closest('#buy-modal-form');
    if (f && !window.SumUpCard && !sdkTag) loadSdk(function () {}, function () {});
  }
  document.addEventListener('focusin', preloadSdk);
  document.addEventListener('pointerdown', preloadSdk);

  function showPay(form, j) {
    form.style.display = 'none';
    var pane = document.createElement('div');
    pane.className = 'pay-pane';
    pane.innerHTML =
      '<div class="pay-secure"><span aria-hidden="true">🔒</span> ' + M.secure + '</div>' +
      '<div id="sumup-card"></div>' +
      '<a class="pay-alt" href="' + j.url + '">' + M.alt + '</a>';
    form.parentNode.appendChild(pane);
    // Leaving for the SumUp page: count it, so these checkouts are not invisible.
    var alt = pane.querySelector('.pay-alt');
    if (alt) alt.addEventListener('click', function () {
      raPixel('AddPaymentInfo', { value: Number(j.amount) || 0, currency: 'CHF', content_name: 'sumup_hosted' });
    });
    function onPaid() {
      pane.innerHTML = raPaidHtml(!!form.querySelector('input[name="formType"][value="spa"]'));
      var pref = j.ref || j.id; // same id as the ?paid=<ref> return from the SumUp page -> no double count
      if (typeof gtag === 'function') gtag('event', 'purchase', { value: Number(j.amount) || 0, currency: 'CHF', transaction_id: pref });
      raPixel('Purchase', { value: Number(j.amount) || 0, currency: 'CHF' }, false, pref);
      try { localStorage.setItem('ra_paid_' + pref, '1'); } catch (x) {}
    }
    loadSdk(function () {
      try {
        var cfg = {
          id: 'sumup-card',
          checkoutId: j.id,
          locale: M.loc,
          currency: 'CHF',
          amount: j.amount ? String(j.amount) : undefined,
          onResponse: function (type, body) {
            if (type === 'success') onPaid();
            else if (type === 'fail' || type === 'error') {
              // 09.12.2026: Nach fail/error zurück zum Formular (Angaben bleiben stehen); «Bezahlen» legt dann einen
              // neuen Checkout an. Der alte kann bei SumUp offen bleiben, checkPendingOrders prüft ihn weiter.
              // Vorher beim Shop nachfragen: «error» heisst nicht sicher, dass nichts bezahlt wurde (Gegenleser G1).
              var back = function () {
                pane.remove();
                form.style.display = '';
                var b = form.querySelector('button[type="submit"]');
                if (b) { b.disabled = false; b.textContent = b.dataset.label || b.textContent; }
                var n = form.querySelector('.checkout-error') || document.createElement('p');
                n.className = 'checkout-error'; n.textContent = M.fail;
                form.appendChild(n);
                (b || n).scrollIntoView({ block: 'center', behavior: 'smooth' });
              };
              if (!j.ref || typeof RA_SHOP_URL === 'undefined') return back();
              fetch(RA_SHOP_URL + '?action=status&ref=' + encodeURIComponent(j.ref))
                .then(function (r) { return r.json(); })
                .then(function (s) { if (s && s.ok && s.status === 'PAID') onPaid(); else back(); })
                .catch(back);
            }
          }
        };
        if (gpayOn()) cfg.googlePay = GPAY;
        window.SumUpCard.mount(cfg);
      } catch (x) { window.location.href = j.url; }
    }, function () { window.location.href = j.url; });
  }

  document.addEventListener('submit', function (e) {
    var form = e.target;
    if (!form || form.id !== 'buy-modal-form' || form.dataset.fallback === '1') return;
    e.preventDefault();
    var btn = form.querySelector('button[type="submit"]');
    if (btn) { if (!btn.dataset.label) btn.dataset.label = btn.textContent; btn.disabled = true; btn.textContent = M.wait; }
    var old = form.querySelector('.checkout-error'); if (old) old.remove();

    var data = new URLSearchParams(new FormData(form));
    data.set('mode', 'json');
    data.set('lang', L);
    fetch(form.action, { method: 'POST', body: data })
      .then(function (r) { return r.text(); })
      .then(function (txt) {
        var j;
        try { j = JSON.parse(txt); } catch (x) { throw new Error('bad response'); }
        if (!j.ok) throw new Error(j.error || 'error');
        if (j.id) showPay(form, j); else window.location.href = j.url;
      })
      .catch(function (x) {
        if (x instanceof TypeError) { form.dataset.fallback = '1'; form.target = '_self'; form.submit(); return; }
        if (btn) { btn.disabled = false; btn.textContent = btn.dataset.label; }
        var p = document.createElement('p');
        p.className = 'checkout-error';
        p.textContent = M.err + (x && x.message && x.message !== 'bad response' ? ' (' + x.message + ')' : '');
        form.appendChild(p);
      });
  });
})();

// ------------------------------------------------------------------
// Shop: live racket prices + stock from the RacketStock sheet
// (Apps Script doGet ?action=stock). Static HTML stays as fallback.
// ------------------------------------------------------------------
(function () {
  document.addEventListener('DOMContentLoaded', function () {
    var cards = document.querySelectorAll('.racket-card');
    var form = document.getElementById('buy-modal-form');
    if (!cards.length || !form || !form.action) return;
    var L = (document.documentElement.lang || 'en').slice(0, 2);
    var SOLD = { en: 'Sold out', fr: 'Épuisé', de: 'Ausverkauft' }[L] || 'Sold out';
    var BUY = { en: 'Buy Now', fr: 'Acheter', de: 'Jetzt kaufen' }[L] || 'Buy Now';
    fetch(form.action + '?action=stock')
      .then(function (r) { return r.json(); })
      .then(function (j) {
        if (!j || !j.ok || !j.rackets) return;
        cards.forEach(function (card) {
          var btn = card.querySelector('.buy-btn');
          var src = (btn && (btn.getAttribute('onclick') || btn.dataset.onclick)) || '';
          var m = src.match(/racketModel:'([^']+)'/);
          if (!m || !j.rackets[m[1]]) return;
          var info = j.rackets[m[1]];
          var priceEl = card.querySelector('.racket-price');
          if (priceEl && info.price) priceEl.textContent = info.price + ' CHF';
          var call = src.replace(/price:\d+(\.\d+)?/, 'price:' + info.price);
          if (info.qty > 0) {
            card.classList.remove('sold-out', 'coming');
            btn.disabled = false;
            btn.textContent = BUY;
            btn.setAttribute('onclick', call);
          } else {
            card.classList.add('sold-out');
            btn.dataset.onclick = call;
            btn.removeAttribute('onclick');
            btn.disabled = true;
            // Neue Modelle vor dem Liefertermin: «Ab 15. Dez.» statt «Ausverkauft» (data-available="JJJJ-MM-TT")
            var av = btn.dataset.available, d = av && new Date(av + 'T00:00:00');
            if (d && d > new Date()) {
              var mo = { en: ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],
                         de: ['Jan.','Feb.','März','Apr.','Mai','Juni','Juli','Aug.','Sep.','Okt.','Nov.','Dez.'],
                         fr: ['janv.','févr.','mars','avr.','mai','juin','juil.','août','sept.','oct.','nov.','déc.'] }[L] || [];
              var day = d.getDate() + (L === 'de' ? '. ' : ' ') + mo[d.getMonth()];
              card.classList.add('coming');
              btn.textContent = ({ en: 'From ', de: 'Ab ', fr: 'Dès le ' }[L] || 'From ') + day;
            } else {
              card.classList.remove('coming');
              btn.textContent = SOLD;
            }
          }
        });
      })
      .catch(function () { /* keep static prices */ });
  });
})();

// ------------------------------------------------------------------
// Shop: Product structured data (Google free listings / rich results),
// built from the racket cards after live prices are applied.
// ------------------------------------------------------------------
(function () {
  function build() {
    var cards = document.querySelectorAll('.racket-card');
    if (!cards.length || document.getElementById('ld-products') || document.getElementById('ld-product')) return;
    var items = [];
    cards.forEach(function (card, i) {
      var btn = card.querySelector('.buy-btn');
      var src = (btn && (btn.getAttribute('onclick') || btn.dataset.onclick)) || '';
      var label = (src.match(/racketLabel:'([^']+)'/) || [])[1];
      var model = (src.match(/racketModel:'([^']+)'/) || [])[1];
      var price = ((card.querySelector('.racket-price') || {}).textContent || '').replace(/[^\d.]/g, '');
      var img = card.querySelector('img');
      if (!label || !price) return;
      items.push({
        '@type': 'ListItem', position: i + 1,
        item: {
          '@type': 'Product',
          name: label.replace(' — ', ' '),
          sku: model,
          brand: { '@type': 'Brand', name: label.split(' ')[0] },
          image: img ? img.src : undefined,
          description: label + ' – padel racket, test it at Rackets Academy (Salgesch / Sion) before you buy.',
          offers: {
            '@type': 'Offer', price: price, priceCurrency: 'CHF',
            availability: card.classList.contains('sold-out') ? 'https://schema.org/OutOfStock' : 'https://schema.org/InStock',
            url: location.href.split('#')[0].replace(/shop\.html.*$/, 'rackets/' + model + '.html'),
            itemCondition: 'https://schema.org/NewCondition',
            // gleich wie auf den Schläger-Seiten (build_rackets.py): 30 Tage Rückgabe, Gratis-Versand CH in 1–2 Werktagen
            hasMerchantReturnPolicy: { '@type': 'MerchantReturnPolicy', applicableCountry: 'CH', returnPolicyCategory: 'https://schema.org/MerchantReturnFiniteReturnWindow', merchantReturnDays: 30, returnMethod: ['https://schema.org/ReturnInStore', 'https://schema.org/ReturnByMail'], returnFees: 'https://schema.org/ReturnFeesCustomerResponsibility' },
            shippingDetails: { '@type': 'OfferShippingDetails', shippingRate: { '@type': 'MonetaryAmount', value: 0, currency: 'CHF' }, shippingDestination: { '@type': 'DefinedRegion', addressCountry: 'CH' },
              deliveryTime: { '@type': 'ShippingDeliveryTime', handlingTime: { '@type': 'QuantitativeValue', minValue: 0, maxValue: 1, unitCode: 'DAY' }, transitTime: { '@type': 'QuantitativeValue', minValue: 1, maxValue: 1, unitCode: 'DAY' } } },
            seller: { '@type': 'Organization', name: 'Rackets Academy' }
          }
        }
      });
    });
    if (!items.length) return;
    var s = document.createElement('script');
    s.type = 'application/ld+json'; s.id = 'ld-products';
    s.textContent = JSON.stringify({ '@context': 'https://schema.org', '@type': 'ItemList', name: 'Padel rackets', itemListElement: items });
    document.head.appendChild(s);
  }
  // after live stock (or 4s fallback)
  document.addEventListener('DOMContentLoaded', function () { setTimeout(build, 4000); });
})();

// ------------------------------------------------------------------
// Racket cards: a click on the photo or the name opens the real product
// page (Guti 1.12.2026: the former pop-up in between is gone).
// ------------------------------------------------------------------
(function () {
  var st = document.createElement('style');
  st.textContent = '.racket-card .racket-model,.racket-card .racket-variant{cursor:pointer}' +
    // Versand-Hinweis direkt im Produktbild (Guti 1.12.2026); nur bei lieferbaren Schlägern. Bewusst HTML statt im Bild selbst (Google-Shopping-Bilder dürfen keinen Werbetext tragen).
    '.racket-card a.racket-link{position:relative;display:block}.racket-card.product-card{position:relative}' +
    '.ship-tag{position:absolute;left:3px;right:3px;bottom:4px;z-index:2;background:#0077de;color:#fff;font-weight:700;font-size:.66rem;line-height:1.2;padding:4px 4px;border-radius:999px;text-align:center;pointer-events:none}' +
    '.product-card>.ship-tag{left:12px;right:auto;top:12px;bottom:auto;font-size:.85rem;padding:7px 14px;white-space:nowrap}' +
    '.racket-card.sold-out .ship-tag,.racket-card.coming .ship-tag,.product-grid:has(.product-buy.sold-out) .ship-tag,.product-grid:has(.product-buy.coming) .ship-tag{display:none}' +
    '@media (max-width:420px){.product-card>.ship-tag{font-size:.78rem;padding:6px 12px}}';
  document.head.appendChild(st);
  document.addEventListener('DOMContentLoaded', function () {
    var L = (document.documentElement.lang || 'en').slice(0, 2);
    var S = { en: ['Ships in 1–2 days', 'Ships from Switzerland in 1–2 working days'],
              fr: ['Envoi en 1–2 jours', 'Envoi depuis la Suisse en 1–2 jours ouvrables'],
              de: ['Versand 1–2 Werktage', 'Versand aus der Schweiz in 1–2 Werktagen'] }[L];
    if (!S) return;
    function tag(el, txt) { if (!el || el.querySelector('.ship-tag')) return; var t = document.createElement('span'); t.className = 'ship-tag'; t.textContent = txt; el.appendChild(t); }
    document.querySelectorAll('.racket-card a.racket-link').forEach(function (a) { tag(a, S[0]); });
    var pc = document.querySelector('.product-page .product-card'); if (pc) tag(pc, S[1]);
  });
  document.addEventListener('click', function (e) {
    var n = e.target.closest && e.target.closest('.racket-model, .racket-variant');
    var c = n && n.closest('.racket-card'), a = c && c.querySelector('a.racket-link');
    if (!a) return;
    if (e.metaKey || e.ctrlKey) window.open(a.href, '_blank'); else location.href = a.href;
  });

  // product pages: keep structured data in sync with live price / stock
  document.addEventListener('DOMContentLoaded', function () {
    var ld = document.getElementById('ld-product'), buy = document.querySelector('.product-buy');
    if (!ld || !buy) return;
    var h1 = document.querySelector('.product-info h1');
    if (h1 && typeof gtag === 'function') gtag('event', 'view_item', { item_name: h1.textContent });
    setTimeout(function () {
      try {
        var d = JSON.parse(ld.textContent);
        d.offers.price = (buy.querySelector('.racket-price').textContent || '').replace(/[^\d.]/g, '') || d.offers.price;
        d.offers.availability = 'https://schema.org/' + (buy.classList.contains('sold-out') ? 'OutOfStock' : 'InStock');
        ld.textContent = JSON.stringify(d);
      } catch (x) {}
    }, 4000);
  });
})();

// open the right shop panel from a #vouchers / #rackets link
document.addEventListener('DOMContentLoaded', function () {
  var h = (location.hash || '').slice(1);
  if ((h === 'rackets' || h === 'vouchers' || h === 'floky') && document.getElementById(h) && typeof showShopPanel === 'function') showShopPanel(h);
});

// ------------------------------------------------------------------
// Homepage hero video: pick size by screen, WebM + MP4 sources,
// retry on first interaction (iOS low-power / autoplay policies)
// ------------------------------------------------------------------
(function () {
  document.addEventListener('DOMContentLoaded', function () {
    var v = document.querySelector('video.hero-bg');
    if (!v) return;
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var save = navigator.connection && navigator.connection.saveData;
    if (reduce || save) return; // poster image stays
    var base = (window.innerWidth <= 760 ? v.getAttribute('data-mobile') : v.getAttribute('data-desktop')).replace(/\.mp4$/, '');
    [['.mp4', 'video/mp4'], ['.webm', 'video/webm']].forEach(function (s) {
      var el = document.createElement('source'); el.src = base + s[0]; el.type = s[1]; v.appendChild(el);
    });
    v.muted = true; v.defaultMuted = true; v.setAttribute('muted', ''); v.controls = false; v.disablePictureInPicture = true;
    v.addEventListener('pause', function () { if (!document.hidden) setTimeout(go, 300); });
    v.load();
    function go() { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
    v.addEventListener('canplay', go, { once: true });
    go();
    ['touchstart', 'scroll', 'click', 'mousemove', 'keydown'].forEach(function (ev) {
      window.addEventListener(ev, function once() { if (v.paused) go(); window.removeEventListener(ev, once); }, { passive: true });
    });
  });
})();

// ------------------------------------------------------------------
// Inquiry forms (kids birthday, company events) -> prefilled WhatsApp (UX F11)
// ------------------------------------------------------------------
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('form.wa-inquiry').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var bad = [].filter.call(f.querySelectorAll('[required]'), function (i) { return !i.value.trim(); });
      f.querySelectorAll('.iq-bad').forEach(function (x) { x.classList.remove('iq-bad'); });
      if (bad.length) { bad.forEach(function (i) { i.classList.add('iq-bad'); }); bad[0].focus(); return; }
      var lines = [f.getAttribute('data-intro')];
      f.querySelectorAll('input[data-label], textarea[data-label]').forEach(function (i) {
        if (i.value.trim()) lines.push('• ' + i.getAttribute('data-label') + ': ' + i.value.trim());
      });
      f.querySelectorAll('fieldset').forEach(function (fs) {
        var v = [].filter.call(fs.querySelectorAll('input:checked'), function () { return true; }).map(function (i) { return i.value; });
        if (v.length) lines.push('• ' + fs.querySelector('legend').textContent + ': ' + v.join(', '));
      });
      var url = 'https://wa.me/41772780115?text=' + encodeURIComponent(lines.join('\n'));
      if (typeof gtag === 'function') gtag('event', 'generate_lead', { form_id: f.id, page_path: location.pathname });
      if (typeof raPixel === 'function') raPixel('Lead', { content_name: f.id });
      var w = window.open(url, '_blank', 'noopener');
      if (!w) location.href = url;
    });
  });
});

// ------------------------------------------------------------------
// Racket specs (shape, weight, hardness, level) on shop cards + product
// pages, with shop filters. Data: /racket-specs.js (from the Shop sheet).
// ------------------------------------------------------------------
document.addEventListener('DOMContentLoaded', function () {
  var shop = document.getElementById('rackets');
  var prod = document.querySelector('.product-page[data-product]');
  if (!shop && !prod) return;
  var L = (document.documentElement.lang || 'en').slice(0, 2);
  var TR = {
    en: { Rund: 'Round', 'Träne': 'Teardrop', Diamant: 'Diamond', Weich: 'Soft', Mittel: 'Medium', Hart: 'Hard', Amateur: 'Amateur', Fortgeschritten: 'Advanced', Profi: 'Pro', Kopflastig: 'Head-heavy', Grifflastig: 'Head-light',
          shape: 'Shape', hard: 'Hardness', level: 'Level', weight: 'Weight', face: 'Face', core: 'Core', balance: 'Balance', any: 'All', specs: 'Specs', none: 'No racket matches these filters.' },
    fr: { Rund: 'Ronde', 'Träne': 'Larme', Diamant: 'Diamant', Weich: 'Souple', Mittel: 'Medium', Hart: 'Dure', Amateur: 'Amateur', Fortgeschritten: 'Confirmé', Profi: 'Expert', Kopflastig: 'En tête', Grifflastig: 'Au manche',
          shape: 'Forme', hard: 'Dureté', level: 'Niveau', weight: 'Poids', face: 'Surface', core: 'Mousse', balance: 'Équilibre', any: 'Tous', specs: 'Caractéristiques', none: 'Aucune raquette ne correspond à ces filtres.' },
    de: { shape: 'Form', hard: 'Härte', level: 'Niveau', weight: 'Gewicht', face: 'Schlagfläche', core: 'Kern', balance: 'Balance', any: 'Alle', specs: 'Technische Daten', none: 'Kein Schläger passt zu diesen Filtern.' }
  }[L] || {};
  function tr(v) { return TR[v] || v; }
  var BAL = { Mittel: { en: 'Even', fr: 'Équilibré', de: 'Ausgewogen' } };
  function trBal(v) { return (BAL[v] && BAL[v][L]) || tr(v); }

  function run() {
    var S = window.RA_SPECS || {};
    if (prod) {
      var d = S[prod.getAttribute('data-product')], info = prod.querySelector('.product-info');
      if (d && info && !info.querySelector('.product-specs')) {
        var rows = [['shape', tr(d.shape)], ['weight', d.weight ? d.weight + ' g' : ''], ['hard', tr(d.hard)], ['level', tr(d.level)], ['balance', trBal(d.balance)], ['face', d.face], ['core', d.core]];
        var dl = document.createElement('div'); dl.className = 'product-specs';
        dl.innerHTML = '<h3>' + TR.specs + '</h3><dl>' + rows.filter(function (r) { return r[1]; }).map(function (r) { return '<dt>' + TR[r[0]] + '</dt><dd>' + r[1] + '</dd>'; }).join('') + '</dl>';
        var facts = info.querySelector('.product-facts');
        info.insertBefore(dl, facts || null);
      }
    }
    if (!shop) return;
    var cards = [].slice.call(shop.querySelectorAll('.racket-card'));
    cards.forEach(function (c) {
      var a = c.querySelector('.racket-link'), id = a && (a.getAttribute('href').match(/rackets\/([^/.]+)\.html/) || [])[1], d = S[id];
      if (!d) return;
      c.setAttribute('data-shape', d.shape); c.setAttribute('data-hard', d.hard); c.setAttribute('data-level', d.level);
      if (!c.querySelector('.racket-spec')) {
        var sp = document.createElement('span'); sp.className = 'racket-spec';
        sp.textContent = [tr(d.shape), d.weight ? d.weight + ' g' : '', tr(d.hard), tr(d.level)].filter(Boolean).join(' · ');
        var price = c.querySelector('.racket-price'); c.insertBefore(sp, price);
      }
    });
    var bar = shop.querySelector('.racket-filter');
    if (!bar || shop.querySelector('.racket-selects')) return;
    var groups = [['shape', ['Rund', 'Träne', 'Diamant']], ['hard', ['Weich', 'Mittel', 'Hart']], ['level', ['Amateur', 'Fortgeschritten', 'Profi']]];
    var box = document.createElement('div'); box.className = 'racket-selects';
    groups.forEach(function (g) {
      var lab = document.createElement('label');
      lab.innerHTML = '<span>' + TR[g[0]] + '</span><select data-k="' + g[0] + '"><option value="">' + TR.any + '</option>' +
        g[1].map(function (v) { return '<option value="' + v + '">' + tr(v) + '</option>'; }).join('') + '</select>';
      box.appendChild(lab);
    });
    var empty = document.createElement('p'); empty.className = 'racket-empty'; empty.textContent = TR.none; empty.hidden = true;
    bar.parentNode.insertBefore(box, bar.nextSibling);
    box.parentNode.insertBefore(empty, box.nextSibling);
    function apply() {
      var sel = {}; box.querySelectorAll('select').forEach(function (s) { if (s.value) sel[s.getAttribute('data-k')] = s.value; });
      var shown = 0;
      cards.forEach(function (c) {
        var ok = Object.keys(sel).every(function (k) { return c.getAttribute('data-' + k) === sel[k]; });
        c.classList.toggle('spec-hide', !ok);
        if (ok && c.style.display !== 'none') shown++;
      });
      shop.querySelectorAll('.racket-grid').forEach(function (g) {
        var any = [].some.call(g.querySelectorAll('.racket-card'), function (c) { return c.style.display !== 'none' && !c.classList.contains('spec-hide'); });
        g.classList.toggle('spec-hide', !any);
        var h = g.previousElementSibling;
        if (h && h.classList.contains('racket-brand-heading')) h.classList.toggle('spec-hide', !any);
      });
      empty.hidden = shown > 0;
    }
    box.addEventListener('change', apply);
    bar.addEventListener('click', function () { setTimeout(apply, 0); });
  }
  if (window.RA_SPECS) return run();
  var s = document.createElement('script'); s.src = '/racket-specs.js?v=1'; s.onload = run; document.head.appendChild(s);
});
