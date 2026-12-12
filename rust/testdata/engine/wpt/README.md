# web-platform-tests URL data (vendored)

Fetched 2026-11-29 from https://github.com/web-platform-tests/wpt at commit
`7171919fcff069da8967607ec3729a326542a851` (master at fetch time), path `url/resources/`. Files are byte-for-byte copies.

| File | Cases | Purpose |
|---|---|---|
| urltestdata.json | 915 objects | WHATWG URL parsing: input, optional base, expected href, protocol, host, hostname, port, pathname, search, hash, or `failure`. The browser-parity gate ("100% match") runs the engine's parser over these. |
| toascii.json | 87 objects | Host to ASCII (UTS #46, non-transitional): input and expected punycode output, or null on failure. |
| IdnaTestV2.json | 2676 objects | JSON form of Unicode's IdnaTestV2.txt: source, expected toUnicode/toAsciiN results and status codes. The file header says it was generated with --exclude-ipv4-like, --exclude-std3 and --exclude-bidi. |

SHA-256: urltestdata.json `24b83b7d2f1b29d041822c8b055c94f961caa7a284eaf019d0d5e040d7bd4bef`,
toascii.json `644eba9d5b593df8095cfa307222f3014542ff9cc02d555f8e5660059d80470f`,
IdnaTestV2.json `84de621e5239676e59e5a3e68ef3e2b1acde9da5480a633d2ef446ef03238b76`.

Licence: 3-Clause BSD, copyright web-platform-tests contributors. The licence text is in
LICENSE.md, copied from the repository at the same commit. Keep it with these files.
IdnaTestV2.json derives from Unicode data files. Its licence, the Unicode License V3, is in
LICENSE-Unicode.txt, copied on 2026-12-05 from https://www.unicode.org/license.txt. Keep it with that file.

Sanity check: Node v24.19.0's `new URL` matches 907 of the 915 urltestdata.json objects
(comment-only strings were skipped; 8 differ, mostly cases that depend on newer or older spec text).
Those 8 are why the gate compares the engine with the file, not with Node.
