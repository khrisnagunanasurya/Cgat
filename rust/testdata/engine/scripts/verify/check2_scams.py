"""Check 2: real-scams.tsv provenance and whole-token rematch. python3 -I check2_scams.py [--fix]"""
import sys, re, collections
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
FIX = '--fix' in sys.argv
def lines(p):
    return set(l.strip() for l in open(D + p, encoding='utf-8', errors='replace'))
FEEDS = {'Phishing.Database phishing-links-ACTIVE': lines('pdb/phishing-links-ACTIVE.txt'),
         'Phishing.Database phishing-domains-ACTIVE': lines('pdb/phishing-domains-ACTIVE.txt')}
def hostset(p, urls=False):
    out = set()
    for l in open(D + p, encoding='utf-8', errors='replace'):
        l = l.strip()
        if not l or l.startswith('#'): continue
        if '://' in l:
            m = re.match(r'^[a-z]+://(?:[^/@?#]*@)?([^/:?#]+)', l, re.I)
            if m: out.add(m.group(1).lower().rstrip('.'))
        else: out.add(l.lower().rstrip('.'))
    return out
NOREDIST = {'openphish': hostset('openphish/feed.txt'), 'phishingarmy': hostset('phishingarmy/phishing_army_blocklist.txt'),
            'certpl': hostset('certpl/domains.txt'), 'phishunt': hostset('phishunt/phishunt.txt')}
BRAND = 'bca klikbca mybca bri brimo bni mandiri livin btn bsi cimb permata danamon jago seabank dana ovo gopay gojek grab shopee shopeepay tokopedia lazada bukalapak blibli tiktok linkaja jenius akulaku kredivo jne jnt sicepat anteraja posindonesia pos telkomsel indosat xl axis tri smartfren pln bpjs pajak coretax djp kemenkeu bansos kemensos prakerja pertamina kai traveloka tiket'.split()
WORDS = 'verifikasi undian hadiah klaim bansos pinjol pinjaman undangan kurir resi paket tarif saldo kuota gratis login promo slot gacor togel judi maxwin'.split()
ALL = set(BRAND + WORDS)
def toks(s): return [t for t in re.split(r'[^a-z]+', s.lower()) if t]
def osa(a, b):
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1): d[i][0] = i
    for j in range(len(b) + 1): d[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            d[i][j] = min(d[i-1][j] + 1, d[i][j-1] + 1, d[i-1][j-1] + (a[i-1] != b[j-1]))
            if i > 1 and j > 1 and a[i-1] == b[j-2] and a[i-2] == b[j-1]: d[i][j] = min(d[i][j], d[i-2][j-2] + 1)
    return d[-1][-1]
c, h, rows = read_tsv('real-scams.tsv')
H = {k: i for i, k in enumerate(h)}
bad = collections.defaultdict(list); keep = []; seen = set(); overlap = collections.Counter(); onlynr = 0
for r in rows:
    rid, inp, host, rh, feed, _, matched, cat, exp = r
    why = None
    if feed not in FEEDS or inp not in FEEDS[feed]: why = 'untraced'
    # host derivation
    if '://' in inp:
        m = re.match(r'^https?://([^/?#]*)([^#]*)', inp, re.I)
        a = m.group(1) if m else ''
        myhost = a.lower().rsplit(':', 1)[0].rstrip('.') if re.search(r':\d*$', a) else a.lower().rstrip('.')
        path = m.group(2) if m else ''
        if '@' in a: why = why or 'userinfo'
    else: myhost, path = inp.lower().rstrip('.'), ''
    if myhost != host: why = why or 'host_mismatch'
    if host in seen: why = why or 'dup_host'
    seen.add(host)
    if reg(host) != rh: bad['reg_hint_differs'].append((rid, host, rh, reg(host)))
    if exp != 'recall': why = why or 'bad_expect'
    if matched != 'sample' and not why:
        if cat == 'typo_or_homoglyph':
            lab = (rh or host).split('.')[0]
            if not (0 < osa(lab, matched) <= 2): why = 'typo_not_within_2_edits'
        else:
            hl = '.'.join(l for l in host.split('.') if not re.fullmatch(r'[0-9a-f-]{12,}', l))
            t = toks(hl) + toks(path)
            ok = matched in t or (matched == 'posindonesia' and 'pos' in t and 'indonesia' in t)
            if matched not in ALL: why = 'token_not_in_documented_list'
            elif not ok: why = 'token_not_whole'
    for k, s in NOREDIST.items():
        if host in s: overlap[k] += 1
    if why: bad[why].append((rid, inp[:90], matched))
    else: keep.append(r)
for k, v in bad.items():
    print(k, len(v)); [print('   ', x) for x in v[:8]]
print('rows', len(rows), 'kept', len(keep))
print('hosts also present in non-redistributable feeds (all still trace to Phishing.Database):', dict(overlap))
print('matched counts:', collections.Counter(r[H['matched']] for r in keep).most_common(70))
print('category counts:', collections.Counter(r[H['category']] for r in keep).most_common())
if FIX and len(keep) != len(rows):
    write_tsv('real-scams.tsv', c, h, keep); print('rewrote real-scams.tsv')
