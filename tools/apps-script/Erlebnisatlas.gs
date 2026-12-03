/**
 * Erlebnisatlas Premium – 15% auf die Padel-Platzmiete Mo–Fr vor 17:30 (ohne Feiertage) (Sion + Salgesch) + Gratis-Getränk
 * Projekt «Erlebnisatlas» (phil@racketsacademy.ch), als Web-App bereitgestellt (Ausführen als: ich, Zugriff: jeder).
 * Gleicher Aufbau wie «Anniviers», aber ohne Playtomic-Import: Der Rabatt wird im Playtomic Manager als Benefit
 * pro Person zugewiesen, mit Ablaufdatum 12 Monate:
 *   Sion:     Benefit «15% before 17h»
 *   Salgesch: Benefit «15% Off before 17h»
 *
 * - doPost: Anmeldung von racketsacademy.ch/(de/|fr/)erlebnisatlas.html → Sheet «RA Erlebnisatlas – Premium»,
 *           Mail an Phil (mit Anleitung), Bestätigung an die Person (DE/FR/EN).
 * - Einmalig: setup() ausführen (legt das Sheet an). Nie auf der laufenden App nochmals ohne Prüfung.
 * - Nach dem Zuweisen in Playtomic: im Sheet «Freigeschaltet am» eintragen → «Läuft ab am» rechnet sich selbst.
 */
var NOTIFY_ = 'phil@racketsacademy.ch';
var TZ_ = 'Europe/Zurich';
var HEAD_ = ['Zeitpunkt', 'Vorname', 'Nachname', 'E-Mail (Playtomic)', 'Telefon', 'Standort', 'Sprache', 'Premium bestätigt', 'Quelle',
             'Benefit Sion ✔', 'Benefit Salgesch ✔', 'Freigeschaltet am', 'Läuft ab am', 'Notiz'];

function setup() {
  var props = PropertiesService.getScriptProperties();
  var id = props.getProperty('SHEET_ID');
  var ss = id ? SpreadsheetApp.openById(id) : SpreadsheetApp.create('RA Erlebnisatlas – Premium');
  props.setProperty('SHEET_ID', ss.getId());
  var sh = ss.getSheets()[0];
  sh.setName('Anmeldungen');
  sh.getRange(1, 1, 1, HEAD_.length).setValues([HEAD_]).setFontWeight('bold').setBackground('#0077de').setFontColor('#ffffff');
  sh.setFrozenRows(1);
  sh.setColumnWidths(1, HEAD_.length, 140);
  Logger.log('Sheet: ' + ss.getUrl());
}

function sheet_() {
  return SpreadsheetApp.openById(PropertiesService.getScriptProperties().getProperty('SHEET_ID')).getSheetByName('Anmeldungen');
}

function doPost(e) {
  var p = (e && e.parameter) || {};
  if (p.website) return out_('ok'); // Spam-Falle
  var clean = function (s, n) { return String(s || '').replace(/[\r\n]+/g, ' ').trim().slice(0, n || 120); };
  var d = {
    first: clean(p.first_name), last: clean(p.last_name), email: clean(p.email, 160).toLowerCase(), phone: clean(p.phone, 40),
    location: ({ Sion: 'Sion', Salgesch: 'Salgesch' })[clean(p.location, 20)] || 'Beide',
    lang: ({ de: 'de', fr: 'fr', en: 'en' })[clean(p.lang || p.page_lang, 5)] || 'de',
    premium: p.premium ? 'ja' : 'nein', source: clean(p.source, 80) || 'website'
  };
  if (!d.email || !/@/.test(d.email) || !d.first) return out_('missing');
  var lock = LockService.getScriptLock(); lock.waitLock(20000);
  var dupe, url;
  try {
    var sh = sheet_();
    var data = sh.getLastRow() > 1 ? sh.getRange(2, 4, sh.getLastRow() - 1, 1).getValues() : [];
    dupe = data.some(function (r) { return String(r[0]).toLowerCase() === d.email; });
    sh.appendRow([new Date(), d.first, d.last, d.email, "'" + d.phone, d.location, d.lang.toUpperCase(), d.premium, d.source,
                  false, false, '', '', dupe ? 'Duplikat' : '']);
    var r = sh.getLastRow();
    sh.getRange(r, 10, 1, 2).insertCheckboxes();
    sh.getRange(r, 13).setFormula('=IF(L' + r + '="","",EDATE(L' + r + ',12))').setNumberFormat('dd.MM.yyyy');
    sh.getRange(r, 12).setNumberFormat('dd.MM.yyyy');
    url = sh.getParent().getUrl();
  } finally { lock.releaseLock(); }
  notifyPhil_(d, dupe, url);
  if (!dupe) confirm_(d);
  return out_('ok');
}

function doGet() { return out_('Rackets Academy Erlebnisatlas form endpoint'); }
function out_(s) { return ContentService.createTextOutput(s).setMimeType(ContentService.MimeType.TEXT); }

function notifyPhil_(d, dupe, url) {
  var name = (d.first + ' ' + d.last).trim();
  var where = d.location === 'Beide' ? 'Sion und Salgesch' : d.location;
  var todo = [];
  if (d.location !== 'Salgesch') todo.push('Sion: Benefit «15% before 17h»');
  if (d.location !== 'Sion') todo.push('Salgesch: Benefit «15% Off before 17h»');
  MailApp.sendEmail({
    to: NOTIFY_, replyTo: d.email, name: 'Rackets Academy Website',
    subject: '🗺️ Erlebnisatlas: ' + name + (dupe ? ' (Duplikat)' : ''),
    body: name + ' hat sich als Premium-Mitglied von Erlebnisatlas angemeldet.\n\n' +
      'E-Mail (Playtomic): ' + d.email + '\nTelefon:  ' + (d.phone || '–') + '\nStandort: ' + where +
      '\nSprache:  ' + d.lang.toUpperCase() + '\nPremium bestätigt: ' + d.premium + '\nQuelle:   ' + d.source + '\n\n' +
      (dupe ? 'Diese E-Mail ist schon im Sheet – vermutlich nichts zu tun.\n\n' :
       'Zu tun im Playtomic Manager (Kunde über die E-Mail suchen, Ablaufdatum 12 Monate):\n- ' + todo.join('\n- ') +
       '\nFindet Playtomic die E-Mail nicht: Person hat noch kein Konto oder eine andere E-Mail → kurz nachfragen.\n' +
       'Danach im Sheet abhaken und «Freigeschaltet am» eintragen.\n\n') + url
  });
}

function confirm_(d) {
  var T = {
    de: ['Dein Erlebnisatlas-Rabatt bei der Rackets Academy',
      'Hallo ' + d.first + ',\n\ndanke für deine Anmeldung! Wir schalten deinen Rabatt in deinem Playtomic-Konto (' + d.email + ') frei, meist innert 1–2 Arbeitstagen.\n\n' +
      'Danach hast du 12 Monate lang 15% Rabatt auf die Padel-Platzmiete, Montag bis Freitag vor 17:30 Uhr (ohne Feiertage), plus ein Getränk gratis zu deiner Buchung.\n\n' +
      'Wichtig: Reservier deinen Platz im Voraus auf Playtomic, mit derselben E-Mail-Adresse. Der Rabatt wird dann automatisch abgezogen.\n\n' +
      'Bis bald auf dem Court!\nThe Rackets Academy\nwww.racketsacademy.ch'],
    fr: ['Ta réduction Erlebnisatlas à la Rackets Academy',
      'Bonjour ' + d.first + ',\n\nmerci pour ton inscription ! On active ta réduction sur ton compte Playtomic (' + d.email + '), en général sous 1 à 2 jours ouvrables.\n\n' +
      'Ensuite tu as pendant 12 mois 15% de réduction sur la location du terrain de padel, du lundi au vendredi avant 17h30 (hors jours fériés), et une boisson offerte avec ta réservation.\n\n' +
      'Important : réserve ton terrain à l\'avance sur Playtomic, avec la même adresse e-mail. La réduction est alors déduite automatiquement.\n\n' +
      'À bientôt sur le terrain !\nThe Rackets Academy\nwww.racketsacademy.ch'],
    en: ['Your Erlebnisatlas discount at Rackets Academy',
      'Hi ' + d.first + ',\n\nthanks for signing up! We\'ll activate your discount on your Playtomic account (' + d.email + '), usually within 1–2 working days.\n\n' +
      'From then on you get 15% off padel court rental for 12 months, Monday to Friday before 5:30 pm (excluding public holidays), plus a free drink with your booking.\n\n' +
      'Important: book your court in advance on Playtomic, with the same email address. The discount is then applied automatically.\n\n' +
      'See you on court!\nThe Rackets Academy\nwww.racketsacademy.ch']
  }[d.lang];
  try { MailApp.sendEmail({ to: d.email, subject: T[0], body: T[1], replyTo: NOTIFY_, name: 'The Rackets Academy' }); } catch (err) {}
}

// Test im Editor (schreibt eine Testzeile und schickt beide Mails an Phil; danach Zeile im Sheet löschen)
function testPost() {
  doPost({ parameter: { first_name: 'Test', last_name: 'Erlebnisatlas', email: NOTIFY_, phone: '079 000 00 00', location: 'Beide', lang: 'de', premium: 'ja', source: 'test' } });
}
