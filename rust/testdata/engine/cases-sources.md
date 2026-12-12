# Engine corpus: tools, data and regeneration

Date: 2026-11-29. Files in this folder:

| File | Rows | What it is |
|---|---|---|
| parser.tsv | 532 | Parser trick URLs; expectations computed by Node |
| lookalikes.tsv | 642 | Synthetic lookalike and signal cases with the verdict the plan's rules require |
| context.tsv | 37 | Cases that need a fixture (blocklist entry, domain age, watchlist, DNS answer, well-known filter, link source, short-link reveal, memory); written by the verifier |
| wpt/ | 3 JSON files | web-platform-tests URL data, vendored |

## Tools and data versions

- Node.js v24.19.0 (built-in WHATWG URL parser, `node:url`). MIT licence.
- Unicode confusables.txt, UTS #39 data version 18.0.0, file dated 2026-08-06, from
  https://www.unicode.org/Public/security/latest/confusables.txt. Used as a tool only; none of its rows are copied
  into the corpus. Terms: https://www.unicode.org/terms_of_use.html.
- web-platform-tests commit `7171919fcff069da8967607ec3729a326542a851` (3-Clause BSD).
- Python 3 (run with `-I`), standard library only. Skeleton function: NFD, map each code point through confusables.txt, NFD again (UTS #39 section 4).
- Plan rules: build plan tab1.md lines 111 to 171 and 491 to 527, logic.md lines 35 to 141.

## How each file was generated

Scripts are in `scripts/` in this folder. They read downloads from `$CORPUS_WORK/downloads/wpt` and `$CORPUS_WORK/downloads/confusables`.

1. wpt/: `curl` of `https://raw.githubusercontent.com/web-platform-tests/wpt/<sha>/url/resources/{urltestdata,toascii,IdnaTestV2}.json` and `.../LICENSE.md`, with `<sha>` from `git ls-remote https://github.com/web-platform-tests/wpt.git refs/heads/master`.
2. parser.tsv: `node gen_parser.js <out>`. The inputs are a hand-written list in the script (each tagged with a trick and a note). The script runs each through `new URL(input)` with no base and writes parse result, scheme, hostname, port, href. expect_engine follows the plan: http/https that parse are checked, other schemes refused, unparseable input suspicious. `common.js` holds the escaping rule and the script checks that decoding the escaped input returns the original string.
3. lookalikes.tsv: `python3 -I gen_lookalikes.py <out>` (fixed seed 20261129; output is byte-identical on rerun). Needs `skel.py` (confusables loader), `resolve.js` (Node parse of every URL) and the downloaded confusables.txt. The script builds each row by a stated rule, then validates it: homoglyph rows must have a parsed Unicode host whose skeleton equals the brand's and differs from the brand string; edit rows must have OSA distance exactly 1 or 2, not be a real brand, and not share a skeleton with any brand; token-negative rows must contain the brand text but not as a whole token and sit more than two edits from every brand. Rows failing validation are dropped (one was, and its line was removed from the script).
4. Re-run order: download, `node gen_parser.js`, `python3 -I gen_lookalikes.py`.

## Provenance of rows

- parser.tsv inputs and lookalikes.tsv rows are own work, dedicated CC0-1.0. They were derived by stated rules; no row comes from a threat feed, and no URL was fetched, resolved or probed.
- Expected values in parser.tsv come from Node, not memory. Expected verdicts in lookalikes.tsv come from the plan's rules, with the open decisions listed below.

## Open decisions the plan leaves (rows carry a lower expect_min)

- Invisible characters that UTS46 deletes (soft hyphen, ZWSP, word joiner, BOM) leave the brand domain itself after parsing. Suspicious only if the engine inspects raw text.
- ZWJ and ZWNJ in Latin labels make Node's parser fail, so those links end suspicious as unreadable; valid-context ZWNJ (Persian) parses.
- Joined brand and word with no separator (bcaverifikasi.com) is no whole-token match.
- Edit distance on 3-letter brands, minimum length, and whether the distance runs over the label or the full domain.
- "Many hyphens or digits" has no stated threshold; scam word location (host or path); repeated scam words as one or several signals.
- The "domain missing from the well-known filter" weak signal applies to every synthetic name; the corpus assumes the harness neutralises it.
- Whether plain http, a port or a scam word still count on a home-network address; whether subdomains of a brand domain inherit its status; .apk match case and query handling; user-content and tunnel hosts beyond the ones the plan names.

## Verifier edits (2026-11-29)

- parser.tsv: Node v24.19.0 reproduces 518 of 532 rows. The other 14 (par-0171 to par-0186, all-ASCII hosts with an xn-- label that is not valid Punycode or IDNA) now follow the vendored WPT files, which pass such hosts through lowercased; Node fails them. The rule was checked against 1,014 all-ASCII inputs in toascii.json and IdnaTestV2.json with no exception. Regenerating parser.tsv with `gen_parser.js` on this Node version would undo the change.
- lookalikes.tsv: 58 rows changed (each has "Verifier:" in its note) and 12 rows added (look-0631 to look-0642: the plan's two own examples and offline unwrap of google.com/url?q= and l.facebook.com/l.php?u=). Regenerating with `gen_lookalikes.py` would undo both.
- context.tsv is generated by `scripts/verify/add8_cases.py`.
- Details in VERIFICATION.md.
