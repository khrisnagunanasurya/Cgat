"""Check 5: run every legit.tsv row through the plan-rule oracle; list rows that trip a hard rule or a strong signal, and weak-signal counts. python3 -I"""
import sys, collections, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
import oracle
c, h, rows = read_tsv('legit.tsv')
ps = oracle.parse_many([r[1] for r in rows])
res = {}
cnt = collections.Counter()
for r, p in zip(rows, ps):
    hard, strong, weak = oracle.signals(r[1], p)
    res[r[0]] = (hard, strong, weak)
    hostok = p['ok'] and (p['host'] == idna(r[2]).lower() or p['uni'] == r[2])
    if not hostok: print('HOST MISMATCH', r[0], r[1], r[2], p.get('host'))
    key = hard if hard not in (None, 'brand') else ('strong' if strong else ('weak>=2' if len(weak) >= 2 else ('weak1' if weak else 'clean')))
    if hard == 'brand' and r[4] != 'brand_real': key = 'brand-domain-in-other-group'
    if hard != 'brand' and r[4] == 'brand_real': key = 'brand_real-not-on-seed-domain'
    cnt[(r[4], key)] += 1
    if key not in ('clean', 'weak1', 'brand'): print(key, '|', r[0], r[4], r[1][:70], '|', strong, weak)
for k, v in sorted(cnt.items()): print(k, v)
json.dump(res, open(S + 'scripts/verify/check5_out.json', 'w'))
