"""Check 4b: how often does each seed token hit a Majestic top-100k domain under the plan's whole-token rule (split on hyphens, dots, digits)? Estimates false-warning risk per token. python3 -I"""
import sys, csv, re, collections
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
_, _, b = read_tsv('brands-seed.tsv')
seed = {reg(r[3]) for r in b if r[3] != 'TBD'}
tokens = sorted({t.strip() for r in b for t in r[4].split(',')})
labels = {d.split('.')[0] for d in seed}
hits = collections.defaultdict(list); n = 0
for row in csv.reader(open(D + 'majestic/majestic_million.csv', encoding='utf-8')):
    if not row[0].isdigit() or int(row[0]) > 100000: continue
    d = row[2].lower(); r = reg(d) or d
    if r in seed: continue
    n += 1
    lab = r.split('.')[0]; tk = [t for t in re.split(r'[-.\d]+', lab) if t]
    for t in tokens:
        if t in tk and lab != t: hits[t].append(d)          # brand-plus-word
        elif lab == t: hits[t].append(d + ' (token alone, other ending)')
print('Majestic top-100k domains outside the seed:', n, '| domains hit by any token:', len({d for v in hits.values() for d in v}))
for t, v in sorted(hits.items(), key=lambda kv: -len(kv[1])): print(f'{t:14} {len(v):4}  e.g. ' + ', '.join(v[:5]))
print('tokens with no hit:', len([t for t in tokens if t not in hits]))
