# Rust workspace structure research (2026-12-01)

## Read this first: what this file is and is not

WebFetch was blocked for every domain (doc.rust-lang.org, matklad.github.io, rust-fuzz.github.io, github, api.github.com) with "Unable to verify if domain ... is safe to fetch", and the sandbox has no DNS (`curl` could not resolve hosts). No page was fetched or read in full. Everything below comes from WebSearch result text dated 2026-12-01 (fetch date, `date +%F`). That text is a search-engine summary, not a verbatim page copy. Short phrases in quotation marks are fragments the search tool reproduced from the named page; I could not check them against the page. Treat every item as a lead to confirm by opening the URL, not as a verified quote. "(inference)" marks my own reasoning or background knowledge not shown in the results. Questions marked "no excerpt" got nothing usable.

## 1. Workspace layout: virtual manifest + crates/ versus crates at root

Short answer: virtual manifest at `rust/Cargo.toml` with members in `rust/crates/<name>/` is the common large-project layout; for 2 crates both work (inference). Confidence: medium-low.

- Cargo book (workspaces page, https://doc.rust-lang.org/cargo/reference/workspaces.html, fetched via search summary 2026-12-01): a virtual manifest is a root `Cargo.toml` with a `[workspace]` section and no `[package]` section; "typically useful when there isn't a 'primary' package, or you want to keep all the packages organized in separate directories."
- matklad, "Large Rust Workspaces" (https://matklad.github.io/2021/08/22/large-rust-workspaces.html, published 2021, older page): search excerpt says he argues a flat listing is easier to scan, using `ls ./crates` as an overview. A third-party summary (skills.sh) lists layouts: flat `crates/`, grouped, nested, root package. The virtual-manifest sentence was not in the excerpts.
- rust-analyzer, ripgrep, uniffi, servo `url` layouts: not checked. (inference: rust-analyzer uses `crates/`; ripgrep has the root package plus `crates/`; `url` is a single-package-plus-members repo.)
- For a 2-crate workspace, a virtual manifest plus `crates/` costs one extra directory level and keeps `rust/` clean for `testdata/`, `fuzz/`, `deny.toml` (inference).

## 2. Shared root tables, inheritance syntax, resolver, latest Rust

Short answer: put `[workspace.package]`, `[workspace.dependencies]`, `[workspace.lints]` and all `[profile.*]` in the root manifest. In a virtual workspace set `resolver = "3"` explicitly. Confidence: high on resolver, medium on the rest.

- Syntax from the search summary of the workspaces page: root `[workspace.dependencies]` entries like `regex = { version = "1.6.0", default-features = false, features = ["std"] }`; members use `cc.workspace = true` or `regex = { workspace = true, features = ["unicode"] }`; package keys inherit as `version.workspace = true` (same for `edition`, `license`, `rust-version`, `authors`). Inheritance stabilized in Rust 1.64 (search summary of the Cargo workspace-deduplicate RFC 2906 page).
- Profiles: (inference, standard Cargo behavior) only the root manifest's `[profile.*]` counts; member profile tables are ignored with a warning. Not confirmed by an excerpt.
- Resolver (Edition Guide, https://doc.rust-lang.org/edition-guide/rust-2024/cargo-resolver.html): "writing edition = "2024" in Cargo.toml will imply resolver = "3"". For a virtual workspace "you will still need to explicitly set the resolver field in the [workspace] definition", because there is no package edition to infer from (search summary; wording is the tool's paraphrase). A member's edition has no effect on the workspace resolver.
- Resolver 3 is the MSRV-aware resolver (`incompatible-rust-versions = "fallback"`). Opt-in since Rust 1.84.0 (https://blog.rust-lang.org/2025/01/09/Rust-1.84.0/); default for edition 2024, which stabilized in Rust 1.85.0 (https://blog.rust-lang.org/2025/02/20/Rust-1.85.0/, 2025-02-20).
- Latest stable as of 2026-12-01: official blog pages seen in results: 1.98.0 (2026-08-20), 1.98.1 (2026-09-03). Secondary coverage (Phoronix, linuxtoday, alternativeto) reports 1.99 (Oct 2026) and 1.100 ("never" type stable). Newest I can name with moderate confidence is 1.100 (secondary source, no date seen); confirm at https://blog.rust-lang.org/releases/latest. Latest edition is 2024 (no newer edition seen).

## 3. Lints via [workspace.lints]; overriding in one member

Short answer: yes, `unsafe_code = "forbid"` and clippy lints can be set in `[workspace.lints.rust]` and `[workspace.lints.clippy]`. A member must opt in with `[lints] workspace = true`. A member cannot mix that with its own `[lints.*]` tables, so the FFI crate should either not inherit and write its own table, or inherit a workspace value of `deny` and use `#![allow(unsafe_code)]`. Confidence: medium.

- Cargo lints/workspace docs (https://doc.rust-lang.org/cargo/reference/lints.html, search summary): `workspace.lints` "is not inherited unless a member opts in with `[lints] workspace = true`".
- Cargo test suite (https://rust.googlesource.com/cargo/+/HEAD/tests/testsuite/lints_table.rs, search summary): mixing `workspace = true` with a local `lints` table is an error saying `workspace.lints` cannot be overridden in `lints`. Forum thread https://users.rust-lang.org/t/override-workspace-lints/142020 quotes RFC 3389 the same way (secondary).
- Same test suite: `#![allow(unsafe_code)]` at the top of `lib.rs` relaxes a workspace `unsafe_code = "deny"`.
- Important (inference from rustc semantics): `forbid` cannot be lowered by an in-source `allow`, so if the workspace sets `forbid` the FFI crate must not inherit it. Practical layout: `cgat-core` inherits workspace lints with `unsafe_code = "forbid"`; `cgat-ffi` omits `workspace = true` and repeats the clippy denies in its own `[lints]` with `unsafe_code = "deny"`/"allow". Alternatively keep `unsafe_code` out of the workspace table and put `#![forbid(unsafe_code)]` in core's `lib.rs` (already planned).
- Verbatim Cargo reference text on override rules: not obtained. Open the lints reference page.

## 4. Test layout, data files, data-driven runners

Short answer: unit tests in `#[cfg(test)] mod tests` for internals; one integration binary `tests/it/main.rs` with modules; locate data via `env!("CARGO_MANIFEST_DIR")` joined to `../../testdata`. `datatest-stable` and `libtest-mimic` both need `harness = false`. Confidence: medium on matklad, low on "2026 norm".

- matklad, "Delete Cargo Integration Tests" (https://matklad.github.io/2021/02/27/delete-cargo-integration-tests.html, Feb 2021, older page; search summary): each integration test file is built as its own crate, which slows compilation and linking; use a single integration test crate with modules (`tests/integration/main.rs`, or `tests/it/main.rs` for larger crates). For a published library with a public API he uses one integration test binary named `it`; for internal libraries he puts tests in the crate as unit tests. Exact timing numbers not captured.
- Cargo's own contributor guide (https://rust-lang.github.io/cargo/contrib/tests/writing.html) appeared in the same search; content not captured.
- Data path: no official or excerpted statement. (inference) `env!("CARGO_MANIFEST_DIR")` is set at compile time by Cargo and is the established idiom; `include_str!` embeds files at compile time (fine for small files, bad for a 5-million-entry list and recompiles on change); a path relative to the CWD is fragile because test CWD is the package root only under cargo.
- datatest-stable (https://github.com/nextest-rs/datatest-stable, https://docs.rs/datatest-stable): setup is "setting harness = false in Cargo.toml" then `datatest_stable::harness!` with a function, a root dir and a regex; "will call the my_test function once per matching file", directory traversal recursive; under nextest each file is a separate test run in its own process. Latest shown 0.3.3, "passively-maintained", Rust 1.72+. It is built on `libtest-mimic` (runner source imports it). So both need `harness = false`; datatest-stable is the file-per-test wrapper, libtest-mimic the general base. "2026 norm" not established.
- Note for this project (inference): about 5,800 rows in TSV/JSON are rows in a file, not files; per-file tests give coarse granularity. A single test looping over rows with a collected failure list may suit better; libtest-mimic can make one trial per row without extra files.

## 5. cargo-fuzz in a workspace

Short answer: `fuzz/` sits beside the fuzzed crate's `Cargo.toml` (so `rust/crates/cgat-core/fuzz/`), or at the workspace root if the root crate is fuzzed; corpus in `fuzz/corpus/<target>/`, artifacts in `fuzz/artifacts/<target>/`; commit the corpus (selectively), do not commit artifacts or `fuzz/target`. Current cargo-fuzz: 0.13.x (0.13.2 per docs.rs search listing). Confidence: medium on layout, low on exclude/workspace details.

- cargo-fuzz README (https://github.com/rust-fuzz/cargo-fuzz, 0.13.1/0.13.2 on docs.rs): "If your crate uses cargo workspaces, add `fuzz` directory to `workspace.members` in root `Cargo.toml`." Also "fuzz directory can be either a part of an existing workspace (default) or use an independent workspace", via `cargo fuzz init --fuzzing-workspace=true`.
- Changelog (https://docs.rs/crate/cargo-fuzz/0.12.0/source/CHANGELOG.md, search summary): `cargo fuzz init` no longer puts the fuzz crate in a separate workspace by default; `--fuzzing-workspace=true` restores it.
- Corpus and artifacts paths: `fuzz/corpus/<target>/` and `fuzz/artifacts/<target>/` (search summary, via a mirror of the rust-fuzz docs). Example crates ignore `fuzz/target/` and `fuzz/artifacts/` (and sometimes `fuzz/corpus/`). A third-party guide warns that committing `fuzz/artifacts/` bloats the repo.
- Whether `exclude = [...]` or an empty `[workspace]` table in `fuzz/Cargo.toml` is recommended: no source found. (inference) With a pinned nightly different from the stable workspace toolchain, an independent workspace (own `Cargo.lock`, own `target/`) is the cleaner choice; the fuzz crate also needs `libfuzzer-sys`, which would otherwise enter the cargo-deny/vet graph. Verify.

## 6. Benchmarks

Short answer: `benches/` inside the crate; Criterion and Divan both need `[[bench]] harness = false`. Criterion is the long-standing standard; Divan (0.1.21, needs Rust 1.80+, stable) is the lighter alternative. No official default; the built-in `#[bench]` is nightly-only (inference). Confidence: medium. Source: search summaries of https://docs.rs/divan and https://bheisler.github.io/criterion.rs/book/; Divan's author calls Criterion "the current go-to Rust benchmarking library" (https://nvzqz.github.io/blog/divan/, search excerpt).

## 7. Helper tools: xtask vs tools/ vs examples/

Short answer: no official recommendation. xtask is a community pattern; for a generator used only by tests and benches, a small `publish = false` binary crate in the workspace (xtask-style or `tools/<name>`) is reasonable; `examples/` is wrong because examples are built per package and publish with it (inference). Confidence: low-medium.

- cargo-xtask (https://github.com/matklad/cargo-xtask): "cargo-xtask is a way to add free-form automation to a Rust project, akin to make, npm run, or bespoke bash scripts" (search summary); lib.rs page says it is "not an officially recommended workflow, but it is a somewhat common pattern". rust-analyzer wires its `xtask` crate through a `cargo xtask` alias in `.cargo/config.toml` (https://rust-lang.github.io/rust-analyzer/xtask/index.html).
- Direct comparison with a plain tools crate: no excerpt found.
- Fixed-seed output (inference): the generator is deterministic, so tests can either call it as a library function or run the binary once; making it a dev-dependency library avoids a subprocess.

## 8. Compiled-in tables: build.rs versus checked-in generated .rs

Short answer: well-known crates in this area check generated tables in and regenerate with a script; rust-analyzer sourcegen uses a test that fails when generated files are stale. Checked-in generation matches the no-build-script goal. Confidence: medium-low.

- `idna` 0.2/0.3 (search result of https://docs.rs/crate/idna/0.3.0/source/src/make_uts46_mapping_table.py): the table is produced by `make_uts46_mapping_table.py IdnaMappingTable.txt > uts46_mapping_table.rs`, sits in `src/` and `uts46.rs` pulls it in with `include!`. idna 1.x moved mapping to `idna_mapping` (https://docs.rs/crate/idna_mapping/latest/source/src/lib.rs), also using `include!` of a generated file. Whether either has a `build.rs`: not confirmed.
- rust-analyzer sourcegen / `cargo test -p xtask` codegen check: the result snippet only showed the xtask alias; no text on the staleness test (the "tests regenerate and compare" description is from my background knowledge, inference).
- `unicode-ident`, `unicode-xid`, `publicsuffix`: no excerpts found.

## 9. Module layout in edition 2024

Short answer: prefer `foo.rs` + `foo/`; `foo/mod.rs` is still supported; keep `lib.rs` thin. No Rust API guideline text found. Confidence: medium.

- Rust reference PR (https://github.com/rust-lang/reference/pull/1703, search summary): "the 2018 lang consensus was indeed to encourage one way (foo.rs) over the other way (foo/mod.rs), while at the same time not deprecating the old way."
- The Rust Book lists the `mod.rs` layout as an older style still supported (https://doc.rust-lang.org/nightly/book/ch07-05-separating-modules-into-different-files.html, search summary). Clippy has `module_style` lints (allow-by-default `self_named_module_files` / `mod_module_files`; the "added in 1.97.0" claim in the result is unverified).
- Thin `lib.rs` with `pub(crate)` internals: no official wording found. (inference) The Rust API Guidelines (https://rust-lang.github.io/api-guidelines/) cover public API hygiene (C-STRUCT-PRIVATE, C-NEWTYPE-HIDE) but I did not read them in this session.

## 10. Where config files must sit when the workspace is rust/

Short answer: put all of them in `rust/`: `Cargo.lock` next to the root manifest, `rust-toolchain.toml`, `.cargo/config.toml`, `rustfmt.toml`, `clippy.toml`, `deny.toml`, `supply-chain/`. Confidence: medium (rustup confirmed, others inference).

- rust-toolchain.toml (https://rust-lang.github.io/rustup/overrides.html): rustup finds it by searching upward from the current directory; "a rust-toolchain.toml file that is closer to the current directory will be preferred over a directory override that is further away" (search summary). So a file in `rust/` applies when rustup runs from `rust/` (or below), and not when run from the repo root (inference).
- `.cargo/config.toml`: search found no Cargo doc excerpt. (inference, from Cargo docs I recall) Cargo reads `.cargo/config.toml` from the CWD and every parent directory, so it must be in `rust/.cargo/` or above when you run from `rust/`.
- `Cargo.lock`: lives in the workspace root (inference). rustfmt and clippy search for `rustfmt.toml`/`clippy.toml` from the file or package up the tree (inference). `deny.toml`: cargo-deny looks in the CWD/workspace root by default, or `--config` (inference). `supply-chain/`: cargo-vet expects it beside the root `Cargo.toml` (inference).
- Gradle Exec task note (inference): set `workingDir` to `rust/` so all of the above resolve.

## 11. cargo-nextest

Short answer: not the default; `cargo test` remains Cargo's runner. Nextest is a widely used faster alternative (JetBrains blog says up to 3x faster, https://blog.jetbrains.com/rust/2026/05/01/faster-rust-tests-with-cargo-nextest/, 2026-05, search summary). It does not run doctests, so keep a `cargo test --doc` step (inference). It runs each test in its own process, which interacts with `datatest-stable` per-file tests (see Q4) and with a once-per-process mmap setup (inference). Layout impact: none required; `.config/nextest.toml` goes in `rust/.config/` (inference). Confidence: medium.

## 12. FFI crate layout (C API, JNI shim, cbindgen header)

Short answer: no official convention found. Sources found show a CI step that regenerates the header and fails on a diff, used by hyper. Confidence: low.

- hyper PR (https://github.com/hyperium/hyper/issues/2488, search summary): adds a CI step that regenerates the C header so a stale committed header is flagged. No excerpt for cdylib+JNI layouts or `cfg(target_os = "android")`.
- (inference) Common practice: `src/lib.rs` thin, `src/c_api.rs`, `src/jni.rs` behind `#[cfg(target_os = "android")]`; checked-in `include/cgat.h`; a `cbindgen.toml` in the crate; header generated by a cbindgen CLI call in CI, not by `build.rs`, to keep build scripts out. Verify against uniffi and other Android FFI repos.

## Not found / uncertain

- No page was fetched; all quotes are search-tool summaries, none verified verbatim. Re-open each cited URL before putting a quote in the plan.
- Latest stable Rust: official posts seen up to 1.98.1 (2026-09-03); 1.99 and 1.100 only from secondary sources. Check blog.rust-lang.org/releases/latest.
- Verbatim Cargo reference text on lint override rules (Q3), profile-only-in-root (Q2), `.cargo/config.toml` lookup (Q10).
- matklad's exact virtual-manifest wording and compile-time numbers (Q1, Q4).
- Whether the fuzz crate needs `exclude` or its own `[workspace]` in a workspace, and which corpus files are committed (Q5). Exact current cargo-fuzz version (0.13.2 seen on docs.rs listing).
- 2026 norm for `datatest-stable` versus `libtest-mimic` (Q4); Divan versus Criterion adoption (Q6).
- Which of `idna`, `unicode-*`, `publicsuffix` use `build.rs`; rust-analyzer sourcegen mechanism (Q8).
- Rust API guideline wording on thin `lib.rs` (Q9); FFI header conventions (Q12).
- Layouts of ripgrep, uniffi, servo `url` repos (Q1) were not checked.

## Verified against the pages (2026-12-01)

The first pass could not open any page, so everything above this heading is a search summary. The main session fetched the pages below with `curl` on 2026-12-01 and read the text. Only these quotes are confirmed; the plan in doc 13 rests on them and marks everything else as our call.

| Fact | Quote | Page |
|---|---|---|
| Stable Rust is 1.100.1 | `[pkg.rust] version = "1.100.1 (20ddd0171 2026-11-25)"`, manifest date 2026-11-27 | https://static.rust-lang.org/dist/channel-rust-stable.toml |
| A virtual manifest has no `[package]` | "This is called a virtual manifest. This is typically useful when there isn't a "primary" package, or you want to keep all the packages organized in separate directories." | https://doc.rust-lang.org/cargo/reference/workspaces.html |
| A virtual workspace must name its resolver | "resolver must be set explicitly in virtual workspaces as they have no package.edition to infer it from"; the page's example uses `resolver = "3"` with `edition = "2024"` | same page |
| Resolver 3 | ""3" (edition = "2024" default, requires Rust 1.84+)" and "If using a virtual workspace, the version should be specified in the [workspace] table" | https://doc.rust-lang.org/cargo/reference/resolver.html |
| Workspace lints | "The workspace.lints table is where you define lint configuration to be inherited by members of a workspace." Members opt in with `[lints] workspace = true`; the page's example is `[workspace.lints.rust] unsafe_code = "forbid"`. "MSRV: Respected as of 1.74" | https://doc.rust-lang.org/cargo/reference/workspaces.html |
| Flat `crates/` layout | "for projects in between ten thousand and one million lines of code, the flat layout makes the most sense"; "In the root of the repo, Cargo.toml defines a virtual manifest" with `members = ["crates/*"]`; "With a flat structure, adding or splitting the crates is trivial." (2021 post) | https://matklad.github.io/2021/08/22/large-rust-workspaces.html |
| One integration test binary | "rustc needs to repeatedly re-link the library crate with each of the integration tests. That is why I recommend that large projects should have only one integration test crate with several modules." Layout shown: `tests/it/main.rs`, `foo.rs`, `bar.rs`. "A nice side-effect of a single modularized integration test is that sharing the code between separate tests becomes trivial" (2021 post) | https://matklad.github.io/2021/02/27/delete-cargo-integration-tests.html |
| Cargo's own layout allows it | The project-layout tree shows `tests/multi-file-test/main.rs` with `test_module.rs`, and "Integration tests go in the tests directory." | https://doc.rust-lang.org/cargo/guide/project-layout.html |
| Toolchain file in a subfolder | "directory overrides and the rust-toolchain.toml file are also preferred by their proximity to the current directory ... discovered by walking up the directory tree toward the filesystem root" | https://rust-lang.github.io/rustup/overrides.html |
| cargo-fuzz 0.13.2 scaffolding | The template writes a `<name>-fuzz` package with `path = ".."`, targets under `fuzz_targets/`, and, when the fuzzed crate is in a workspace, `# Use independent workspace for fuzzers` / `[workspace] members = ["."]`. Its `.gitignore` template lists `target`, `corpus`, `artifacts`, `coverage` | https://raw.githubusercontent.com/rust-fuzz/cargo-fuzz/main/src/templates.rs |

Not confirmed from a page: whether a member that inherits `[lints] workspace = true` may also add its own lint entries (the agent's summary says Cargo rejects the mix); the choice between Criterion and Divan; where projects keep a cbindgen header.
