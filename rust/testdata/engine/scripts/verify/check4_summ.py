"""Check 4 summary: status, final URL, page title and certificate organisation per brand domain. Reads only files this verifier downloaded. python3 -I"""
import sys, re, os, html
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
P = D + 'verify_brands/'; C = D + 'verify_certs/'
_, _, rows = read_tsv('brands-seed.tsv')
for r in rows:
    d = r[3]
    if d == 'TBD': continue
    for h in (d, 'www.' + d):
        try: f = open(C + h + '.txt', encoding='utf-8', errors='replace').read().rstrip('\n').split('\t')
        except FileNotFoundError: f = [h, '', '', '']
        f += [''] * (4 - len(f))
        code, final, cert = f[1], f[2], f[3]
        title = ''
        try:
            t = open(P + h + '.html', encoding='utf-8', errors='replace').read(400000)
            m = re.search(r'<title[^>]*>(.*?)</title>', t, re.S | re.I)
            title = html.unescape(re.sub(r'\s+', ' ', m.group(1)).strip())[:70] if m else ''
            size = len(t)
        except FileNotFoundError: size = 0
        o = re.search(r'O\s*=\s*("[^"]+"|[^,/]+)', cert.split('issuer')[0])
        iss = re.search(r'issuer=.*?O\s*=\s*("[^"]+"|[^,/]+)', cert)
        print('\t'.join([r[0][-4:], r[1][:18], h, code, final[:60], str(size), title, 'certO=' + (o.group(1) if o else '-'), 'iss=' + (iss.group(1)[:22] if iss else '-')]))
