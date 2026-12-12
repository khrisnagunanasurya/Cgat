"""Fix legit.tsv after checks 3 and 5. Idempotent. python3 -I"""
import sys, json, re
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
c, h, rows = read_tsv('legit.tsv')
res = json.load(open(S + 'scripts/verify/check5_out.json'))
REMOVE = {'legit-0890': 'registrable domain smkn1blitar.sch.id is itself listed in Phishing.Database links (hacked site)',
          'legit-0671': 'cited Wikidata item Q968291 (Xpress Air) has a dissolved date', 'legit-0777': 'cited Wikidata item Q2625105 has a dissolved date',
          'legit-0860': 'cited Wikidata item Q122976178 has a dissolved date'}
SUBHOST = {'legit-0379': 'bsk.kemenkum.go.id', 'legit-0382': 'bosscha.itb.ac.id', 'legit-0385': 'meth2.methodist2.sch.id', 'legit-0390': 'kuta.badungkab.go.id',
           'legit-0450': 'lpse.haltengkab.go.id', 'legit-0451': 'lpse.maltengkab.go.id', 'legit-0486': 'lpse.munakab.go.id'}
out = []; opened = []
for r in rows:
    if r[0] in REMOVE: continue
    hard, strong, weak = res[r[0]]
    ed = sorted({s.split(':', 1)[1] for s in strong if s.startswith('edit<=2:')})
    if ed and 'OPEN:' not in r[3]:
        r[3] += '; OPEN: one or two edits from the protected domain(s) ' + ', '.join(ed) + ', which the plan lists as a strong signal with no stated exemption for real neighbours, so safe is the wanted result but not decided by the plan'
        r[5] = 'open'; opened.append(r[0])
    if r[0] == 'legit-0707' and 'OPEN:' not in r[3]:
        r[3] += '; OPEN: the host is itself a public suffix (Public Suffix List private section), so it has no registrable domain and the plan does not say what the engine does'
        r[5] = 'open'; opened.append(r[0])
    if r[0] in SUBHOST and 'P856 names' not in r[7]:
        r[7] += '; the item\'s P856 names the host ' + SUBHOST[r[0]] + ' under this registrable domain, and the row uses the registrable domain'
    out.append(r)
c = [l.replace('#   expect     always safe', '#   expect     safe, or open for rows where the plan\'s own rule text does not decide safe (the reason follows "OPEN:" in why_tricky). For open rows assert only must_not')
     for l in c]
NOTES = ['# Verifier edits 2026-11-29 (see VERIFICATION.md): removed legit-0890 (its registrable domain is listed in the Phishing.Database feed) and legit-0671, legit-0777, legit-0860 (the cited Wikidata organisation is dissolved); set expect to open on rows within one or two edits of a protected domain and on the public-suffix host blogspot.com; corrected the source text of 7 rows whose Wikidata statement names a subdomain. Ids of removed rows are not reused.',
         '# Harness assumption for expect=safe: the row\'s registrable domain is in the well-known filter, or the "domain missing from the well-known filter" weak signal is switched off. Without it, plain_http_and_ports rows carry two weak signals (unknown domain plus http or a port) and the verdict depends on weights the plan keeps in the signed data file. Other feeds list other hosts under some of these registrable domains (hacked subsites of universities and agencies, user pages on platforms); VERIFICATION.md lists them.']
for n in NOTES:
    if n not in c: c.append(n)
write_tsv('legit.tsv', c, h, out)
print('rows', len(rows), '->', len(out), 'opened now', len(opened), 'open total', sum(1 for r in out if r[5] == 'open'))
