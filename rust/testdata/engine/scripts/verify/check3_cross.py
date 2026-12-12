"""Check 3: legit/brand hosts and registrable domains against every raw feed and real-scams.tsv. python3 -I check3_cross.py"""
import sys, re, collections, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
def feed_hosts(p):
    hosts = {}
    for l in open(D + p, encoding='utf-8', errors='replace'):
        l = l.strip()
        if not l or l.startswith('#'): continue
        if '://' in l:
            m = re.match(r'^[a-z]+://(?:[^/@?#]*@)?([^/:?#]+)', l, re.I)
            if m: hosts.setdefault(m.group(1).lower().rstrip('.'), l)
        else: hosts.setdefault(l.lower().rstrip('.'), l)
    return hosts
FEEDS = {'pdb-links': 'pdb/phishing-links-ACTIVE.txt', 'pdb-domains': 'pdb/phishing-domains-ACTIVE.txt', 'openphish': 'openphish/feed.txt',
         'phishingarmy': 'phishingarmy/phishing_army_blocklist.txt', 'certpl': 'certpl/domains.txt', 'phishunt': 'phishunt/phishunt.txt'}
fh = {}; fr = {}
for k, p in FEEDS.items():
    fh[k] = feed_hosts(p)
    d = collections.defaultdict(list)
    for hst, line in fh[k].items():
        r = reg(hst)
        if r and len(d[r]) < 3: d[r].append(line)
    fr[k] = d
_, sh, srows = read_tsv('real-scams.tsv')
fh['real-scams.tsv'] = {r[2]: r[1] for r in srows}
d = collections.defaultdict(list)
for r in srows:
    if r[3]: d[r[3]].append(r[1])
fr['real-scams.tsv'] = d
def uhost(url):
    m = re.match(r'^[a-z]+://(?:[^/@?#]*@)?(\[[^\]]+\]|[^/:?#]+)', url, re.I)
    return m.group(1).lower().rstrip('.') if m else ''
targets = []
_, lh, lrows = read_tsv('legit.tsv')
for r in lrows: targets.append(('legit.tsv', r[0], idna(uhost(r[1])), r[4]))
_, bh, brows = read_tsv('brands-seed.tsv')
for r in brows:
    if r[3] != 'TBD': targets.append(('brands-seed.tsv', r[0], r[3], r[2]))
out = []
for f, rid, host, grp in targets:
    rg = reg(host) or host
    for k in fh:
        if host in fh[k]: out.append((f, rid, host, grp, 'host', k, fh[k][host][:140]))
        elif rg in fh[k]: out.append((f, rid, host, grp, 'regdomain-listed', k, fh[k][rg][:140]))
        elif rg in fr[k]: out.append((f, rid, host, grp, 'regdomain-has-listed-subhost', k, ' | '.join(x[:100] for x in fr[k][rg][:3])))
print('targets', len(targets), 'overlaps', len(out))
byrow = collections.defaultdict(list)
for o in out: byrow[(o[0], o[1], o[2], o[3])].append(o[4:])
for k, v in sorted(byrow.items()):
    print(k)
    for x in v: print('     ', x)
json.dump(out, open(S + 'scripts/verify/check3_out.json', 'w'))
