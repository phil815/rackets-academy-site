// Writes the events of the next 30 days as plain HTML + JSON-LD into events.html (EN/FR/DE), so that search engines
// and AI crawlers that do not run JavaScript can read them. Runs daily via .github/workflows/events-prerender.yml.
// Uses the real events-week.js (same filter, same cards), so there is no second copy of the logic.
// Internal calendar entries stay out exactly as on the live page. If a calendar cannot be read, nothing is written.
// Manual run: node tools/prerender_events.js   (Node 18+, no packages)
process.env.TZ = 'Europe/Zurich';
const fs = require('fs'), path = require('path'), vm = require('vm');
const ROOT = path.join(__dirname, '..'), SITE = 'https://www.racketsacademy.ch/';
const PAGES = [['en', 'events.html'], ['fr', 'fr/events.html'], ['de', 'de/events.html']];
const code = fs.readFileSync(path.join(ROOT, 'events-week.js'), 'utf8');
const ADDRESS = {
  Salgesch: { street: 'Littenstrasse 30', zip: '3970', city: 'Salgesch' },
  Sion: { street: 'Route de Préjeux 16', zip: '1950', city: 'Sion' }
};
const NAMED = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: '\u00a0' };
const decode = s => s.replace(/&(#x[0-9a-f]+|#\d+|[a-z]+);/gi, (m, e) =>
  e[0] !== '#' ? (NAMED[e.toLowerCase()] || m) : String.fromCodePoint(/^#x/i.test(e) ? parseInt(e.slice(2), 16) : +e.slice(1)));

const cache = {};
async function getCalendar(url) {
  const key = url.replace(/&time(Min|Max)=[^&]*/g, '');   // same data for all three languages
  if (!cache[key]) cache[key] = (async () => {
    for (let i = 1; ; i++) {
      try {
        const r = await fetch(url, { headers: { Referer: SITE }, signal: AbortSignal.timeout(20000) });
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return await r.json();
      } catch (e) { if (i === 3) throw e; await new Promise(ok => setTimeout(ok, 3000 * i)); }
    }
  })();
  return cache[key];
}

function run(lang) {
  return new Promise((resolve, reject) => {
    const el = () => ({ innerHTML: '', querySelector: () => null, querySelectorAll: () => [] });
    const nodes = { 'evw-list': el(), 'evw-chips': el() };
    let ready;
    const document = {
      documentElement: { lang }, getElementById: id => nodes[id] || null,
      addEventListener: (_, fn) => { ready = fn; },
      createElement: () => ({ set innerHTML(v) { this.value = decode(v); }, value: '' })
    };
    const window = { __raEvents: events => resolve({ html: nodes['evw-list'].innerHTML, events }) };
    const fetchShim = url => getCalendar(url).then(j => ({ ok: true, json: () => j }), e => { reject(e); throw e; });
    vm.runInNewContext(code, { document, window, location: { search: '', hash: '' }, fetch: fetchShim, Date, Promise, encodeURIComponent, decodeURIComponent,
      setTimeout: fn => { const t = setTimeout(fn, 120000); t.unref(); return t; } });
    ready();
  });
}

const iso = d => {   // local time with offset, e.g. 2027-01-22T18:30:00+01:00
  const p = n => String(n).padStart(2, '0'), o = -d.getTimezoneOffset();
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T${p(d.getHours())}:${p(d.getMinutes())}:00${o < 0 ? '-' : '+'}${p(Math.floor(Math.abs(o) / 60))}:${p(Math.abs(o) % 60)}`;
};
const abs = u => u.startsWith('/') ? SITE + u.slice(1) : u;

function jsonLd(events, page, image) {
  const graph = events.map(e => {
    const a = ADDRESS[e.loc], price = /^\s*(\d+(?:\.\d+)?)\s*CHF\s*$/i.exec(e.price);
    const o = {
      '@type': 'Event', name: e.title, startDate: e.allDay ? iso(e.start).slice(0, 10) : iso(e.start),
      eventStatus: 'https://schema.org/EventScheduled', eventAttendanceMode: 'https://schema.org/OfflineEventAttendanceMode',
      url: SITE + page + (e.id ? '#' + e.id : ''), image: abs(e.photo || image),
      location: { '@type': 'Place', name: 'Rackets Academy ' + e.loc, address: { '@type': 'PostalAddress', streetAddress: a.street, postalCode: a.zip, addressLocality: a.city, addressRegion: 'VS', addressCountry: 'CH' } },
      organizer: { '@type': 'Organization', name: 'Rackets Academy', url: SITE }
    };
    if (e.end && !e.allDay) o.endDate = iso(new Date(e.end));
    if (e.end && e.allDay) { const d = new Date(e.end + 'T12:00:00'); d.setDate(d.getDate() - 1); o.endDate = iso(d).slice(0, 10); }   // calendar end date is exclusive
    if (e.short) o.description = e.short.replace(/\*\*/g, '');
    if (price) o.offers = { '@type': 'Offer', price: price[1], priceCurrency: 'CHF', url: abs(e.href),
      availability: 'https://schema.org/' + (e.pl && e.pl.taken >= e.pl.total ? 'SoldOut' : 'InStock') };
    return o;
  });
  return graph.length ? '<script type="application/ld+json">' + JSON.stringify({ '@context': 'https://schema.org', '@graph': graph }).replace(/</g, '\\u003c') + '</script>' : '';
}

function between(s, name, content) {
  const a = `<!-- ${name}:start -->`, b = `<!-- ${name}:end -->`, i = s.indexOf(a), j = s.indexOf(b);
  if (i < 0 || j < i) throw new Error('marker missing: ' + name);
  return s.slice(0, i + a.length) + content + s.slice(j);
}

(async () => {
  const out = [];
  for (const [lang, page] of PAGES) {
    const { html, events } = await run(lang), file = path.join(ROOT, page), old = fs.readFileSync(file, 'utf8');
    const image = (/property="og:image" content="([^"]+)"/.exec(old) || [])[1] || '';
    out.push([file, page, old, between(between(old, 'evw', html), 'evw-ld', jsonLd(events, page, image)), events.length]);
  }
  let sitemap = fs.readFileSync(path.join(ROOT, 'sitemap.xml'), 'utf8'), changed = 0;
  for (const [file, page, old, neu, n] of out) {
    console.log(page, n, 'events', old === neu ? '(unchanged)' : '(updated)');
    if (old === neu) continue;
    changed++;
    fs.writeFileSync(file, neu);
    sitemap = sitemap.replace(new RegExp(`(<loc>${(SITE + page).replace(/[.]/g, '\\.')}</loc><lastmod>)[^<]*`), '$1' + iso(new Date()).slice(0, 10));
  }
  if (changed) fs.writeFileSync(path.join(ROOT, 'sitemap.xml'), sitemap);
})().catch(e => { console.error('Nothing written:', e.message); process.exit(1); });
