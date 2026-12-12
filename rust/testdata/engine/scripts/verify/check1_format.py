"""Check 1: format of every .tsv. python3 -I check1_format.py"""
import sys, re, collections
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
# columns allowed to be empty, per each file's own header text
OPTIONAL = {
 'real-scams.tsv': {'feed_date', 'registrable_hint'},
 'brands-seed.tsv': set(),
 'legit.tsv': set(),
 'parser.tsv': {'input', 'expect_scheme', 'expect_host', 'expect_port', 'expect_href'},
 'lookalikes.tsv': set(),
 'context.tsv': set(),
}
PREFIX = {'real-scams.tsv': 'scam-', 'brands-seed.tsv': 'brand-', 'legit.tsv': 'legit-', 'parser.tsv': 'par-', 'lookalikes.tsv': 'look-', 'context.tsv': 'ctx-'}
# feed rows must not carry third parties' data (real-scams-sources.md, "Scrubbed"); the other files are synthetic or official sites
from urllib.parse import unquote
EMAIL = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}')
IPV4 = re.compile(r'(?:\d{1,3}\.){3}\d{1,3}')
PLACEHOLDERS = {'', 'x', 'x@example.invalid'}
def query_parts(url):
    """(name, value) of every part after ? or # (a part with no = is all value), and of &name=value or ;name=value pairs before it"""
    path, query = (re.split(r'[?#]', url, maxsplit=1) + [''])[:2]
    return re.findall(r'[&;]([^=&;#?/]*)=([^&;#?/]*)', path) + [tuple(p.split('=', 1)) if '=' in p else ('', p) for p in re.split(r'[&;#]', query)]
UUID = re.compile(r'[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}')
def opaque(seg):
    """a path segment that can hold a token, an id or an encoded address: an IPv4 address, a UUID, or a piece between non-base64
    characters that is 20+ hex or 24+ letters and digits mixed. Readable slugs such as smart-tv-32-inch-60hz stay.
    shortcut: a urlsafe token that - or _ cuts into pieces under 24 characters passes; lower the length if one turns up"""
    return bool(IPV4.fullmatch(seg) or UUID.search(seg)) or any(
        re.fullmatch(r'[0-9a-fA-F]{20,}', p) or (len(p) >= 24 and re.search(r'\d', p) and re.search(r'[A-Za-z]', p))
        for p in re.split(r'[^A-Za-z0-9+=]', seg))
def path_segments(url):
    return re.match(r'(?:[A-Za-z][A-Za-z0-9+.-]*://)?[^/?#]*([^?#]*)', url).group(1).split('/')
def third_party(v):
    """kinds of unscrubbed data in one cell; never the value itself. 8+ characters can hold a token, an id or an address; lang=en or page=2 cannot.
    A name gets the same care when it is long or holds a number, because a padded base64 token (abc...=) parses as a name"""
    parts = query_parts(v)
    return [k for k in ['email address'] if any(m != 'x@example.invalid' for m in EMAIL.findall(unquote(unquote(v))))] + \
           [k for k in ['query value'] if any(q not in PLACEHOLDERS and (len(q) >= 8 or IPV4.fullmatch(unquote(q))) for _, q in parts)] + \
           [k for k in ['query name'] if any(len(n) >= 25 or re.search(r'\d{3}', n) for n, _ in parts)] + \
           [k for k in ['path segment'] if any(opaque(s) for s in path_segments(v))]
assert third_party('https://a.example/p;s=x/?email=x@example.invalid&token=x&session=&cmd=login&amp;utm_source=x&page=2') == []
assert third_party('https://a.example/u/someone%2540mail.example/') == ['email address']
for leak in ['?sessionid=0123456789abcdef', '?ip=10.1.2.3', '?dGhpcyBpcyBhIHRva2Vu', '#dGhpcyBpcyBhIHRva2Vu', ';jsessionid=0123456789/', '&uid=1234567890?a=b']:
    assert third_party('https://a.example/p' + leak) == ['query value'], leak
assert third_party('https://a.example/?dGhpcyBpcyBhIGxvbmcgdG9rZW4x=') == third_party('https://a.example/?acct-19268099=x') == ['query name']
for seg in ['0123456789abcdef0123', 'token/0123456789abcdef0123456789abcdef.html', 'eur/123e4567-e89b-12d3-a456-426614174000/login',
            'dGhpcyBpcyBhIHRva2VuIDEyMw==', 'mail_id:abcdefghij0123456789abcdefgh', 'auth-id-0123456789abcdef0123', '10.1.2.3/index.html']:
    assert third_party('https://a.example/' + seg + '?a=b') == ['path segment'], seg
assert third_party('a.example/0123456789abcdef0123/') == ['path segment']
assert third_party('https://a.example/x/token/x.html') == third_party('https://a.example/smart-tv-led-32-inch-hdmi-60hz-preta/x.php') == []
bad = 0
for name in OPTIONAL:
    c, h, rows = read_tsv(name)
    probs = []
    if h[0] != 'id': probs.append('header does not start with id')
    ctext = '\n'.join(c).lower()
    for need in ('2026-11-29', r'licen|cc0|mit|terms of use', 'http'):
        if not re.search(need, ctext): probs.append('header comments lack ' + need)
    import unicodedata
    for r in rows:
        for col, v in zip(h, r):
            for ch in v:
                cat = unicodedata.category(ch)
                if cat in ('Cc', 'Cf', 'Zl', 'Zp', 'Co', 'Cs', 'Cn') or (cat == 'Zs' and ch != ' '):
                    probs.append(f'row {r[0]} raw invisible or control character U+{ord(ch):04X} in {col}'); break
    for col in h:
        if not re.search(r'#\s*' + re.escape(col) + r'\b', '\n'.join(c)): probs.append('column not documented: ' + col)
    ids = collections.Counter(r[0] for r in rows)
    for i, r in enumerate(rows):
        if len(r) != len(h): probs.append(f'row {r[0]} has {len(r)} cells, want {len(h)}'); continue
        for col, v in zip(h, r):
            if v == '' and col not in OPTIONAL[name]: probs.append(f'row {r[0]} empty {col}')
            if v != v.strip() and col != 'input': probs.append(f'row {r[0]} whitespace-padded {col}')
        if not re.fullmatch(re.escape(PREFIX[name]) + r'\d{4}', r[0]): probs.append('bad id ' + r[0])
        if name == 'real-scams.tsv':
            for col, v in zip(h, r):
                for k in third_party(v): probs.append(f'row {r[0]} {col} holds an unscrubbed {k}')
    for k, n in ids.items():
        if n > 1: probs.append('duplicate id ' + k)
    print(name, 'rows', len(rows), 'cols', len(h), 'problems', len(probs))
    for p in probs[:25]: print('   ', p)
    bad += len(probs)
print('TOTAL problems', bad)
sys.exit(1 if bad else 0)
