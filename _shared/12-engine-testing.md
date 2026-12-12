# 12 · Engine testing
> Status: draft for review · Corpus built and verified 2026-11-29 · Applies to: the `rust/` workspace, `:engine`, the list pipeline

This doc says how the Rust engine is tested: which test sets exist, the files that hold their cases, what blocks a release and what is only tracked. The cases are in `rust/testdata/engine/` (5,762 rows in six files plus the vendored browser test data). The engine's parse step exists (2026-12-03), so the TEST-3 files run on every `cargo test`; no other case has run against the engine yet. QA-15 (doc 10) lists the plan's gates and RUST-17 (doc 08) owns fuzzing and sanitisers; this doc owns the corpus and the harness.

Tags: `[Plan]` required by the build plan · `[Our call]` our decision or inference · `[Verify]` not trusted until the engine exists and the check has run.

## What is in the corpus

| File | Rows | What it tests | Expectation |
|---|---|---|---|
| `wpt/urltestdata.json`, `toascii.json`, `IdnaTestV2.json` | 915, 87 and 2,676 objects | The engine reads a URL as browsers do | The file's own expected values |
| `parser.tsv` | 532 | Our own trick URLs: fullwidth letters, ideographic dots, backslashes, userinfo, hex and decimal IPs, percent-encoded hosts, odd schemes | Parse result, host, port and what the engine does next: 353 check, 67 refuse, 112 suspicious |
| `lookalikes.tsv` | 642 | Synthetic lookalikes and signal cases on 13 brand domains | 66 dangerous, 432 suspicious, 144 safe |
| `context.tsv` | 37 | Verdicts that depend on more than the URL text: a blocklist entry, domain age, a DNS answer, a short-link reveal, a remembered site | 12 dangerous, 14 suspicious, 11 safe |
| `legit.tsv` | 894 | Real sites that must stay safe | 859 safe, 35 open; none may be dangerous |
| `real-scams.tsv` | 3,567 | Real phishing hosts and URLs from one public feed | Recall: the share that comes out at least suspicious with an empty blocklist |
| `brands-seed.tsv` | 90 (88 domains) | The protected brands and their real domains; the other files are built from it | Input data, not cases |

`VERIFICATION.md` in the same folder records the independent check of every file: what was examined, what failed and what was fixed. `real-scams-sources.md`, `legit-sources.md` and `cases-sources.md` hold the sources and licences; the licence texts sit beside the files they cover, and [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) lists them. `scripts/` holds the code that built and checked the files.

## Rules

### TEST-1 · Cases are data files, read by one harness `[Our call]`
Every case is a row in a file, and the Rust tests are loops over those files. `rust/crates/cgat-core/tests/` gets one test per file. A test collects every failing row and prints the ids at the end, so one run shows the whole damage. Adding a case means adding a row; no Rust changes. The corpus lives in `rust/testdata/engine/` so the crate's tests reach it by a relative path. **Why:** the weekly red-team job and the recall job add cases by machine, and a row is easier to review than a test function. The same files can later feed the iOS engine build.

### TEST-2 · One row format, and ids never change `[Our call]`
Every `.tsv` file is UTF-8, tab-separated, with a `#` comment header that states the date, the source, the licence and the columns. The first line without `#` is the column header. Ids (`par-0171`, `look-0055`) are stable: a removed row leaves a gap, and no row is renumbered. Invisible, control and format characters in an `input` cell are written `\u{XXXX}` and the harness decodes them before the engine sees them. `check1_format.py` checks the format and runs in CI on every change to the folder. **Why:** an issue or a commit that names `look-0055` has to mean the same row a year later, and a zero-width joiner pasted raw into a file is lost by the first editor that touches it.

### TEST-3 · Browser parity is measured against the vendored WPT files `[Plan]`
The plan's gate is a 100% match. The reference is `wpt/`, a byte-for-byte copy of web-platform-tests at commit `7171919f`, plus `parser.tsv`. Node is only the tool that computed `parser.tsv`; where Node and WPT disagree, the rows follow WPT. They disagree on one class: Node v24.19.0 fails an all-ASCII host with an `xn--` label that is not valid Punycode, and WPT passes it through lowercased (14 rows between par-0171 and par-0186, each marked in its note). The harness runs each file by WPT's own runner rules: urltestdata cases with a base URL are skipped because the engine reads absolute links only, and an empty IdnaTestV2 input is skipped as WPT skips it. The skipped counts are pinned in the test, so a silent skip fails. **Why:** the plan says "exactly as browsers do", and WPT is what browsers test against. **Consequence:** browsers open a host such as `xn--bca.co.id`. The url crate cannot read it, and since 2026-12-04 the engine blocks it before any later step (below); the lookalike step decodes Punycode only for valid `xn--` labels.

First run, 2026-12-03, with `url` 2.5.9 and `idna_adapter` 1.2.2: every case matches except that same class, which the url crate fails as Node does. The URL Standard returns an ASCII domain lowercased "regardless of Unicode ToASCII's outcome, due to web compatibility", so the crate is behind the spec here. The class holds 8 urltestdata objects (one is `file://xn--/p`), 7 toascii inputs, 757 IdnaTestV2 inputs and the 14 `parser.tsv` rows; 342 urltestdata objects and 1 IdnaTestV2 input are skipped. Each count is pinned, and any other difference fails. The owner accepted the class as the one exception to the plan's 100% on 2026-12-04 and asked that such a link be blocked: the engine returns the verdict `BrokenXn` (1) for an http or https link whose host is ASCII, has an `xn--` label and fails ToASCII, and the app shows the block screen. It finds the host by the URL Standard's main rules: tabs and newlines dropped, the slashes, the last `@`, the port, and percent escapes decoded. The harness requires that verdict for every http or https case of the class; `file://xn--/p` stays refused. A real international domain such as `müsch-ahr.de` is not in the class and goes on to the checks, and a test asserts that no `legit.tsv` row is blocked. The same run moved par-0391 `https://aא.com/` to failure: Node passes it, but the URL Standard runs ToASCII with CheckBidi on and the label breaks the Bidi rule (`VERIFICATION.md`).

### TEST-4 · Each row states the verdict the plan requires, and how far the plan decides it `[Plan]` `[Our call]`
`lookalikes.tsv` and `context.tsv` carry `expect` (the verdict the rule gives) and `expect_min` (the weakest acceptable verdict). They differ on 82 lookalike rows where the plan leaves a weight, a threshold or a choice open, and the note says which. The gate is `expect_min`: a row fails when the verdict is weaker than `expect_min`, and a safe row fails when the verdict is anything but safe. Rows that meet `expect_min` but not `expect` are counted and printed. When a decision is made, raise `expect_min` on its rows in the same commit. **Why:** a test that fails on an undecided question gets switched off, and one that hides the question lets it ship undecided.

### TEST-5 · Zero dangerous verdicts on `legit.tsv`, and the warning rate is tracked `[Plan]`
Any dangerous verdict on any of the 894 rows blocks the release. The 859 `safe` rows must come out safe. The 35 `open` rows assert only "not dangerous": 34 are real Indonesian sites one or two edits from a protected domain (`bnn.go.id` and `bsn.go.id` from `bkn.go.id`, `kemendag.go.id` from `kemenag.go.id`), which the plan's own edit-distance rule warns on. The plan's second number, warnings on fewer than 1 site in 1,000, cannot be measured on 894 rows; it needs the top-million run (TEST-10). **Why:** the no-override block must never hit a real site, and the plan gates on exactly that.

### TEST-6 · Real-scam recall is a number per category, tracked and never a per-row gate `[Plan]` `[Our call]`
The harness runs `real-scams.tsv` with an empty blocklist and lookups off, and reports the share at least suspicious, in total and per `category` (brand in subdomain 1,417, brand plus word 1,315, brand in path 358, free hosting 205 and seven smaller ones). The first run sets the baseline. After that the plan's rule applies: a drop blocks the release. We read "a drop" as more than 2 percentage points below the last release, in total or in any category with 100 rows or more. No single row is asserted. **Why:** the rows were picked by token match and not confirmed by a person, so some are dead pages or not Indonesian scams ("gratis" is also Spanish, "Paket" German). A share is meaningful where a single row is not.

### TEST-7 · The committed scam set is a frozen regression set; the weekly set is separate `[Plan]` `[Our call]`
`real-scams.tsv` is a snapshot of 2026-11-29 and does not grow by itself. The plan's weekly recall job collects fresh links, runs them through the engine, and records two numbers: recall on the week's links and how long the list took to add them. It appends to a dated file per week and never edits the frozen set. **Why:** a set that changes every week cannot tell an engine regression from a change in what scammers send. The frozen set answers the first question and the weekly set the second.

### TEST-8 · A real sample enters the repo only with a licence that allows it, and never enters the APK `[Our call]`
A row from an outside source is committed only when the source's terms allow redistribution, and its file header names the source, the licence and the fetch date. One feed passed: Phishing.Database (MIT). OpenPhish and Phishing Army forbid redistribution, CERT Polska and phishunt state no terms, and URLhaus and ThreatFox now need a key; their rows were counted and not copied. Majestic rows keep their CC BY 3.0 attribution in the `source` column. The corpus is test data: no build packages it, and `rust/testdata/` stays outside every Android source set. **Why:** everything committed here is published with the source code, so every row has to be redistributable under its source's terms.

### TEST-9 · Nobody opens a scam link, by hand or by machine `[Our call]`
Collectors and tests read feed files as text. No job resolves, fetches or probes a host from `real-scams.tsv` or from a raw feed, and the engine tests run with the network off (the harness uses fixtures from `context.tsv` for anything a lookup would answer). Scripts that read downloaded files run Python with `-I`. **Why:** fetching a phishing page from a CI runner or a developer laptop tells the attacker who is looking, and some of these hosts serve malware.

### TEST-10 · The plan's larger sets are generated in CI and never committed `[Plan]` `[Our call]` `[Verify]`
Three of the plan's sets are too large or too restricted to keep in git:
- **dnstwist permutations of every protected domain.** A CI job generates them offline from `brands-seed.tsv` and applies the lookalike gate. `lookalikes.tsv` stays as the reviewed, hand-checked sample on 13 domains.
- **The top million sites.** Majestic Million (CC BY 3.0) is downloaded in CI and run for the two false-positive numbers. Tranco's terms do not clearly allow redistribution, so it is not used.
- **The 5-million-entry list.** Generated from a fixed seed at test time (QA-15) for the speed benchmark and for the plan's property test: every entry in the list is found, and 10 million random names are not.

**Why:** a 5-million-entry fixture is 35 MB, and the permutations change whenever a brand is added.

### TEST-11 · The brand seed is evidence-backed, and a brand without evidence does not ship `[Our call]`
Each of the 88 domains in `brands-seed.tsv` was confirmed twice by different agents with different sources: the collector used the brand's own pages and Google Play listings, the verifier used the organisation named in the site's TLS certificate, Wikidata and App Store listings. A new brand needs a second party that ties the domain to the organisation before its row is added. Fourteen brands and domains were left out because no fetch confirmed them (Maybank Indonesia, Panin, Bank DKI and others, listed in `legit-sources.md`). **Why:** a wrong domain in this file makes the engine protect the wrong site, or block the real one as a lookalike of it.

### TEST-12 · The engine's skeleton data and the corpus must use the same Unicode version `[Our call]` `[Verify]`
The dangerous rows in `lookalikes.tsv` were computed from `confusables.txt` 18.0.0. A test asserts the Unicode version the engine's skeleton code was built from, and fails when it differs from the version in the file's header. **Why:** an engine crate that bundles an older table would miss some mappings, and those rows would fail for a reason that looks like a logic bug.

## Setup

Started 2026-12-03: `corpus.rs`, `json.rs`, `parity_wpt.rs` and `parity_tricks.rs` exist as modules of `tests/it/` (STRUCT-10); the rest is still the plan below.

```
rust/
  testdata/engine/            # this corpus
  crates/cgat-core/tests/
    corpus.rs                 # shared: read a .tsv, decode \u{XXXX}, collect failures
    parity_wpt.rs             # wpt/*.json            gate: 100%
    parity_tricks.rs          # parser.tsv            gate: 100%
    lookalikes.rs             # lookalikes.tsv        gate: expect_min
    context.rs                # context.tsv           gate: expect_min, must_not
    false_positives.rs        # legit.tsv             gate: zero dangerous
    recall.rs                 # real-scams.tsv        prints shares; compares with baseline
    recall-baseline.tsv       # written by a release, read by recall.rs
```

The harness has no dependency. `json.rs` is a small JSON reader for the WPT files: serde_json refuses the two lone surrogate escapes in `IdnaTestV2.json`, and the reader turns them into U+FFFD, which is what a browser's `new URL()` receives. The `.tsv` files are read with the standard library.

Harness defaults, the same in every file unless a `context.tsv` row sets otherwise: the blocklist is empty, lookups are off, the link did not arrive from a messaging app, and the "domain missing from the well-known filter" signal is neutral. The last one matters: without it every synthetic name and every small real site starts with one weak signal.

To rebuild or re-check the files, the scripts take two folders from the environment: `CORPUS_WORK` (downloads; default `work`) and `CORPUS_OUT` (this folder; default the current directory). The raw feed files are 221 MB and are not in the repo; `real-scams-sources.md` gives each URL and fetch time. `parser.tsv` and `lookalikes.tsv` were corrected by the verifier after generation, so re-running their generators loses those corrections (see Open questions).

## How we check it

| Rule | Check | When |
|---|---|---|
| TEST-1, TEST-2 | `scripts/verify/check1_format.py` over every `.tsv` | Every change to the corpus |
| TEST-3 | `parity_wpt.rs`, `parity_tricks.rs`; pinned count of skipped base-URL cases | Every engine change |
| TEST-4 | `lookalikes.rs`, `context.rs` | Every engine change |
| TEST-5 | `false_positives.rs`; top-million run for the 1-in-1,000 number | Every engine change; top-million before a release |
| TEST-6, TEST-7 | `recall.rs` against `recall-baseline.tsv`; weekly job for fresh links | Every engine change; weekly |
| TEST-8 | Review: every new outside row names source, licence and date in its file header | Every change to the corpus |
| TEST-9 | Engine tests run with no network; review of any new collector script | Every engine change |
| TEST-10 | dnstwist job, top-million job, generated-list benchmark and property test | Before a release; benchmark on a device (doc 03) |
| TEST-11 | Review: a new brand row cites a second-party source | Every change to `brands-seed.tsv` |
| TEST-12 | Version assertion in `lookalikes.rs` | Every engine change |

TEST-3's two tests run on every `cargo test` since 2026-12-03; none of the other checks has run against an engine. Before that, the verification pass over the data itself removed 259 rows, corrected about 160 and added 49 (`VERIFICATION.md`).

## Open questions

### Changes to the plan
- **The plan's lookalike gate has no room for undecided rows.** "The rest are at least suspicious" assumes every rule is settled. 82 rows depend on a decision the plan has not made, so TEST-4 gates on `expect_min` until each is made.
- **The plan's edit-distance rule warns on real Indonesian sites.** 34 real sites sit one or two edits from a protected domain. The plan exempts only protected brands. It needs a minimum label length, a well-known-filter exemption for warnings, or a list of known neighbours.
- **A blocklist built by registrable domain would block 45 legitimate domains.** The feeds list hacked subsites and user pages under `itb.ac.id`, `google.com`, `whatsapp.com` and 42 others. The pipeline has to list such entries by host or URL prefix, and the pipeline's own tests should use that list of 45 as a fixture.
- **Recall "drop" needs a number.** TEST-6 proposes 2 percentage points.

### Decided by the owner on 2026-12-03
1. The 3,567 Phishing.Database rows stay in the repo. Confirmed on 2026-12-12: they stay with email addresses, opaque query values of 8 or more characters and opaque path segments replaced (see `rust/testdata/engine/real-scams-sources.md`), and the feed's full MIT notice is in `rust/testdata/engine/LICENSE-Phishing.Database.txt`.
2. Short or ordinary brand tokens (mega, jet, bi, bea, blu, pos, kai, tri, xl, axis, dana, jago, lion, ninja, allo, raya, octo, bima and the regional-bank place names) count only next to a second signal.
3. Sister domains of protected brands (`shopee.vn`, `lazada.co.th`, `hsbc.com`, `tiktokshop.com`) join the seed as the brand's own.
4. An identical skeleton is compared on both the registrable domain and the whole host, and either match blocks.
5. Userinfo on a home-network address, on a brand's own domain, and an empty userinfo (`https://@host/`) all warn.
6. `bansos` stays a weak scam word.

### Decided by the owner on 2026-12-04
1. The url crate's one difference from WPT is accepted as a pinned exception to the 100% gate, and a link in that class is blocked instead of ending "can't read" (TEST-3). Only a broken `xn--` label is blocked; a valid international domain goes on to the checks.

### Open decisions
1. **Does "missing from the well-known filter" count for small real sites** on plain http or an unusual port (37 rows)? It decides whether they warn.
2. **dana.id's certificate** names PT Aliansi Teknologi Indonesia while the App Store seller is PT Espay Debit Indonesia Koe. Wikidata and the App Store both give `dana.id`, so the row stays; you may know which company holds it.
3. **Two of the developer's own brands** have no domain in the seed. Both rows say TBD.

### Not covered by any case
- Real `.apk` download links (the feed has none; URLhaus and ThreatFox need a free abuse.ch key) and real short links (2 rows).
- The 5-hop and 5-second reveal limits, HEAD-to-GET fallback, relative `Location` values and request headers. Those need the proxy test in the app (QA-7), not URL rows.
- A check that runs past 2 seconds, an engine error, a DNS service that does not answer.
- Lookalikes for 71 of the 84 registrable seed domains; TEST-10's dnstwist job closes this.
- A short-link set, and legitimate sites that use the scam words hadiah, undian, klaim or verifikasi.
- OJK and Bank Indonesia directories could not be fetched, so no regulator list backs the bank rows.

### Verify in the first prototype build
- The Unicode version of the skeleton table the engine ships with.
- The first recall baseline, and whether any category is too small or too noisy to gate.
- That re-running the generators can be made safe: move the verifier's corrections into the generators, or freeze `parser.tsv` and `lookalikes.tsv` as hand-maintained files.

## Sources
- Build plan, "Testing and red-teaming", "How checking works", "Revealing short links safely" and "Speed targets and tests".
- [web-platform-tests, `url/resources`](https://github.com/web-platform-tests/wpt/tree/7171919fcff069da8967607ec3729a326542a851/url/resources), 3-Clause BSD.
- [Phishing.Database](https://github.com/Phishing-Database/Phishing.Database), MIT. Full notice: `rust/testdata/engine/LICENSE-Phishing.Database.txt`.
- [Majestic Million](https://majestic.com/reports/majestic-million), CC BY 3.0.
- [Wikidata](https://www.wikidata.org), CC0 1.0.
- [Public Suffix List](https://publicsuffix.org/list/), MPL-2.0.
- [Unicode confusables.txt](https://www.unicode.org/Public/security/latest/confusables.txt), UTS #39, version 18.0.0.
- `testdata/engine/VERIFICATION.md` and the three `*-sources.md` files for per-file detail.
