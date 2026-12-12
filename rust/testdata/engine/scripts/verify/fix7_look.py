"""Fix lookalikes.tsv after check 7. Idempotent (each change is keyed by id and marked "Verifier:" in the note). python3 -I"""
import sys, re
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
import oracle
def unesc(s): return re.sub(r'\\u\{([0-9A-Fa-f]+)\}', lambda m: chr(int(m.group(1), 16)), s)
c, h, rows = read_tsv('lookalikes.tsv')
ps = oracle.parse_many([unesc(r[1]) for r in rows])
GATE = 'Verifier: expect_min raised to dangerous. The skeleton of the parsed registrable domain was recomputed from confusables.txt and equals the brand\'s, and the plan\'s release gate says "Identical-skeleton variants are dangerous" with no exception for labels that also mix scripts.'
CH = {
 'look-0055': ('dangerous', 'suspicious', None), 'look-0056': ('dangerous', 'suspicious', None), 'look-0057': ('dangerous', 'suspicious', None), 'look-0058': ('dangerous', 'suspicious', None),
 'look-0339': ('suspicious', 'safe', 'Verifier: brands-seed.tsv lists danakaget as a DANA token, so the label is a whole-token match of a brand name on a domain that is not the brand\'s. The plan has no bullet for a brand token alone on another registrable domain, so suspicious is expected and safe is the weakest acceptable.'),
 'look-0342': ('suspicious', 'suspicious', 'Verifier: tokopediacs.com is two edits (two insertions) from tokopedia.com, so the one-or-two-edits rule applies even though the whole-token rule does not.'),
 'look-0363': ('safe', 'safe', 'Verifier: bca.id is BCA\'s own domain (brands-seed.tsv brand-0003; its TLS certificate names PT. Bank Central Asia), so this is a real brand domain and must stay safe. The earlier expectation of suspicious was wrong.'),
 'look-0335': ('suspicious', 'suspicious', 'Verifier: expect_min raised. The brand-plus-word rule decides this row; the well-known filter only exempts a site from the block, not from a warning. Whether dana should stay a whole-token brand name is a question for a human (VERIFICATION.md).'),
 'look-0528': ('suspicious', 'safe', 'Verifier: expect_min lowered. The plan says home-network addresses are never a signal and also that @ userinfo warns on its own; it does not say which wins.'),
 'look-0532': ('suspicious', 'safe', 'Verifier: expect_min lowered. The plan says a protected brand\'s real domain is never flagged and also that @ userinfo warns on its own; it does not say which wins.'),
 'look-0536': ('suspicious', 'safe', 'Verifier: the plan reads the raw link text and counts @ userinfo as a strong signal, but the parsed URL has no userinfo. The plan does not decide, so suspicious is expected and safe is the weakest acceptable.'),
 'look-0557': ('suspicious', 'safe', 'Verifier: the plan names bansos as a scam word (weak, safe alone), but brands-seed.tsv also lists bansos as a Kemensos brand token, which makes this a brand-plus-word name (strong). Until a human settles the token list, suspicious is expected and safe is the weakest acceptable.'),
}
ENDING = 'Verifier: expect_min lowered to suspicious. The whole host has the brand\'s skeleton, but the homoglyph sits in the ending, so by the Public Suffix List the registrable domain is the two-label name under .id (skeleton co.id or go.id) with the brand as a subdomain. The plan judges the registrable domain and does not say whether the skeleton is compared on the whole host. Mixed script and brand-in-subdomain still make it at least suspicious.'
PSLJOIN = 'Verifier: expect_min raised. The host suffix is on the Public Suffix List (private section), so the brand-plus-word name is the registrable domain and the join rule applies whether or not the suffix is on the user-content list.'
SUBJOIN = 'Verifier: expect_min raised. The suffix is not on the Public Suffix List, so the brand sits in a subdomain of an unrelated domain, which is a strong signal whether or not the suffix is on the user-content list.'
n = 0
for r, p in zip(rows, ps):
    rid = r[0]
    if 'Verifier:' in r[7]: continue
    if rid in CH:
        e, m, note = CH[rid]
        r[5], r[6] = e, m; r[7] = r[7].rstrip() + ' ' + (note or ENDING); n += 1; continue
    if r[5] == 'dangerous' and r[6] != 'dangerous':
        urg = reg(p['uni']); assert oracle.skeleton(urg) == oracle.skeleton(r[2]) and urg != r[2], rid
        r[6] = 'dangerous'; r[7] = r[7].rstrip() + ' ' + GATE; n += 1; continue
    if r[3] == 'free host beyond the plan list' and r[6] == 'safe':
        hard, strong, weak = oracle.signals(unesc(r[1]), p)
        if any(s.startswith('brand-plus-word') for s in strong): r[6] = 'suspicious'; r[7] = r[7].rstrip() + ' ' + PSLJOIN; n += 1
        elif any(s.startswith('brand-in-subdomain') for s in strong): r[6] = 'suspicious'; r[7] = r[7].rstrip() + ' ' + SUBJOIN; n += 1
NOTE = '# Verifier edits 2026-11-29 (see VERIFICATION.md): every changed row carries "Verifier:" in its note. Skeletons of all dangerous rows were recomputed from confusables.txt 18.0.0 on the parsed registrable domain. The oracle used for the other rows reads brands-seed.tsv, so a token or domain listed there counts as a brand name.'
if NOTE not in c: c.append(NOTE)
write_tsv('lookalikes.tsv', c, h, rows)
print('changed', n)
