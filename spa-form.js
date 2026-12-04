/* Spa Salgesch ohne App (Gutis Entscheide 03./04.12.2026).
   Das Formular heisst id="buy-modal-form": Absenden und SumUp-Zahlung macht der Checkout-Block in nav.js,
   das Shop-Apps-Script (Spa.gs, formType=spa) legt die Zahlung an und mailt nach PAID an Person und Team.
   Diese Datei: Auswahl wie Playtomic (Dauer, Tag, Startzeit als Knöpfe, Personen +/−), Total, Hinweis Privat-Spa, Handy-Leiste.
   Zeiten wie Playtomic: Mo–Fr 12–23, Sa–So 9–23 Uhr; der Besuch muss bis 23 Uhr enden.
   Startzeiten im 30-Min.-Takt (Playtomic kann halbe Stunden, Guti 04.12.). Frühester Start = jetzt + 2 Std. (Zeit fürs Team, in Playtomic einzutragen); wer zwischen 21 und 8 Uhr bucht,
   kann frühestens um 10 Uhr starten (Gutis Entscheid 04.12.2026). Dieselbe Regel prüft Spa.gs.
   Preise pro Person wie Playtomic: 60 Min 15, 120 Min 25, 180 Min 35 CHF (auch in Spa.gs und build_spa.py). */
(function () {
  var SPA_PRICES = { 60: 15, 120: 25, 180: 35 };
  var OPEN = { week: 12, weekend: 9 }, CLOSE = 23, STEP = 30, DAYS = 30, LEAD_H = 2, NIGHT_FROM = 21, DAY_FROM = 8, MAX_PEOPLE = 8;
  var f = document.getElementById('buy-modal-form');
  if (!f || !f.querySelector('input[name="formType"][value="spa"]')) return;
  var lang = (document.documentElement.lang || 'en').slice(0, 2);
  var PERS = { en: ['person', 'people'], fr: ['personne', 'personnes'], de: ['Person', 'Personen'] };
  var loc = { en: 'en-GB', fr: 'fr-CH', de: 'de-CH' }[lang] || 'en-GB';
  var el = f.elements;
  var daysBox = f.querySelector('.sb-days'), timesBox = f.querySelector('.sb-times');
  var empty = f.querySelector('.sb-empty'), err = f.querySelector('.sb-err');
  var pad = function (n) { return (n < 10 ? '0' : '') + n; };
  var iso = function (d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); };

  // Frühester möglicher Start (volle Stunde)
  function earliest() {
    var b = new Date(), h = b.getHours();
    if (h >= NIGHT_FROM) { b.setDate(b.getDate() + 1); b.setHours(DAY_FROM, 0, 0, 0); }
    else if (h < DAY_FROM) b.setHours(DAY_FROM, 0, 0, 0);
    b = new Date(b.getTime() + LEAD_H * 3600e3);
    var m = b.getMinutes() + (b.getSeconds() || b.getMilliseconds() ? 1 : 0);   // auf die nächste halbe Stunde
    if (m > 30) b.setHours(b.getHours() + 1, 0, 0, 0); else if (m > 0) b.setMinutes(30, 0, 0);
    return b;
  }
  function slots(dayIso) {
    var d = new Date(dayIso + 'T00:00:00'), wd = d.getDay(), first = earliest(), out = [];
    var from = ((wd === 0 || wd === 6) ? OPEN.weekend : OPEN.week) * 60, last = CLOSE * 60 - +el.duration.value;
    for (var m = from; m <= last; m += STEP) {
      var t = pad(Math.floor(m / 60)) + ':' + pad(m % 60);
      if (new Date(dayIso + 'T' + t + ':00') >= first) out.push(t);
    }
    return out;
  }
  function chip(label, sub, val) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'sb-chip'; b.setAttribute('role', 'radio'); b.setAttribute('aria-checked', 'false');
    b.dataset.v = val; b.innerHTML = label + (sub ? '<small>' + sub + '</small>' : '');
    return b;
  }
  function select(box, val) {
    [].forEach.call(box.children, function (c) { c.setAttribute('aria-checked', c.dataset.v === val ? 'true' : 'false'); });
  }

  function buildDays() {
    var keep = el.date.value, start = new Date(); start.setHours(0, 0, 0, 0);
    daysBox.innerHTML = '';
    for (var i = 0; i < DAYS; i++) {
      var d = new Date(start); d.setDate(start.getDate() + i);
      var v = iso(d);
      if (!slots(v).length) continue;
      var top = i === 0 ? daysBox.dataset.today : i === 1 ? daysBox.dataset.tomorrow : d.toLocaleDateString(loc, { weekday: 'short' });
      daysBox.appendChild(chip('<small>' + top + '</small><b>' + d.getDate() + '</b>', d.toLocaleDateString(loc, { month: 'short' }), v));
    }
    var vals = [].map.call(daysBox.children, function (c) { return c.dataset.v; });
    el.date.value = vals.indexOf(keep) >= 0 ? keep : (vals[0] || '');
    empty.hidden = !(vals.length && vals[0] !== iso(start));
    select(daysBox, el.date.value);
    buildTimes();
  }
  function buildTimes() {
    var keep = el.time.value, list = el.date.value ? slots(el.date.value) : [];
    timesBox.innerHTML = '';
    list.forEach(function (t) { timesBox.appendChild(chip(t, '', t)); });
    el.time.value = list.indexOf(keep) >= 0 ? keep : '';
    select(timesBox, el.time.value);
    total();
  }
  function total() {
    var n = +el.people.value, dur = +el.duration.value, pp = SPA_PRICES[dur] || 0;
    document.getElementById('spa-people').textContent = n;
    f.querySelector('.sb-stepper [data-d="-1"]').disabled = n <= 1;
    f.querySelector('.sb-stepper [data-d="1"]').disabled = n >= MAX_PEOPLE;
    document.getElementById('spa-total').textContent = (n * pp) + ' CHF';
    document.getElementById('spa-calc').textContent = '(' + n + ' × ' + pp + ' CHF)';
    f.querySelector('.spa-group').hidden = !(dur === 120 && n * pp > 120);
    var when = document.getElementById('spa-when');
    if (el.date.value && el.time.value) {
      var d = new Date(el.date.value + 'T12:00:00'), end = +el.time.value.slice(0, 2) * 60 + +el.time.value.slice(3, 5) + dur;
      when.textContent = d.toLocaleDateString(loc, { weekday: 'short', day: 'numeric', month: 'short' }) + ' · ' +
        el.time.value + '–' + pad(Math.floor(end / 60)) + ':' + pad(end % 60) + ' · ' + n + ' ' + (PERS[lang] || PERS.en)[n === 1 ? 0 : 1];
      err.hidden = true;
    } else when.textContent = err.dataset.pick;
  }

  f.querySelector('.sb-chips').addEventListener('click', function (e) {
    var c = e.target.closest('.sb-chip'); if (!c) return;
    el.duration.value = c.dataset.v; select(this, c.dataset.v); buildDays();
  });
  daysBox.addEventListener('click', function (e) {
    var c = e.target.closest('.sb-chip'); if (!c) return;
    el.date.value = c.dataset.v; select(daysBox, c.dataset.v); buildTimes();
  });
  timesBox.addEventListener('click', function (e) {
    var c = e.target.closest('.sb-chip'); if (!c) return;
    el.time.value = c.dataset.v; select(timesBox, c.dataset.v); total();
  });
  f.querySelector('.sb-stepper').addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    el.people.value = Math.min(MAX_PEOPLE, Math.max(1, +el.people.value + +b.dataset.d)); total();
  });
  // Vor nav.js prüfen (nav.js hört auf document): ohne Startzeit oder Name/E-Mail nicht absenden
  f.addEventListener('submit', function (e) {
    var t = el.time.value, bad = !el.date.value || !t;
    if (!bad && slots(el.date.value).indexOf(t) < 0) { buildDays(); bad = true; }   // Zeit inzwischen vorbei
    if (bad) {
      e.preventDefault(); e.stopPropagation();
      err.textContent = err.dataset.pick; err.hidden = false;
      timesBox.scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }
    if (!f.checkValidity()) { e.preventDefault(); e.stopPropagation(); f.reportValidity(); }
  });
  var qd = new URLSearchParams(location.search).get('date');   // aus dem Buchungsfenster (Startseite): Tag vorwählen
  if (qd && /^\d{4}-\d{2}-\d{2}$/.test(qd)) el.date.value = qd;
  buildDays();

  var qs = new URLSearchParams(location.search), src = qs.get('src') || qs.get('utm_source') || '';
  try { if (src) sessionStorage.setItem('ra_src', src); else src = sessionStorage.getItem('ra_src') || ''; } catch (e) {}
  el.source.value = src || (document.referrer ? 'web:' + new URL(document.referrer).hostname : 'direct');

  // Handy-Leiste unten (nav.js): «Spa buchen» führt hier zum Formular statt zu Playtomic, ohne nav.js zu ändern
  function stickyToForm() {
    var a = document.querySelector('.sb-court[href*="playtomic"]');
    if (a) { a.href = '#book'; a.removeAttribute('target'); a.removeAttribute('rel'); }
  }
  stickyToForm(); window.addEventListener('load', stickyToForm);
})();
