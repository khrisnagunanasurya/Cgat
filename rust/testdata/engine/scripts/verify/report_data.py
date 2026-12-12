"""Builds the tables VERIFICATION.md embeds: brand evidence, feed overlaps, coverage counts. python3 -I report_data.py > report_data.md"""
import sys, json, re, collections
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
import check4_evidence
ev = check4_evidence.evidence()
APP = {'seabank.co.id': 'PT.Bank Seabank Indonesia', 'jenius.com': 'PT. Bank SMBC Indonesia Tbk', 'linkaja.id': 'PT. FINTEK KARYA NUSANTARA', 'akulaku.com': 'AKULAKU SILVRR INDONESIA, PT',
       'shopee.co.id': 'SHOPEE INTERNATIONAL INDONESIA, PT', 'axis.co.id': 'PT XL Axiata Tbk', 'pln.co.id': 'PLN (PERSERO), PT (layanan.pln.co.id)', 'mypertamina.id': 'PT.Pertamina(Persero)',
       'dana.id': 'ESPAY DEBIT INDONESIA KOE, PT', 'jago.com': 'PT. Bank Artos Indonesia Tbk', 'ovo.id': 'Visionet Internasional, Pt', 'gopay.co.id': 'PT. GOTO GOJEK TOKOPEDIA TBK',
       'gojek.com': 'PT. GOTO GOJEK TOKOPEDIA TBK', 'blubybcadigital.id': 'PT. Bank Digital BCA', 'allobank.com': 'PT Allo Bank Indonesia Tbk', 'bri.co.id': 'PT. Bank Rakyat Indonesia (Persero) Tbk.',
       'btn.co.id': 'BANK TABUNGAN NEGARA', 'bca.co.id': 'PT Bank Central Asia Tbk.', 'hsbc.co.id': 'HSBC Global Services UK Limited', 'tokopedia.com': 'TOKOPEDIA PT', 'telkomsel.com': 'Telekomunikasi Selular, PT'}
OTHER = {'shopeepay.co.id': 'App Store page of ShopeePay (seller PT. AIRPAY INTERNATIONAL INDONESIA) links https://shopeepay.co.id/privacy',
         'kredivo.id': 'www.kredivo.com (certificate organisation PT Kredivo Finance Indonesia) redirects to https://www.kredivo.id/',
         'tokopedia.link': 'linked from https://www.tokopedia.com/ (certificate organisation PT. Tokopedia)',
         'jet.co.id': 'Wikidata Q95690344 (J&T Express) P856 https://www.jet.co.id',
         'ninjaxpress.co': 'linked from https://www.ninjavan.co/ (Wikidata Q107272402 Ninja Van; App Store seller Ninja Logistics Pte Ltd)',
         'cekbansos.kemensos.go.id': 'host under kemensos.go.id, which is confirmed'}
print('| id | domain | certificate organisation | Wikidata item | App Store seller | other |'); print('|---|---|---|---|---|---|')
none = []
for d, e in ev.items():
    cells = [e['cert'] or '', '; '.join(e['wd'])[:60], APP.get(d, ''), OTHER.get(d, '')]
    if not any(cells): none.append(d)
    print('| ' + ' | '.join([e['id'], d] + [c.replace('|', '/') for c in cells]) + ' |')
print('\nUNCONFIRMED:', none)
out = json.load(open(S + 'scripts/verify/check3_out.json'))
doms = collections.defaultdict(set)
for f, rid, host, grp, kind, feed, sample in out:
    if f == 'legit.tsv' and feed != 'real-scams.tsv': doms[reg(host) or host].add(rid)
print('\nOVERLAP legit rows', len({r for v in doms.values() for r in v}), 'registrable domains', len(doms))
print(', '.join(f'{d} ({len(v)})' for d, v in sorted(doms.items())))
info = json.load(open(S + 'scripts/verify/check5_wd_info.json'))
_, _, lg = read_tsv('legit.tsv'); grp = {r[0]: r[4] for r in lg}
print('\nidn_legit rows whose item is a person:', sum(1 for k, v in info.items() if 'Q5' in v['p31'] and grp.get(k) == 'idn_legit'), 'all groups:', sum(1 for k, v in info.items() if 'Q5' in v['p31'] and k in grp))
_, _, lk = read_tsv('lookalikes.tsv')
print('lookalikes verifier-touched rows', sum(1 for r in lk if 'Verifier:' in r[7]), 'expect', collections.Counter(r[5] for r in lk), 'min<expect', sum(1 for r in lk if r[5] != r[6]))
_, _, cx = read_tsv('context.tsv'); print('context expect', collections.Counter(r[4] for r in cx), 'min<expect', sum(1 for r in cx if r[4] != r[5]))
_, _, pr = read_tsv('parser.tsv'); print('parser', collections.Counter((r[2], r[7]) for r in pr))
_, _, sc = read_tsv('real-scams.tsv'); print('scams category', collections.Counter(r[7] for r in sc).most_common())
print('legit expect', collections.Counter(r[5] for r in lg))
