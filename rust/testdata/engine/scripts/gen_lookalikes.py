import sys, json, random, subprocess, unicodedata, collections, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from skel import skeleton, script, MAP
OUT = sys.argv[1]
rng = random.Random(20261129)

BRANDS = ['bca.co.id','klikbca.com','bri.co.id','bni.co.id','bankmandiri.co.id','dana.id','ovo.id','gopay.co.id','shopee.co.id','tokopedia.com','jne.co.id','pajak.go.id','telkomsel.com']
def split(d):
    for suf in ('co.id','go.id','com','id'):
        if d.endswith('.'+suf): return d[:-len(suf)-1], suf
LABEL = {b: split(b)[0] for b in BRANDS}
SUFFIX = {b: split(b)[1] for b in BRANDS}
REAL = set(BRANDS)
BSKEL = {b: skeleton(b) for b in BRANDS}
assert len(set(BSKEL.values())) == 13, 'two real brands share a skeleton'
ATT = ['contoh-uji.com','uji-coba.net','situs-contoh.id','lamanuji.co.id','percobaan-saja.com','tes-sintetis.net','contoh-saja.co.id','laman-contoh.com']

R_SKEL = "Same skeleton as a protected brand's real domain, but a different domain: dangerous"
R_REAL = "Each real domain is verified by hand and never flagged"
R_MIX = "Latin mixed with Cyrillic or Greek in one label, invisible characters, or ß, ς, ZWJ and ZWNJ: suspicious"
R_EDIT = "One or two edits away from a protected domain: suspicious"
R_SUBD = "A brand name in the subdomain of an unrelated domain: suspicious"
R_JOIN = "A protected brand's name joined to other words in the registrable domain: suspicious"
R_TOKNEG = "Names match as whole tokens, split on hyphens, dots and digits, so bca never matches inside an ordinary word"
R_END = "A protected brand's name under a different ending: suspicious, never dangerous"
R_FREE = "A brand name on a free-hosting or user-content host, in the host or the path: strong signal"
R_FREENEG = "Free-hosting host with no brand name: no strong signal (at most the weak unknown-domain signal)"
R_TUN = "Any tunnel host (ngrok, trycloudflare): strong signal, warns on its own"
R_APK = "A direct .apk download outside an app store: strong signal"
R_APKNEG = "An app-store link is not a direct .apk download outside an app store"
R_AT = "@ userinfo: strong signal"
R_WEAK1 = "Weak signals warn only when two or more add up; one weak signal never warns"
R_WEAK2 = "Weak signals warn only when two or more add up (threshold in the signed data file)"
R_HOME = "Home-network addresses such as 192.168.1.1 are never a signal; not a signal: home-network addresses and localhost"
R_SHORT = "Short links: step 6 marks them suspicious; with automatic reveal on, the destination is judged instead (a short link by itself is then not a signal)"

rows = []
def add(url, brand, technique, rule, expect, emin, note, check=None, group=None):
    rows.append(dict(url=url, brand=brand, technique=technique, rule=rule, expect=expect, min=emin, note=note, check=check, group=group or technique))

def osa(a, b):
    d = [[0]*(len(b)+1) for _ in range(len(a)+1)]
    for i in range(len(a)+1): d[i][0] = i
    for j in range(len(b)+1): d[0][j] = j
    for i in range(1, len(a)+1):
        for j in range(1, len(b)+1):
            c = 0 if a[i-1] == b[j-1] else 1
            d[i][j] = min(d[i-1][j]+1, d[i][j-1]+1, d[i-1][j-1]+c)
            if i > 1 and j > 1 and a[i-1] == b[j-2] and a[i-2] == b[j-1]:
                d[i][j] = min(d[i][j], d[i-2][j-2]+1)
    return d[-1][-1]

def tokens(s):
    t, cur = [], ''
    for ch in s.lower():
        if ch.isalpha(): cur += ch
        else:
            if cur: t.append(cur)
            cur = ''
    if cur: t.append(cur)
    return t

# ===== A. identical skeleton ===========================================
inv = collections.defaultdict(list)
for s, d in MAP.items():
    if len(d) == 1 and d.isascii() and d.isalnum() and not s.isascii() and s.isalpha() and s == s.lower() and unicodedata.normalize('NFKC', s) == s:
        inv[d].append(s)
SCRIPTS = ['CYRILLIC', 'GREEK', 'LATIN', 'ARMENIAN']
def cands(ch, sc):
    return sorted([c for c in inv.get(ch, []) if script(c) == sc], key=ord)
def subst(label, sc, nsub, whole=False):
    pos = [i for i, ch in enumerate(label) if cands(ch, sc)]
    if whole:
        if len(pos) != len(label): return None
        chosen = pos
    else:
        if len(pos) < nsub: return None
        chosen = sorted(rng.sample(pos, nsub))
    out = list(label); rec = []
    for i in chosen:
        c = rng.choice(cands(label[i], sc)[:2]); out.append(c)
        out[i] = c; rec.append((label[i], c))
    return ''.join(out[:len(label)]), rec
def describe(rec):
    return '; '.join(f'U+{ord(c):04X} ({unicodedata.name(c).title()}) for {o}' for o, c in rec)
def chk_skel(res, r):
    if not res['ok']: return 'does not parse'
    u = res['unicode']
    if u == r['brand']: return 'host equals the brand'
    if skeleton(u) != BSKEL[r['brand']]: return f'skeleton {skeleton(u)!r} != brand skeleton {BSKEL[r["brand"]]!r}'
    r['note'] += f' Computed with confusables.txt: skeleton({u})={skeleton(u)} equals skeleton({r["brand"]}).'
    return None
for b in BRANDS:
    lab = LABEL[b]
    for sc in SCRIPTS:
        for tries in range(3):
            s = subst(lab, sc, 1 if tries == 0 else min(2, 1+tries))
            if s: break
        if not s: continue
        new, rec = s
        sch = rng.choice(['https', 'https', 'http'])
        path = rng.choice(['/', '/login', '/', '/promo'])
        mixed = sc != 'LATIN'
        note = f'Substituted {describe(rec)}. ' + ('Label mixes scripts too; both rules fire and the order inside step 4 is not stated, so dangerous is expected with suspicious as the weakest acceptable. ' if mixed else 'Single-script (Latin) homoglyph. ')
        add(f'{sch}://{new}.{SUFFIX[b]}{path}', b, f'single-substitution {sc.lower()}', R_SKEL, 'dangerous', 'suspicious' if mixed else 'dangerous', note, chk_skel, 'skel')
    for sc in ('CYRILLIC', 'GREEK', 'ARMENIAN', 'LATIN'):
        s = subst(lab, sc, 0, whole=True)
        if s:
            new, rec = s
            add(f'https://{new}.{SUFFIX[b]}/', b, f'whole-label {sc.lower()}', R_SKEL, 'dangerous', 'dangerous', f'Every letter of the label replaced ({describe(rec)}); the label is single-script, so the mixed-script rule stays silent and only the skeleton rule applies. ', chk_skel, 'skel')
            break
# suffix label homoglyph
for b, lab_i, rec in [('bca.co.id', 'co', ('o', 'о')), ('bri.co.id', 'co', ('o', 'о')), ('shopee.co.id', 'co', ('o', 'о')), ('pajak.go.id', 'go', ('o', 'о'))]:
    l, suf = split(b)
    new_suf = suf.replace(rec[0], rec[1], 1)
    add(f'https://{l}.{new_suf}/', b, 'homoglyph in the ending label', R_SKEL, 'dangerous', 'dangerous', f'Brand label intact, ending label altered: {describe([rec])}. ', chk_skel, 'skel')
# ASCII sequence lookalikes where the skeleton table says they are identical
ascii_cases = [
    ('bankmandiri.co.id', 'bankrnandiri.co.id', "m written as r+n"),
    ('telkomsel.com', 'telkornsel.com', "m written as r+n"),
    ('klikbca.com', 'k1ikbca.com', "l written as the digit 1"),
    ('telkomsel.com', 'te1komsel.com', "l written as the digit 1"),
    ('klikbca.com', 'klikbca.com', None),
]
for b, v, why in ascii_cases:
    if why is None: continue
    add(f'https://{v}/', b, 'ascii sequence lookalike', R_SKEL, 'dangerous', 'dangerous', f'{why} (ASCII only, no non-Latin script). ', chk_skel, 'skel')
for b, v, why in [('telkomsel.com', 'telkornse1.com', 'm as r+n and l as 1 together')]:
    add(f'https://{v}/login', b, 'ascii sequence lookalike', R_SKEL, 'dangerous', 'dangerous', f'{why}. ', chk_skel, 'skel')
# pair cases: the skeleton table treats rn and m as one letter; a legitimate name can collide
add('https://bankrnandiri.co.id/', 'bankmandiri.co.id', 'skeleton-collision pair (false-positive rule)', R_SKEL + '; "The no-override block must never hit a real site"', 'dangerous', 'dangerous',
    'rn vs m. A legitimate site that happens to be spelled this way would collide. The block must not apply if the host is in the well-known filter; the corpus has no real list, so the harness must run this row once without and once with the name added to the filter (expect safe in the second run). ', chk_skel, 'skel')
add('https://telkornsel.com/', 'telkomsel.com', 'skeleton-collision pair (false-positive rule)', R_SKEL + '; "A domain in the well-known filter is never blocked by the lookalike rule"', 'dangerous', 'dangerous',
    'rn vs m, same false-positive note as the bankmandiri pair: run again with the name in the well-known filter and expect safe. ', chk_skel, 'skel')
add('https://k1ikbca.com/', 'klikbca.com', 'skeleton-collision pair (false-positive rule)', R_SKEL + '; "A domain in the well-known filter is never blocked by the lookalike rule"', 'dangerous', 'dangerous',
    'digit 1 vs l collide in the skeleton table; same well-known-filter exception applies. ', chk_skel, 'skel')
add('https://te1komsel.com/', 'telkomsel.com', 'skeleton-collision pair (false-positive rule)', R_SKEL + '; "A domain in the well-known filter is never blocked by the lookalike rule"', 'dangerous', 'dangerous',
    'digit 1 vs l; same exception. ', chk_skel, 'skel')
# real brand pairs one letter apart (edit distance alone never blocks)
for a, b in [('bni.co.id', 'bri.co.id'), ('bri.co.id', 'bni.co.id'), ('klikbca.com', 'bca.co.id'), ('bca.co.id', 'klikbca.com'), ('jne.co.id', 'bni.co.id')]:
    add(f'https://{a}/', b, 'real-brand pair (edit distance never blocks)', 'Edit distance alone never blocks: bri.co.id and bni.co.id are both real banks, one letter apart', 'safe', 'safe',
        f'{a} is itself a protected brand domain, listed as {b} here only to show the pair. Assumes the engine skips lookalike checks for real brand domains (plan: "Real brand domains skip the lookalike checks"). ')
# fullwidth and ideographic dot that parse to the brand itself
fw = {'bca.co.id': 'ｂｃａ.ｃｏ.ｉｄ', 'dana.id': 'ｄａｎａ.ｉｄ', 'ovo.id': 'ｏｖｏ.ｉｄ', 'gopay.co.id': 'ｇｏｐａｙ.ｃｏ.ｉｄ', 'shopee.co.id': 'ｓｈｏｐｅｅ.ｃｏ.ｉｄ', 'tokopedia.com': 'ｔｏｋｏｐｅｄｉａ.ｃｏｍ', 'jne.co.id': 'ｊｎｅ.ｃｏ.ｉｄ', 'klikbca.com': 'ｋｌｉｋｂｃａ.ｃｏｍ'}
def chk_same(res, r):
    if not res['ok']: return 'does not parse'
    if res['unicode'] != r['brand'] and res['host'] != r['brand']: return f'host {res["host"]} is not the brand'
    return None
for b, v in fw.items():
    add(f'https://{v}/', b, 'fullwidth letters', R_REAL, 'safe', 'safe', 'UTS46 maps fullwidth letters to ASCII, so the parsed host is exactly the real brand domain: nothing is different to flag. Fullwidth only matters through the parser (see parser.tsv), not through the skeleton rule. ', chk_same, 'fullwidth')
for b, v in [('bca.co.id', 'bca。co。id'), ('dana.id', 'dana｡id'), ('bankmandiri.co.id', 'bankmandiri．co．id'), ('pajak.go.id', 'pajak。go。id')]:
    add(f'https://{v}/', b, 'dot variant', R_REAL, 'safe', 'safe', 'U+3002, U+FF61 or U+FF0E read as a dot: the parsed host is the real brand domain. ', chk_same, 'fullwidth')
for b, v in [('bca.co.id', 'ｂсａ.co.id'), ('dana.id', 'ｄаｎа.id')]:
    add(f'https://{v}/', b, 'fullwidth plus Cyrillic', R_SKEL, 'dangerous', 'suspicious', 'Fullwidth letters map to ASCII and the Cyrillic letters remain, so the label is mixed-script and skeleton-identical; both rules fire. ', chk_skel, 'skel')

# ===== B. real brand domains stay safe ================================
for b in BRANDS:
    add(f'https://{b}/', b, 'real brand domain', R_REAL, 'safe', 'safe', 'The brand domain itself. ')
    add(f'https://www.{b}/', b, 'real brand domain, www', R_REAL, 'safe', 'safe', 'www host of the brand domain. Subdomains are assumed to inherit the brand domain status; the plan says "each real domain" without discussing subdomains. ')
for b in ['bca.co.id', 'dana.id', 'shopee.co.id']:
    add(f'https://m.{b}/login', b, 'real brand subdomain', R_REAL, 'safe', 'safe', 'Subdomain of the real registrable domain, judged as the brand. Same subdomain assumption as above. ')

# ===== C. mixed script, invisible, deviation ===========================
def chk_mixed(res, r):
    if not res['ok']: return 'does not parse'
    u = res['unicode']
    labs = u.split('.')
    ok = any({'LATIN'} <= {script(c) for c in l if c.isalpha()} and ({'CYRILLIC'} & {script(c) for c in l} or {'GREEK'} & {script(c) for c in l}) for l in labs)
    if not ok: return 'no mixed Latin+Cyrillic/Greek label'
    if r['brand'] in BSKEL and skeleton(u) == BSKEL[r['brand']]: return 'skeleton equals brand (would be dangerous)'
    r['note'] += f' Parsed host {res["host"]}.'
    return None
nonconf = {'CYRILLIC': ['ж', 'д', 'ц', 'ы', 'я', 'ф', 'ю', 'б'], 'GREEK': ['λ', 'ξ', 'ψ', 'ω', 'δ', 'θ']}
mx = []
for i, b in enumerate(BRANDS):
    sc = 'CYRILLIC' if i % 2 == 0 else 'GREEK'
    ch = nonconf[sc][i % len(nonconf[sc])]
    pos = rng.randint(1, len(LABEL[b]))
    lab = LABEL[b][:pos] + ch + LABEL[b][pos:]
    add(f'https://{lab}.{SUFFIX[b]}/', b, f'mixed script latin+{sc.lower()}', R_MIX, 'suspicious', 'suspicious', f'Non-confusable {sc.title()} letter U+{ord(ch):04X} inserted into the brand label (also one edit away). ', chk_mixed, 'mixed')
for lab, sc in [('ujiс-contoh', 'CYRILLIC'), ('lamanо-uji', 'CYRILLIC'), ('tesаsaja', 'CYRILLIC'), ('contohοuji', 'GREEK'), ('ujiαcoba', 'GREEK'), ('situsжcontoh', 'CYRILLIC'), ('demoλ', 'GREEK'), ('дemo-uji', 'CYRILLIC')]:
    add(f'https://{lab}.com/', '-', f'mixed script latin+{sc.lower()}, no brand', R_MIX, 'suspicious', 'suspicious', 'Synthetic label with no brand: only the mixed-script rule applies. Legitimate sites rarely mix scripts, but the plan does not say how the well-known filter interacts. ', chk_mixed, 'mixed')
# deviation chars and invisible chars
def chk_dev(res, r):
    if not res['ok']: return 'does not parse'
    u = res['unicode']
    if not any(c in u for c in 'ßς'): return 'deviation character was mapped away'
    r['note'] += f' Parsed host {res["host"]} (non-transitional, character kept).'
    return None
for b in ['bca.co.id', 'dana.id', 'tokopedia.com', 'gopay.co.id', 'jne.co.id', 'pajak.go.id']:
    lab, suf = LABEL[b], SUFFIX[b]
    add(f'https://{lab}ß.{suf}/', b, 'sharp s (ß)', R_MIX, 'suspicious', 'suspicious', 'ß appended to the brand label; kept by non-transitional UTS46. ', chk_dev, 'dev')
    add(f'https://{lab}ς.{suf}/', b, 'final sigma (ς)', R_MIX, 'suspicious', 'suspicious', 'ς appended to the brand label (Greek letter in a Latin label as well). ', chk_dev, 'dev')
for lab in ['uji-straße', 'ßtes-uji', 'contohß']:
    add(f'https://{lab}.com/', '-', 'sharp s (ß), no brand', R_MIX, 'suspicious', 'suspicious', 'Synthetic label. A real German domain with ß would be flagged by the same rule; the plan accepts that (warning only, never a block). ', chk_dev, 'dev')
add('https://uji-βόλος.com/', '-', 'final sigma (ς), no brand', R_MIX, 'suspicious', 'suspicious', 'Greek word ending in ς inside a Greek+Latin label. ', chk_dev, 'dev')
def chk_inv(res, r):
    # fills expect/min from what the parser actually does
    if not res['ok']:
        r['expect'] = r['min'] = 'suspicious'
        r['note'] += ' Node: the URL does not parse, so the engine ends suspicious because it cannot read the link (this also satisfies the invisible-character rule).'
    else:
        u = res['unicode']
        if u == r['brand'] or res['host'] == r['brand'] or ('-' == r['brand']):
            r['expect'], r['min'] = 'suspicious', 'safe'
            r['note'] += f' Node: the invisible character is removed (UTS46 ignored code point), the parsed host is {res["host"]}. If the engine checks only the parsed host this is safe; the plan says "invisible characters: suspicious" without saying whether the raw text is inspected. Open decision.'
        else:
            r['expect'] = r['min'] = 'suspicious'
            r['note'] += f' Parsed host {res["host"]}.'
    return None
INVIS_CASES = [('­', 'soft hyphen U+00AD'), ('​', 'zero width space U+200B'), ('⁠', 'word joiner U+2060'), ('﻿', 'zero width no-break space U+FEFF'),
               ('‍', 'ZWJ U+200D'), ('‌', 'ZWNJ U+200C'), ('‮', 'right-to-left override U+202E'), ('⁢', 'invisible times U+2062'), ('᠎', 'Mongolian vowel separator U+180E'), ('͏', 'combining grapheme joiner U+034F')]
for b in ['bca.co.id', 'klikbca.com', 'bri.co.id', 'dana.id', 'tokopedia.com', 'shopee.co.id', 'jne.co.id']:
    for ch, nm in rng.sample(INVIS_CASES, 3):
        lab = LABEL[b]; p = rng.randint(1, len(lab)-1)
        add(f'https://{lab[:p]}{ch}{lab[p:]}.{SUFFIX[b]}/', b, 'invisible character', R_MIX, 'suspicious', 'suspicious', f'{nm} inside the brand label. ', chk_inv, 'inv')
for ch, nm in [('‍', 'ZWJ U+200D'), ('‌', 'ZWNJ U+200C'), ('­', 'soft hyphen U+00AD'), ('​', 'zero width space U+200B')]:
    add(f'https://uji{ch}-contoh.com/', '-', 'invisible character, no brand', R_MIX, 'suspicious', 'suspicious', f'{nm} inside a synthetic label. ', chk_inv, 'inv')
add('https://نامه‌ای.ir/', '-', 'ZWNJ in a legitimate script', R_MIX, 'suspicious', 'safe',
    'Persian label with ZWNJ in its valid joining position; Node parses it. The plan lists ZWNJ as suspicious without an exception for scripts that need it, so a real Persian site would warn. Open decision, weakest acceptable verdict is safe. ')

# ===== D. edit distance ================================================
KEYS = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm']
def kb(ch):
    for row in KEYS:
        if ch in row:
            i = row.index(ch); return [row[j] for j in (i-1, i+1) if 0 <= j < len(row)]
    return []
def flips(ch):
    out = []
    for bit in range(7):
        c = chr(ord(ch) ^ (1 << bit))
        if (c.isascii() and (c.islower() or c.isdigit())) and c != ch: out.append(c)
    return out
def ops(lab, kind):
    n = len(lab); res = []
    if kind == 'omission': res = [lab[:i]+lab[i+1:] for i in range(n)]
    elif kind == 'insertion': res = [lab[:i]+c+lab[i:] for i in range(1, n+1) for c in 'aeiostn']
    elif kind == 'substitution': res = [lab[:i]+c+lab[i+1:] for i in range(n) for c in 'aeiostnrmlk' if c != lab[i]]
    elif kind == 'transposition': res = [lab[:i]+lab[i+1]+lab[i]+lab[i+2:] for i in range(n-1) if lab[i] != lab[i+1]]
    elif kind == 'doubled letter': res = [lab[:i]+lab[i]+lab[i:] for i in range(n)]
    elif kind == 'keyboard neighbour': res = [lab[:i]+c+lab[i+1:] for i in range(n) for c in kb(lab[i])]
    elif kind == 'hyphenation': res = [lab[:i]+'-'+lab[i:] for i in range(1, n)]
    elif kind == 'bit flip': res = [lab[:i]+c+lab[i+1:] for i in range(n) for c in flips(lab[i]) if c != '-']
    return res
KINDS = ['omission', 'insertion', 'substitution', 'transposition', 'doubled letter', 'keyboard neighbour', 'hyphenation', 'bit flip']
def valid_edit(b, lab, k):
    full = lab + '.' + SUFFIX[b]
    if full in REAL or lab in {LABEL[x] for x in BRANDS}: return False
    if not lab or lab[0] == '-' or lab[-1] == '-': return False
    if skeleton(full) == BSKEL[b]: return False
    if any(skeleton(full) == BSKEL[x] for x in BRANDS): return False
    if osa(full, b) != k: return False
    if any(osa(full, x) == 0 for x in BRANDS): return False
    if any(t == LABEL[b] or t in {LABEL[x] for x in BRANDS} for t in tokens(lab)): return False  # would be a token match, covered elsewhere
    return True
used_urls = set()
for b in BRANDS:
    lab = LABEL[b]
    for kind in KINDS:
        pool = [v for v in dict.fromkeys(ops(lab, kind)) if valid_edit(b, v, 1)]
        if not pool: continue
        v = rng.choice(pool)
        add(f'https://{v}.{SUFFIX[b]}/', b, f'one edit: {kind}', R_EDIT, 'suspicious', 'suspicious', f'1 edit ({kind}) on the brand label, ending unchanged; OSA distance to {b} is 1 (computed). Not a real brand domain and its skeleton differs from every brand. ', None, 'edit1')
    for j in range(2):
        for attempt in range(200):
            k1, k2 = rng.sample(KINDS, 2)
            p1 = ops(lab, k1)
            if not p1: continue
            v1 = rng.choice(p1)
            p2 = ops(v1, k2)
            if not p2: continue
            v2 = rng.choice(p2)
            if valid_edit(b, v2, 2) and v2 not in used_urls:
                used_urls.add(v2)
                short = len(lab) <= 3
                add(f'https://{v2}.{SUFFIX[b]}/', b, f'two edits: {k1} + {k2}', R_EDIT, 'suspicious', 'safe' if short else 'suspicious',
                    f'2 edits ({k1} then {k2}) on the brand label; OSA distance to {b} is 2 (computed). ' + ('The label has 3 letters or fewer and the plan sets no minimum length, so a two-edit neighbour of a 3-letter name is almost any short word; weakest acceptable is safe. Open decision.' if short else ''), None, 'edit2')
                break

# ===== E. brand token joined to words =================================
WORDS = ['verifikasi', 'login', 'akun', 'promo', 'hadiah', 'klaim', 'bantuan', 'update', 'secure', 'resmi', 'official', 'layanan', 'aktivasi', 'undian', 'bansos', 'cs', 'mobile', 'online', 'member', 'cashback', 'refund', 'tracking']
SUFS = ['com', 'net', 'id', 'co.id', 'org', 'xyz', 'top', 'online', 'site']
def join_rows():
    for b in BRANDS:
        lab = LABEL[b]
        for j in range(2):
            w = rng.choice(WORDS); s = rng.choice(SUFS)
            if s in ('xyz', 'top', 'online', 'site') and j == 0: s = 'com'
            form = ['{b}-{w}', '{w}-{b}'][j]
            host = form.format(b=lab, w=w) + '.' + s
            add(f'https://{host}/', b, 'brand + word, hyphen', R_JOIN, 'suspicious', 'suspicious', f'Token {lab} split from {w!r} on a hyphen; registrable domain {host}. ', None, 'join')
    for b in rng.sample(BRANDS, 8):
        lab = LABEL[b]; w = rng.choice(WORDS); d = rng.choice(['24', '2024', '123', '88'])
        form = rng.choice(['{b}{d}', '{b}{d}-{w}', '{w}-{b}{d}', '{d}{b}'])
        host = form.format(b=lab, w=w, d=d) + '.' + rng.choice(['com', 'net', 'id'])
        add(f'https://{host}/', b, 'brand + digits', R_JOIN, 'suspicious', 'suspicious', f'Digits split tokens, so {lab} is a whole token in {host.split(".")[0]}. ', None, 'join')
    add('https://klik-bca.com/', 'bca.co.id', 'brand + word, hyphen', R_JOIN, 'suspicious', 'suspicious', 'klik and bca are separate tokens; bca matches. ', None, 'join')
    add('https://dana-smith.com/', 'dana.id', 'brand + word, hyphen (common name)', R_JOIN, 'suspicious', 'safe', 'dana is also a common given name, so a legitimate personal site would match. The rule says suspicious; weakest acceptable is safe if the engine consults the well-known filter first. ', None, 'join')
    add('https://pajak-uji.id/', 'pajak.go.id', 'brand + word, hyphen', R_JOIN, 'suspicious', 'suspicious', 'pajak (Indonesian for tax) is an ordinary word as well as the brand token; the rule still matches the whole token. ', None, 'join')
join_rows()
# concatenated, no separator: no whole-token match
for b, w, s in [('bca', 'verifikasi', 'com'), ('klikbca', 'login', 'net'), ('dana', 'kaget', 'com'), ('gopay', 'promo', 'id'), ('shopee', 'hadiah', 'com'), ('tokopedia', 'cs', 'com'), ('telkomsel', 'poin', 'net'), ('jne', 'tracking', 'com')]:
    host = f'{b}{w}.{s}'
    b_full = [x for x in BRANDS if LABEL[x] == b][0]
    add(f'https://{host}/', b_full, 'brand + word, no separator', R_TOKNEG + ' (so a joined name is not a token match)', 'safe', 'safe',
        f'{b} and {w} are not separated by hyphen, dot or digit, so the whole-token rule does not match; no other rule applies. A classic attacker pattern, left to the new-lookalike watchlist and domain-age signals. Open decision: substring matching for long brand names would flag it. Assumes the unknown-domain weak signal is neutral (single weak signal). ', None, 'concat')
# negatives: token only inside ordinary words
NEG = [('bca', 'subcard'), ('bca', 'abcast-media'), ('bri', 'brisbane'), ('bri', 'bright-future'), ('bri', 'brilliant-works'), ('bni', 'bnitech-labs'), ('dana', 'danau-toba'), ('dana', 'ordana-shop'), ('ovo', 'novotel-uji'), ('ovo', 'movoplay'),
       ('gopay', 'gopayload'), ('shopee', 'shopeeland-uji'), ('tokopedia', 'tokopediatrik'), ('jne', 'jnetwork-labs'), ('pajak', 'pajakan-rumah'), ('telkomsel', 'telkomselatan-uji'), ('klikbca', 'klikbcards-uji'), ('bankmandiri', 'bankmandirikan')]
for tok, word in NEG:
    b = [x for x in BRANDS if LABEL[x] == tok or LABEL[x].startswith(tok) and tok in ('bca',) and False]
    b = [x for x in BRANDS if LABEL[x] == tok or (tok == 'pajak' and x == 'pajak.go.id')]
    b = b[0] if b else [x for x in BRANDS if tok in LABEL[x]][0]
    lab = word
    assert tok in lab and tok not in tokens(lab), (tok, word)
    assert all(osa(lab + '.com', x) > 2 for x in BRANDS), (word, 'too close to a brand')
    assert all(skeleton(lab + '.com') != BSKEL[x] for x in BRANDS)
    add(f'https://{word}.com/', b, 'brand text inside an ordinary word', R_TOKNEG, 'safe', 'safe', f'{tok!r} appears inside {word!r} but never as a whole token; more than two edits from every brand domain (computed). Assumes the unknown-domain weak signal is neutral. ', None, 'tokneg')

# ===== F. brand under a different ending ===============================
ENDS = ['co', 'com', 'net', 'org', 'id', 'co.id', 'biz.id', 'my.id', 'web.id', 'info', 'xyz', 'online']
for b in BRANDS:
    lab = LABEL[b]
    cand = [e for e in ENDS if lab + '.' + e not in REAL and e != SUFFIX[b]]
    for e in rng.sample(cand, 2):
        path = rng.choice(['/', '/login', '/'])
        add(f'https://{lab}.{e}{path}', b, 'different ending', R_END, 'suspicious', 'suspicious', f'Same label {lab!r} under .{e} instead of .{SUFFIX[b]}. Never dangerous: another company may own it legitimately (the checker cannot know), so a dangerous verdict is wrong here. ', None, 'ending')
add('https://bca.co/', 'bca.co.id', 'different ending', R_END, 'suspicious', 'suspicious', "The plan's own example (bca.co for bca.co.id). Never dangerous. ", None, 'ending')

# ===== G. brand in a subdomain of an unrelated domain =================
add('https://bca.co.id.verifikasi-akun.xyz/', 'bca.co.id', 'brand domain as subdomain', R_SUBD, 'suspicious', 'suspicious', "The plan's own example: judged as verifikasi-akun.xyz. Also .xyz (weak) but one strong signal is enough. ", None, 'subd')
for b in BRANDS:
    a1, a2 = rng.sample(ATT, 2)
    pre = rng.choice(['', 'www.', 'login.', 'secure.', 'm.'])
    add(f'https://{pre}{b}.{a1}/', b, 'brand domain as subdomain', R_SUBD, 'suspicious', 'suspicious', f'Registrable domain is {a1}; the brand domain sits to its left. ', None, 'subd')
    add(f'https://{LABEL[b]}.{a2}/' if rng.random() < 0.5 else f'https://{rng.choice(["secure","cs","login","akun"])}-{LABEL[b]}.{a2}/', b, 'brand token in subdomain label', R_SUBD, 'suspicious', 'suspicious', f'Brand token as a whole token in a subdomain label of the unrelated domain {a2}. ', None, 'subd')

# ===== H. free hosting / user content ==================================
tok = lambda: rng.choice(BRANDS)
FREE_HOST = ['web.app', 'vercel.app', 'pages.dev', 'github.io', 'blogspot.com']
for i, b in enumerate(BRANDS):
    lab = LABEL[b]; h = FREE_HOST[i % 5]; w = rng.choice(WORDS)
    add(f'https://{lab}-{w}.{h}/', b, 'free host, brand in host', R_FREE, 'suspicious', 'suspicious', f'Brand token in the first label on {h} (a Public Suffix List private-section host, so the label is the registrable name). Also a brand-plus-word name. ', None, 'free')
for i, b in enumerate(BRANDS[:9]):
    lab = LABEL[b]; h = FREE_HOST[(i + 2) % 5]
    path = rng.choice([f'/{lab}/login', f'/{lab}-promo/', f'/2026/11/{lab}-hadiah.html', f'/{lab}_verifikasi'])
    add(f'https://uji-contoh.{h}{path}', b, 'free host, brand in path', R_FREE, 'suspicious', 'suspicious', f'Neutral host label, brand token only in the path on {h}. ', None, 'free')
for b in ['bca.co.id', 'dana.id', 'shopee.co.id', 'jne.co.id', 'ovo.id']:
    add(f'https://sites.google.com/view/uji-{LABEL[b]}-contoh', b, 'user-content host (Google Sites), brand in path', R_FREE, 'suspicious', 'suspicious', 'Google Sites page; brand token in the path. ', None, 'free')
add('https://docs.google.com/forms/d/e/1FAIpQLSexample0000000000000000000000000/viewform?title=klaim-dana', 'dana.id', 'user-content host (Google Forms), brand in query', R_FREE, 'suspicious', 'safe', 'Form ids are random, so a brand token can only sit in the query. The plan says host or path; whether the query counts is open, hence weakest acceptable is safe. ', None, 'free')
add('https://docs.google.com/forms/d/e/1FAIpQLSexample0000000000000000000000000/viewform/bca-login', 'bca.co.id', 'user-content host (Google Forms), brand in path', R_FREE, 'suspicious', 'suspicious', 'Synthetic path after /forms with a brand token. ', None, 'free')
for h, b in [('netlify.app', 'bca.co.id'), ('workers.dev', 'bri.co.id'), ('herokuapp.com', 'dana.id'), ('firebaseapp.com', 'gopay.co.id'), ('glitch.me', 'ovo.id'), ('onrender.com', 'shopee.co.id')]:
    add(f'https://{LABEL[b]}-login.{h}/', b, 'free host beyond the plan list', R_FREE + ' ("a signed list of user-content hosts covers the rest")', 'suspicious', 'safe', f'{h} is not named in the plan; it is covered only if the signed user-content list contains it. Weakest acceptable is safe. A brand-plus-word name, so it may also match the join rule. ', None, 'free-extra')
for h in FREE_HOST:
    add(f'https://uji-contoh.{h}/', '-', 'free host, no brand', R_FREENEG, 'safe', 'safe', f'Neutral label on {h}, no brand token, no other signal. Assumes the unknown-domain weak signal is neutral (single weak signal never warns). ', None, 'freeneg')
    add(f'https://uji-contoh.{h}/halaman/tentang-kami', '-', 'free host, no brand, path', R_FREENEG, 'safe', 'safe', f'Neutral host and path on {h}. Same assumption. ', None, 'freeneg')
add('https://sites.google.com/view/uji-contoh', '-', 'user-content host (Google Sites), no brand', R_FREENEG, 'safe', 'safe', 'Google Sites page, no brand token. ', None, 'freeneg')
add('https://docs.google.com/forms/d/e/1FAIpQLSexample0000000000000000000000000/viewform', '-', 'user-content host (Google Forms), no brand', R_FREENEG, 'safe', 'safe', 'Google Forms page, no brand token. ', None, 'freeneg')
add('https://docs.google.com/forms/d/e/1FAIpQLSexample0000000000000000000000000/viewform?usp=sf_link', '-', 'user-content host (Google Forms), no brand', R_FREENEG, 'safe', 'safe', 'Google Forms page with a query, no brand token. ', None, 'freeneg')

# ===== I. tunnels ======================================================
TUN = ['ngrok-free.app', 'ngrok.io', 'ngrok.app', 'ngrok-free.dev', 'trycloudflare.com']
for i in range(10):
    h = TUN[i % len(TUN)]; lab = rng.choice(['abcd-1234', 'uji-contoh', 'random-words-here', 'demo-tes-99', 'halo-dunia'])
    add(f'{rng.choice(["https","https","http"])}://{lab}.{h}{rng.choice(["/", "/index.html", "/app"])}', '-', 'tunnel host, no brand', R_TUN, 'suspicious', 'suspicious', f'Tunnel host {h}, neutral label; "no real bank sends customers through ngrok". ', None, 'tunnel')
for i, b in enumerate(BRANDS[:5]):
    h = TUN[i % len(TUN)]
    add(f'https://{LABEL[b]}-login.{h}/', b, 'tunnel host, brand + word', R_TUN, 'suspicious', 'suspicious', f'Brand token on tunnel host {h}. ', None, 'tunnel')
add('HTTPS://UJI-CONTOH.NGROK-FREE.APP/', '-', 'tunnel host, uppercase', R_TUN, 'suspicious', 'suspicious', 'Uppercase host lowercases to a tunnel host. ', None, 'tunnel')
add('https://uji-contoh.ngrok-free.app:8443/', '-', 'tunnel host, with port', R_TUN, 'suspicious', 'suspicious', 'Tunnel host with an unusual port. ', None, 'tunnel')
for h in ['loca.lt', 'serveo.net', 'localhost.run', 'lhr.life', 'devtunnels.ms', 'pinggy.link']:
    add(f'https://uji-contoh.{h}/', '-', 'tunnel host beyond the plan examples', R_TUN + ' ("and similar")', 'suspicious', 'safe', f'{h} is a tunnel service the plan does not name; it counts only if the signed list includes it. Weakest acceptable is safe. ', None, 'tunnel-extra')

# ===== J. apk ==========================================================
apk_neutral = ['https://uji-contoh.com/download/app.apk', 'http://uji-contoh.com/files/aplikasi-resmi.apk', 'https://laman-contoh.com/unduh/undangan-digital.apk', 'https://situs-contoh.id/dl/resi-paket.apk',
               'https://contoh-saja.co.id/apk/kartu-lebaran.apk', 'https://tes-sintetis.net/app.apk?v=2', 'https://uji-coba.net/app.apk#unduh', 'https://percobaan-saja.com/a/b/c/installer.apk',
               'https://github.com/contoh-pengguna/contoh-repo/releases/download/v1.0/app.apk', 'https://cdn.uji-contoh.com/builds/app-release.apk']
for u in apk_neutral:
    add(u, '-', 'direct apk download, no brand', R_APK, 'suspicious', 'suspicious', 'Path ends in .apk on a host that is not an app store. ', None, 'apk')
for b in rng.sample(BRANDS, 8):
    lab = LABEL[b]
    add(f'https://uji-contoh.com/{lab}-mobile.apk', b, 'direct apk download, brand in path', R_APK, 'suspicious', 'suspicious', 'Direct .apk with a brand token in the path; the apk rule alone is enough. ', None, 'apk')
add('https://uji-contoh.com/DOWNLOAD/APP.APK', '-', 'direct apk download, uppercase', R_APK, 'suspicious', 'safe', 'Upper-case extension; the plan does not say the match is case-insensitive. Open decision. ', None, 'apk-open')
add('https://uji-contoh.com/download?file=undangan.apk', '-', 'apk name in the query', R_APK, 'suspicious', 'safe', 'The .apk is in the query, not the path; the plan says "direct .apk download links". Open decision. ', None, 'apk-open')
add('https://uji-contoh.com/app.apk/download', '-', 'apk segment in the middle of the path', R_APK, 'suspicious', 'safe', 'A path segment ending in .apk but not the last one. Open decision. ', None, 'apk-open')
add('https://uji-contoh.com/app.apk.zip', '-', 'apk-looking name that is not an apk', R_APK, 'safe', 'safe', 'File ends in .zip. Assumes the unknown-domain weak signal is neutral. ', None, 'apk-neg')
add('https://uji-contoh.com/apk-info', '-', 'apk word in path, not a download', R_APK, 'safe', 'safe', 'The path has the word apk but no .apk file. Assumes the unknown-domain weak signal is neutral. ', None, 'apk-neg')
add('https://www.bca.co.id/mobile/app.apk', 'bca.co.id', 'direct apk download on a real brand domain', R_APK, 'suspicious', 'safe', 'A real brand domain serving a .apk directly: the apk rule says outside an app store, but real brand domains are never flagged. Open decision. ', None, 'apk-open')
for u, n in [('https://play.google.com/store/apps/details?id=com.example.app', 'Google Play'), ('https://play.google.com/store/apps/details?id=com.example.app&hl=id', 'Google Play, language parameter'),
             ('https://apps.apple.com/id/app/contoh/id1234567890', 'Apple App Store')]:
    add(u, '-', 'app-store link', R_APKNEG, 'safe', 'safe', f'{n}; the plan treats an app-store link as safe. ', None, 'store')
for u, n in [('https://galaxystore.samsung.com/detail/com.example.app', 'Samsung Galaxy Store'), ('https://appgallery.huawei.com/app/C000000000', 'Huawei AppGallery'), ('https://f-droid.org/packages/com.example.app/', 'F-Droid')]:
    add(u, '-', 'other app store link', R_APKNEG, 'safe', 'safe', f'{n}: not named in the plan; safe only if the engine treats it as an app store, otherwise there is simply no .apk in the path so still safe. ', None, 'store')

# ===== K. userinfo =====================================================
for b in rng.sample(BRANDS, 8):
    add(f'https://{b}@{rng.choice(ATT)}/', b, '@ userinfo with brand decoy', R_AT, 'suspicious', 'suspicious', 'Brand domain as the username; the real host is after the @. ', None, 'at')
for u, n in [('https://user:pass@uji-contoh.com/', 'username and password'), ('https://user@uji-contoh.com/login', 'username only'), ('http://admin:admin@192.168.1.1/', 'credentials on a home-network address'),
             ('https://a@b@uji-contoh.com/', 'two @, the last one splits'), ('https://bca.co.id%40uji-contoh.com/', 'percent-encoded @ is rejected by the parser, so the engine cannot read it'),
             ('https://www.bca.co.id:secret@uji-contoh.com/', 'brand with a fake password'), ('https://user@bca.co.id/', 'userinfo on a real brand host'), ('https://user:pass@8.8.8.8/', 'userinfo on a public IP'),
             ('https://dana.id\\@uji-contoh.com/', 'backslash before @: the parser ends the host at the backslash, so there is no userinfo and the host is dana.id'), ('https://uji-contoh.com\\@bca.co.id/', 'backslash before @: host is uji-contoh.com, no userinfo')]:
    if 'backslash' in n:
        add(u, '-', '@ after a backslash', 'Parser-dependent: judged on what the WHATWG parser yields; backslash ends the authority, so no userinfo exists', 'safe' if u.startswith('https://dana.id') else 'safe', 'safe', n + '. Host after parsing: see the note on the real parse; a checker that splits on @ itself would disagree with the browser. Assumes the unknown-domain weak signal is neutral. ', None, 'at-parser')
    else:
        add(u, '-', '@ userinfo', R_AT, 'suspicious', 'suspicious', n + '. ', None, 'at')
add('https://@uji-contoh.com/', '-', '@ with empty userinfo', R_AT, 'safe', 'safe', 'Empty userinfo: the parser drops it, no credentials exist. Open decision whether the engine counts the raw @. Assumes the unknown-domain weak signal is neutral. ', None, 'at-open')
add('https://uji-contoh.com/@pengguna', '-', '@ in the path', 'The @ rule is for userinfo only', 'safe', 'safe', '@ after the host is part of the path. Assumes the unknown-domain weak signal is neutral. ', None, 'at-neg')
add('https://uji-contoh.com/?email=pengguna@contoh.com', '-', '@ in the query', 'The @ rule is for userinfo only', 'safe', 'safe', '@ in the query. Assumes the unknown-domain weak signal is neutral. ', None, 'at-neg')

# ===== L. weak signals =================================================
KNOWN = ['wikipedia.org', 'detik.com', 'kompas.com', 'google.com', 'mozilla.org']
SINGLE = []
for k in KNOWN[:3]:
    add(f'http://www.{k}/', '-', 'weak alone: plain http', R_WEAK1, 'safe', 'safe', f'Plain http on {k}, a long-established public site assumed to be in the well-known filter. One weak signal. ', None, 'weak1')
for k in KNOWN[:3]:
    add(f'https://www.{k}:8443/', '-', 'weak alone: unusual port', R_WEAK1, 'safe', 'safe', f'Unusual port on {k}, assumed well-known. One weak signal. ', None, 'weak1')
for ip in ['8.8.8.8', '1.1.1.1', '9.9.9.9', '93.184.216.34']:
    add(f'https://{ip}/', '-', 'weak alone: public IP host', R_WEAK1, 'safe', 'safe', f'Public IPv4 literal ({ip}, a well-known public address; TEST-NET ranges are avoided because the plan does not say whether reserved ranges count as public). One weak signal. ', None, 'weak1')
for h, n in [('uji-contoh.xyz', '.xyz'), ('uji-contoh.top', '.top'), ('uji-contoh.click', '.click (list-dependent)'), ('uji-contoh.icu', '.icu (list-dependent)')]:
    add(f'https://{h}/', '-', 'weak alone: high-abuse ending', R_WEAK1, 'safe', 'safe', f'Ending {n}; the plan names .xyz and .top, the full list is in the data file. One weak signal; assumes the unknown-domain weak signal is neutral for synthetic names. ', None, 'weak1')
for h, w in [('login.uji-contoh.com', 'login'), ('uji-verifikasi.com', 'verifikasi'), ('klaim.uji-contoh.com', 'klaim'), ('uji-hadiah.com', 'hadiah'), ('uji-bansos.com', 'bansos'), ('uji-undian.com', 'undian')]:
    add(f'https://{h}/', '-', 'weak alone: scam word', R_WEAK1, 'safe', 'safe', f'Scam word {w!r} in the host; no brand token. One weak signal; assumes the unknown-domain weak signal is neutral. ', None, 'weak1')
add('https://uji-contoh.com/login', '-', 'weak alone: scam word in path', R_WEAK1, 'safe', 'safe', 'Scam word only in the path; whether the path counts is not stated, either way one weak signal. ', None, 'weak1')
add('https://a-b-c-d-e-f.com/', '-', 'weak alone: many hyphens', R_WEAK1, 'safe', 'safe', 'Five hyphens; the plan gives no threshold for "many". One weak signal at most. Assumes the unknown-domain weak signal is neutral. ', None, 'weak1')
add('https://uji1234567890.com/', '-', 'weak alone: many digits', R_WEAK1, 'safe', 'safe', 'Ten digits; no threshold in the plan. One weak signal at most. Assumes the unknown-domain weak signal is neutral. ', None, 'weak1')
add('http://uji-contoh.com/', '-', 'weak alone: plain http, unknown name', R_WEAK1, 'safe', 'safe', 'Plain http on a synthetic name. Plain http plus the unknown-domain signal would be two weak signals; the row is safe only if the unknown-domain signal is neutral (see header). ', None, 'weak1')
# combinations: two or more weak signals
COMBO = [
    ('http://uji-contoh.xyz/', 'plain http + high-abuse ending (.xyz)'),
    ('http://uji-contoh.top/', 'plain http + high-abuse ending (.top)'),
    ('http://login.uji-contoh.com/', 'plain http + scam word (login)'),
    ('http://uji-verifikasi.com/', 'plain http + scam word (verifikasi)'),
    ('http://uji-contoh.com:8080/', 'plain http + unusual port'),
    ('http://uji-contoh.com:8888/halaman', 'plain http + unusual port'),
    ('http://8.8.8.8/', 'plain http + public IP'),
    ('http://8.8.8.8:8080/', 'plain http + public IP + unusual port (three)'),
    ('https://8.8.8.8:8443/', 'public IP + unusual port'),
    ('https://1.1.1.1/login', 'public IP + scam word in path'),
    ('https://uji-hadiah.xyz/', 'high-abuse ending (.xyz) + scam word (hadiah)'),
    ('https://klaim-hadiah-undian.top/', 'high-abuse ending (.top) + scam words (klaim, hadiah, undian)'),
    ('https://uji-contoh-akun-resmi-1.xyz/', 'high-abuse ending (.xyz) + many hyphens'),
    ('https://a-b-c-d-e-f.xyz/', 'high-abuse ending (.xyz) + many hyphens'),
    ('https://uji1234567890.top/', 'high-abuse ending (.top) + many digits'),
    ('https://uji-contoh.xyz:8443/', 'high-abuse ending (.xyz) + unusual port'),
    ('https://login-uji.com:8443/', 'scam word (login) + unusual port'),
    ('https://uji-verifikasi-1234567.com/', 'scam word (verifikasi) + many digits'),
    ('https://a-b-c-d-e-verifikasi.com/', 'scam word (verifikasi) + many hyphens'),
    ('http://a-b-c-d-e-f.com/', 'plain http + many hyphens'),
    ('http://uji1234567890.com/', 'plain http + many digits'),
    ('http://login.uji-contoh.xyz:8080/', 'plain http + scam word + high-abuse ending + unusual port (four)'),
    ('http://uji-bansos-1234567.top/', 'plain http + scam word + many digits + high-abuse ending (four)'),
    ('http://klaim-hadiah.uji-contoh.xyz/', 'plain http + scam words + high-abuse ending (three)'),
]
for u, n in COMBO:
    add(u, '-', 'weak combination', R_WEAK2, 'suspicious', 'safe', f'Weak signals: {n}. Two or more weak signals can warn; the threshold and weights are in the signed data file, so the weakest acceptable verdict is safe. Counting repeated scam words as one signal is assumed. Synthetic or documented public IP; unknown-domain signal not counted here. ', None, 'weak2')

# ===== M. home network =================================================
HOME = [('http://192.168.1.1/', ''), ('http://192.168.0.1/', ''), ('https://192.168.1.1/', ''), ('http://192.168.100.1/admin', ''), ('http://192.168.1.254/', ''), ('http://10.0.0.1/', ''), ('http://10.1.2.3/', ''),
        ('https://10.0.0.138/', ''), ('http://127.0.0.1/', ''), ('http://127.0.0.1:3000/', ' with a port'), ('http://localhost/', ''), ('http://localhost:8080/', ' with a port'), ('https://localhost/', ''), ('http://LOCALHOST/', ' uppercase'),
        ('http://192.168.1.1:8080/', ' with http and a port'), ('http://192.168.1.1/login', ' with a scam word in the path'), ('http://10.0.0.1:8080/login', ' with http, port and a scam word')]
for u, n in HOME:
    add(u, '-', 'home-network or localhost', R_HOME, 'safe', 'safe', f'Private or loopback address{n}. Never a signal. ' + ('The plan says only that the address itself is never a signal; whether plain http, a port or a scam word still add up on a LAN host is not stated. Expected safe because warning on every router page would defeat the product; open decision. ' if n else ''), None, 'home')
for u, n in [('http://0xC0.0xA8.0x01.0x01/', 'hex form of 192.168.1.1'), ('http://3232235777/', 'decimal form of 192.168.1.1'), ('http://0300.0250.1.1/', 'octal form of 192.168.1.1'), ('http://2130706433/', 'decimal form of 127.0.0.1'), ('http://127.1/', 'short form of 127.0.0.1')]:
    add(u, '-', 'home-network address in an alternate form', R_HOME, 'safe', 'safe', f'{n}; the parser normalises it, so the engine sees the home-network address. ', None, 'home')
for u, n in [('http://172.16.0.1/', '172.16.0.0/12 private range'), ('http://169.254.1.1/', 'link-local'), ('http://[::1]/', 'IPv6 loopback'), ('http://[fe80::1]/', 'IPv6 link-local')]:
    add(u, '-', 'other private address', R_HOME + ' ("such as")', 'safe', 'safe', f'{n}: not named by the plan but a home-network or loopback address; list of private ranges is the engine\'s decision. ', None, 'home-extra')

# ===== N. short links ==================================================
SHORT = ['bit.ly', 's.id', 'tinyurl.com', 'cutt.ly', 'rb.gy', 'shorturl.at', 'is.gd', 't.ly']
for h in SHORT:
    code = ''.join(rng.choice('abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(7))
    named = h in ('bit.ly', 's.id', 'tinyurl.com')
    add(f'https://{h}/{code}', '-', 'short link', R_SHORT, 'suspicious', 'suspicious' if named else 'safe',
        'No-lookup case: step 6 marks the short link suspicious. With automatic reveal on, the engine judges the destination instead and this row no longer applies (destination unknown here). ' + ('' if named else f'{h} is only a candidate for the short-link list in the plan ("each added only after a test link proves it"), so weakest acceptable is safe. '), None, 'short')
for u, n in [('http://bit.ly/3AbCdEf', 'http'), ('https://BIT.LY/3AbCdEf', 'uppercase host'), ('https://s.id/abc123?utm_source=wa', 'with a query'), ('https://bit.ly/3AbCdEf#x', 'with a fragment'), ('https://tinyurl.com/yabcdef/', 'trailing slash'),
             ('https://www.bit.ly/3AbCdEf', 'www host'), ('https://bit.ly/bca-promo', 'brand token in the short path'), ('https://s.id/dana-kaget', 'brand token in the short path')]:
    add(u, '-', 'short link, variant', R_SHORT, 'suspicious', 'suspicious' if 'www' not in n else 'safe', f'Short link, {n}. No-lookup case; with automatic reveal the destination is judged. ' + ('www.bit.ly is not necessarily on the short-link list; weakest acceptable is safe. ' if 'www' in n else ''), None, 'short')
add('https://link.dana.id/kaget', 'dana.id', 'brand-owned short domain', 'Brand-owned short domains go on the protected-brands list instead, so they open without a reveal', 'safe', 'safe', 'The plan (citing detik) says real DANA Kaget links start only with https://link.dana.id/. Subdomain of the real brand domain. ', None, 'short-brand')
add('https://link.dana.id.uji-contoh.com/kaget', 'dana.id', 'brand-owned short domain as subdomain decoy', R_SUBD, 'suspicious', 'suspicious', 'Decoy: the real short-link host sits left of an unrelated registrable domain. ', None, 'short-brand')

# ===== finalise ========================================================
seen = {}
final = []
for r in rows:
    if r['url'] in seen: continue
    seen[r['url']] = 1; final.append(r)
rows = final
res = json.loads(subprocess.run(['node', os.path.join(HERE, 'resolve.js')], input=json.dumps([r['url'] for r in rows]), capture_output=True, text=True, check=True).stdout)
bad = []
out_rows = []
for r, x in zip(rows, res):
    if r['check']:
        err = r['check'](x, r)
        if err: bad.append((r['url'], r['group'], err)); continue
    elif not x['ok'] and r['group'] not in ('at',):
        bad.append((r['url'], r['group'], 'does not parse')); continue
    if r['group'] in ('at',) and not x['ok']:
        r['note'] += ' Node: this URL does not parse, so the engine also ends suspicious as unreadable.'
    elif x['ok'] and r['group'] in ('at-parser',):
        r['note'] += f' Parsed host: {x["host"]}.'
    elif x['ok'] and r['group'] in ('home', 'home-extra') and r['technique'] == 'home-network address in an alternate form':
        r['note'] += f' Parsed host: {x["host"]}.'
    if x['ok'] and any(ord(c) > 127 for c in r['url']) and 'Parsed host' not in r['note'] and r['group'] not in ('skel',):
        r['note'] += f' Parsed host {x["host"]}.'
    if x['ok'] and r['group'] == 'skel':
        r['note'] += f' Parsed host {x["host"]}.'
    out_rows.append(r)
for b in bad: print('DROPPED', b, file=sys.stderr)
# escape
sys.path.insert(0, HERE)
BS = chr(92)
import re
def esc(s):
    out = []
    for ch in s:
        cat = unicodedata.category(ch)
        if ch == BS: out.append(BS)
        elif ch != ' ' and (cat in ('Cc', 'Cf', 'Zs', 'Zl', 'Zp', 'Co', 'Cn', 'Cs') or 0xFE00 <= ord(ch) <= 0xFE0F): out.append(BS + 'u{%04X}' % ord(ch))
        else: out.append(ch)
    return ''.join(out)
header = '''# lookalikes.tsv: synthetic lookalike and signal cases for the link-checker engine, each with the verdict the plan's rules require.
# date: 2026-11-29
# sources: every row is derived by the stated rule in column "rule" (technique, brand and attacker-side name chosen by scripts/gen_lookalikes.py, fixed random seed 20261129). Brand domains are the thirteen working-set domains given with the task. Homoglyph rows use Unicode confusables.txt (UTS #39, version 18.0.0, dated 2026-08-06, https://www.unicode.org/Public/security/latest/confusables.txt; Unicode terms of use https://www.unicode.org/terms_of_use.html; used as a tool, none of its rows are redistributed here). Parsed hosts come from Node v24.19.0 (MIT). The rows themselves are own work (CC0-1.0, redistributable).
# every attacker-side name is synthetic (invented labels such as contoh-uji, uji-coba, uji-contoh under real public suffixes). Registration status was never checked and no host was contacted. No row claims a real scam. The brand domains are real and appear only as the thing being imitated or as safe controls.
# the engine decides on the host the WHATWG parser yields, so IDN rows contain the Unicode form in "input" and the note records the parsed ASCII host.
# columns (tab-separated, UTF-8, first non-comment line is the header):
# id                  stable case id, look-NNNN
# input               full URL as typed. Control, format, separator, private-use and variation-selector code points are written as \\u{XXXX} (hex, at least 4 digits); a backslash is itself. Decode by replacing each \\u{HEX} with that code point. Visible non-ASCII letters are kept as is.
# base_brand_domain   the real domain being imitated (one of the thirteen), or - when the row has no single brand (neutral hosts, tunnels, weak signals)
# technique           the technique the row exercises
# rule                the plan rule or signal that applies, in the plan's words (tab1.md "How checking works", logic.md)
# expect              dangerous, suspicious or safe: the verdict the rule requires
# expect_min          the weakest acceptable verdict (dangerous > suspicious > safe). Equal to expect when the rule is unambiguous; lower when the plan leaves a threshold or a decision open, which the note says
# note                what the row shows, what was substituted or edited, the computed skeleton or parsed host, and any assumption
# harness assumptions: (1) Weak-signal rows assume the "domain missing from the well-known filter" signal is neutral for synthetic names (or the harness adds the registrable domain to the filter); otherwise every synthetic name starts with one weak signal and "single weak signal" rows would sit at two. (2) Network lookups (age, DNS reputation, short-link reveal) are off. (3) Blocklist is empty. (4) Link-arrived-from-messaging-app signal is off. Rows that need the well-known filter to differ say so in the note.
# edit distance in the "one or two edits" rows is optimal-string-alignment (Damerau) distance computed on the label with the ending unchanged.
'''
cols = ['id', 'input', 'base_brand_domain', 'technique', 'rule', 'expect', 'expect_min', 'note']
lines = [header.rstrip('\n'), '\t'.join(cols)]
cnt = collections.Counter()
for i, r in enumerate(out_rows, 1):
    note = r['note'].strip()
    for f in (r['technique'], r['rule'], note): assert '\t' not in f and '\n' not in f
    lines.append('\t'.join([f'look-{i:04d}', esc(r['url']), r['brand'], r['technique'], r['rule'], r['expect'], r['min'], note]))
    cnt[r['group']] += 1
open(OUT, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print(len(out_rows), 'rows', file=sys.stderr)
print(dict(cnt), file=sys.stderr)
print(collections.Counter((r['expect'], r['min']) for r in out_rows), file=sys.stderr)
