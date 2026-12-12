"""Check 5: re-fetch every Wikidata item cited in legit.tsv and confirm its P856 (official website) names the row's host; check near_neighbours partners. python3 -I"""
import sys, re, json, time, urllib.request, urllib.parse, collections, os, socket
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
c, h, rows = read_tsv('legit.tsv')
cited = {}
for r in rows:
    m = re.search(r'Wikidata (Q\d+)', r[7])
    if m: cited[r[0]] = m.group(1)
qids = sorted(set(cited.values()))
ents = {}
cache = D + 'verify_wd_entities/'
for i in range(0, len(qids), 50):
    fn = cache + 'batch%03d.json' % (i // 50)
    if not os.path.exists(fn):
        u = 'https://www.wikidata.org/w/api.php?' + urllib.parse.urlencode({'action': 'wbgetentities', 'ids': '|'.join(qids[i:i+50]), 'props': 'labels|claims|descriptions', 'languages': 'en|id', 'format': 'json'})
        raw = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'corpus-verifier/1.0'}), timeout=60).read()
        open(fn, 'wb').write(raw); time.sleep(1)
    ents.update(json.load(open(fn))['entities'])
def vals(e, p):
    out = []
    for cl in e.get('claims', {}).get(p, []):
        dv = cl['mainsnak'].get('datavalue', {}).get('value')
        if cl.get('rank') == 'deprecated': continue
        out.append(dv if isinstance(dv, str) else (dv or {}).get('id', ''))
    return out
def uhost(u):
    m = re.match(r'^[a-z]+://(?:[^/@?#]*@)?([^/:?#]+)', u, re.I)
    return idna(m.group(1).lower().rstrip('.')) if m else ''
info = {}; bad = []
for r in rows:
    q = cited.get(r[0])
    if not q: continue
    e = ents.get(q, {})
    if 'missing' in e or not e: bad.append((r[0], q, 'item missing')); continue
    sites = vals(e, 'P856'); hosts = {uhost(s) for s in sites}
    myh = uhost(r[1])
    label = (e.get('labels', {}).get('en') or e.get('labels', {}).get('id') or {}).get('value', '')
    desc = (e.get('descriptions', {}).get('en') or e.get('descriptions', {}).get('id') or {}).get('value', '')
    info[r[0]] = {'q': q, 'label': label, 'desc': desc, 'p31': vals(e, 'P31'), 'p17': vals(e, 'P17'), 'dissolved': vals(e, 'P576'), 'hosts': sorted(hosts)}
    strip = lambda x: x[4:] if x.startswith('www.') else x
    if myh not in hosts and strip(myh) not in {strip(x) for x in hosts}:
        if reg(myh) in {reg(x) for x in hosts}: bad.append((r[0], q, 'P856 on same registrable domain but another host', myh, sorted(hosts)))
        else: bad.append((r[0], q, 'P856 does not name this host', myh, sorted(hosts)))
    if not label: bad.append((r[0], q, 'no label'))
    if info[r[0]]['dissolved']: bad.append((r[0], q, 'item has a dissolved date', label))
print('cited rows', len(cited), 'distinct items', len(qids), 'problems', len(bad))
for b in bad: print('  ', b)
json.dump(info, open(S + 'scripts/verify/check5_wd_info.json', 'w'), ensure_ascii=False)
# near_neighbours partners
_, _, brows = read_tsv('brands-seed.tsv')
seed = {reg(r[3]) for r in brows if r[3] != 'TBD'}
regrow = collections.defaultdict(list)
for r in rows: regrow[reg(uhost(r[1]))].append(r[0])
unk = []; same = []
for r in rows:
    if r[4] != 'near_neighbours': continue
    m = re.search(r'from (\S+) \(labels', r[3]) or re.search(r'with (\S+)', r[3])
    if not m: unk.append((r[0], 'no partner parsed', r[3][:80])); continue
    partner = m.group(1)
    if partner in seed: continue
    pr = regrow.get(partner)
    if not pr: unk.append((r[0], 'partner not in legit.tsv or seed', partner)); continue
    qs = {cited.get(x) for x in pr}
    if cited.get(r[0]) in qs: same.append((r[0], partner, cited.get(r[0])))
print('near_neighbours partner unknown', len(unk)); [print('  ', x) for x in unk]
print('near_neighbours same item as partner', same)
