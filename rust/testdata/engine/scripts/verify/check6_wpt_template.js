// Check 6d: structural equivalence with WPT urltestdata.json. Each plain ASCII host name is replaced by HOST in the input and in the expected href,
// http and https are treated alike when the input has no port digits, and rows whose template equals a WPT (no-base) input template are compared.
// node check6_wpt_template.js <parser.tsv> <wpt dir>
const fs = require('fs');
const [,, file, wdir] = process.argv;
const unesc = s => s.replace(/\\u\{([0-9A-Fa-f]+)\}/g, (_, h) => String.fromCodePoint(parseInt(h, 16)));
const HOSTRE = /(?<![a-z0-9.%-])(?:(?!xn--)[a-z][a-z0-9-]*\.)+(?!xn--)[a-z][a-z-]*[a-z](?![a-z0-9-])/gi; // xn-- labels are never hidden
function tpl(s) {
  if (s == null) return null;
  let t = s.replace(HOSTRE, 'HOST');
  if (!/:\d/.test(s)) t = t.replace(/^(\s*)https?(?=:)/i, '$1SCHEME');
  return t;
}
const wpt = JSON.parse(fs.readFileSync(wdir + '/urltestdata.json', 'utf8')).filter(x => typeof x === 'object' && (x.base == null));
const byT = new Map();
for (const t of wpt) { if (!/HOST/.test(tpl(t.input))) continue; const k = tpl(t.input); if (!byT.has(k)) byT.set(k, t); }
const rows = fs.readFileSync(file, 'utf8').split('\n').filter(l => l && !l.startsWith('#')).slice(1).map(l => l.split('\t'));
let n = 0, bad = 0; const ids = [];
for (const f of rows) {
  const raw = unesc(f[1]); const k = tpl(raw);
  if (!/HOST/.test(k)) continue;
  const w = byT.get(k); if (!w || w.input === raw) continue; // exact inputs are covered by check6_wpt.js
  // host case: the template hides the host, so compare hrefs with hosts hidden and lowercased
  n++; ids.push(f[0]); if (process.argv.includes('--list')) console.log(f[0], JSON.stringify(k), '~', JSON.stringify(w.input));
  const eok = f[2] === 'ok';
  const ok = w.failure ? !eok : (eok && tpl(w.href).toLowerCase() === tpl(f[6]).toLowerCase());
  if (!ok) { bad++; console.log('TEMPLATE MISMATCH', f[0], JSON.stringify(raw), 'tsv', f[2], f[6], '| wpt', JSON.stringify(w.input), w.failure ? 'failure' : w.href); }
}
console.log('template-equivalent rows compared', n, 'mismatches', bad);
