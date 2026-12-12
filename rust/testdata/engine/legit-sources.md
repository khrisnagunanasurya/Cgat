# Sources and method for brands-seed.tsv and legit.tsv

Date: 2026-11-29. Files: `brands-seed.tsv` (87 brands incl. 2 family rows) and `legit.tsv` (894 rows after verification; the collector wrote 898).

## Sources and licences

| Source | URL | Licence or terms | Used for |
|---|---|---|---|
| Brands' own sites, government sites | each `evidence_url` in brands-seed.tsv | Public pages fetched for verification only; no text copied beyond page titles. Domain names are facts. | Brand domains, links on those pages (brand_real) |
| Google Play listings | `https://play.google.com/store/apps/details?id=...` as named in evidence_url | Public pages read only for the developer-website field | Second source for BCA, BRI, BNI, Mandiri, BSI, BTN, Permata, Jago, DANA, TikTok |
| Wikidata, property P856 (official website) | https://query.wikidata.org/sparql | CC0 1.0. Redistributable. | near_neighbours, id_popular (go.id, ac.id, sch.id, or.id, co.id), idn_legit, free_hosting_legit, plain_http_and_ports |
| Majestic Million | https://downloads.majestic.com/majestic_million.csv | Creative Commons Attribution 3.0 Unported (stated on https://majestic.com/reports/majestic-million; licence https://creativecommons.org/licenses/by/3.0/). Redistributable with attribution. Rows were selected and filtered as described below, not copied whole; each row's `source` column names Majestic Million and the global rank. | id_popular, global_popular, token_inside_word, scam_word_legit |
| Public Suffix List | https://publicsuffix.org/list/public_suffix_list.dat | MPL-2.0 | Only to compute registrable domains. No rows copied. |
| Phishing.Database (ACTIVE domains) | https://github.com/Phishing-Database/Phishing.Database | MIT | Only to drop hosts: any row whose host or registrable domain appears in it was removed. The listed hosts were never opened. |
| Tranco top 1M | https://tranco-list.eu/top-1m.csv.zip | No licence stated for the list itself, and it is built partly from Cloudflare Radar (CC BY-NC 4.0), Majestic (CC BY 3.0), CrUX (CC BY-SA 4.0), Cisco Umbrella. Terms do not clearly allow redistribution, so no Tranco row was copied. | Not used. It had 4,543 hosts ending in .id (2,660 under co.id, ac.id, go.id, sch.id, or.id, web.id or my.id). A human can decide whether to use it. |
| URLhaus (abuse.ch) | https://urlhaus.abuse.ch/downloads/hostfile/ | Export now needs an Auth-Key (HTTP 410). Not downloaded. | Not used as an exclusion list. |

## How each group was gathered

- **brand_real (361 rows).** Each seed domain's root (and its www host if it answered). Plus links taken verbatim from the brand pages fetched on 2026-11-29: hosts and paths under the brand's own registrable domain, preferring login, account and internet-banking pages, up to 5 per domain. Asset files (js, css, images) were dropped, and so were http links. The link's page is named in `source`.
- **near_neighbours (126 rows).** All registrable domains under Indonesian endings (co.id, ac.id, go.id, or.id, sch.id, web.id, id) taken from Wikidata P856 for entities in Indonesia (P17 = Q252), plus the seed domains. Pairs kept when their first labels were 1 edit apart (labels up to 5 letters) or up to 2 edits apart (longer), or shared a hyphen-separated word of 4+ letters. Pairs of the same Wikidata item were dropped. Both members had to answer over HTTPS. Quotas per ending keep banks, universities, ministries and companies in the mix. bri.co.id and bni.co.id (1 edit) sit in brand_real because they are in the seed; bsi, bri, bni, btn are also close pairs.
- **token_inside_word (63 rows).** Majestic top 60,000 domains whose first label contains a seed brand token (or the listed words dana, tri, xl, pos, mega, grab, ...) inside a longer word and not as a whole token (split on hyphens and digits), up to 3 per token. Excluded: labels that are token plus a scam word, adult or gambling words, and seed domains. Rule is stated per row in `why_tricky`.
- **id_popular (124 rows).** Majestic Million rows with an Indonesian ending (id, co.id, ac.id, go.id, sch.id, or.id and so on), top-ranked first, and Wikidata P856 sites under go.id, ac.id, sch.id, or.id and co.id. Shorteners (for example s.id) were dropped.
- **global_popular (66 rows).** Majestic top 700 without adult, gambling and short-link hosts, one per name, plus account hosts (accounts.google.com, account.apple.com, account.microsoft.com, id.atlassian.com) found as links on the fetched homepages of large services.
- **idn_legit (59 rows).** Wikidata P856 hosts that are not pure ASCII or contain xn--, kept only if they have no ß, ς, ZWJ or ZWNJ, no Latin mixed with Cyrillic or Greek in one label, no adult or gambling words, and they answered over HTTPS in punycode form. Round-robin across scripts (Cyrillic, Han, Hebrew, Thai, accented Latin and others). `input` and `host` are in Unicode form; the punycode is in `why_tricky`. Majestic IDN rows were not used: the sample was full of spam and casino names.
- **free_hosting_legit (26 rows).** Wikidata P856 pages on github.io, web.app, blogspot.com, vercel.app, pages.dev that returned HTTP 200, with no brand token and no scam word in the host or path. Wikidata has few web.app, vercel.app and pages.dev entries, hence the small count.
- **scam_word_legit (32 rows).** Majestic domains containing login, promo, claim, verify, giveaway, gratis or bonus, picked by hand from the candidate list because only recognisable real services were kept (rank is not proof of legitimacy: the same list holds casino sites). Plus login hosts found as links on fetched homepages (login.yahoo.com and similar). Brand login and promo URLs (promo.bca.co.id, mybca.bca.co.id/auth/login, ojk.go.id login pages, member.lazada.co.id/user/pure-login) are in brand_real.
- **plain_http_and_ports (37 rows).** Two kinds. (a) https on an unusual port, from Wikidata P856 entries that answered on 2026-11-29. (b) institution sites (ac.id, go.id, sch.id, or.id, desa.id) where an https request failed and an http request answered without redirecting to https. http plus an unusual port in one row was left out on purpose: those are two weak signals and may legitimately warn.

## Row filters applied to every group

Rows were dropped when the host or its registrable domain appears in Phishing.Database ACTIVE, when the name matched an adult, gambling, piracy or hacking word list, when the URL was a known short-link host, or when the site did not answer. A live answer shows that a name resolves, not that the site is harmless.

## Known gaps

- No row for sites.google.com: the host `sites.google.com` itself is listed in Phishing.Database (abused platform), so the hard rule against feed hosts removed all of its candidates. pages.dev has one Wikidata entry.
- No legitimate example was found for the scam words hadiah, undian, klaim and verifikasi. The only Indonesian-word hosts were brand subdomains (promo.*, login pages), which are in brand_real.
- Regulators (OJK, Bank Indonesia, Komdigi, Polri, indonesia.go.id) blocked or failed automated fetches, so no regulator directory backs the brand rows.
- Wikidata and Majestic are not vetted for current ownership. A domain that was legitimate in the source may have lapsed and been re-registered; rerun the liveness and feed filter before each release.

## Verifier edits (2026-11-29)

- Removed legit-0890 (its registrable domain smkn1blitar.sch.id is listed in Phishing.Database) and legit-0671, legit-0777, legit-0860 (the cited Wikidata organisation has a dissolved date).
- 35 rows now have expect `open`: 34 sit one or two edits from a protected domain, which the plan lists as a strong signal with no exemption for real neighbours, and blogspot.com is itself a public suffix. Their must_not stays dangerous.
- The source text of 7 near_neighbours rows now says that the Wikidata statement names a subdomain.
- brands-seed.tsv: all 88 domains were confirmed against a second source (certificate organisation, Wikidata, App Store listing, or a link or redirect from a confirmed host). The token "kai access" was removed.
- Scripts: `scripts/verify/` in this folder. Details in VERIFICATION.md.

## Brands left out of brands-seed.tsv

No fetch on 2026-11-29 confirmed a domain for these, so they have no row. Their domains are expected to exist. Add each one once a second party ties the domain to the organisation (doc 12, TEST-11).

- Maybank Indonesia (maybank.co.id), Panin, UOB Indonesia (empty index page), KB Bukopin (certificate mismatch), BTPN (btpn.com does not resolve)
- Bank DKI / Bank Jakarta (403 from its firewall), Bank Aceh (timeout), Bank Muamalat (captcha), Bank Neo Commerce (504), BJB (maintenance page only)
- Livin (livin.co.id does not resolve), indosat.com (does not resolve), Prakerja (404 at the root), Polri (certificate chain error, then 403)

Also not built: a short-link set. Short-link hosts (bit.ly, s.id, wa.me, t.me, forms.gle and similar) were kept out of legit.tsv because the plan treats a short link as suspicious unless the reveal step handles it. No legitimate example was found for the scam words hadiah, undian, klaim and verifikasi.
