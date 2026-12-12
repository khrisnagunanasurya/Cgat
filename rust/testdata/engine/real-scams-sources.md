# real-scams sources

Fetch time for every feed file: 2026-11-29, about 19:47 UTC. Raw files (221 MB) are not in the repo; the scripts read them from `$CORPUS_WORK/downloads/<source>/`. Matching and sampling scripts: `scripts/build.py` and `write.py`. Rows in `real-scams.tsv` come from one source only (Phishing.Database). The numbers below were counted by the same matcher the file header describes.

## Phishing.Database (committed)
- URL: https://github.com/mitchellkrogza/Phishing.Database (files `phishing-links-ACTIVE.txt`, `phishing-domains-ACTIVE.txt`, fetched from raw.githubusercontent.com, master branch).
- Licence: MIT. LICENSE file: "Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions: The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software." Copyright (c) 2018-2025 Mitchell Krog, Nissar Chababy, Phishing.Database Contributors. The notice is kept in the file header, and the full licence text is in `LICENSE-Phishing.Database.txt`, copied on 2026-12-05 from https://raw.githubusercontent.com/Phishing-Database/Phishing.Database/master/LICENSE.
- Total rows: 789,054 lines in links, 392,178 in domains; 752,716 unique valid hosts after merging (links first, then domains for hosts not already seen; ftp links and userinfo URLs skipped).
- Matched Indonesian tokens: 38,680 hosts; 3,865 of them match something other than the generic word "login".
- Committed: 3,237 Indonesia-relevant rows (capped at 3 per registrable domain, "login" capped at 150) and 330 general-sample rows. Total 3,567. The collector wrote 3,492 and 3,822; the verifier removed 255 rows (see the end of this file).
- Decision: the rows stay in this repository under the MIT grant, with the full notice kept. Open doubt: the lists aggregate third-party reports and the repo does not say which upstream terms apply; the MIT grant is the only licence stated. No `.apk` links exist in this feed (0 rows).

## URLhaus by abuse.ch (not copied, no data)
- URL: https://urlhaus.abuse.ch/downloads/csv_recent/ and /downloads/text_online/.
- Terms: CC0 (known from abuse.ch, not re-checked on a page today). Both URLs returned HTTP 410: "Since 21 October 2026, abuse.ch file exports need an Auth-Key." Free key from https://auth.abuse.ch/ was not obtained (needs an account).
- Rows: 0 fetched, 0 committed. This is why the file has no apk_download rows. A human with a key can add them.

## abuse.ch ThreatFox (not copied, no data)
- URL: https://threatfox.abuse.ch/export/csv/domains/recent/. HTTP 410, same Auth-Key message. 0 rows fetched, 0 committed.

## OpenPhish community feed (not copied)
- URL: https://raw.githubusercontent.com/openphish/public_feed/refs/heads/main/feed.txt; terms https://openphish.com/terms.html.
- Terms: "You agree not to use any part of the Services for any commercial purposes, including, but not limited to, security operations, threat intelligence, detection, enrichment, product development..." and "you agree not to license, sell, rent, lease, transfer, assign, distribute, display, disclose, create derivative works or otherwise make all or any portion of the information obtained through the Services available to any third party."
- Total rows: 300. Rows matching Indonesian tokens: 1. Committed: 0. Redistribution is not allowed.

## Phishing Army (not copied)
- URL: https://phishing.army/download/phishing_army_blocklist.txt; terms https://phishing.army/license/.
- Terms: "It does not grant, transfer or sublicense any rights belonging to the independent upstream data providers." The upstreams include PhishTank, OpenPhish, CERT.PL, Phishunt, urlscan.io and others, and users must "review the terms of every upstream source". Free for personal use; the list header says commercial users are responsible for upstream terms. Mixed upstream terms (OpenPhish forbids redistribution) mean redistribution is unclear.
- Total rows: 146,823 domains (feed header Entries). Matching Indonesian tokens: 261. Committed: 0.

## CERT Polska warning list (not copied)
- URL: https://hole.cert.pl/domains/v2/domains.txt (index https://hole.cert.pl/domains/).
- Terms: no licence statement found on the index or the cert.pl page I could reach (the cert.pl posts page I tried returned "Page not found"). Absence of terms is not permission.
- Total rows: 127,825 domains. Matching Indonesian tokens: 103. Committed: 0.

## phishunt.io (not copied)
- URL: https://phishunt.io/feed.txt (site https://phishunt.io/). The page says "Free phishing websites & domains feed (TXT/JSON/CSV)". The Terms page link (/terms) returned 404 and no licence was found. "Free" access is not a redistribution grant.
- Total rows: 832 URLs. Matching Indonesian tokens: 48. Committed: 0. Six lines mention "apk" somewhere (not checked as .apk links).

## PhishTank (skipped)
- Not fetched: a download needs an application key. 0 rows.

## Indonesian-specific feeds or repositories (none usable found)
- GitHub repository search (queries on phishing, apk, scam, pinjol with "indonesia", via api.github.com search, 2026-11-29) found only student projects, classifiers and demo apps (for example crawlers and BERT smishing detectors). None was a feed of scam hosts with a clear data licence, so none was downloaded. The `idrepo` scratch folder is empty. Komdigi's lists are not published as open data that I found.

## Other data fetched (not scam rows)
- Public Suffix List, https://publicsuffix.org/list/public_suffix_list.dat (MPL-2.0), used only to compute registrable_hint. Raw copy in `downloads/psl/`.

## Verifier edits (2026-11-29)

- Every row was traced to the raw feed file it names (exact line match). None failed.
- Removed 253 rows whose matched token of 4 letters or fewer (bca 95, xl 82, tri 17, pos 14, dana 10 and others) sits only inside a mixed letter-and-digit string such as a hash, never as a clean token. They were not Indonesian-brand rows.
- Removed 2 rows on a protected brand's own domain (awareness.pln.co.id, e.sicepat.com): the plan never flags those domains, so they cannot count toward recall.
- Emptied registrable_hint on 44 IP-address rows (it held the last two octets).
- Scripts: `scripts/verify/` in this folder (check2_scams.py, check2b_blob.py, fix2_scams.py). Details in VERIFICATION.md.

## Scrubbed

Phishing links often carry the address, session or account id of the person they were sent to. The `input` cell of 177 rows was edited as text so it holds no third party's data:

- Every email address, plain or percent-encoded, became `x@example.invalid`.
- Every query value of 8 or more characters became `x`, or `x@example.invalid` if it held an address. A query value is what follows `=` in a part after `?` or `#`, or a whole part with no `=`; `&name=value` and `;name=value` pairs inside the path count too. A value that is an IPv4 address was replaced at any length. Shorter values such as `lang=en` or `page=2` stay, because they cannot single anyone out.
- A parameter name of 25 or more characters, or with 3 digits in a row, became `x`, because a padded base64 token (`abc...=`) parses as a name.
- Empty values were left alone.
- A path segment became `x` when it is an IPv4 address, holds a UUID, or has a piece (split at any character other than letters, digits, `+` and `=`) that is 20 or more hex characters or 24 or more characters mixing letters and digits. These are kit folders, tokens and encoded addresses. A file extension stays, so `/token/<hex>.html` became `/token/x.html`. Readable slugs such as a product name with a model number stay.
- In scam-2129 the segment before an encoded address held that address's local part, a person's name, so it became `x` as well. `check1_format.py` can't detect this kind of segment.
- In scam-0339 and scam-0340 a 23-character random segment, just under the check's 24-character limit, became `x` by hand.

Ids and every other cell are unchanged (TEST-1, TEST-2), so `matched` and `category` still say how a row was picked. In 21 rows the matched token sat only inside a replaced value or segment, so their `input` no longer contains it: scam-0018, scam-0185, scam-0337, scam-0345, scam-0651, scam-0653, scam-1169, scam-1193, scam-1545, scam-1556, scam-1613, scam-1946, scam-1954, scam-2097, scam-2129, scam-2131, scam-2310, scam-2467, scam-2536, scam-3205 and scam-3379. The edited rows no longer match the raw feed line by line, so `check2_scams.py` will report them if it is run again.

`scripts/verify/check1_format.py` exits 1 on any email address, query value, parameter name or path segment in a `real-scams.tsv` cell that breaks the rules above, and the `rust` CI job runs it. It reads only the files in this folder, so it runs from a plain checkout with no downloads. No host was opened (TEST-9).
