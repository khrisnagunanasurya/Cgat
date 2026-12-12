// Check 6c: where does Node's host parsing differ from the vendored WPT toascii.json and IdnaTestV2.json? node check6_idna.js <wpt dir>
// Also validates the rule "an all-ASCII domain is passed through lowercased" against those files.
const fs = require('fs');
const dir = process.argv[2];
const SKIP = /[\/\\?#@:\[\]\s%<>^|]/; // characters the URL parser treats specially or forbids in hosts; not comparable through new URL
let stats = {};
for (const f of ['toascii.json', 'IdnaTestV2.json']) {
  const objs = JSON.parse(fs.readFileSync(dir + '/' + f, 'utf8')).filter(x => typeof x === 'object');
  let n = 0, diff = 0, asciiDiff = 0, nonAsciiDiff = [], asciiN = 0, asciiRuleBad = [];
  for (const t of objs) {
    if (t.input === '' || SKIP.test(t.input) || /[\u0000- \u007f]/.test(t.input)) continue;
    const isAscii = /^[\x00-\x7f]*$/.test(t.input);
    let got = null; try { got = new URL('https://' + t.input + '/x').hostname; } catch (e) {}
    n++;
    // an expected output that is IPv4-like or empty is serialised differently by the URL parser; compare only when Node's answer is a domain
    if (isAscii) { asciiN++; if (t.output !== null && t.output !== t.input.toLowerCase()) asciiRuleBad.push(t); if (t.output === null) asciiRuleBad.push(t); }
    if (got !== t.output) { diff++; if (isAscii) asciiDiff++; else nonAsciiDiff.push([t.input, [...t.input].map(c => c.codePointAt(0).toString(16)).join(' '), t.output, got, t.comment || '']); }
  }
  console.log(f, 'comparable', n, 'Node differs', diff, 'of which all-ASCII input', asciiDiff, '| all-ASCII inputs', asciiN, 'breaking the lowercase pass-through rule', asciiRuleBad.length);
  asciiRuleBad.slice(0, 8).forEach(t => console.log('   RULE-BREAK', JSON.stringify(t)));
  console.log('   non-ASCII inputs where Node differs:', nonAsciiDiff.length); nonAsciiDiff.slice(0, 40).forEach(d => console.log('   ', JSON.stringify(d)));
}
