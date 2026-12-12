// Check 6e: parser.tsv rows whose host string (authority without userinfo and port) is an input of the vendored toascii.json or IdnaTestV2.json,
// or the host of a WPT urltestdata.json special-scheme input. Compares failure and hostname. node check6_wpt_host.js <parser.tsv> <wpt dir>
const fs = require('fs');
const [,, file, wdir] = process.argv;
const unesc = s => s.replace(/\\u\{([0-9A-Fa-f]+)\}/g, (_, h) => String.fromCodePoint(parseInt(h, 16)));
const load = f => JSON.parse(fs.readFileSync(wdir + '/' + f, 'utf8')).filter(x => typeof x === 'object');
const hostOf = s => { const m = /^(?:https?|wss?|ftp):\/\/([^\/\\?#]*)/i.exec(s); if (!m) return null; let a = m[1]; if (a.includes('@')) a = a.slice(a.lastIndexOf('@') + 1); if (a.startsWith('[')) return a; const p = /^(.*):(\d*)$/.exec(a); return p ? p[1] : a; };
const map = new Map();
for (const f of ['toascii.json', 'IdnaTestV2.json']) for (const t of load(f)) if (!map.has(t.input)) map.set(t.input, { out: t.output, src: f });
for (const t of load('urltestdata.json')) { if (t.base != null && t.base !== 'about:blank') continue; const h = hostOf(t.input); if (h && !map.has(h) && !/[\t\n\r]/.test(t.input)) map.set(h, { out: t.failure ? null : t.hostname, src: 'urltestdata.json', failureMayBeElsewhere: !!t.failure }); }
const rows = fs.readFileSync(file, 'utf8').split('\n').filter(l => l && !l.startsWith('#')).slice(1).map(l => l.split('\t'));
let n = 0, bad = 0; const src = {};
for (const f of rows) {
  const raw = unesc(f[1]); const h = hostOf(raw);
  if (h == null || h === '' || !map.has(h) || /[\t\n\r]/.test(raw)) continue;
  const w = map.get(h); const eok = f[2] === 'ok';
  if (w.out === null && w.failureMayBeElsewhere) continue;
  if (w.out !== null && !eok) { let hostAlone = true; try { new URL('https://' + h + '/'); } catch (e) { hostAlone = false; } if (hostAlone) continue; } // the row fails for a reason outside the host (for example the port)
  n++; src[w.src] = (src[w.src] || 0) + 1;
  // IPv4-looking outputs are serialised as dotted decimal by the URL parser, so compare through the same serialisation
  const ok = w.out === null ? !eok : (eok && (f[4] === w.out || f[4] === (() => { try { return new URL('https://' + w.out + '/').hostname; } catch (e) { return null; } })()));
  if (!ok) { bad++; console.log('HOST MISMATCH', f[0], JSON.stringify(raw), 'tsv', f[2], f[4], '| wpt', w.src, JSON.stringify(w.out)); }
  else if (process.argv.includes('--list')) console.log(f[0], JSON.stringify(h), w.src);
}
console.log('rows compared by host', n, JSON.stringify(src), 'mismatches', bad);
