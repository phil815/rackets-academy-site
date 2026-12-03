/* Erlebnisatlas Premium: Anmeldung für 15% vor 17:30 (Mo–Fr, Sion + Salgesch) + Gratis-Getränk.
   ENDPOINT = eigenes Apps Script «Erlebnisatlas» (Code: tools/apps-script/Erlebnisatlas.gs).
   Solange leer: Absenden öffnet WhatsApp mit allen Angaben (gleicher Ablauf wie anniviers-form.js). */
(function () {
  var ENDPOINT = 'https://script.google.com/macros/s/AKfycbyA_HoUr9SuqqzukvDzzpt_yLkntkU88mLW003fhLPakp4ymRAQckLW7YuYVMzxAqoz2g/exec';
  var WA = '41762914369';
  var f = document.getElementById('erlebnisatlas-form');
  if (!f) return;
  var lang = (document.documentElement.lang || 'en').slice(0, 2);
  var msg = {
    en: { sending: 'Sending…', fail: 'Something went wrong — please try again or write to us on WhatsApp.', wa: 'Erlebnisatlas Premium – 15% discount', loc: 'Location', lang: 'Language', both: 'Sion and Salgesch' },
    fr: { sending: 'Envoi…', fail: 'Oups, ça n’a pas marché — réessaie ou écris-nous sur WhatsApp.', wa: 'Erlebnisatlas Premium – réduction 15%', loc: 'Site', lang: 'Langue', both: 'Sion et Salgesch' },
    de: { sending: 'Wird gesendet…', fail: 'Das hat nicht geklappt — bitte nochmals versuchen oder schreib uns auf WhatsApp.', wa: 'Erlebnisatlas Premium – 15% Rabatt', loc: 'Standort', lang: 'Sprache', both: 'Sion und Salgesch' }
  }[lang] || {};
  var qs = new URLSearchParams(location.search), src = qs.get('src') || qs.get('utm_source') || '';
  try { if (src) sessionStorage.setItem('ra_src', src); else src = sessionStorage.getItem('ra_src') || ''; } catch (e) {}
  f.elements.source.value = src || (document.referrer ? 'web:' + new URL(document.referrer).hostname : 'direct');
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    if (!f.reportValidity()) return;
    if (f.elements.website.value) return; // Spam-Falle
    var data = new URLSearchParams(new FormData(f));
    data.set('page_lang', lang);
    data.set('program', 'erlebnisatlas');
    var btn = f.querySelector('button[type=submit]'), label = btn.textContent;
    var done = function () {
      f.hidden = true;
      document.getElementById('erlebnisatlas-form-ok').hidden = false;
      if (window.gtag) gtag('event', 'generate_lead', { form: 'erlebnisatlas_premium', lead_source: data.get('source') });
    };
    if (!ENDPOINT) {
      var loc = data.get('location') === 'Beide' ? msg.both : data.get('location');
      var t = [msg.wa, data.get('first_name') + ' ' + data.get('last_name'), data.get('email'), data.get('phone'), msg.loc + ': ' + loc, msg.lang + ': ' + String(data.get('lang')).toUpperCase()].join('\n');
      window.open('https://wa.me/' + WA + '?text=' + encodeURIComponent(t), '_blank');
      f.hidden = true; // kein «Danke» und kein Lead: erst das Absenden in WhatsApp zählt
      document.getElementById('erlebnisatlas-form-wa').hidden = false;
      return;
    }
    btn.disabled = true; btn.textContent = msg.sending;
    fetch(ENDPOINT, { method: 'POST', mode: 'no-cors', body: data })
      .then(done)
      .catch(function () { btn.disabled = false; btn.textContent = label; alert(msg.fail); });
  });
})();
