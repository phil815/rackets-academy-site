import re, json, sys
ROOT=sys.argv[1]
SHOP='https://script.google.com/macros/s/AKfycbwLWTwsILcSkAHe9FSKjicU1pUk5s3nxSnS4PQ2Tws2RVejiHjBltJJ8gKpmIe3JLRe/exec'
L={
'de':{'title':'Dein Spa-Pass | Rackets Academy','h1':'Dein Spa-Pass','lede':'Spa Salgesch buchen, ohne App und ohne Bezahlen. Den Türcode siehst du 24 Std. vor deiner Spa-Zeit hier, dazu kommt er per E-Mail.',
 'hi':'Hallo','loading':'Dein Pass wird geladen…','none':'Auf diesem Handy ist noch kein Spa-Pass gespeichert. Öffne einmal den Link aus deiner E-Mail.','buy':'Spa-Gutschein oder Abo kaufen',
 'left':'Eintritte übrig','left1':'Eintritt übrig','until':'Gültig bis','aboStart':'Dein Abo beginnt mit der ersten Buchung.','expired':'Dein Pass ist abgelaufen.','empty':'Alle Eintritte sind gebraucht.',
 'next':'Deine nächsten Buchungen','book':'Neue Buchung','day':'Tag','dur':'Dauer','h':'Std.','people':'Personen','time':'Startzeit','noslot':'An diesem Tag ist keine Zeit mehr frei. Wähl einen anderen Tag.',
 'pickTime':'Wähl eine Startzeit','btn':'Buchen','booking':'Wird gebucht…','done':'Gebucht!','slotsLoading':'Freie Zeiten werden geladen…','code':'Türcode','codeHint':'Tippe den Code an der Tür und bestätige mit #. Mach am besten einen Screenshot.',
 'codeLater':'Den Türcode schicken wir dir 24 Std. vor deinem Termin per E-Mail, dann steht er auch hier.','cal':'In den Kalender','cancel':'Stornieren','cancelQ':'Diese Buchung stornieren?','cancelled':'Storniert.','cancelRule':'Stornieren bis 24 Std. vorher.','noCancel':'Stornieren nicht mehr möglich (bis 24 Std. vorher).',
 'private':'Privat-Spa: das ganze Spa für euch.','err':'Das hat nicht geklappt. Versuch es nochmal oder schreib uns auf WhatsApp.','help':'Hilfe? Schreib uns auf WhatsApp: +41 77 278 01 15',
 'forgot':'Link vergessen?','forgotText':'Gib die E-Mail oder Handynummer ein, die wir zu deinem Spa-Pass haben. Per E-Mail kommt der Link sofort. Mit der Handynummer schicken wir ihn dir per WhatsApp, sobald jemand vom Team es sieht. Hast du den Pass geschenkt bekommen, ging der Link an die Person, die ihn gekauft hat.','email':'E-Mail oder Handynummer','forgotDonePhone':'Falls es zu dieser Nummer einen Spa-Pass gibt, schicken wir dir den Link per WhatsApp, sobald jemand vom Team es sieht. Eilt es, schreib uns auf WhatsApp: +41 77 278 01 15','forgotBtn':'Link schicken','forgotDone':'Falls es zu dieser E-Mail einen Spa-Pass gibt, ist der Link jetzt unterwegs. Schau auch im Spam-Ordner nach.',
 'days':['So','Mo','Di','Mi','Do','Fr','Sa'],'today':'Heute','tomorrow':'Morgen','addr':'Littenstrasse 30, 3970 Salgesch','gv':'gift-vouchers.html'},
'fr':{'title':'Ton pass spa | Rackets Academy','h1':'Ton pass spa','lede':'Réserve le spa de Salgesch, sans app et sans payer. Le code de la porte s’affiche ici 24 h avant ton créneau, et tu le reçois aussi par e-mail.',
 'hi':'Bonjour','loading':'Chargement de ton pass…','none':'Aucun pass spa n’est encore enregistré sur ce téléphone. Ouvre une fois le lien de ton e-mail.','buy':'Acheter un bon ou un abo spa',
 'left':'entrées restantes','left1':'entrée restante','until':'Valable jusqu’au','aboStart':'Ton abo commence à la première réservation.','expired':'Ton pass a expiré.','empty':'Toutes les entrées sont utilisées.',
 'next':'Tes prochaines réservations','book':'Nouvelle réservation','day':'Jour','dur':'Durée','h':'h','people':'Personnes','time':'Heure de début','noslot':'Plus d’horaire libre ce jour-là. Choisis un autre jour.',
 'pickTime':'Choisis une heure','btn':'Réserver','booking':'Réservation…','done':'Réservé !','slotsLoading':'Chargement des horaires libres…','code':'Code de la porte','codeHint':'Tape le code à la porte et valide avec #. Le mieux : fais une capture d’écran.',
 'codeLater':'On t’envoie le code de la porte par e-mail 24 h avant ton créneau, il s’affiche alors aussi ici.','cal':'Ajouter au calendrier','cancel':'Annuler','cancelQ':'Annuler cette réservation ?','cancelled':'Annulé.','cancelRule':'Annulation jusqu’à 24 h avant.','noCancel':'Annulation plus possible (jusqu’à 24 h avant).',
 'private':'Spa privatif : tout le spa pour vous.','err':'Ça n’a pas marché. Réessaie ou écris-nous sur WhatsApp.','help':'Besoin d’aide ? Écris-nous sur WhatsApp : +41 77 278 01 15',
 'forgot':'Lien oublié ?','forgotText':'Indique l’e-mail ou le numéro de portable que nous avons pour ton pass spa. Par e-mail, le lien arrive tout de suite. Avec ton numéro, on te l’envoie par WhatsApp dès que quelqu’un de l’équipe le voit. Si on t’a offert le pass, le lien a été envoyé à la personne qui l’a acheté.','email':'E-mail ou numéro de portable','forgotDonePhone':'S’il existe un pass spa pour ce numéro, on t’envoie le lien par WhatsApp dès que quelqu’un de l’équipe le voit. Si c’est urgent, écris-nous sur WhatsApp : +41 77 278 01 15','forgotBtn':'Envoyer le lien','forgotDone':'S’il existe un pass spa pour cet e-mail, le lien est en route. Regarde aussi dans les spams.',
 'days':['dim','lun','mar','mer','jeu','ven','sam'],'today':'Aujourd’hui','tomorrow':'Demain','addr':'Littenstrasse 30, 3970 Salgesch','gv':'gift-vouchers.html'},
'en':{'title':'Your spa pass | Rackets Academy','h1':'Your spa pass','lede':'Book the spa in Salgesch, without an app and without paying. Your door code shows here 24 hours before your time, and we email it to you too.',
 'hi':'Hi','loading':'Loading your pass…','none':'No spa pass is saved on this phone yet. Open the link from your email once.','buy':'Buy a spa voucher or pass',
 'left':'visits left','left1':'visit left','until':'Valid until','aboStart':'Your pass starts with the first booking.','expired':'Your pass has expired.','empty':'All visits have been used.',
 'next':'Your next bookings','book':'New booking','day':'Day','dur':'Duration','h':'h','people':'People','time':'Start time','noslot':'No free time left on this day. Please choose another day.',
 'pickTime':'Choose a start time','btn':'Book','booking':'Booking…','done':'Booked!','slotsLoading':'Loading free times…','code':'Door code','codeHint':'Type the code at the door and confirm with #. Best take a screenshot.',
 'codeLater':'We email you the door code 24 hours before your time, then it also shows here.','cal':'Add to calendar','cancel':'Cancel','cancelQ':'Cancel this booking?','cancelled':'Cancelled.','cancelRule':'Cancel up to 24 hours before.','noCancel':'Cancelling is no longer possible (up to 24 hours before).',
 'private':'Private spa: the whole spa just for you.','err':'That did not work. Try again or write to us on WhatsApp.','help':'Need help? Write to us on WhatsApp: +41 77 278 01 15',
 'forgot':'Lost your link?','forgotText':'Enter the email or mobile number we have for your spa pass. By email, the link arrives right away. With your number, we send it to you on WhatsApp as soon as someone from the team sees it. If the pass was a gift, the link went to the person who bought it.','email':'Email or mobile number','forgotDonePhone':'If there is a spa pass for this number, we will send you the link on WhatsApp as soon as someone from the team sees it. In a hurry? Write to us on WhatsApp: +41 77 278 01 15','forgotBtn':'Send link','forgotDone':'If there is a spa pass for this email, the link is on its way. Please also check your spam folder.',
 'days':['Sun','Mon','Tue','Wed','Thu','Fri','Sat'],'today':'Today','tomorrow':'Tomorrow','addr':'Littenstrasse 30, 3970 Salgesch','gv':'gift-vouchers.html'},
}
CSS='''<style>
.sp{max-width:620px;}
.sp-box{background:#fff;border:2px solid #d7e0ea;border-radius:18px;padding:18px 18px;margin:0 0 16px;}
.sp .sp-box h2{font-size:1.25rem;line-height:1.2;margin:0 0 10px;}
.sp-pass{background:#0b1a2b;color:#fff;border-color:#0b1a2b;}
.sp-pass b{color:var(--green);} .sp-pass .sp-sub{opacity:.85;}
.sp-label{font-weight:700;color:#4c5d70;margin:14px 0 8px;font-size:.95rem;}
.sp-chips{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;padding-bottom:2px;}
.sp-chips::-webkit-scrollbar{display:none;}
.sp-chip{flex:none;font:inherit;font-weight:700;font-size:1rem;color:#0b1a2b;background:#fff;border:2px solid #c9d3de;border-radius:999px;padding:9px 16px;min-height:46px;cursor:pointer;}
.sp-chip[aria-pressed="true"]{background:#0077de;border-color:#0077de;color:#fff;}
.sp-times{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;}
.sp-step{display:flex;align-items:center;gap:14px;font-weight:800;font-size:1.2rem;}
.sp-step button{width:46px;height:46px;border-radius:50%;border:2px solid #c9d3de;background:#fff;font:inherit;font-size:1.4rem;cursor:pointer;}
.sp-go{width:100%;margin-top:18px;text-align:center;font-size:1.1rem;padding:15px;}
.sp-code{font-size:2.6rem;font-weight:900;letter-spacing:.08em;color:#0b1a2b;background:var(--green);border-radius:14px;text-align:center;padding:12px;margin:10px 0;}
.sp-bk{border-top:1px solid #e3e9f0;padding:12px 0;} .sp-bk:first-of-type{border-top:0;}
.sp-bk .sp-when{font-weight:800;}
.sp-small{font-size:.9rem;opacity:.8;}
.sp-link{background:none;border:0;padding:0;font:inherit;color:#045bab;text-decoration:underline;cursor:pointer;margin-right:14px;}
.sp-msg{color:#b00020;font-weight:700;margin-top:10px;}
#sp-form{scroll-margin-top:110px;}
</style>'''
JS='''<script>
(function () {
  var T = JSON.parse(document.getElementById('sp-t').textContent), SHOP = '%SHOP%', LANG = document.documentElement.lang.slice(0, 2);
  var root = document.getElementById('sp-app'), KEY = 'ra_spapass';
  var m = location.hash.match(/t=([a-f0-9]{32})/);
  if (m) { try { localStorage.setItem(KEY, m[1]); } catch (e) {} history.replaceState(null, '', location.pathname); }
  var tok = m ? m[1] : (function () { try { return localStorage.getItem(KEY); } catch (e) { return null; } })();
  var st = null, sel = { date: null, minutes: 120, people: 1, time: null };
  function el(h) { var d = document.createElement('div'); d.innerHTML = h; return d.firstElementChild; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function iso(d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
  function nice(ds) { var d = new Date(ds + 'T12:00:00'); return T.days[d.getDay()] + ' ' + ds.slice(8, 10) + '.' + ds.slice(5, 7) + '.'; }
  function endT(t, m) { var x = +t.slice(0, 2) * 60 + +t.slice(3, 5) + m; return ('0' + Math.floor(x / 60)).slice(-2) + ':' + ('0' + x % 60).slice(-2); }
  function post(obj) { var f = new FormData(); Object.keys(obj).forEach(function (k) { f.append(k, obj[k]); }); f.append('t', tok); f.append('lang', LANG); f.append('mode', 'json');
    return fetch(SHOP, { method: 'POST', body: f }).then(function (r) { return r.json(); }); }
  function ics(b) {
    var s = b.date.replace(/-/g, '') + 'T' + b.time.replace(':', '') + '00', e = b.date.replace(/-/g, '') + 'T' + endT(b.time, b.minutes).replace(':', '') + '00';
    var txt = 'BEGIN:VCALENDAR\\r\\nVERSION:2.0\\r\\nPRODID:-//Rackets Academy//Spa//EN\\r\\nBEGIN:VEVENT\\r\\nUID:' + b.ref + '@racketsacademy.ch\\r\\nDTSTART;TZID=Europe/Zurich:' + s + '\\r\\nDTEND;TZID=Europe/Zurich:' + e +
      '\\r\\nSUMMARY:Spa Rackets Academy\\r\\nLOCATION:' + T.addr.replace(/,/g, '\\\\,') + '\\r\\nDESCRIPTION:' + (b.code ? T.code + ' ' + b.code + ' #' : '') + '\\r\\nEND:VEVENT\\r\\nEND:VCALENDAR';
    return 'data:text/calendar;charset=utf-8,' + encodeURIComponent(txt);
  }
  function bookingHtml(b, big) {
    return '<div class="sp-bk"><div class="sp-when">' + nice(b.date) + ' · ' + b.time + '–' + endT(b.time, b.minutes) + '</div>' +
      (b.code ? '<div class="sp-code">' + esc(b.code) + ' #</div><p class="sp-small">' + T.codeHint + '</p>' : '<p class="sp-small">' + T.codeLater + '</p>') +
      '<p><a class="sp-link" href="' + ics(b) + '" download="spa-' + b.date + '.ics">' + T.cal + '</a>' +
      '</p>' + (big ? '' : (new Date(b.date + 'T' + b.time + ':00') - new Date() > 864e5 ?
        '<p class="sp-small"><button type="button" class="sp-link" data-cancel="' + esc(b.ref) + '">' + T.cancel + '</button> ' + T.cancelRule + '</p>' :
        '<p class="sp-small">' + T.noCancel + '</p>')) + '</div>';
  }
  function none() {
    root.innerHTML = '<div class="sp-box"><p>' + T.none + '</p>' +
      '<form id="sp-forgot"><h2>' + T.forgot + '</h2><p class="sp-small">' + T.forgotText + '</p>' +
      '<label class="sp-label" for="sp-mail">' + T.email + '</label><input id="sp-mail" type="text" required autocomplete="email" inputmode="email" autocapitalize="off" spellcheck="false" style="width:100%;font:inherit;font-size:1.05rem;padding:12px 14px;border:2px solid #c9d3de;border-radius:12px;">' +
      '<button class="btn btn-green sp-go" type="submit">' + T.forgotBtn + '</button><p id="sp-fmsg"></p></form>' +
      '<p style="margin-top:18px;"><a class="btn btn-green" href="' + T.gv + '#spa">' + T.buy + '</a></p><p class="sp-small">' + T.help + '</p></div>';
    document.getElementById('sp-forgot').addEventListener('submit', function (e) {
      e.preventDefault(); var b = this.querySelector('button'), msg = document.getElementById('sp-fmsg'); b.disabled = true;
      var val = document.getElementById('sp-mail').value.trim(), byMail = val.indexOf('@') >= 0;   // ohne @ = Handynummer (Team schickt den Link per WhatsApp)
      post(byMail ? { formType: 'passresend', email: val } : { formType: 'passresend', phone: val })
        .then(function (j) { if (!j || !j.ok) throw new Error('shop'); msg.className = ''; msg.textContent = byMail ? T.forgotDone : T.forgotDonePhone; })
        .catch(function () { msg.className = 'sp-msg'; msg.textContent = T.err; b.disabled = false; });
    });
  }
  function load() {
    if (!tok) return none();
    root.innerHTML = '<p>' + T.loading + '</p>';
    fetch(SHOP + '?action=pass&t=' + tok).then(function (r) { return r.json(); }).then(function (j) {
      if (!j.ok) { if (j.error === 'token') { try { localStorage.removeItem(KEY); } catch (e) {} return none(); } root.innerHTML = '<p class="sp-msg">' + T.err + '</p>'; return; }
      st = j; sel.minutes = j.durations.indexOf(120) >= 0 ? 120 : j.durations[0]; sel.people = j.kind === 'card' ? 1 : j.people; sel.time = null; render();
    }).catch(function () { root.innerHTML = '<p class="sp-msg">' + T.err + '</p>'; });
  }
  function passInfo() {
    return st.kind === 'abo' ? (st.until ? T.until + ' <b>' + st.until.split('-').reverse().join('.') + '</b>' : T.aboStart)
      : (st.left != null ? '<b>' + st.left + '</b> ' + (st.left === 1 ? T.left1 : T.left) + ' · ' : '') + T.until + ' <b>' + st.until.split('-').reverse().join('.') + '</b>';
  }
  function render() {
    var info = passInfo();
    var h = '<div class="sp-box sp-pass"><p style="margin:0 0 4px;">' + T.hi + ' ' + esc(st.first) + '</p><h2 style="color:#fff;">' + esc(st.label) + '</h2><p class="sp-sub" style="margin:0;">' + info + '</p>' +
      (st.priv ? '<p class="sp-sub">' + T.private + '</p>' : '') + '</div>';
    if (st.bookings.length) h += '<div class="sp-box"><h2>' + T.next + '</h2>' + st.bookings.map(function (b) { return bookingHtml(b, false); }).join('') + '</div>';
    var blocked = st.expired ? T.expired : (st.left === 0 ? T.empty : '');
    if (blocked) h += '<div class="sp-box"><p>' + blocked + '</p><p><a class="btn btn-green" href="' + T.gv + '#spa">' + T.buy + '</a></p></div>';
    else {
      h += '<div class="sp-box" id="sp-form"><h2>' + T.book + '</h2><p class="sp-label">' + T.day + '</p><div class="sp-chips" id="sp-days"></div>';
      if (st.durations.length > 1) h += '<p class="sp-label">' + T.dur + '</p><div class="sp-chips" id="sp-durs">' + st.durations.map(function (d) { return '<button type="button" class="sp-chip" data-min="' + d + '" aria-pressed="' + (d === sel.minutes) + '">' + d / 60 + ' ' + T.h + '</button>'; }).join('') + '</div>';
      if (st.kind === 'card' && st.maxPeople > 1) h += '<p class="sp-label">' + T.people + '</p><div class="sp-step"><button type="button" data-p="-1">−</button><span id="sp-pp">' + sel.people + '</span><button type="button" data-p="1">+</button></div>';
      h += '<p class="sp-label">' + T.time + '</p><div id="sp-times"></div><button type="button" class="btn btn-green sp-go" id="sp-go" disabled>' + T.pickTime + '</button><p class="sp-msg" id="sp-msg"></p></div>';
    }
    h += '<p class="sp-small">' + T.help + '</p>';
    root.innerHTML = h;
    if (!blocked) days();
  }
  function days() {
    var wrap = document.getElementById('sp-days'), d0 = new Date(), out = '';
    for (var i = 0; i < 21; i++) {
      var d = new Date(d0.getTime() + i * 864e5), ds = iso(d);
      if (st.until && ds > st.until) break;
      out += '<button type="button" class="sp-chip" data-date="' + ds + '">' + (i === 0 ? T.today : i === 1 ? T.tomorrow : nice(ds)) + '</button>';
    }
    wrap.innerHTML = out;
    if (!sel.date || !wrap.querySelector('[data-date="' + sel.date + '"]')) sel.date = iso(d0);
    pressDay(); slots();
  }
  function pressDay() { document.querySelectorAll('#sp-days .sp-chip').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.date === sel.date ? 'true' : 'false'); }); }
  function slots() {
    var box = document.getElementById('sp-times'), go = document.getElementById('sp-go');
    sel.time = null; go.disabled = true; go.textContent = T.pickTime; box.innerHTML = '<p class="sp-small">' + T.slotsLoading + '</p>';
    post({ formType: 'passslots', date: sel.date, minutes: sel.minutes, people: sel.people }).then(function (j) {
      if (!j.ok) { box.innerHTML = '<p class="sp-msg">' + T.err + '</p>'; return; }
      box.innerHTML = j.slots.length ? '<div class="sp-times">' + j.slots.map(function (s) { return '<button type="button" class="sp-chip" data-time="' + s + '">' + s + '</button>'; }).join('') + '</div>' : '<p>' + T.noslot + '</p>';
    }).catch(function () { box.innerHTML = '<p class="sp-msg">' + T.err + '</p>'; });
  }
  root.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.dataset.date) { sel.date = b.dataset.date; pressDay(); slots(); }
    else if (b.dataset.min) { sel.minutes = +b.dataset.min; document.querySelectorAll('#sp-durs .sp-chip').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); }); slots(); }
    else if (b.dataset.p) { sel.people = Math.max(1, Math.min(st.maxPeople, sel.people + +b.dataset.p)); document.getElementById('sp-pp').textContent = sel.people; slots(); }
    else if (b.dataset.time) { sel.time = b.dataset.time; document.querySelectorAll('#sp-times .sp-chip').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      var go = document.getElementById('sp-go'); go.disabled = false; go.textContent = T.btn + ' · ' + nice(sel.date) + ' ' + sel.time; }
    else if (b.id === 'sp-go' && sel.time) {
      b.disabled = true; b.textContent = T.booking; document.getElementById('sp-msg').textContent = '';
      post({ formType: 'passbook', date: sel.date, time: sel.time, minutes: sel.minutes, people: sel.people }).then(function (j) {
        if (!j.ok) { document.getElementById('sp-msg').textContent = j.error || T.err; slots(); return; }
        var f = document.getElementById('sp-form');
        f.innerHTML = '<h2>' + T.done + '</h2>' + bookingHtml(j.booking, true);
        f.scrollIntoView({ block: 'start' });
        st.left = j.left; st.until = j.until || st.until; st.bookings.push(j.booking);
        var pi = root.querySelector('.sp-pass .sp-sub'); if (pi) pi.innerHTML = passInfo();
      }).catch(function () { document.getElementById('sp-msg').textContent = T.err; b.disabled = false; b.textContent = T.btn; });
    }
    else if (b.dataset.cancel && confirm(T.cancelQ)) {
      post({ formType: 'passcancel', ref: b.dataset.cancel }).then(function (j) { if (!j.ok) alert(j.error || T.err); load(); });
    }
  });
  load();
})();
</script>'''.replace('%SHOP%',SHOP)
for lang,path in [('de','de/spa-pass.html'),('fr','fr/spa-pass.html'),('en','spa-pass.html')]:
    src=open(ROOT+'/'+('' if lang=='en' else lang+'/')+'gift-vouchers.html').read()
    t=L[lang]
    s=re.sub(r'<title>.*?</title>','<title>'+t['title']+'</title>',src,count=1,flags=re.S)
    s=re.sub(r'<meta name="description"[^>]*>','<meta name="description" content="'+t['lede']+'">\n<meta name="robots" content="noindex">',s,count=1)
    s=re.sub(r'<link rel="canonical"[^>]*>\n?','',s); s=re.sub(r'<link rel="alternate"[^>]*>\n?','',s)
    s=re.sub(r'<script type="application/ld\+json">.*?</script>\n?','',s,flags=re.S)
    s=re.sub(r'<meta property="og:[^>]*>\n?','',s)
    a=s.index('<section class="hero shop-hero">'); b=s.index('<div class="buy-modal-overlay"')
    main=('<section class="hero" style="padding:34px 0 30px;">\n  <span class="ball b1"></span><span class="ball b2"></span><span class="ball b3"></span>\n  <div class="wrap hero-inner">\n    <h1>'+t['h1']+'</h1>\n    <p class="lede">'+t['lede']+'</p>\n  </div>\n</section>\n'
      '<section class="section-tight"><div class="wrap sp">'+CSS+'<div id="sp-app"></div></div></section>\n'
      '<script type="application/json" id="sp-t">'+json.dumps(t,ensure_ascii=False)+'</script>\n'+JS+'\n\n')
    s=s[:a]+main+s[b:]
    # Sprachwahl: auf die Pass-Seite der anderen Sprache, nicht auf den Gutscheinshop
    s=re.sub(r'(<div class="lang-menu">.*?</div>)',lambda m:m.group(1).replace('gift-vouchers.html','spa-pass.html'),s,flags=re.S)
    # remove old page-specific script after nav.js (Privatlektion helper)
    s=re.sub(r'<script>\n// Privatlektionen-Gutschein.*?</script>\n','',s,flags=re.S)
    open(ROOT+'/'+path,'w').write(s)
    print(path, len(s))
