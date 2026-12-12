"""Check 4 evidence table: per seed domain, certificate organisation (own TLS handshake), Wikidata P856 item, own page title. python3 -I"""
import sys, json, re, collections
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
_, _, rows = read_tsv('brands-seed.tsv')
summ = collections.defaultdict(dict)
for l in open(S + 'scripts/verify/check4_summary.tsv', encoding='utf-8'):
    f = l.rstrip('\n').split('\t')
    summ[f[2]] = {'code': f[3], 'final': f[4], 'title': f[6], 'certO': f[7][6:], 'iss': f[8][4:]}
wd = collections.defaultdict(set)
for b in json.load(open(D + 'verify_wikidata/p856.json'))['results']['bindings']:
    h = re.sub(r'^https?://(www\.)?', '', b['site']['value']).strip('/')
    wd[h].add(b['item']['value'].rsplit('/', 1)[-1] + ' ' + b['itemLabel']['value'])
def evidence():
    out = {}
    for r in rows:
        d = r[3]
        if d == 'TBD': continue
        a, w = summ.get(d, {}), summ.get('www.' + d, {})
        cert = next((x for x in (a.get('certO'), w.get('certO')) if x and x != '-'), '')
        title = next((x for x in (a.get('title'), w.get('title')) if x and 'Access Denied' not in x and 'Cloudflare' not in x), '')
        out[d] = {'id': r[0], 'brand': r[1], 'sector': r[2], 'cert': cert, 'wd': sorted(wd.get(d, [])), 'title': title,
                  'codes': (a.get('code', ''), w.get('code', '')), 'final': (a.get('final', ''), w.get('final', ''))}
    return out
if __name__ == '__main__':
    ev = evidence()
    for d, e in ev.items():
        n = bool(e['cert']) + bool(e['wd'])
        print(n, e['id'][-4:], e['sector'][:6], d, '| cert:', e['cert'] or '-', '| wd:', '; '.join(e['wd'])[:60] or '-', '| title:', e['title'][:50] or '-', e['codes'])
