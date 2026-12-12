"""Check 7b: every "Parsed host X" and "skeleton(A)=B" statement in lookalikes.tsv notes is recomputed. python3 -I"""
import sys, re
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
import oracle
def unesc(s): return re.sub(r'\\u\{([0-9A-Fa-f]+)\}', lambda m: chr(int(m.group(1), 16)), s)
c, h, rows = read_tsv('lookalikes.tsv')
ps = oracle.parse_many([unesc(r[1]) for r in rows])
nh = ns = bad = 0
for r, p in zip(rows, ps):
    if r[3].startswith('offline unwrap'): continue
    m = re.search(r'Parsed host:? ([^\s;]+?)[.;]?(\s|$)', r[7])
    if m:
        nh += 1
        if not p['ok'] or p['host'] != m.group(1).rstrip('.'): bad += 1; print('HOST NOTE', r[0], m.group(1), p.get('host'))
    for a, b in re.findall(r'skeleton\(([^)]+)\)=(\S+)', r[7]):
        ns += 1
        if oracle.skeleton(a) != b.rstrip('.;,'): bad += 1; print('SKELETON NOTE', r[0], a, b, oracle.skeleton(a))
    if 'does not parse' in r[7] and p['ok']: bad += 1; print('NOTE SAYS NO PARSE BUT PARSES', r[0])
print('parsed-host notes', nh, 'skeleton notes', ns, 'wrong', bad)
