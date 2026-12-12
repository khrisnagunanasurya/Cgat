"""Check 3b: real-scams rows that sit on well-known registrable domains (Majestic top 100k) or on a seed brand domain; www-equivalent host overlaps. python3 -I"""
import sys, csv, collections, re, glob
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
rank = {}
for row in csv.reader(open(glob.glob(D + 'majestic/*.csv')[0], encoding='utf-8')):
    if row[0].isdigit() and int(row[0]) <= 100000: rank[row[2].lower()] = int(row[0])
_, _, brows = read_tsv('brands-seed.tsv')
seed = {reg(r[3]) for r in brows if r[3] != 'TBD'}
_, h, rows = read_tsv('real-scams.tsv')
onbrand = [r for r in rows if r[3] in seed]
print('scam rows on a seed brand registrable domain:', [(r[0], r[1]) for r in onbrand])
wk = [(rank[r[3]], r[0], r[1][:100], r[7]) for r in rows if r[3] in rank and public_suffix(r[2]) == public_suffix(r[3]) ]
# exclude rows where the registrable domain is itself a PSL-private user-content site (each page its own site)
print('scam rows whose registrable domain is in Majestic top 100k:', len(wk))
for x in sorted(wk)[:400]: print('  ', x)
