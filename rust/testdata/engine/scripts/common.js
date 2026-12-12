// shared helpers: TSV escaping of the input column
const INVIS = /[\p{Cc}\p{Cf}\p{Zs}\p{Zl}\p{Zp}\p{Co}\p{Cn}\p{Cs}︀-️]/u;
const BS = String.fromCharCode(92);
function esc(s) {
  const cps = [...s];
  let out = '';
  for (let i = 0; i < cps.length; i++) {
    const ch = cps[i];
    const cp = ch.codePointAt(0);
    if (ch === BS) { out += (cps[i + 1] === 'u' && cps[i + 2] === '{') ? BS + 'u{005C}' : BS; continue; }
    if (ch !== ' ' && INVIS.test(ch)) out += BS + 'u{' + cp.toString(16).toUpperCase().padStart(4, '0') + '}';
    else out += ch;
  }
  return out;
}
function unesc(s) { return s.replace(/\\u\{([0-9A-Fa-f]+)\}/g, (_, h) => String.fromCodePoint(parseInt(h, 16))); }
module.exports = { esc, unesc };
