"""Plan-rule oracle: which of the plan's URL-derivable signals a URL trips, given brands-seed.tsv. Not an engine: it only reports signals so that
expectations can be checked. Uses Node for parsing (resolve via parse.js) and confusables.txt for skeletons. python3 -I oracle.py (self-check)"""
import sys, re, json, subprocess, unicodedata
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
CONF = {}
for line in open(D + 'confusables/confusables.txt', encoding='utf-8-sig'):
    line = line.split('#')[0].strip()
    if not line: continue
    f = [x.strip() for x in line.split(';')]
    CONF[chr(int(f[0], 16))] = ''.join(chr(int(x, 16)) for x in f[1].split())
def skeleton(s):
    s = unicodedata.normalize('NFD', s)
    return unicodedata.normalize('NFD', ''.join(CONF.get(c, c) for c in s))
def osa(a, b):
    if abs(len(a) - len(b)) > 2: return 9
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1): d[i][0] = i
    for j in range(len(b) + 1): d[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            d[i][j] = min(d[i-1][j] + 1, d[i][j-1] + 1, d[i-1][j-1] + (a[i-1] != b[j-1]))
            if i > 1 and j > 1 and a[i-1] == b[j-2] and a[i-2] == b[j-1]: d[i][j] = min(d[i][j], d[i-2][j-2] + 1)
    return d[-1][-1]
_, _, _b = read_tsv('brands-seed.tsv')
BRAND_DOMAINS = sorted({reg(r[3]) for r in _b if r[3] != 'TBD'})
TOKENS = sorted({t.strip() for r in _b for t in r[4].split(',') if ' ' not in t.strip()})
SKEL = {skeleton(d): d for d in BRAND_DOMAINS}
LABELS = {d.split('.')[0]: d for d in BRAND_DOMAINS}
# the plan's own named lists only
FREE = ['web.app', 'vercel.app', 'pages.dev', 'github.io', 'blogspot.com', 'sites.google.com', 'docs.google.com', 'forms.gle']
TUNNEL = ['ngrok.io', 'ngrok-free.app', 'ngrok-free.dev', 'ngrok.app', 'ngrok.dev', 'trycloudflare.com']
SCAM = ['login', 'verifikasi', 'klaim', 'hadiah', 'bansos', 'undian']
ABUSED_TLD = ['xyz', 'top']
SHORT = ['bit.ly', 's.id', 'tinyurl.com', 'cutt.ly', 'rb.gy', 'shorturl.at', 'is.gd', 't.ly']
def toks(s): return [t for t in re.split(r'[-.\d_/?=&%+:~]+', s.lower()) if t]
def script(c):
    try: n = unicodedata.name(c)
    except ValueError: return '?'
    return n.split()[0]
def parse_many(urls):
    js = "const u=require('url');const a=JSON.parse(require('fs').readFileSync(0,'utf8'));console.log(JSON.stringify(a.map(s=>{try{const x=new URL(s);return{ok:1,scheme:x.protocol.slice(0,-1),host:x.hostname,port:x.port,user:x.username,pass:x.password,path:x.pathname,search:x.search,uni:u.domainToUnicode(x.hostname),href:x.href}}catch(e){return{ok:0}}})))"
    return json.loads(subprocess.run(['node', '-e', js], input=json.dumps(urls), capture_output=True, text=True, check=True).stdout)
def signals(raw, p):
    """returns (hard, strong[], weak[]) ; hard in {None,'refuse','unreadable','dangerous-skeleton','home','brand','short'}"""
    strong = []; weak = []
    if not p['ok']: return 'unreadable', strong, weak
    if p['scheme'] not in ('http', 'https'): return 'refuse', strong, weak
    host = p['host']; uni = p['uni'] or host
    isip = bool(re.fullmatch(r'[\d.]+', host)) or host.startswith('[')
    if p['user'] or p['pass'] or re.match(r'^[a-z]+:[/\\]*[^/\\?#]*@', raw.strip(), re.I): strong.append('userinfo')  # raw @ inside the authority, which a backslash also ends
    if re.search(r'\.apk$', p['path'], re.I): strong.append('apk')
    if re.search('[­​-‏⁠-⁤﻿͏᠎]', raw): strong.append('invisible-raw')
    if isip:
        if re.match(r'^(10\.|127\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|169\.254\.)', host) or host in ('[::1]',): return 'home', strong, weak
        weak.append('public-ip')
    if host == 'localhost' or host.endswith('.localhost'): return 'home', strong, weak
    rg = reg(host) if not isip else ''
    urg = reg(uni) if not isip else ''
    if rg in BRAND_DOMAINS: return 'brand', strong, weak
    if host in SHORT or rg in SHORT: return 'short', strong, weak
    if not isip:
        sk = skeleton(urg or uni)
        if sk in SKEL and (urg or uni) != SKEL[sk]: return 'dangerous-skeleton', strong, weak
        for lab in uni.split('.'):
            sc = {script(c) for c in lab if c.isalpha()}
            if 'LATIN' in sc and ({'CYRILLIC', 'GREEK'} & sc): strong.append('mixed-script')
            if any(c in lab for c in 'ßς‌‍'): strong.append('sharp-s/final-sigma/zwj')
        label = (urg or uni).split('.')[0]; ending = (urg or uni)[len(label) + 1:]
        sub = uni[:-len(urg) - 1] if urg and uni != urg else ''
        for d in BRAND_DOMAINS:
            if 0 < osa(urg, d) <= 2: strong.append('edit<=2:' + d)
        if label in LABELS and urg not in BRAND_DOMAINS: strong.append('different-ending:' + LABELS[label])
        lt = toks(label)
        for t in TOKENS:
            if t in lt and label != t: strong.append('brand-plus-word:' + t)
            if t in lt and label == t and label not in LABELS: strong.append('brand-token-alone-other-ending:' + t)
            if t in toks(sub): strong.append('brand-in-subdomain:' + t)
        free = any(host == f or host.endswith('.' + f) for f in FREE)
        if free:
            pt = toks(p['path'])
            for t in TOKENS:
                if t in toks(host) or t in pt: strong.append('brand-on-free-host:' + t)
        if any(host == f or host.endswith('.' + f) for f in TUNNEL): strong.append('tunnel')
        if host.rsplit('.', 1)[-1] in ABUSED_TLD: weak.append('abused-tld')
        if uni.count("-") >= 3 or sum(c.isdigit() for c in uni) >= 4: weak.append('many-hyphens-digits?')
    if p['scheme'] == 'http': weak.append('http')
    if p['port']: weak.append('port')
    words = toks(host) + toks(p['path'] + p['search'])
    for w in SCAM:
        if w in words: weak.append('scam-word:' + w)
    return None, sorted(set(strong)), sorted(set(weak))
if __name__ == '__main__':
    tests = ['https://bca.co.id.verifikasi-akun.xyz/', 'https://klikbca-login.web.app/', 'https://www.bca.co.id/', 'http://192.168.1.1/', 'https://bca.co/', 'https://example.org/']
    for u, p in zip(tests, parse_many(tests)): print(u, signals(u, p))
    r = [signals(u, p) for u, p in zip(tests, parse_many(tests))]
    assert 'brand-in-subdomain:bca' in r[0][1] and any(x.startswith('brand-on-free-host') for x in r[1][1]) and r[2][0] == 'brand' and r[3][0] == 'home'
    assert any(x.startswith('different-ending:bca.') for x in r[4][1]) and r[5] == (None, [], [])
    print('oracle ok; tokens', len(TOKENS), 'brand domains', len(BRAND_DOMAINS))
