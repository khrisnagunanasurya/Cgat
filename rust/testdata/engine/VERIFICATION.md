# Verification of the engine test corpus

Date: 2026-11-29 (UTC). Verifier: an independent agent that did not build the files. It assumed the corpus had errors and looked for them.

Scripts are in `scripts/verify/` in this folder (they read the download folder from `CORPUS_WORK` and this folder from `CORPUS_OUT`; the 221 MB of raw feed files are not in the repo). Python ran with `-I`, Node is v24.19.0. Feed files were read as text only. No scam host or feed URL was opened, resolved or probed. The only hosts contacted were the brands' own sites, Wikidata, the App Store search API and pages, play.google.com, ninjavan.co, jtexpress.com, majestic.com, raw.githubusercontent.com (WPT) and DNS for hosts in legit.tsv. The task forbade git; one read-only `git status` was run by mistake at the end of the last check run. It printed nothing and changed nothing.

## Final row counts

| File | Rows before | Rows now |
|---|---|---|
| real-scams.tsv | 3,822 | 3,567 |
| brands-seed.tsv | 90 | 90 |
| legit.tsv | 898 | 894 |
| parser.tsv | 532 | 532 |
| lookalikes.tsv | 630 | 642 |
| context.tsv (new) | 0 | 37 |
| wpt/urltestdata.json | 915 objects | unchanged |
| wpt/toascii.json | 87 objects | unchanged |
| wpt/IdnaTestV2.json | 2,676 objects | unchanged |

## Results per check

| Check | Rows examined | Failed | Fixed |
|---|---|---|---|
| 1 Format | 5,972 rows in the 5 collected files, then all 6 final files | 3 | 3 |
| 2 real-scams provenance and tokens | 3,822 | 299 | 299 (255 removed, 44 cells corrected) |
| 3 Cross-contamination | 986 hosts and domains | 3 | 3 removed; 67 legit rows share a registrable domain with a feed entry on another host and stay |
| 4 Brand domains | 88 of 88 domains | 0 | 2 cell fixes |
| 5 legit.tsv | 898 | 45 | 3 removed, 35 set to open, 7 source texts corrected |
| 6 parser.tsv | 532 against Node; 63 against WPT by input or host, 29 by structure | 14 | 14 |
| 7 lookalikes.tsv | 630 | 58 | 58 |
| 8 Coverage | 26 rule groups, listed below | 10 had no case | 10 covered by 49 new rows; what still has no case is under Remaining gaps |

### 1. Format

`check1_format.py` reads every .tsv strictly as UTF-8 and checks the header row, column count per row, unique ids, id pattern, empty required cells, documented columns, a date, a source URL and a licence in the header comments, and raw control or invisible characters in any cell. In `real-scams.tsv` it also fails on an email address, a long query value, a long parameter name or an opaque path segment (real-scams-sources.md, "Scrubbed"). It exits 1 on any problem and needs no downloads.

- brands-seed.tsv: the two family rows had an empty `evidence_url` (now `-`), and the header named no source URL (the verifier note now does).
- The header of brands-seed.tsv called `domain` "one registrable domain", but four government rows hold a service host (coretaxdjp.pajak.go.id, cekbansos.kemensos.go.id, dukcapil.kemendagri.go.id, sscasn.bkn.go.id). The header now says so.
- All files pass now.

### 2. real-scams.tsv

`check2_scams.py` loads both Phishing.Database files and looks up every `input` as an exact line in the file its `feed` column names. It also recomputes `host` and `registrable_hint` with its own Public Suffix List code, checks for duplicate hosts, and reruns the whole-token match.

- All 3,822 inputs trace to the named feed file. No row came from OpenPhish, Phishing Army, CERT Polska or phishunt. One committed host also appears in Phishing Army, which aggregates the same reports.
- The whole-token rule the header states holds for every row. `check2b_blob.py` then asked a stricter question: does the token ever appear as a clean token (alone, or with digits only before or after it)? For 300 rows it does not. It sits inside a hash or random id, for example `bca` in `1a56e595795eed1b8bca178c5446b648`. The 253 of those with a token of 4 letters or fewer were removed (bca 95, xl 82, tri 17, pos 14, dana 10, slot 5, kai, bni, pln, jne and others). `bca` fell from 114 rows to 19. The 47 with a longer token (tiktok, gratis, hadiah, promo) stay, because a 5-letter word does not arise by chance.
- 2 rows sat on a protected brand's own domain (`awareness.pln.co.id`, `https://e.sicepat.com/rck/rackspace/rackspace.php`). The plan never flags those domains, so they cannot count toward recall. Removed.
- `registrable_hint` held the last two octets for 46 IP-address rows. 44 were emptied; 2 were among the removed rows.
- 59 remaining rows sit on a registrable domain in the Majestic top 100,000. They are hosting platforms (weebly.com, 000webhostapp.com, wpengine.com, sendgrid.net) and a few open redirectors (`newsletter.eurowings.com`). `check3b_scam_on_wellknown.py` lists them.

### 3. Cross-contamination

`check3_cross.py` compares every host and registrable domain in legit.tsv and brands-seed.tsv with real-scams.tsv and with all six raw feed files (Phishing.Database links and domains, OpenPhish, Phishing Army, CERT Polska, phishunt).

- No legit host equals a feed host.
- One legit row's registrable domain is itself a feed entry: legit-0890 `www.smkn1blitar.sch.id` (feed: `https://smkn1blitar.sch.id/c/chase.com-rd283-passed`, a hacked school site). Removed.
- Two real-scams rows were on seed brand domains (see check 2). Removed from real-scams.tsv. The brand rows stay.
- 67 legit rows on 45 registrable domains share that registrable domain with a feed entry on a different host. They stay, because the listed host is not the row's host and the feed entries are hacked subsites or user pages:
  - Universities and agencies with hacked subsites (wp-content, wp-admin paths) or abused campus short links: itb.ac.id, uns.ac.id, ulm.ac.id, unila.ac.id, bnn.go.id and others.
  - Platforms: google.com (sites.google.com, docs.google.com), tumblr.com, blogspot.co.id, archive.org, bluehost.com, b2clogin.com, whatsapp.com (chat.whatsapp.com invites), instagram.com (l.instagram.com), twitter.com, office.com, sendinblue.com.
  - Two false reports: `https://www.Amazon.com` and `https://www.googletagmanager.com/gtag/js?id=ua-112763434-1` are the sites themselves.
  - Full list: acehprov.go.id, amazon.com, archive.org, b2clogin.com, bandungkab.go.id, blogspot.co.id, bluehost.com, bnn.go.id, google.com, googletagmanager.com, instagram.com, ipb.ac.id, isi.ac.id, itats.ac.id, itb.ac.id, itera.ac.id, kepriprov.go.id, mubakab.go.id, office.com, pens.ac.id, pln.co.id, pn-subang.go.id, sendinblue.com, sicepat.com, sumbarprov.go.id, teknokrat.ac.id, tumblr.com, twitter.com, ub.ac.id, uhamka.ac.id, uinsgd.ac.id, ulm.ac.id, um.ac.id, umj.ac.id, unand.ac.id, undip.ac.id, unej.ac.id, unhas.ac.id, unila.ac.id, unj.ac.id, unri.ac.id, uns.ac.id, unsoed.ac.id, unsri.ac.id, whatsapp.com.
- A blocklist built from these feeds by registrable domain would block those 45 domains. The pipeline has to list such entries by host or URL prefix.

### 4. brands-seed.tsv

All 88 domains were re-checked, banks and e-wallets first, without using the `evidence_url` column. `check4_fetch.sh` fetched each domain's own root page and read its TLS certificate with openssl. `check4_evidence.py` combines that with Wikidata official-website statements fetched by the verifier and `check4_appstore.py` with App Store listings (seller name and seller URL).

A domain counts as confirmed when a second party ties it to the organisation: a certificate authority that validated the organisation name, Wikidata, Apple's listing of the brand's own app, or a link or redirect from a host already confirmed.

- 88 of 88 confirmed. None removed. The evidence per domain is in the table at the end.
- 51 domains serve a certificate that names the organisation (for example bca.co.id, klikbca.com and bca.id all name PT. Bank Central Asia), 58 have a Wikidata official-website statement, and 21 are the seller URL of the brand's App Store listing.
- 6 needed a targeted check: shopeepay.co.id (privacy link on its App Store page), kredivo.id (www.kredivo.com, certified for PT Kredivo Finance Indonesia, redirects to it), tokopedia.link (linked from www.tokopedia.com), jet.co.id (Wikidata), ninjaxpress.co (linked from ninjavan.co), cekbansos.kemensos.go.id (a host under kemensos.go.id).
- dana.id: the certificate names PT Aliansi Teknologi Indonesia, while the App Store seller is PT Espay Debit Indonesia Koe. Wikidata and the App Store both give dana.id, so it stays. A human may want to confirm the certificate holder.
- Neither family brand has a guessed domain. Both rows say TBD.
- brand-0086 had the token `kai access`, which holds a space and could never match as one token. It is now `kai`.
- OJK and Bank Indonesia directories were not used; no regulator list backs the bank rows.

Token risk, from `check4b_tokens.py`: under the plan's whole-token rule the seed tokens hit 79 of the Majestic top 100,000 domains outside the seed, about 0.8 per 1,000 against a budget of 1 warning per 1,000 sites. The worst are mega (9: mega.nz, mega.io), shopee (9: shopee.vn, shopee.tw), lazada (6), jet (6: jet2.com, jet.com), hsbc (5: hsbc.com, hsbc.co.uk), bi (4), bsi (4: bsi.de), bea (3: bea.gov), dana (3: dana-farber.org), blu, pos, kai (3 each).

### 5. legit.tsv

- `check5_wikidata.py` re-fetched all 306 Wikidata items cited by 308 rows and compared each item's official website (P856) with the row's host. 301 match. In 7 near_neighbours rows the statement names a subdomain (for example `bosscha.itb.ac.id` for the row `itb.ac.id`); the registrable domain is the parent institution, so the rows stay and their source text now says so. 3 items carry a dissolved date (Xpress Air, the former Russian Ministry of Education and Science, a closed embassy); legit-0671, legit-0777 and legit-0860 were removed because nobody can vouch for who runs those sites now.
- near_neighbours: every one of the 126 rows names a partner that is a seed brand domain or another row with a different Wikidata item. No pair is one organisation twice.
- idn_legit: 59 rows remain, each backed by a Wikidata official-website statement. 8 are personal sites of public figures, which lapse more easily than an institution's.
- `check5b_sources.py` reproduced the Majestic rank in all 229 Majestic rows and resolved every host by DNS. 5 brand_real hosts no longer resolve (kemitraan.posindonesia.co.id, mib.bankmandiri.co.id, infraco.telkom.co.id, lelang.bankbanten.co.id, bpdbali.co.id without www). They sit on protected domains, so they stay.
- `check5_legit.py` runs each row through `oracle.py`, which reports the plan's URL-derivable signals using brands-seed.tsv. No row trips brand-plus-word, brand-in-subdomain, free-hosting, tunnel, mixed-script, userinfo or .apk.
- 34 rows sit one or two edits from a protected domain (bsn.go.id and bnn.go.id from bkn.go.id, bfi.co.id from bni.co.id, kemendag.go.id from kemenag.go.id, voi.id from ovo.id). The plan lists that as a strong signal and exempts only protected brands, so its own rules warn on these real sites. Their `expect` is now `open` and `must_not` stays dangerous.
- legit-0707 `https://blogspot.com/`: the host is itself a public suffix, so it has no registrable domain. Also `open`.
- plain_http_and_ports (37 rows): each has one weak signal, and none of these small sites will be in a well-known filter. If the engine counts "missing from the filter", they carry two weak signals. The header now states the harness assumption.

### 6. parser.tsv

- `check6_parser.js` decoded every input and ran `new URL` on it. All 532 rows matched Node on parse result, scheme, host, port, href and engine action.
- The vendored WPT files equal a fresh download at commit 7171919fcff069da8967607ec3729a326542a851 (same SHA-256).
- `check6_wpt.js` and `check6_wpt_host.js` compared 63 rows with WPT through the same input, the same authority, or the same host string in urltestdata.json, toascii.json or IdnaTestV2.json. `check6_wpt_template.js` compared 29 more by structure only (same shape with the host name hidden), which is a weak comparison.
- 2 rows contradicted WPT directly: par-0171 `https://xn--/` and par-0181 `https://xn--0.com/`. WPT parses both; the file said failure.
- The cause is one class. Node v24.19.0 fails an all-ASCII host that has an `xn--` label which is not valid Punycode or IDNA. The vendored WPT data passes every all-ASCII host through lowercased. `check6_idna.js` found no exception to that in 1,014 all-ASCII inputs, and Node disagrees with WPT on 8 urltestdata.json objects, 7 toascii.json inputs and 761 IdnaTestV2.json inputs, all of this class.
- The release gate is a 100% match with WPT, so the 14 rows of this class (par-0171 to par-0176, par-0178 to par-0183, par-0185, par-0186) now follow WPT: they parse and are checked. `fix6_parser.js` computes the values with Node on a surrogate label and puts the prefix back. Each row says so in its note.
- Consequence for the engine: the parser will not reject an ASCII `xn--` label that decodes to a ZWJ, a mixed-script label or nothing valid. The lookalike step has to decode Punycode itself and treat a label it cannot decode as a signal.
- 2026-12-03, first engine run (`url` 2.5.9 with `idna_adapter` 1.2.2): par-0391 `https://aא.com/` changed from ok to failure. Node passes it, but the URL Standard sets CheckBidi to true, and an L-first label may not hold an R letter (RFC 5893 rule 5). WPT has no case for it, because IdnaTestV2.json was generated with `--exclude-bidi`. The 14 `xn--` rows above are unchanged; the url crate fails them as Node does (doc 12, TEST-3).

### 7. lookalikes.tsv

`check7_look.py` parses every input with Node, recomputes skeletons from confusables.txt 18.0.0 (NFD, map, NFD) on the parsed registrable domain, and runs the oracle on the other rows. `check7b_notes.py` recomputed all 143 parsed-host notes and 65 skeleton notes; all are right.

- Dangerous rows: 65. 61 have a registrable domain whose skeleton equals the brand's. 4 do not (look-0055 to look-0058, a Cyrillic о in `co` or `go`): the whole host matches, but the registrable domain becomes `cо.id` with the brand as a subdomain. They stay dangerous with expect_min suspicious.
- 40 identical-skeleton rows had expect_min suspicious because the label also mixes scripts. The release gate says "Identical-skeleton variants are dangerous", so expect_min is now dangerous.
- look-0363 `https://bca.id/login` expected suspicious as "bca under a different ending". bca.id is BCA's own domain (brand-0003). Now safe.
- look-0342 `tokopediacs.com` expected safe. It is two edits from tokopedia.com. Now suspicious.
- look-0339 `danakaget.com` and look-0557 `uji-bansos.com` expected safe, but brands-seed.tsv lists `danakaget` and `bansos` as brand tokens. Now suspicious with expect_min safe.
- look-0446 to look-0451 (brand-plus-word names on netlify.app, workers.dev, herokuapp.com, firebaseapp.com, onrender.com, glitch.me) had expect_min safe because the suffix is not in the plan's list. The join rule or the subdomain rule applies anyway. Now suspicious.
- look-0335 `dana-smith.com`: the brand-plus-word rule decides it. expect_min raised to suspicious.
- look-0528 (`admin:admin@192.168.1.1`), look-0532 (`user@bca.co.id`) and look-0536 (`https://@uji-contoh.com/`): the plan gives two rules that disagree. expect suspicious, expect_min safe.
- No safe row trips a strong signal after these fixes. No dangerous row rests on anything but an identical skeleton.
- 82 rows have expect_min below expect. Each note says which decision is open.

### 8. Coverage

Rules in "How checking works", the signal and verdict tables and the short-link rules, and where their cases are:

| Rule | Cases |
|---|---|
| Parser tricks: fullwidth, ideographic dot, backslash, userinfo, hex and decimal IPs, percent-encoded hosts, uppercase XN-- | parser.tsv (33 trick groups), wpt/ |
| Anything but http or https is refused | parser.tsv, 67 rows |
| Unreadable link ends suspicious | parser.tsv, 111 rows |
| Registrable domain by the Public Suffix List, private section included | lookalikes.tsv subdomain and free-host rows |
| Blocklist: host, registrable domain, URL prefix; confirmed blocks, single feed warns | context.tsv ctx-0001 to ctx-0011 (new) |
| Emergency entry can block a brand's hacked page; routine lists cannot touch brand domains | context.tsv ctx-0012 to ctx-0014 (new) |
| Same skeleton as a brand | lookalikes.tsv, 66 rows |
| Mixed Latin with Cyrillic or Greek, invisible characters, ß, ς, ZWJ, ZWNJ | lookalikes.tsv |
| One or two edits | lookalikes.tsv, 130 rows; legit.tsv near_neighbours as the counter-case |
| Brand in a subdomain; brand plus word; whole-token matching; different ending | lookalikes.tsv, now with the plan's own examples (look-0631, look-0632) |
| Free hosting and user-content hosts, host and path | lookalikes.tsv (web.app, vercel.app, pages.dev, github.io, blogspot.com, Google Sites, Google Forms) |
| Tunnel hosts | lookalikes.tsv |
| Direct .apk outside an app store | lookalikes.tsv, synthetic only |
| @ userinfo | lookalikes.tsv, parser.tsv |
| Weak signals alone and combined: ending, scam words (all six named), hyphens and digits, public IP, http, port | lookalikes.tsv |
| Home network and localhost | lookalikes.tsv |
| Domain age: under 7 days strong, 7 to 30 weak, never a block, registry silent | context.tsv ctx-0015 to ctx-0019 (new) |
| New-lookalike watchlist | context.tsv ctx-0020 (new) |
| Protective DNS: block is strong, pass adds nothing | context.tsv ctx-0021, ctx-0022 (new) |
| Link arrived from a messaging app | context.tsv ctx-0023, ctx-0024 (new) |
| Well-known filter never lets the lookalike rule block | context.tsv ctx-0025 (new) |
| Short link, lookups off | lookalikes.tsv |
| Short link, automatic reveal: clean, risky, identical, two hops, blocklisted destination, odd scheme, private address, own page, loop, no answer | context.tsv ctx-0026 to ctx-0035 (new) |
| Offline unwrap of google.com/url?q= and l.facebook.com/l.php?u= | lookalikes.tsv look-0633 to look-0642 (new) |
| Brand-owned short domain (link.dana.id) | lookalikes.tsv |
| A remembered or trusted domain never hides a blocklist entry | context.tsv ctx-0036, ctx-0037 (new) |

The new rows are synthetic and each quotes the plan sentence it rests on. `add8_cases.py` builds them and asserts, with the oracle, that every input behaves as the row assumes before the fixture is applied.

## Remaining gaps

- No real .apk download rows. Phishing.Database has none, and URLhaus and ThreatFox now need an abuse.ch Auth-Key. Only 2 real short-link rows.
- real-scams.tsv comes from one feed with no per-row date. Tokens such as gratis (517 rows), paket (166), xl, pos, tarif and tri are whole tokens but often not Indonesian scams (Spanish "gratis", German "Paket").
- The well-known filter does not exist yet, so the "domain missing from the filter" weak signal has no case of its own. Every safe row on a synthetic or small site assumes it is neutral.
- The false-positive corpus is 894 rows, not the top million. Tranco was not used.
- No cases for the 5-hop and 5-second limits, HEAD-to-GET fallback, relative Location values, request headers or certificate checks of the reveal request. Those need a proxy test, not URL rows.
- No cases for a check that runs past 2 seconds, an engine error, or a DNS service that does not answer.
- No cases for the two family brands. Their domains are not decided.
- No dnstwist corpus. The lookalike rows are a hand-built sample on 13 brand domains; the other 71 seed domains have no lookalike rows.
- Nested unwrapping, a wrapper around an odd scheme, `.APK` in capitals, `.apk` in a query, and a brand domain serving an .apk are rows with expect_min safe.
- The skeleton data is confusables.txt 18.0.0. The engine's unicode-security crate may bundle an older Unicode version and miss some mappings.
- parser.tsv and lookalikes.tsv can no longer be rebuilt with the collectors' generators without losing the verifier's changes.

## What a human must decide

1. Licences. Phishing.Database is MIT, but it aggregates third-party reports and names no upstream terms. Decided: the 3,567 rows stay under the MIT grant, with the full notice in `LICENSE-Phishing.Database.txt` and third parties' data replaced (real-scams-sources.md, "Scrubbed"). CERT Polska (103 Indonesian matches) and phishunt (48) state no terms. Majestic rows keep the CC BY 3.0 attribution: the legit.tsv header and legit-sources.md name the source and the licence URI, and each row's `source` cell names Majestic Million. Tranco is unused.
2. Parser behaviour for invalid `xn--` labels. WPT accepts them; Node 24 and possibly the Rust `url` and `idna` crates reject them. Check which the engine's parser does, and make the lookalike step decode Punycode itself either way.
3. Edit distance against real neighbours. 34 real Indonesian sites (bnn.go.id, bsn.go.id, bfi.co.id, kemendag.go.id, rri.co.id) are one or two edits from a protected domain. The plan needs a minimum label length, a well-known-filter exemption for warnings, or a list of known neighbours.
4. Brand tokens that are ordinary words or place names: mega, jet, bi, bea, blu, pos, kai, tri, xl, axis, dana, jago, lion, ninja, allo, raya, octo, bima, lampung, banten, jambi, jatim, jateng, sumut, kalbar, nagari. Also `bansos`, which the plan calls a weak scam word and the seed makes a strong brand token.
5. Sister domains of protected brands (shopee.vn, shopee.tw, lazada.co.th, hsbc.com, tiktokshop.com) are not in the seed and would warn as "brand under a different ending".
6. Whether an identical skeleton is compared on the registrable domain or the whole host (look-0055 to look-0058).
7. Userinfo on a home-network address or on a brand's own domain, and an empty userinfo (`https://@host/`).
8. Whether "missing from the well-known filter" counts for small real sites on plain http or an unusual port (37 rows), and the weights and threshold behind the 24 weak-combination rows.
9. Feed entries under 45 legitimate registrable domains: the blocklist pipeline must not promote them to registrable-domain entries.
10. dana.id's certificate holder, and whether the bank rows should also be checked against OJK and Bank Indonesia lists, which no agent could fetch.
11. Family brand domains (Sndirian, Sgap).

## Brand evidence

Collected by the verifier on 2026-11-29. "Certificate organisation" is the O field of the certificate the domain or its www host served.

| id | domain | certificate organisation | Wikidata item | App Store seller | other |
|---|---|---|---|---|---|
| brand-0001 | bca.co.id | PT. Bank Central Asia | Q806626 Bank Central Asia | PT Bank Central Asia Tbk. |  |
| brand-0002 | klikbca.com | PT. Bank Central Asia |  |  |  |
| brand-0003 | bca.id | PT. Bank Central Asia |  |  |  |
| brand-0004 | bri.co.id | PT Bank Rakyat Indonesia (Persero) Tbk |  | PT. Bank Rakyat Indonesia (Persero) Tbk. |  |
| brand-0005 | bni.co.id | PT Bank Negara Indonesia (Persero) Tbk | Q2882611 Bank Negara Indonesia |  |  |
| brand-0006 | bankmandiri.co.id | PT. Bank Mandiri (Persero) | Q806639 Mandiri |  |  |
| brand-0007 | btn.co.id | PT Bank Tabungan Negara (Persero) Tbk |  | BANK TABUNGAN NEGARA |  |
| brand-0008 | bankbsi.co.id | PT Bank Syariah Indonesia | Q105574200 Bank Syariah Indonesia; Q108439272 Bank Syariah I |  |  |
| brand-0009 | cimbniaga.co.id | PT Bank CIMB NIAGA Tbk. | Q5011747 Bank CIMB Niaga |  |  |
| brand-0010 | permatabank.com | PT Bank Permata Tbk | Q4855963 PermataBank |  |  |
| brand-0011 | danamon.co.id | PT Bank Danamon Indonesia Tbk. | Q4855913 Bank Danamon Indonesia |  |  |
| brand-0012 | ocbc.id | PT Bank OCBC NISP Tbk | Q19724214 Bank OCBC NISP |  |  |
| brand-0013 | jago.com |  | Q12474471 Bank Jago | PT. Bank Artos Indonesia Tbk |  |
| brand-0014 | seabank.co.id |  |  | PT.Bank Seabank Indonesia |  |
| brand-0015 | jenius.com |  |  | PT. Bank SMBC Indonesia Tbk |  |
| brand-0016 | bankmega.com | PT. Bank Mega Tbk. | Q12474504 Bank Mega |  |  |
| brand-0017 | bankjatim.co.id |  | Q12474496 Bank Jatim |  |  |
| brand-0018 | bankjateng.co.id |  | Q19724200 Bank Jateng |  |  |
| brand-0019 | banknagari.co.id | PT. Bank Nagari | Q12474510 Bank Nagari |  |  |
| brand-0020 | banksumut.co.id |  | Q19724223 Bank Sumut |  |  |
| brand-0021 | bankaltimtara.co.id | PT. BPD KALIMANTAN TIMUR DAN KALIMANTAN UTARA | Q19724226 Bank Kaltimtara |  |  |
| brand-0022 | bpdbali.co.id |  | Q19724189 Bank BPD Bali |  |  |
| brand-0023 | banklampung.co.id | PT. Bank Lampung | Q12474500 Bank Lampung |  |  |
| brand-0024 | bankkalbar.co.id |  | Q17998907 Bank Kalbar |  |  |
| brand-0025 | bankbanten.co.id |  | Q96472799 PT Bank Pembangunan Daerah Banten Tbk. |  |  |
| brand-0026 | bankjambi.co.id | PT Bank Pembangunan Daerah Jambi Disebut Bank Jambi | Q17998904 Bank Jambi |  |  |
| brand-0027 | bankraya.co.id | PT. Bank Raya Indonesia Tbk | Q12474469 Bank Raya Indonesia |  |  |
| brand-0028 | hsbc.co.id | HSBC Group Management Services Limited |  | HSBC Global Services UK Limited |  |
| brand-0029 | allobank.com | PT. Allo Bank Indonesia Tbk | Q12474491 Allo Bank | PT Allo Bank Indonesia Tbk |  |
| brand-0030 | blubybcadigital.id | PT BANK DIGITAL BCA |  | PT. Bank Digital BCA |  |
| brand-0031 | banksinarmas.com | PT Bank Sinarmas Tbk | Q61852434 Bank Sinarmas |  |  |
| brand-0032 | dana.id | PT Aliansi Teknologi Indonesia | Q97228532 Dana | ESPAY DEBIT INDONESIA KOE, PT |  |
| brand-0033 | ovo.id |  | Q56391710 OVO | Visionet Internasional, Pt |  |
| brand-0034 | gopay.co.id |  | Q66424312 GoPay | PT. GOTO GOJEK TOKOPEDIA TBK |  |
| brand-0035 | gojek.com |  | Q20426955 Gojek | PT. GOTO GOJEK TOKOPEDIA TBK |  |
| brand-0036 | shopeepay.co.id |  |  |  | App Store page of ShopeePay (seller PT. AIRPAY INTERNATIONAL INDONESIA) links https://shopeepay.co.id/privacy |
| brand-0037 | linkaja.id |  |  | PT. FINTEK KARYA NUSANTARA |  |
| brand-0038 | akulaku.com |  |  | AKULAKU SILVRR INDONESIA, PT |  |
| brand-0039 | kredivo.id |  |  |  | www.kredivo.com (certificate organisation PT Kredivo Finance Indonesia) redirects to https://www.kredivo.id/ |
| brand-0040 | kredivo.com | PT Kredivo Finance Indonesia |  |  |  |
| brand-0041 | shopee.co.id |  |  | SHOPEE INTERNATIONAL INDONESIA, PT |  |
| brand-0042 | tokopedia.com | PT. Tokopedia | Q12521890 Tokopedia | TOKOPEDIA PT |  |
| brand-0043 | tokopedia.link |  |  |  | linked from https://www.tokopedia.com/ (certificate organisation PT. Tokopedia) |
| brand-0044 | lazada.co.id | Alibaba (China) Technology Co. |  |  |  |
| brand-0045 | bukalapak.com |  | Q17320327 Bukalapak |  |  |
| brand-0046 | blibli.com |  | Q118574859 Global Digital Niaga; Q12476649 Blibli |  |  |
| brand-0047 | tiktok.com |  | Q121133407 Tiktok; Q131882262 Q131882262; Q48938223 TikTok |  |  |
| brand-0048 | jne.co.id | PT Tiki Jalur Nugraha Ekakurir | Q6127003 JNE |  |  |
| brand-0049 | jet.co.id |  |  |  | Wikidata Q95690344 (J&T Express) P856 https://www.jet.co.id |
| brand-0050 | sicepat.com |  | Q56394041 SiCepat Ekspres |  |  |
| brand-0051 | anteraja.id | PT Tri Adi Bersama | Q109439307 Anteraja |  |  |
| brand-0052 | posindonesia.co.id | PT. Pos Indonesia (Persero) | Q4273095 Pos Indonesia |  |  |
| brand-0053 | ninjaxpress.co |  |  |  | linked from https://www.ninjavan.co/ (Wikidata Q107272402 Ninja Van; App Store seller Ninja Logistics Pte Ltd) |
| brand-0054 | lionparcel.com |  | Q106616410 Lion Parcel |  |  |
| brand-0055 | telkomsel.com | PT TELEKOMUNIKASI SELULAR |  | Telekomunikasi Selular, PT |  |
| brand-0056 | telkom.co.id | PT Telekomunikasi Indonesia (Persero) Tbk |  |  |  |
| brand-0057 | im3.id | PT. Indosat Tbk |  |  |  |
| brand-0058 | xl.co.id |  | Q12485456 XL |  |  |
| brand-0059 | xlsmart.co.id |  | Q3482752 XLSmart |  |  |
| brand-0060 | axis.co.id |  |  | PT XL Axiata Tbk |  |
| brand-0061 | tri.co.id | PT Indosat TBK | Q20895775 Tri Indonesia |  |  |
| brand-0062 | smartfren.com | PT Smartfren Telecom Tbk | Q3476312 Smartfren |  |  |
| brand-0063 | pajak.go.id | Direktorat Jenderal Pajak | Q3909179 Direktorat Jenderal Pajak, Kementerian Keuangan |  |  |
| brand-0064 | coretaxdjp.pajak.go.id | Direktorat Jenderal Pajak |  |  |  |
| brand-0065 | kemenkeu.go.id | KEMENTERIAN KEUANGAN REPUBLIK INDONESIA | Q12490741 Kementerian Keuangan |  |  |
| brand-0066 | kemensos.go.id |  | Q11046702 Kementerian Sosial |  |  |
| brand-0067 | cekbansos.kemensos.go.id |  |  |  | host under kemensos.go.id, which is confirmed |
| brand-0068 | bpjs-kesehatan.go.id | BPJS Kesehatan | Q12472745 BPJS Kesehatan |  |  |
| brand-0069 | bpjsketenagakerjaan.go.id | BPJS Ketenagakerjaan |  |  |  |
| brand-0070 | ojk.go.id | Otoritas Jasa Keuangan | Q17051470 Otoritas Jasa Keuangan |  |  |
| brand-0071 | bi.go.id | Bank Indonesia | Q1906161 Bank Indonesia |  |  |
| brand-0072 | komdigi.go.id | Kementerian Komunikasi dan Digital Republik Indonesia |  |  |  |
| brand-0073 | kemendagri.go.id | KEMENTERIAN DALAM NEGERI REPUBLIK INDONESIA | Q6867142 Kementerian Dalam Negeri |  |  |
| brand-0074 | dukcapil.kemendagri.go.id | KEMENTERIAN DALAM NEGERI REPUBLIK INDONESIA |  |  |  |
| brand-0075 | imigrasi.go.id |  | Q3957044 Direktorat Jenderal Imigrasi |  |  |
| brand-0076 | bkn.go.id | Badan Kepegawaian Negara | Q11045064 Badan Kepegawaian Negara |  |  |
| brand-0077 | sscasn.bkn.go.id | Badan Kepegawaian Negara |  |  |  |
| brand-0078 | kemnaker.go.id | Ministry of Manpower | Q11046949 Kementerian Ketenagakerjaan |  |  |
| brand-0079 | kemenag.go.id | Kementerian Agama Republik Indonesia | Q12490738 Kementerian Agama |  |  |
| brand-0080 | kemlu.go.id | Kementerian Luar Negeri Republik Indonesia | Q12490747 Kementerian Luar Negeri |  |  |
| brand-0081 | beacukai.go.id |  | Q12481590 Direktorat Jenderal Bea dan Cukai, Kementerian Keu |  |  |
| brand-0082 | kemendikdasmen.go.id | Pusat Data dan Teknologi Informasi (PUSDATIN) Kemendikdasmen RI | Q12490749 Kementerian Pendidikan Dasar dan Menengah |  |  |
| brand-0083 | pln.co.id |  |  | PLN (PERSERO), PT (layanan.pln.co.id) |  |
| brand-0084 | pertamina.com |  | Q1641044 Pertamina |  |  |
| brand-0085 | mypertamina.id |  |  | PT.Pertamina(Persero) |  |
| brand-0086 | kai.id | PT. KERETA API INDONESIA (PERSERO) | Q111449895 Coworking Space Stasiun Gubeng; Q2745027 Kereta A |  |  |
| brand-0087 | traveloka.com |  | Q25455665 Traveloka |  |  |
| brand-0088 | tiket.com |  | Q24283864 Tiket.com |  |  |
