/* Spa Salgesch ohne App (Gutis Entscheide 03./04.12.2026).
   Das Formular heisst id="buy-modal-form": Absenden und SumUp-Zahlung macht der Checkout-Block in nav.js,
   das Shop-Apps-Script (Spa.gs, formType=spa) legt die Zahlung an und mailt nach PAID an Person und Team.
   Diese Datei: Startzeiten je Tag und Dauer, Total, Hinweis Privat-Spa, Handy-Leiste.
   Zeiten wie Playtomic (04.12.2026): Mo–Fr 12–23, Sa–So 9–23 Uhr; der Besuch muss bis 23 Uhr enden.
   Preise pro Person wie Playtomic: 60 Min 15, 120 Min 25, 180 Min 35 CHF (auch in Spa.gs und build_spa.py). */
(function () {
  var SPA_PRICES = { 60: 15, 120: 25, 180: 35 };
  var OPEN = { week: 12, weekend: 9 }, CLOSE = 23, AHEAD = 60;
  var f = document.getElementById('buy-modal-form');
  if (!f || !f.querySelector('input[name="formType"][value="spa"]')) return;
  var lang = (document.documentElement.lang || 'en').slice(0, 2);
  var PICK = { en: 'Choose a date first', fr: 'Choisis d’abord une date', de: 'Zuerst Datum wählen' }[lang] || 'Choose a date first';
  var el = f.elements;
  var pad = function (n) { return (n < 10 ? '0' : '') + n; };
  var iso = function (d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); };
  var today = new Date(), max = new Date(); max.setDate(max.getDate() + AHEAD);
  el.date.min = iso(today); el.date.max = iso(max);

  function fillTimes() {
    var v = el.date.value, sel = el.time, keep = sel.value;
    sel.innerHTML = '';
    if (!v) { sel.add(new Option(PICK, '')); return; }
    var d = new Date(v + 'T00:00:00'), wd = d.getDay();
    var from = (wd === 0 || wd === 6) ? OPEN.weekend : OPEN.week, last = CLOSE - (+el.duration.value / 60);
    var now = new Date(), isToday = v === iso(now);
    for (var h = from; h <= last; h++) {
      if (isToday && h <= now.getHours()) continue;
      sel.add(new Option(pad(h) + ':00', pad(h) + ':00'));
    }
    if (!sel.options.length) sel.add(new Option('–', ''));
    if (keep && [].some.call(sel.options, function (o) { return o.value === keep; })) sel.value = keep;
  }
  function total() {
    var n = +el.people.value, pp = SPA_PRICES[el.duration.value] || 0;
    document.getElementById('spa-total').textContent = (n * pp) + ' CHF';
    document.getElementById('spa-calc').textContent = '(' + n + ' × ' + pp + ' CHF)';
    f.querySelector('.spa-group').hidden = !(+el.duration.value === 120 && n * pp > 120);
  }
  el.date.addEventListener('change', fillTimes);
  el.duration.addEventListener('change', function () { fillTimes(); total(); });
  el.people.addEventListener('change', total);
  total();

  var qs = new URLSearchParams(location.search), src = qs.get('src') || qs.get('utm_source') || '';
  try { if (src) sessionStorage.setItem('ra_src', src); else src = sessionStorage.getItem('ra_src') || ''; } catch (e) {}
  el.source.value = src || (document.referrer ? 'web:' + new URL(document.referrer).hostname : 'direct');

  // Handy-Leiste unten (nav.js): «Spa buchen» führt hier zum Formular statt zu Playtomic, ohne nav.js zu ändern
  function stickyToForm() {
    var a = document.querySelector('.sb-court[href*="playtomic"]');
    if (a) { a.href = '#anfrage'; a.removeAttribute('target'); a.removeAttribute('rel'); }
  }
  stickyToForm(); window.addEventListener('load', stickyToForm);
})();
