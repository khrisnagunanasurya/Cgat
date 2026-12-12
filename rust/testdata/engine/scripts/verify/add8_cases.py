"""Check 8 additions: (A) rows appended to lookalikes.tsv for plan examples and offline unwrap; (B) context.tsv, cases that need a fixture
(blocklist entry, domain age, watchlist, DNS answer, well-known filter, link source, short-link reveal, memory). Every row is derived from a quoted
plan rule; hosts are parsed with Node and checked with the plan-rule oracle; nothing is fetched. Idempotent. python3 -I add8_cases.py"""
import sys, re, urllib.parse
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
import oracle
def decide(url):
    p = oracle.parse_many([url])[0]
    hard, strong, weak = oracle.signals(url, p)
    if hard in ('unreadable', 'short'): return 'suspicious', p
    if hard == 'dangerous-skeleton': return 'dangerous', p
    if hard in ('home', 'brand'): return 'safe', p
    if hard == 'refuse': return 'refused', p
    return ('suspicious' if strong else 'weak2' if len(weak) >= 2 else 'safe'), p
enc = lambda u: urllib.parse.quote(u, safe='')
c, h, rows = read_tsv('lookalikes.tsv')
have = {r[1] for r in rows}
byid = {r[0]: r for r in rows}
DANGER = byid['look-0003'][1]                      # http://bᴄa.co.id/ , identical skeleton, checked in check 7
assert byid['look-0003'][5] == 'dangerous' and decide(DANGER)[0] == 'dangerous'
RN = next(r for r in rows if r[3] == 'ascii sequence lookalike' and 'rn' in r[1])
assert decide(RN[1])[0] == 'dangerous'
UNWRAP = 'Unwrap offline (always on): the destination is already inside the link, as in google.com/url?q=… or l.facebook.com/l.php?u=…; Cgat stops at the first address that isn\'t on a known short-link host and checks it on the phone'
A = [  # (input, base, technique, rule, expect, expect_min, note, destination-or-None)
 ('https://bca-verifikasi.com/', 'bca.co.id', 'brand + word, hyphen', 'A protected brand\'s name joined to other words in the registrable domain (bca-verifikasi.com, klikbca-login.web.app): suspicious', 'suspicious', 'suspicious', 'The plan\'s own example, added by the verifier.', None),
 ('https://klikbca-login.web.app/', 'klikbca.com', 'free host, brand in host', 'A protected brand\'s name joined to other words in the registrable domain (bca-verifikasi.com, klikbca-login.web.app): suspicious', 'suspicious', 'suspicious', 'The plan\'s own example, added by the verifier. web.app is on the Public Suffix List, so the whole host is the registrable domain.', None),
 ('https://www.google.com/url?q=' + enc('https://www.bca.co.id/'), 'bca.co.id', 'offline unwrap, real brand destination', UNWRAP, 'safe', 'safe', 'Destination https://www.bca.co.id/ is the real brand domain.', 'https://www.bca.co.id/'),
 ('https://www.google.com/url?q=' + enc('https://bca-verifikasi.com/'), 'bca.co.id', 'offline unwrap, lookalike destination', UNWRAP, 'suspicious', 'suspicious', 'Destination https://bca-verifikasi.com/ is a brand-plus-word name.', 'https://bca-verifikasi.com/'),
 ('https://www.google.com/url?q=https://klikbca-login.web.app/', 'klikbca.com', 'offline unwrap, lookalike destination', UNWRAP, 'suspicious', 'suspicious', 'Destination written without percent-encoding: https://klikbca-login.web.app/.', 'https://klikbca-login.web.app/'),
 ('https://l.facebook.com/l.php?u=' + enc('https://www.tokopedia.com/'), 'tokopedia.com', 'offline unwrap, real brand destination', UNWRAP, 'safe', 'safe', 'Destination https://www.tokopedia.com/ is the real brand domain.', 'https://www.tokopedia.com/'),
 ('https://l.facebook.com/l.php?u=' + enc('https://bca.co.id.verifikasi-akun.xyz/'), 'bca.co.id', 'offline unwrap, lookalike destination', UNWRAP, 'suspicious', 'suspicious', 'Destination https://bca.co.id.verifikasi-akun.xyz/ has the brand in a subdomain of an unrelated domain (the plan\'s own example).', 'https://bca.co.id.verifikasi-akun.xyz/'),
 ('https://l.facebook.com/l.php?u=' + enc(DANGER), 'bca.co.id', 'offline unwrap, identical-skeleton destination', UNWRAP, 'dangerous', 'dangerous', 'Destination is the host of look-0003 (U+1D04 for c), percent-encoded as UTF-8; its skeleton equals bca.co.id.', DANGER),
 ('https://www.google.com/url?q=' + enc('https://bit.ly/3AbCdEf'), '-', 'offline unwrap, short-link destination', UNWRAP, 'suspicious', 'suspicious', 'The unwrapped address is a short link, which stays suspicious with lookups off (harness assumption 2).', 'https://bit.ly/3AbCdEf'),
 ('https://www.google.com/url?q=' + enc('https://uji-contoh.com/'), '-', 'offline unwrap, neutral destination', UNWRAP, 'safe', 'safe', 'Destination is a synthetic name with no signal. Assumes the unknown-domain weak signal is neutral.', 'https://uji-contoh.com/'),
 ('https://www.google.com/url?q=' + enc('javascript:alert(1)'), '-', 'offline unwrap, odd-scheme destination', 'Odd destinations: only http and https destinations are shown. intent:, market:, javascript: and data: are never opened and count as suspicious', 'suspicious', 'safe', 'The plan states this rule for the reveal request, not for offline unwrap, so safe is the weakest acceptable.', None),
 ('https://www.google.com/url?q=' + enc('https://l.facebook.com/l.php?u=' + enc('https://bca-verifikasi.com/')), 'bca.co.id', 'offline unwrap, nested twice', UNWRAP, 'suspicious', 'safe', 'A wrapper inside a wrapper. The plan does not say whether unwrapping repeats, so safe is the weakest acceptable.', None),
]
n = int(max(r[0] for r in rows).split('-')[1]); added = 0
for inp, base, tech, rule, exp, emin, note, dest in A:
    if inp in have: continue
    d, p = decide(dest or inp)
    if dest or tech in ('brand + word, hyphen', 'free host, brand in host'): assert d == exp, (inp, d, exp)
    w, wp = decide(inp); assert wp['ok']
    if dest: note += ' Parsed wrapper host: ' + wp['host'] + '; parsed destination host: ' + p['host'] + '.'
    else: note += ' Parsed host: ' + wp['host'] + '.'
    n += 1; added += 1
    rows.append(['look-%04d' % n, inp, base, tech, rule, exp, emin, 'Verifier: ' + note])
write_tsv('lookalikes.tsv', c, h, rows)
print('lookalikes rows added', added, 'total', len(rows))

# ---- context.tsv
U = 'https://uji-contoh.com/'
assert decide(U)[0] == 'safe' and decide('http://uji-contoh.com/')[0] == 'safe'
BL = 'Check the blocklist. Look up the full host, the registrable domain and URL-prefix entries in the signed on-device list. A confirmed entry blocks; an entry from a single public feed only warns'
DG = 'Dangerous: a confirmed blocklist match (hand-reviewed, or seen in two feeds)'
EM = 'The blocklist runs before the protected-brand check, so a root-signed emergency entry can still block a brand\'s hacked page. Routine lists can\'t touch those domains'
AGE = 'Registered 7 to 30 days ago is a weak signal (under 7 days counts as strong). A young domain raises the score and never blocks alone'
NOANS = 'A registry or short-link service that doesn\'t answer leaves the score as it was, so being offline never blocks a tap'
WL = 'A name on the new-lookalike watchlist: strong signal, warns on its own'
DNS = 'A block by a protective DNS service is a strong signal; a pass adds nothing'
MSG = 'A link that arrived from a messaging or SMS app: weak signal; one weak signal never warns'
WK = 'A domain in the well-known filter is never blocked by the lookalike rule'
RV = 'With automatic lookups on, Cgat reveals in the background and judges the destination, so a clean one opens with no screen'
RR = 'Revealed and risky: the usual block or warning screen, judged on the destination'
STOP = 'Cgat stops at the first address that isn\'t on a known short-link host and checks it on the phone'
ODD = 'Only http and https destinations are shown. intent:, market:, javascript: and data: are never opened and count as suspicious'
LAN = 'A redirect to 192.168.x.x, localhost or any other private address is never followed'
PAGE = 'Services that show their own page: Cgat doesn\'t read such pages; it says it can\'t reveal the destination and keeps the warning'
LOOP = 'At most 5 hops and 5 seconds in total; an address seen twice ends the reveal'
MEM = 'A remembered domain never hides a new blocklist entry'
TR = 'A block can never be trusted away'
SITE = 'https://sites.google.com/view/uji-contoh-halaman'
HACK = 'https://www.bca.co.id/promo/halaman-diretas'
S1 = 'https://bit.ly/3AbCdEf'
rn_host = oracle.parse_many([RN[1]])[0]['host']
C = [  # (input, context, rule, expect, expect_min, must_not, note, base-check)
 (U, 'blocklist=host|uji-contoh.com|hand_reviewed|routine', BL + '. ' + DG, 'dangerous', 'dangerous', '-', 'Host entry, hand-reviewed.'),
 ('https://uji-contoh.com/masuk?id=1', 'blocklist=host|uji-contoh.com|hand_reviewed|routine', BL + '. ' + DG, 'dangerous', 'dangerous', '-', 'Same host, another path and a query.'),
 ('http://uji-contoh.com/', 'blocklist=host|uji-contoh.com|hand_reviewed|routine', BL + '. ' + DG, 'dangerous', 'dangerous', '-', 'A host entry has no scheme, so plain http matches too.'),
 ('HTTPS://UJI-CONTOH.COM/', 'blocklist=host|uji-contoh.com|hand_reviewed|routine', BL + '. ' + DG, 'dangerous', 'dangerous', '-', 'Uppercase scheme and host; the parser lowercases both before the lookup.'),
 ('https://akun.uji-contoh.com/', 'blocklist=domain|uji-contoh.com|two_feeds|routine', BL + '. ' + DG, 'dangerous', 'dangerous', '-', 'Registrable-domain entry seen in two feeds; the link is on a subdomain.'),
 (U, 'blocklist=domain|uji-contoh.com|single_feed|routine', BL, 'suspicious', 'suspicious', 'dangerous', 'Entry from a single public feed: warns, never blocks.'),
 ('https://uji-contoh.web.app/', 'blocklist=host|uji-contoh.web.app|single_feed|routine', BL, 'suspicious', 'suspicious', 'dangerous', 'Single-feed entry for a page on a free host.'),
 ('https://akun.uji-contoh.com/', 'blocklist=host|masuk.uji-contoh.com|hand_reviewed|routine', BL, 'safe', 'safe', 'dangerous', 'The entry names another host under the same registrable domain, and the registrable domain itself is not listed, so nothing matches. Assumes the unknown-domain weak signal is neutral.'),
 (SITE + '/', 'blocklist=prefix|' + SITE + '|hand_reviewed|routine', BL + ' (URL-prefix entries are for scam pages on shared hosting). ' + DG, 'dangerous', 'dangerous', '-', 'URL-prefix entry on a shared host; the link is the listed page.'),
 (SITE + '/masuk', 'blocklist=prefix|' + SITE + '|hand_reviewed|routine', BL + ' (URL-prefix entries are for scam pages on shared hosting). ' + DG, 'dangerous', 'dangerous', '-', 'A page below the listed prefix.'),
 ('https://sites.google.com/view/halaman-lain/', 'blocklist=prefix|' + SITE + '|hand_reviewed|routine', BL, 'safe', 'safe', 'dangerous', 'Another page on the same shared host; the prefix does not match and the path holds no brand name.'),
 (HACK, 'blocklist=prefix|' + HACK + '|hand_reviewed|root_emergency', EM, 'dangerous', 'dangerous', '-', 'Root-signed emergency entry for a hacked page on a protected brand\'s own domain (synthetic path).'),
 ('https://www.bca.co.id/individu', 'blocklist=prefix|' + HACK + '|hand_reviewed|root_emergency', EM, 'safe', 'safe', 'dangerous', 'Another page of the same brand site; the emergency prefix does not match.'),
 ('https://www.bca.co.id/', 'blocklist=domain|bca.co.id|two_feeds|routine', EM, 'safe', 'safe', 'dangerous', 'A routine-list entry that names a protected brand domain must be ignored.'),
 (U, 'lookups=on;age_days=3', AGE, 'suspicious', 'suspicious', 'dangerous', 'Registered 3 days ago: strong on its own, but never a block.'),
 (U, 'lookups=on;age_days=15', AGE, 'safe', 'safe', 'dangerous', 'Registered 15 days ago: one weak signal. Assumes the unknown-domain weak signal is neutral.'),
 ('http://uji-contoh.com/', 'lookups=on;age_days=15', AGE + '. Weak signals warn only when two or more add up', 'suspicious', 'safe', 'dangerous', 'Two weak signals (age and plain http); weights and threshold live in the signed data file, so safe is the weakest acceptable.'),
 (U, 'lookups=on;age_days=400', AGE, 'safe', 'safe', 'dangerous', 'An old registration adds nothing.'),
 (U, 'lookups=on;age=no_answer', NOANS, 'safe', 'safe', 'dangerous', 'The registry does not answer; the score stays as it was.'),
 (U, 'watchlist=uji-contoh.com', WL, 'suspicious', 'suspicious', 'dangerous', 'The registrable domain is on the offline new-lookalike watchlist.'),
 (U, 'lookups=on;dns=block', DNS, 'suspicious', 'suspicious', 'dangerous', 'A protective DNS service blocks the domain. Only a blocklist match or an identical lookalike can block, so this is a warning.'),
 (U, 'lookups=on;dns=pass', DNS, 'safe', 'safe', 'dangerous', 'Both services pass the domain.'),
 (U, 'source=messaging', MSG, 'safe', 'safe', 'dangerous', 'One weak signal. Assumes the unknown-domain weak signal is neutral.'),
 ('http://uji-contoh.com/', 'source=messaging', MSG + '. Weak signals warn only when two or more add up', 'suspicious', 'safe', 'dangerous', 'Two weak signals (messaging app and plain http); threshold-dependent.'),
 (RN[1], 'wellknown=' + rn_host, WK, 'suspicious', 'safe', 'dangerous', 'The host of ' + RN[0] + ' (rn for m, same skeleton as ' + RN[2] + ') with its name placed in the well-known filter: it must not be blocked. It is still within two edits of the brand, and the plan does not say whether the filter also exempts it from that warning.'),
 (S1, 'lookups=on;redirect=' + S1 + '>https://www.bca.co.id/', RV, 'safe', 'safe', 'dangerous', 'The short link reveals a real brand domain.'),
 (S1, 'lookups=on;redirect=' + S1 + '>https://bca-verifikasi.com/', RR, 'suspicious', 'suspicious', 'dangerous', 'The short link reveals a brand-plus-word name.'),
 (S1, 'lookups=on;redirect=' + S1 + '>' + DANGER, RR, 'dangerous', 'dangerous', '-', 'The short link reveals the host of look-0003, whose skeleton equals bca.co.id.'),
 (S1, 'lookups=on;redirect=' + S1 + '>https://s.id/zVaZ45V;redirect=https://s.id/zVaZ45V>https://www.tokopedia.com/', STOP, 'safe', 'safe', 'dangerous', 'Two hops through listed short-link hosts, then a real brand domain. s.id is one of the three hosts the plan names.'),
 (S1, 'lookups=on;redirect=' + S1 + '>' + U + ';blocklist=host|uji-contoh.com|hand_reviewed|routine', RR + '. ' + DG, 'dangerous', 'dangerous', '-', 'The revealed destination has a confirmed blocklist entry.'),
 (S1, 'lookups=on;redirect=' + S1 + '>market://details?id=com.contoh.uji', ODD, 'suspicious', 'suspicious', 'dangerous', 'The service answers with a market: address (synthetic package name).'),
 (S1, 'lookups=on;redirect=' + S1 + '>http://192.168.1.1/', LAN, 'suspicious', 'safe', 'dangerous', 'The redirect points at a home-network address and is not followed. The plan does not say what verdict follows; an unrevealed short link stays suspicious, so that is expected, with safe as the weakest acceptable.'),
 (S1, 'lookups=on;redirect=' + S1 + '>page', PAGE, 'suspicious', 'suspicious', 'dangerous', 'The service answers with its own page and no Location header.'),
 (S1, 'lookups=on;redirect=' + S1 + '>https://bit.ly/3XyZabc;redirect=https://bit.ly/3XyZabc>' + S1, LOOP + '. Can\'t reveal: "Tujuan tidak bisa dilihat"', 'suspicious', 'suspicious', 'dangerous', 'A two-address loop; the reveal ends and the short link keeps its warning.'),
 (S1, 'lookups=on;redirect=' + S1 + '>no_answer', NOANS, 'suspicious', 'suspicious', 'dangerous', 'The short-link service does not answer within the time limit; the short link keeps its warning.'),
 (U, 'remembered=uji-contoh.com;blocklist=host|uji-contoh.com|hand_reviewed|routine', MEM + '. ' + DG, 'dangerous', 'dangerous', '-', 'The domain passed its outside checks earlier and was remembered, then a confirmed entry arrived in a list update.'),
 (U, 'trusted=uji-contoh.com;blocklist=host|uji-contoh.com|hand_reviewed|routine', TR + '. ' + DG, 'dangerous', 'dangerous', '-', 'The person ticked "Percayai situs ini" on an earlier warning; a later confirmed entry still blocks.'),
]
for row in C:
    assert all('=' in kv for kv in row[1].split(';')), row[1]
    p = oracle.parse_many([row[0]])[0]; assert p['ok'] and p['scheme'] in ('http', 'https'), row[0]
    base = decide(row[0])[0]
    # without the fixture each input must be judged by the rules already tested elsewhere: neutral names are safe, short links suspicious, the rn row dangerous
    want = 'suspicious' if row[0] == S1 else 'dangerous' if row[0] == RN[1] else 'safe'
    assert base == want, (row[0], base)
head = ['# context.tsv: link-checker cases whose verdict depends on something besides the URL text: a blocklist entry, a domain-age answer, the new-lookalike watchlist, a protective DNS answer, the well-known filter, where the link arrived from, a short-link reveal, or remembered and trusted domains.',
 '# date: 2026-11-29',
 '# sources: every row is derived from the plan rule quoted in column "rule" (build plan, "How checking works" and "Revealing short links safely"). Written by the verifier with scripts/verify/add8_cases.py. Own work, CC0-1.0 (https://creativecommons.org/publicdomain/zero/1.0/), redistributable. No threat feed was used and no URL was fetched, resolved or probed. Parsed with Node v24.19.0 (MIT, https://github.com/nodejs/node); the identical-skeleton hosts are rows of lookalikes.tsv, checked against Unicode confusables.txt 18.0.0 (https://www.unicode.org/Public/security/latest/confusables.txt, Unicode terms of use).',
 '# every attacker-side name is synthetic (uji-contoh and similar). The short-link codes and the page paths are invented. The brand domains are real and appear only as real destinations or as the thing imitated.',
 '# columns (tab-separated, UTF-8, first non-comment line is the header):',
 '# id          stable case id, ctx-NNNN',
 '# input       the URL handed to the engine',
 '# context     the fixture the harness must set up, as key=value pairs joined by ";". Keys: blocklist=KIND|VALUE|CONFIDENCE|SIGNER (KIND host, domain = registrable domain, or prefix = URL prefix; CONFIDENCE hand_reviewed, two_feeds or single_feed; SIGNER routine or root_emergency). lookups=on (automatic lookups on). age_days=N (the registry says the domain was registered N days ago) or age=no_answer. watchlist=NAME (registrable domain on the new-lookalike watchlist). dns=block or dns=pass (answer of the protective DNS services). source=messaging (the link arrived from a messaging or SMS app). wellknown=NAME (registrable domain present in the well-known filter). redirect=FROM>TO (the short-link service answers a request for FROM with a Location header TO; TO may also be "page" for a page with no redirect, or "no_answer"). remembered=NAME (passed its outside checks within 30 days). trusted=NAME (the person ticked "Percayai situs ini").',
 '# rule        the plan sentence that decides the row, in the plan\'s words',
 '# expect      dangerous, suspicious or safe: the verdict the rule requires',
 '# expect_min  the weakest acceptable verdict (dangerous > suspicious > safe). Equal to expect when the rule decides; lower when the plan leaves a weight, a threshold or a choice open, which the note says',
 '# must_not    a verdict the row must never get, or - when there is none',
 '# note        what the row shows and any assumption',
 '# harness defaults for anything the context does not set, the same as lookalikes.tsv: the blocklist is empty, network lookups are off, the link did not come from a messaging app, and the "domain missing from the well-known filter" weak signal is neutral.']
write_tsv('context.tsv', head, ['id', 'input', 'context', 'rule', 'expect', 'expect_min', 'must_not', 'note'],
          [['ctx-%04d' % (i + 1)] + list(r) for i, r in enumerate(C)])
print('context rows', len(C))
