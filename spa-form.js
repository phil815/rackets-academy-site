/* Spa-Anfrage ohne App (Salgesch). Gutis Entscheid 03.12.2026.
   ENDPOINT = eigenes Apps Script «Spa-Anfrage» (Sicherung: rackets-pl-data/apps/spa-anfrage/Code.gs).
   Solange leer: Absenden öffnet WhatsApp mit allen Angaben (gleicher Ablauf wie erlebnisatlas-form.js).
   Startzeiten wie die Spa-Preisregeln in Playtomic (Stand 04.12.2026): Mo–Fr 12–23, Sa–So 9–23 Uhr,
   letzte Startzeit 21:00. */
(function () {
  var ENDPOINT = '';
  var WA = '41772780115';
  var f = document.getElementById('spa-form');
  if (!f) return;
  var lang = (document.documentElement.lang || 'en').slice(0, 2);
  var M = {
    en: { sending: 'Sending…', fail: 'Something went wrong — please try again or write to us on WhatsApp.', contact: 'Please enter your e-mail or mobile.', pick: 'Choose a date first', wa: 'Spa request (Salgesch)', people: 'people', days: ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'] },
    fr: { sending: 'Envoi…', fail: 'Oups, ça n’a pas marché — réessaie ou écris-nous sur WhatsApp.', contact: 'Indique ton e-mail ou ton mobile.', pick: 'Choisis d’abord une date', wa: 'Demande spa (Salgesch)', people: 'personnes', days: ['dim', 'lun', 'mar', 'mer', 'jeu', 'ven', 'sam'] },
    de: { sending: 'Wird gesendet…', fail: 'Das hat nicht geklappt — bitte nochmals versuchen oder schreib uns auf WhatsApp.', contact: 'Bitte E-Mail oder Handy angeben.', pick: 'Zuerst Datum wählen', wa: 'Spa-Anfrage (Salgesch)', people: 'Personen', days: ['So', 'Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa'] }
  }[lang] || {};
  var OPEN = { week: 12, weekend: 9 }, LAST = 21;
  var el = f.elements, hint = document.getElementById('spa-contact-hint'), hintTxt = hint.textContent;
  var pad = function (n) { return (n < 10 ? '0' : '') + n; };
  var iso = function (d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); };
  var today = new Date(), max = new Date(); max.setDate(max.getDate() + 60);
  el.date.min = iso(today); el.date.max = iso(max);

  function fillTimes() {
    var v = el.date.value, sel = el.time, keep = sel.value;
    sel.innerHTML = '';
    if (!v) { sel.disabled = true; sel.add(new Option(M.pick, '')); return; }
    var d = new Date(v + 'T00:00:00'), wd = d.getDay(), from = (wd === 0 || wd === 6) ? OPEN.weekend : OPEN.week;
    var now = new Date(), isToday = v === iso(now);
    for (var h = from; h <= LAST; h++) {
      if (isToday && h <= now.getHours()) continue;
      sel.add(new Option(pad(h) + ':00', pad(h) + ':00'));
    }
    sel.disabled = !sel.options.length;
    if (!sel.options.length) sel.add(new Option('–', ''));
    if (keep) sel.value = keep;
  }
  // Handy-Leiste unten (nav.js): «Spa buchen» führt hier zum Formular statt zu Playtomic, ohne nav.js zu ändern
  function stickyToForm() {
    var a = document.querySelector('.sb-court[href*="playtomic"]');
    if (a) { a.href = '#anfrage'; a.removeAttribute('target'); a.removeAttribute('rel'); }
  }
  stickyToForm(); window.addEventListener('load', stickyToForm);
  el.date.addEventListener('change', fillTimes);
  el.people.addEventListener('change', function () {
    f.querySelector('.spa-group').hidden = +el.people.value < 5;
  });

  var qs = new URLSearchParams(location.search), src = qs.get('src') || qs.get('utm_source') || '';
  try { if (src) sessionStorage.setItem('ra_src', src); else src = sessionStorage.getItem('ra_src') || ''; } catch (e) {}
  el.source.value = src || (document.referrer ? 'web:' + new URL(document.referrer).hostname : 'direct');

  f.addEventListener('submit', function (e) {
    e.preventDefault();
    var hasContact = el.email.value.trim() || el.phone.value.trim();
    hint.textContent = hasContact ? hintTxt : M.contact;
    hint.classList.toggle('err', !hasContact);
    if (!hasContact) { el.email.focus(); return; }
    if (!f.reportValidity()) return;
    if (el.website.value) return; // Spam-Falle
    var data = new URLSearchParams(new FormData(f));
    data.set('time', el.time.value);
    data.set('page_lang', lang);
    var btn = f.querySelector('button[type=submit]'), label = btn.textContent;
    var d = new Date(el.date.value + 'T00:00:00');
    var when = M.days[d.getDay()] + ' ' + pad(d.getDate()) + '.' + pad(d.getMonth() + 1) + '.' + d.getFullYear() + ', ' + el.time.value;
    if (!ENDPOINT) {
      var t = [M.wa, el.name.value, el.email.value, el.phone.value, when, el.people.value + ' ' + M.people].filter(Boolean).join('\n');
      window.open('https://wa.me/' + WA + '?text=' + encodeURIComponent(t), '_blank');
      f.hidden = true; // kein «Danke» und kein Lead: erst das Absenden in WhatsApp zählt
      document.getElementById('spa-form-wa').hidden = false;
      return;
    }
    btn.disabled = true; btn.textContent = M.sending;
    fetch(ENDPOINT, { method: 'POST', mode: 'no-cors', body: data })
      .then(function () {
        f.hidden = true;
        document.getElementById('spa-form-ok').hidden = false;
        if (window.gtag) gtag('event', 'generate_lead', { form: 'spa_request', lead_source: data.get('source') });
        if (typeof raPixel === 'function') raPixel('Lead', { content_name: 'spa_request' });
      })
      .catch(function () { btn.disabled = false; btn.textContent = label; alert(M.fail); });
  });
})();
