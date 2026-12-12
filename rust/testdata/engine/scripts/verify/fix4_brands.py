"""Fix brands-seed.tsv after check 4. Idempotent. python3 -I"""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
c, h, rows = read_tsv('brands-seed.tsv')
for r in rows:
    if r[0] == 'brand-0086': r[4] = 'kai'            # "kai access" held a space, so it could never match as one token
    if r[3] == 'TBD' and r[5] == '': r[5] = '-'
c = [l.replace('#   domain        one registrable domain (or TBD for family brands)',
               '#   domain        one registrable domain, or TBD for family brands. Four government rows give a service host under a registrable domain that has its own row (coretaxdjp.pajak.go.id, cekbansos.kemensos.go.id, dukcapil.kemendagri.go.id, sscasn.bkn.go.id)')
      .replace('#   evidence_url  page that shows', '#   evidence_url  (- for family brands) page that shows') for l in c]
NOTES = ['# Verifier edits 2026-11-29 (see VERIFICATION.md): all 88 domains were re-checked against a second source that the collector did not use: the organisation named in the site\'s own TLS certificate (read with openssl), Wikidata official-website statements (https://www.wikidata.org, CC0 1.0), Apple App Store listings (seller name and seller URL from https://itunes.apple.com/search, read only), and links or redirects from a host already confirmed. None was removed. brand-0086 lost the token "kai access" (it held a space); the two family rows got "-" in evidence_url.',
         '# Open for a human: several tokens are ordinary words or place names (mega, jet, bi, bea, blu, pos, kai, tri, xl, axis, dana, jago, lion, ninja, allo, raya, octo, bima, lampung, banten, jambi, jatim, jateng, sumut, kalbar, nagari). Under the plan\'s whole-token rule they hit 79 of the Majestic top 100,000 domains; VERIFICATION.md has the counts. Sister domains of the same brands in other countries (shopee.vn, lazada.co.th, hsbc.com) are not listed and would warn as "brand under a different ending".']
for n in NOTES:
    if n not in c: c.append(n)
write_tsv('brands-seed.tsv', c, h, rows)
print('ok', len(rows))
