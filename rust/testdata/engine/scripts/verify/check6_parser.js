// Check 6: recompute every parser.tsv expectation with Node's WHATWG URL parser and diff. node check6_parser.js <parser.tsv> [--fix]
const fs = require('fs');
const file = process.argv[2], FIX = process.argv.includes('--fix');
const unesc = s => s.replace(/\\u\{([0-9A-Fa-f]+)\}/g, (_, h) => String.fromCodePoint(parseInt(h, 16)));
const lines = fs.readFileSync(file, 'utf8').split('\n');
let wptClass = 0, header = null, diffs = 0, n = 0, out = [], ids = new Set(), inputs = new Map(), dupInputs = [];
for (const line of lines) {
  if (line === '' || line.startsWith('#')) { out.push(line); continue; }
  const f = line.split('\t');
  if (!header) { header = f; out.push(line); continue; }
  n++;
  const [id, input, eparse, escheme, ehost, eport, ehref, eengine] = f;
  const raw = unesc(input);
  let got;
  try { const u = new URL(raw); got = ['ok', u.protocol.slice(0, -1), u.hostname, u.port, u.href]; } catch (e) { got = ['failure', '', '', '', '']; }
  // rows tagged "Verifier:" follow the vendored WPT data where Node is known to differ (all-ASCII host with an invalid xn-- label): recompute through the xq-- surrogate
  if (got[0] === 'failure' && f[9].includes('Verifier:')) { wptClass++; try { const u = new URL(raw.replace(/xn--/gi, 'xq--')); const b = s => s.replace(/xq--/g, 'xn--'); got = ['ok', u.protocol.slice(0, -1), b(u.hostname), u.port, b(u.href)]; } catch (e) {} }
  const engine = got[0] === 'failure' ? 'suspicious' : (got[1] === 'http' || got[1] === 'https') ? 'check' : 'refuse';
  const want = [...got, engine], have = [eparse, escheme, ehost, eport, ehref, eengine];
  if (JSON.stringify(want) !== JSON.stringify(have)) { diffs++; console.log('DIFF', id, JSON.stringify(input), 'have', JSON.stringify(have), 'node', JSON.stringify(want)); for (let i = 0; i < 6; i++) f[2 + i] = want[i]; }
  if (/[\t\n\r]/.test(got[4])) console.log('HREF HAS CONTROL', id);
  if (inputs.has(input)) dupInputs.push([id, inputs.get(input)]); else inputs.set(input, id);
  out.push(f.join('\t'));
}
console.log('rows', n, 'rows following WPT instead of Node', wptClass, 'diffs', diffs, 'duplicate inputs', JSON.stringify(dupInputs), 'node', process.version);
if (FIX && diffs) fs.writeFileSync(file, out.join('\n'));
