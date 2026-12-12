// Check 6b: compare parser.tsv rows with the vendored WPT data. node check6_wpt.js <parser.tsv> <wpt dir>
// (1) Node vs every urltestdata.json object; (2) exact-input matches (no base); (3) same-authority matches under a special scheme; (4) toascii.json host matches.
const fs = require('fs'), url = require('url');
const [,, file, wdir] = process.argv;
const unesc = s => s.replace(/\\u\{([0-9A-Fa-f]+)\}/g, (_, h) => String.fromCodePoint(parseInt(h, 16)));
const wpt = JSON.parse(fs.readFileSync(wdir + '/urltestdata.json', 'utf8')).filter(x => typeof x === 'object');
const toascii = JSON.parse(fs.readFileSync(wdir + '/toascii.json', 'utf8')).filter(x => typeof x === 'object');
const parse = (i, b) => { try { return b == null ? new URL(i) : new URL(i, b); } catch (e) { return null; } };
let nodeDiff = [];
for (const t of wpt) { const u = parse(t.input, t.base); const ok = t.failure ? u === null : (u && u.href === t.href); if (!ok) nodeDiff.push({ input: t.input, base: t.base, wpt: t.failure ? 'failure' : t.href, node: u ? u.href : 'failure' }); }
console.log('WPT objects', wpt.length, 'Node disagrees on', nodeDiff.length); nodeDiff.forEach(d => console.log('  NODE!=WPT', JSON.stringify(d)));
const SPECIAL = /^(https?|wss?|ftp):\/\//i;
const auth = s => { const m = /^[a-z][a-z0-9+.-]*:\/\/([^\/?#\\]*)/i.exec(s); return m ? m[1] : null; };
const exact = new Map(), byAuth = new Map();
for (const t of wpt) {
  if (t.base == null || t.base === 'about:blank') { if (!exact.has(t.input)) exact.set(t.input, t); }
  if (SPECIAL.test(t.input) && (t.base == null || t.base === 'about:blank' || /^https?:/.test(t.base))) { const a = auth(t.input); if (a !== null && !a.includes('@') && !byAuth.has(a)) byAuth.set(a, t); }
}
const ta = new Map(toascii.map(t => [t.input, t.output]));
const rows = fs.readFileSync(file, 'utf8').split('\n').filter(l => l && !l.startsWith('#')).slice(1).map(l => l.split('\t'));
let nExact = 0, nAuth = 0, nTa = 0, bad = 0; const seen = new Set();
for (const f of rows) {
  const raw = unesc(f[1]); const eok = f[2] === 'ok';
  const t = exact.get(raw);
  if (t) { nExact++; seen.add(f[0]); const ok = t.failure ? !eok : (eok && t.href === f[6]); if (!ok) { bad++; console.log('  EXACT MISMATCH', f[0], JSON.stringify(raw), 'tsv', f[2], f[6], 'wpt', t.failure ? 'failure' : t.href); } continue; }
  if (SPECIAL.test(raw)) {
    const a = auth(raw);
    if (a !== null && a !== '' && !a.includes('@') && byAuth.has(a)) {
      const w = byAuth.get(a); nAuth++; seen.add(f[0]);
      // same authority string under a special scheme: failure must agree, and so must hostname and port unless the port is the scheme default
      const ok = w.failure ? !eok : (eok && w.hostname === f[4] && (w.port === f[5] || /^https?:/i.test(raw) !== /^https?:/i.test(w.input) || raw.slice(0, 5).toLowerCase() !== w.input.slice(0, 5).toLowerCase()));
      if (!ok) { bad++; console.log('  AUTH MISMATCH', f[0], JSON.stringify(raw), 'tsv', f[2], f[4], f[5], 'wpt', JSON.stringify(w.input), w.failure ? 'failure' : w.hostname + ':' + w.port); }
      continue;
    }
    // toascii.json: bare host with no port, userinfo or IPv4-looking form
    const m = /^https?:\/\/([^\/?#\\:@\[\]%]+)\/?$/i.exec(raw);
    if (m && ta.has(m[1])) { nTa++; seen.add(f[0]); const o = ta.get(m[1]); const ok = o === null ? !eok : (eok && f[4] === o); if (!ok) { bad++; console.log('  TOASCII MISMATCH', f[0], JSON.stringify(raw), 'tsv', f[2], f[4], 'wpt', o); } }
  }
}
console.log('parser.tsv rows', rows.length, 'exact-input matches', nExact, 'same-authority matches', nAuth, 'toascii host matches', nTa, 'total compared', seen.size, 'mismatches', bad);
if (process.argv.includes('--list')) console.log('IDS ' + [...seen].join(' '));
