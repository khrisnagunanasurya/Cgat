"""Check 5b: Majestic rank claims, Wikidata item types, DNS resolution of legit hosts (legit sites only, never feed hosts). python3 -I"""
import sys, re, csv, json, socket, collections, concurrent.futures
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
c, h, rows = read_tsv('legit.tsv')
rank = {}
for row in csv.reader(open(D + 'majestic/majestic_million.csv', encoding='utf-8')):
    if row[0].isdigit(): rank[row[2].lower()] = int(row[0])
def uhost(u):
    m = re.match(r'^[a-z]+://(?:[^/@?#]*@)?([^/:?#]+)', u, re.I)
    return idna(m.group(1).lower().rstrip('.')) if m else ''
bad = []; n = 0
for r in rows:
    m = re.search(r'Majestic Million 2026-11-29 \([^)]*\) global rank (\d+)', r[7])
    if not m: continue
    n += 1
    hst = uhost(r[1]); cands = [hst, hst[4:] if hst.startswith('www.') else hst, reg(hst)]
    m2 = re.search(r'; (\S+) Majestic Million', r[7])
    if m2: cands.append(m2.group(1))
    if not any(rank.get(x) == int(m.group(1)) for x in cands): bad.append((r[0], hst, m.group(1), [rank.get(x) for x in cands]))
print('Majestic rows', n, 'rank claim not reproduced', len(bad)); [print('  ', b) for b in bad]
info = json.load(open(S + 'scripts/verify/check5_wd_info.json'))
nop31 = [(k, v['label']) for k, v in info.items() if not v['p31']]
human = [(k, v['label']) for k, v in info.items() if 'Q5' in v['p31']]
print('Wikidata rows', len(info), 'without instance-of', len(nop31), nop31[:12], 'instance of human', human)
def res(r):
    import time
    for attempt in range(4):
        try: socket.getaddrinfo(uhost(r[1]), 443); return None
        except socket.gaierror as e:
            if e.errno != socket.EAI_AGAIN: return (r[0], r[4], uhost(r[1]), str(e)[:40])
            time.sleep(2)
    return (r[0], r[4], uhost(r[1]), 'temporary failure x4')
with concurrent.futures.ThreadPoolExecutor(4) as ex: out = [x for x in ex.map(res, rows) if x]
print('hosts that do not resolve now:', len(out)); [print('  ', x) for x in out]
