// Fix parser.tsv rows where Node v24 fails only because an all-ASCII host has an xn-- label that is not valid Punycode/IDNA.
// The vendored WPT data passes every all-ASCII domain through lowercased (rule checked by check6_idna.js: 0 exceptions in 1,014 ASCII inputs;
// urltestdata.json "Domain is ASCII, but a label is invalid IDNA"). The WPT-consistent result is computed with Node on a surrogate
// (xn-- replaced by xq-- in the authority, which Node passes through), then the prefix is put back. node fix6_parser.js <parser.tsv> [--fix]
const fs = require('fs');
const file = process.argv[2], FIX = process.argv.includes('--fix');
const unesc = s => s.replace(/\\u\{([0-9A-Fa-f]+)\}/g, (_, h) => String.fromCodePoint(parseInt(h, 16)));
const TAG = 'Verifier: Node v24.19.0 returns failure here; the expected values follow the vendored WPT data, which passes an all-ASCII domain through lowercased without validating xn-- labels.';
const lines = fs.readFileSync(file, 'utf8').split('\n');
let header = null, changed = [], out = [];
// self-check of the surrogate on the two WPT objects with an http(s) scheme that Node gets wrong
for (const [i, want] of [['https://xn--/', 'https://xn--/'], ['http://a.b.c.XN--pokxncvks', 'http://a.b.c.xn--pokxncvks/']]) {
  const u = new URL(i.replace(/xn--/gi, 'xq--')); if (u.href.replace(/xq--/g, 'xn--') !== want) throw new Error('surrogate self-check failed ' + i);
}
for (const line of lines) {
  if (line === '' || line.startsWith('#')) { out.push(line); continue; }
  const f = line.split('\t');
  if (!header) { header = f; out.push(line); continue; }
  const raw = unesc(f[1]);
  let node = null; try { node = new URL(raw); } catch (e) {}
  const m = /^\s*(https?):[\/\\]*([^\/\\?#]*)/i.exec(raw);
  if (!node && m && /xn--/i.test(m[2]) && /^[\x21-\x7e]*$/.test(m[2]) && !/[@%]/.test(m[2])) {
    const start = raw.indexOf(m[2], m[0].length - m[2].length);
    const sur = raw.slice(0, start) + m[2].replace(/xn--/gi, 'xq--') + raw.slice(start + m[2].length);
    let u = null; try { u = new URL(sur); } catch (e) {}
    if (u && !/xn--/i.test(raw.slice(start + m[2].length)) && !/xq--/i.test(raw)) {
      const back = s => s.replace(/xq--/g, 'xn--');
      const want = ['ok', u.protocol.slice(0, -1), back(u.hostname), u.port, back(u.href), 'check'];
      if (JSON.stringify(want) !== JSON.stringify(f.slice(2, 8))) {
        for (let i = 0; i < 6; i++) f[2 + i] = want[i];
        if (!f[9].includes('Verifier:')) f[9] = f[9] + ' ' + TAG;
        changed.push(f[0] + ' ' + raw + ' -> ' + want[2]);
      }
    } else console.log('NOT FIXED (surrogate also fails or xn-- outside host)', f[0], JSON.stringify(raw));
  }
  out.push(f.join('\t'));
}
console.log('changed', changed.length); changed.forEach(c => console.log('  ', c));
if (FIX && changed.length) {
  const note = '# Verifier edits 2026-11-29 (see VERIFICATION.md): Node v24.19.0 disagrees with the vendored WPT files on one class, all-ASCII hosts with an xn-- label that is not valid Punycode or IDNA (8 urltestdata.json objects, 7 toascii.json and 761 IdnaTestV2.json inputs). WPT passes such hosts through lowercased; Node fails. Rows of that class carry "Verifier:" in the note and follow WPT, because the release gate is a 100% match with the WPT cases. Every other row equals Node\'s output.';
  let idx = out.findIndex(l => !l.startsWith('#'));
  if (!out.some(l => l.startsWith('# Verifier edits'))) out.splice(idx, 0, note);
  fs.writeFileSync(file, out.join('\n'));
}
