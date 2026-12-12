"""Fix real-scams.tsv: drop short-token blob matches, drop rows on protected brand domains, blank registrable_hint on IP hosts. Idempotent. python3 -I"""
import sys, re, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
import check2b_blob
c, h, rows = read_tsv('real-scams.tsv')
_, _, brows = read_tsv('brands-seed.tsv')
seed = {reg(r[3]) for r in brows if r[3] != 'TBD'}
blob = {r[0] for r in check2b_blob.suspects() if len(r[6]) <= 4}
out = []; removed = {'blob': [], 'brand_domain': []}; ipfix = 0
for r in rows:
    if r[0] in blob: removed['blob'].append(r[0]); continue
    if r[3] in seed: removed['brand_domain'].append((r[0], r[1])); continue
    if re.fullmatch(r'[\d.]+', r[2]) and r[3]: r[3] = ''; ipfix += 1
    out.append(r)
NOTE = '# Verifier edits 2026-11-29 (see VERIFICATION.md): removed rows whose matched token of 4 letters or fewer only occurs inside a mixed letter-and-digit string such as a hash or random id (never as a clean token, alone or with digits only before or after it); removed rows on a protected brand\'s own registrable domain (awareness.pln.co.id, e.sicepat.com), which the plan says is never flagged; emptied registrable_hint for IP hosts. Ids of removed rows are not reused.'
if not any(l.startswith('# Verifier edits') for l in c): c.append(NOTE)
write_tsv('real-scams.tsv', c, h, out)
print('removed blob', len(removed['blob']), 'brand', removed['brand_domain'], 'ipfix', ipfix, 'rows now', len(out))
json.dump(removed, open(S + 'scripts/verify/fix2_removed.json', 'w'))
