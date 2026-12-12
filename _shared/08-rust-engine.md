# 08 · Rust engine
> Status: draft for review · Researched 2026-11-29 · Applies to: `rust/` (cargo workspace), `:engine`, `:androidApp`

The engine is one Rust library that every tapped link passes through, so its load time, call overhead and size count against the router budget in [03 · Performance](03-performance.md). This doc decides how the engine is bound to Kotlin, built, packaged and loaded on Android, how panics and crashes are kept from carrying a link, and what to leave out of the core crate so the iOS and WebAssembly builds stay cheap. The owner approved RUST-1 (hand-written JNI in place of the plan's UniFFI) on 2026-12-03, and the first slice of the engine is built.

## Rules

### RUST-1 · Bind with a hand-written JNI shim over an `extern "C"` core `[Our call]`
Decided by the owner on 2026-12-03. The plan named UniFFI; the engine has a plain C API of about five functions, a thin JNI shim for Android in the same library, a cbindgen header for iOS later and a separate wasm crate later. UniFFI stays the fallback if the API grows past what is comfortable to maintain by hand. **Why:** the evidence below favours JNI for a small, hot API. Nobody has published Android numbers, so the load and call times are still to be measured (RUST-14).

| | UniFFI 0.33.0 | Hand-written JNI |
|---|---|---|
| Kotlin runtime | JNA 5.19.1; the 5.18.1 AAR is 522,677 bytes for all ABIs | None |
| Call cost | Desktop JVM only: 1.83 µs per empty call and 11.46 µs per string call with JNA, against 4.3 ns and 324 ns with FFM (third-party benchmark). No Android measurement exists | Unmeasured on Android |
| Load cost | Loads JNA's own native library and runs checksum checks at init (opt-out since 0.29). Unmeasured | One `System.loadLibrary`. Unmeasured |
| KMP route | Gobley 0.3.7, last released 2025-10-08, built on UniFFI 0.29.x, AGP 9 and KMP-library-plugin support raised in issues and pull requests newer than that release (their open or closed state is unconfirmed), no WebAssembly | Not needed; iOS uses cinterop over the C header |
| Panics | Caught by generated code and raised as `InternalException` | We write `catch_unwind` at each export (RUST-5) |
| Other platforms | Generates Swift and Kotlin from one definition | One C header by cbindgen; Swift and wasm wrappers by hand |
| Maintenance | Generated; an experimental JNI backend sits in UniFFI's unreleased changelog | About five functions of `unsafe` glue to review and fuzz |

**Source:** [UniFFI changelog](https://raw.githubusercontent.com/mozilla/uniffi-rs/main/CHANGELOG.md), [UniFFI Kotlin Gradle docs](https://mozilla.github.io/uniffi-rs/latest/kotlin/gradle.html), [uniffi-bindgen-java benchmarks](https://docs.rs/crate/uniffi-bindgen-java/0.4.1/source/benches/README.md), [Gobley](https://github.com/gobley/gobley), [Gobley AGP 9 issues](https://github.com/gobley/gobley/issues?q=AGP+9)

### RUST-2 · Split the workspace into a pure core and a thin FFI crate `[Our call]`
`rust/crates/cgat-core` holds every check and has no JNI types, no file or mmap calls, no threads and no clock in its public API; list data reaches it as `&[u8]`. `rust/crates/cgat-ffi` (`cdylib`, and `staticlib` once iOS needs it) holds the C API, the Android JNI shim and the mmap. A `cgat-wasm` crate comes later. **Why:** the same core must compile to WebAssembly, where files, threads and mmap do not exist, and a byte slice works for an mmapped file and a fetched buffer alike.

### RUST-3 · Keep the API to bytes in, bytes out, integer codes `[Our call]` `[Google]`
Kotlin encodes the link to UTF-8 and passes a `ByteArray`; the engine returns one `ByteArray` (a fixed-layout header of verdict, reason codes and offsets, then the normalised address as UTF-8, which the plan says is what the browser receives) or an error code. The reply also carries what UI-18 draws: the address as it looks, its `xn--` form, and offsets for the registrable domain and any flagged letter, so Kotlin never derives a displayed address itself. A failure after parsing returns the normalised address with its error code; a failure before parsing, a panic or an abandoned call returns none, and SEC-3 says what the warning offers in each case. No objects are built in JNI, no Java strings are created from engine bytes, and Rust never calls back into Kotlin. **Why:** Google's JNI guidance says never to pass raw bytes to `NewStringUTF`, to return a `jbyteArray` instead, and to avoid calls from native code into Kotlin, which R8 cannot see. **Source:** [Keep rules overview](https://developer.android.com/topic/performance/app-optimization/keep-rules-overview)

### RUST-4 · Hide `external` functions behind a validating wrapper `[Google]`
`:engine` exposes one Kotlin object whose `external` functions are `private`. The public wrapper rejects an empty link and anything over the per-link cap, which ends as the plan's "can't read" warning. SEC-2 owns that number, and the router, this wrapper and Rust all use it. Shared text is split into links in Kotlin before the engine sees any of it (SEC-2). The Rust side checks every length again. **Why:** Google's JNI security skill requires private `external` declarations and a wrapper that enforces non-empty input and a maximum byte length; the engine treats the Kotlin side as untrusted.

### RUST-5 · Build with `panic = "unwind"` and catch at every export `[Rust]` `[Plan]`
Every exported function wraps its body in `std::panic::catch_unwind` and maps a panic to an error code, which ends as a warning. Failures on the Kotlin side of the call are SEC-20's. `panic = "abort"` is banned. **Why:** the plan requires panics to become codes, and the standard library says `catch_unwind` "only catches unwinding panics, not those that abort the process". A panic that escapes an `extern "C"` function aborts the process. **Source:** [std::panic::catch_unwind](https://doc.rust-lang.org/std/panic/fn.catch_unwind.html)

### RUST-6 · Never log, print or format a link `[Plan]` `[Our call]`
PRIV-2 owns the logging ban and QA-3 owns the pattern list, which scans `rust/**/*.rs`. In the crates that means no `log`, `println!`, `eprintln!`, `dbg!` or Android logger. Clippy lints deny the print macros and `dbg!`, and cargo-deny's bans list keeps logging crates out of the dependency tree (RUST-19). The library installs an empty panic hook at init so a panic message, which can hold input through `Debug` formatting, goes nowhere. Errors are codes, never strings built from input. **Why:** the plan's rule is that a link is never copied into a log, file or exception message.

### RUST-7 · Bound every call by construction `[Plan]` `[Our call]`
No engine function loops on unbounded input: lengths are capped on entry, lookups are a fixed number of hashes per link, and replies from lookups arrive already size-capped. The engine does no I/O except reading the mapped list. **Why:** a JNI call cannot be cancelled, so the plan's 2-second timeout can only abandon a call. `VerdictActivity` calls the engine off the main thread and enforces the limit that way. The router makes its one call on the main thread and cannot abandon it, so there these bounds stand in for the 2 s limit (PERF-6 owns the model and lists it as a change to the plan).

### RUST-8 · Do no parsing at engine init `[Our call]` `[Verify]`
Every data set the engine needs at start (Public Suffix List, brands, filters, blocklist) is either compiled into the binary or stored in a layout that is usable straight from the mapping. Init maps the file and reads a header. **Why:** init runs on every cold tap inside a budget of tens of milliseconds; the real cost is unmeasured.

### RUST-9 · Build with cargo-ndk from one Gradle task `[Our call]`
`:engine` owns an `Exec` task that runs `cargo ndk ... build --release --locked` with declared inputs and outputs, and adds the output directory to `jniLibs` through the Variant API. Pin two Rust toolchains: a stable release in `rust-toolchain.toml` for everything that ships, and one dated nightly, named in a single CI variable, used only by the fuzz and sanitiser jobs (RUST-17). cargo-ndk is 4.1.2. Mozilla's rust-android-gradle 0.11.0 states AGP 9.0+ and Gradle 9.1+ support and is the alternative if the task grows. **Why:** one task is less to maintain than a plugin whose configuration-cache behaviour is undocumented. The wiring builds on AGP 9.1.1 with the configuration cache on (2026-12-03). **Source:** [cargo-ndk](https://github.com/bbqsrc/cargo-ndk), [rust-android-gradle](https://github.com/mozilla/rust-android-gradle)

### RUST-10 · Use NDK r30 and three Rust targets `[Google]` `[Rust]` `[Our call]`
Pin NDK r30, the 2026 LTS. Build `aarch64-linux-android` and `armv7-linux-androideabi` for release and `x86_64-linux-android` for debug and emulators. **Why:** Rust supports the most recent LTS NDK, and all three targets are Tier 2 with `std`. Shipping 32-bit ARM is our call for low-end phones; UniFFI's own 2026 changelog still carries ARM32 fixes, so that target needs its own test run. **Source:** [NDK wiki](https://github.com/android/ndk/wiki), [rustc Android support](https://doc.rust-lang.org/rustc/platform-support/android.html), [rustc platform support](https://doc.rust-lang.org/rustc/platform-support.html)

### RUST-11 · Ship every library 16 KB aligned `[Google]` `[Verify]`
NDK r28 and later align to 16 KB by default, so r30 needs no linker flag. Checked on 2026-12-02 with a one-function test library (Rust 1.100.1, cargo-ndk 4.1.2, NDK 30.0.16248370): every `LOAD` segment of the `arm64-v8a` and `x86_64` outputs shows `2**14`. The `armeabi-v7a` output shows `2**12`, which I read as allowed because the 16 KB rule covers 64-bit devices. The checks on the real library and the APK are still to run. No code assumes a 4096-byte page: page size comes from `sysconf(_SC_PAGESIZE)`, and the list is mapped from offset 0. **Why:** from 1 February 2027 Play refuses updates that do not support 16 KB pages, and Android 17 can make an unaligned binary abort. **Source:** [16 KB page sizes](https://developer.android.com/guide/practices/page-sizes)

### RUST-12 · Package the library in `:engine`, one `.so`, uncompressed `[Google]`
The `.so` and its Kotlin wrapper live in `:engine`, a plain `com.android.library`. `:shared` never carries native code. Libraries are stored uncompressed and loaded from the APK. **Why:** Google's KMP library plugin omits Android native builds and recommends a separate `com.android.library` module; uncompressed libraries skip the install-time copy. **Source:** [Android KMP library plugin](https://developer.android.com/kotlin/multiplatform/plugin), [Reduce app size](https://developer.android.com/topic/performance/reduce-apk-size)

### RUST-13 · Use a size-first release profile and hold a size ceiling `[Rust]` `[Our call]` `[Verify]`
`opt-level = "z"` (compare with `"s"`), `lto = true`, `codegen-units = 1`, `strip = true`, and `panic = "unwind"`. The stripped library stays under 2 MB per ABI as a starting ceiling. Do not switch off `idna`'s `compiled_data` without measuring. **Why:** the profile is the community min-sized-rust set minus `panic = "abort"`. No measured size for a library with `url`, `idna` and a suffix list was found, so the ceiling is a guess until the first `cargo bloat` run. **Source:** [min-sized-rust](https://github.com/johnthagen/min-sized-rust), [idna features](https://docs.rs/crate/idna/latest/features)

### RUST-14 · Load the library from the wrapper, not from `Application` `[Our call]` `[Verify]`
`System.loadLibrary` runs in the wrapper object's initialiser, first touched by the router or by a screen that needs a check. A failed load throws there; the router's catch of `Throwable` turns it into the "can't check" screen (SEC-20). **Why:** `Application` stays empty (PERF-3). Load time on a low-end phone is unmeasured.

### RUST-15 · Pass the list as a file descriptor and map it read-only `[Google]` `[Our call]`
Kotlin opens the list file under `noBackupFilesDir` (PRIV-4) and passes the descriptor; Rust duplicates it if it needs ownership, maps it read-only and never closes a descriptor it was lent. The filter sits in front so most links cost three memory reads (the plan's figure). The plan's list-speed gate runs as a device benchmark in `:engine` against a 5-million-entry list that a generator in the `rust/` workspace writes from a fixed seed; the file is not checked in (our call). **Why:** Google's JNI security skill says to pass descriptors instead of paths and never to close a descriptor owned by `ParcelFileDescriptor`. Page-cache behaviour after a reboot and under memory pressure has no source and needs the plan's cold-start test.

### RUST-16 · Follow Google's JNI checklist in the shim `[Google]` `[Our call]`
Copy input with `GetByteArrayRegion` after checking `GetArrayLength`, check `ExceptionCheck` after every JNI call that can throw, release what is acquired on every path and never share a `JNIEnv` across threads. Never using `GetStringCritical` is our call (an inference in the notes). The shim uses the raw types of `jni-sys` `=0.3.0` and no wrapper crate (see Setup for why `jni` 0.22.4 was dropped). **Why:** these are the rules in Google's JNI security skill.

### RUST-17 · Confine `unsafe` and test it with sanitisers and fuzzing `[Google]` `[Plan]` `[Our call]` `[Verify]`
`cgat-core` carries `#![forbid(unsafe_code)]`; `unsafe` exists only in `cgat-ffi` (our call). The plan's nightly cargo-fuzz job (0.13.2) covers the parser and every check, including the readers for lookup replies that the plan calls "the fuzzed Rust engine"; we add the C API. Toolchains (RUST-9): the shipped library and the ordinary CI build use stable. The fuzz job and the HWASan device run build the engine with the dated nightly, because a stable-built library under HWASan would leave the Rust code uninstrumented and the tests would pass without checking it. Release builds keep GWP-ASan where the toolchain allows it, and leave PAC/BTI out until stable Rust supports it. **Why:** the NDK team's order is "Always use PAC/BTI", "Always use GWP-ASan", HWASan in testing, MTE on select devices. The notes mark Rust's branch-protection flag as nightly and unverified; that cargo-fuzz and the sanitiser flags need nightly is the reviewer's judgement, to confirm on the pinned toolchains. **Source:** [NDK memory debugging](https://developer.android.com/ndk/guides/memory-debug)

### RUST-18 · Assume a native crash dump can hold a link `[Plan]` `[Our call]`
The app never reads or uploads `ApplicationExitInfo` native traces, and the Crashlytics NDK add-on stays out. `catch_unwind` keeps aborts rare. **Why:** tombstones hold every thread's stack trace and a memory map; whether they include memory near registers is unconfirmed, so we plan as if they do. **Source:** [Debugging native code](https://source.android.com/docs/core/tests/debug), [ApplicationExitInfo](https://developer.android.com/reference/android/app/ApplicationExitInfo)

### RUST-19 · Lock and audit every crate `[Plan]` `[Our call]` `[Verify]`
`Cargo.lock` is committed and every build uses `--locked`. CI runs cargo-deny 0.22.2, cargo-vet 0.10.3 and cargo-audit 0.23.0. cargo-deny's `bans` list denies the logging crates `log`, `android_logger` and `tracing` (RUST-6). Each new or upgraded crate passes the vetting in QA-16 ([10 · Quality gates](10-quality-gates.md)) before it lands, and a crate that pulls in logging, networking or a build script is refused unless reviewed. **Why:** the plan names cargo-deny, cargo-vet and committed lockfiles, and a compromised crate runs on every tap. cargo-audit, the bans list and the refusal list are our additions. `jni` 0.22.4 does depend on `log`, which is one reason the shim does not use it.

## Setup

The files are the reference now: `rust/Cargo.toml`, `rust/rust-toolchain.toml`, `rust/crates/cgat-ffi/` and `engine/` (built 2026-12-03). They differ from the first sketches of this doc in five ways:

- **JNI types come from `jni-sys` pinned to `=0.3.0`, not from `jni` 0.22.4.** The resolved tree of `jni` 0.22.4 has about 20 crates, among them `log` (banned by RUST-19), three proc-macro crates and two build scripts. `jni-sys` 0.3.0 is one file of type definitions with no dependency and no build script; 0.3.1 and 0.4.1 add a proc-macro and a build script, which is why the pin is exact. The shim calls three JNI functions.
- **The cargo task is wired through the Variant API.** `android.sourceSets["main"].jniLibs.srcDir(task)` fails on AGP 9.1.1 ("You cannot add Provider instances to the Android SourceSet API"). `variant.sources.jniLibs.addGeneratedSourceDirectory(task, …)` works with the configuration cache on, and the task is skipped when nothing under `rust/` changed.
- **`cgat_check` takes a pointer and a length and returns a code.** The output buffer joins the signature with the reply format (RUST-3).
- **`cgat-ffi` builds `cdylib` and `rlib`.** The `rlib` lets `tests/it` call the C API; `staticlib` joins with the iOS build.
- **The empty panic hook is set in `JNI_OnLoad`,** so host tests keep their failure messages.

The parse step (2026-12-03) uses `url` 2.5.9 with `std` only, and pins `idna_adapter` to `=1.2.2`, which puts ICU4X's normaliser and property tables behind `idna`. Against 1.1.0 (the unicode-rs back end) it was smaller on both ARM targets in a test build and matched 14 more IDNA cases. Two new error codes cross the C API: `NotUrl` (-7, the parser cannot read the link) and `NotWeb` (-8, a scheme other than http or https). `normalise` returns the address the browser would receive. The first verdict crossed on 2026-12-04: `BrokenXn` (1), a blocked link whose ASCII host has an `xn--` label that fails ToASCII (TEST-3). Verdicts are positive and error codes negative until the reply format above replaces the single number.

The QA-16 record for the 33 crates it added (`cargo tree -p cgat-ffi --target aarch64-linux-android`):
- **Who publishes them.** `url`, `idna`, `percent-encoding` and `form_urlencoded` come from servo/rust-url; `idna_adapter`, `utf8_iter` and `utf_types` from Henri Sivonen, who maintains `idna`; 18 from unicode-org/icu4x; `smallvec`, `stable_deref_trait`; and six that run only at build time (`proc-macro2`, `quote`, `syn`, `unicode-ident`, `synstructure`, `displaydoc`). Licences are MIT, Apache-2.0 and Unicode-3.0. crates.io offers no signature or provenance to check.
- **Build scripts.** `proc-macro2` and `quote` ask rustc for its version. `icu_normalizer_data` and `icu_properties_data` read `ICU4X_DATA_DIR`: when it is set, they compile data from that folder instead of their own, so no build of ours may set it. Proc macros: `displaydoc`, `yoke-derive`, `zerofrom-derive`, `zerovec-derive`.
- **What the code can reach.** `icu_provider` and `icu_properties` call `log` only behind their `logging` feature, which is off; cargo-deny's ban on `log` passes. The one network path is `url::Url::socket_addrs`, a DNS lookup, and `rust/clippy.toml` bans it. A temporary call to it failed clippy, as intended.
- **Not checked:** the publish date of each version, and a line-by-line read. REA's analysers cover JavaScript and .NET, not Rust source; the look above is a scan of each crate's sources for network, process, file and environment calls.

`rust/deny.toml` is the real file: advisories (unmaintained included), bans with `log`, `android_logger` and `tracing` denied, licences and sources, for the three Android targets. A test copy that also banned `url` failed with "explicitly banned", so the `bans` syntax works on 0.22.2. `rust/supply-chain/` is cargo-vet's: audits imported from Mozilla, Google, the Bytecode Alliance and Zcash cover 4 crates, and the other 33 start as exemptions. An upgrade of an exempt crate needs an audit or an import that covers it. CI installs both tools from their release archives, pinned by SHA-256.

Alignment checks, from Google's page:

```sh
llvm-objdump -p libcgat_engine.so | grep LOAD              # every LOAD shows align 2**14 or more
llvm-readelf -Wl libcgat_engine.so | grep 'LOAD\|RELRO\|Type'
zipalign -v -c -P 16 4 androidApp-release.apk              # ends "Verification successful"
bundletool dump config --bundle=androidApp-release.aab | grep alignment   # PAGE_ALIGNMENT_16K
```

## How we check it

Running now, in CI on every change to `rust/`: `cargo test --locked` (22 tests: the entry rules, the parse with the WPT and `parser.tsv` parity gates, the broken `xn--` block, the C API, a forced panic), clippy with warnings denied and `socket_addrs` banned, `cargo fmt --check`, `cargo deny --locked check` and `cargo vet --locked`. `engine/src/androidTest/…/EngineTest.kt` (9 tests) runs locally with `./gradlew :engine:connectedDebugAndroidTest` (QA-17). cargo-audit is not installed yet; cargo-deny's advisories check reads the same RustSec database. The rest of this list is still to build.

| Rule | Check | Runs |
|---|---|---|
| RUST-14 | Device benchmark: `System.loadLibrary` plus first call, then 1,000 calls | Before the first release |
| RUST-14 | SEC-20's device test with the `.so` missing ends on the "can't check" screen | As SEC-20 says |
| RUST-2 | `cargo build -p cgat-core --target wasm32-unknown-unknown` succeeds | Every CI build |
| RUST-3, 4, 16 | Unit tests for empty, oversized and malformed input on both sides of the boundary, with the cap read from one constant; an error after parsing carries the address and a forced panic carries none; a worst-case host returns the display form, the `xn--` form and offsets (UI-18); intent-abuse tests from the plan | Every CI build |
| RUST-5 | Test that forces a panic inside each export and expects the error code | Every CI build |
| RUST-6 | Clippy with the three lints denied; `cargo deny check bans`; QA-3's source scan and its two-part Logcat test (the system loader's own line when the `.so` loads belongs on QA-3's tag allowlist) | Every CI build; every release |
| RUST-7, 8 | `engine` trace section in the router benchmark (doc 03); `VerdictActivity`'s 2 s test is PERF-6's | Before every release |
| RUST-9, 19 | `--locked` build on the pinned stable; `cargo deny check`, `cargo vet`, `cargo audit`; QA-16's vetting record for each new or upgraded crate | Every CI build |
| RUST-11 | The four alignment commands above on the release APK and AAB | Every CI build |
| RUST-13 | Stripped `.so` size per ABI against the ceiling; `cargo bloat --release --crates` when it grows | Every CI build |
| RUST-15 | Device benchmark in `:engine`: the plan's list-speed test on the generated 5-million-entry list (budget in doc 03), and its property test (every entry found, 10 million random names not) | Before every release |
| RUST-17 | cargo-fuzz on the dated nightly; device tests under HWASan with a nightly-built engine, where a test-only export with a seeded out-of-bounds read must trip the sanitiser | Nightly; before every release |
| RUST-10 | Engine test suite on a 32-bit ARM device or image | Before every release |
| RUST-18 | None yet | |

## Open questions

Changes to the plan:
- RUST-7: the router's engine call cannot be abandoned at 2 seconds, so the engine's own bounds stand in for that limit there. The owner approved PERF-6 on 2026-12-03.
- RUST-8: init reads a header only, while the plan re-verifies the list's hash and signature at app start. Doc 03 holds the decision.
- RUST-3: a failure that leaves no normalised address gives SEC-3 nothing to forward, so that warning has no "Open anyway". The owner approved it on 2026-12-03 (doc 06, SEC-3).
- RUST-13: a 2 MB per ABI ceiling on the stripped library; the plan sets none.
- RUST-19: cargo-audit, a ban on logging crates and the refusal list are added to the plan's cargo-deny and cargo-vet.

Decided by the owner on 2026-12-03: the engine stays in this repository's `rust/` workspace, and release builds keep `armeabi-v7a` until Play Console shows its real share.

Asked in another doc: the list check at app start (doc 03); the per-link size cap (doc 06, SEC-2); a Firebase-free or F-Droid flavor (doc 01).

Checked on 2026-12-02: the NDK r30 build number is 30.0.16248370, and `cargo ndk` finds it from `ANDROID_HOME` with no NDK variable set and builds all three targets.

Checked on 2026-12-03 with the real library, which has the entry rules and no check yet:
- Stripped size: 302,464 bytes for `arm64-v8a`, 213,588 for `armeabi-v7a`, 323,608 for `x86_64`. The release APK grew from 1.54 MB to 2.04 MB with the two ARM libraries.
- The libraries are stored uncompressed in the APK without setting `useLegacyPackaging`, and `zipalign -c -P 16` ends "Verification successful". The 64-bit libraries show `2**14` on every `LOAD` segment.
- All three export `cgat_check`, `JNI_OnLoad` and `Java_id_sndirian_cgat_engine_Engine_nativeCheck`.
- AGP strips native libraries only when the app module sets `ndkVersion`; without it the build prints "Unable to strip".
- The JNI shim works on a device: `EngineTest` passed 5 of 5 on an API 35 `x86_64` emulator and on a low-end arm64 phone (API 37, `arm64-v8a`, 4 KB pages). `armeabi-v7a` and a 16 KB device have not run it.

Checked on 2026-12-03 after the parse step:
- Stripped size: 514,336 bytes for `arm64-v8a` (+211,872) and 378,156 for `armeabi-v7a` (+164,568). The release APK is 2,496,441 bytes. Every `LOAD` segment of the arm64 library still shows `2**14`, and `zipalign -c -P 16` passes.
- `EngineTest` passed 7 of 7 and `RouterActivityTest` 3 of 3 on the API 35 `x86_64` emulator. The phone has not run this build.

Verify in the first prototype build:
- Library load time and first-call time on the reference phone, cold (RUST-14), and stripped `.so` size per ABI with `opt-level` `"z"` and `"s"` (RUST-13).
- The size floor: the one-function test library, built with `panic = "unwind"`, `opt-level = "z"`, LTO and `strip`, is 253,640 bytes for `arm64-v8a`, 281,904 for `x86_64` and 2,784 for `armeabi-v7a`. Why the 64-bit outputs keep that much is not looked into yet; RUST-13 needs it.
- Whether PAC/BTI can be enabled for the arm64 build on stable Rust (RUST-17 leaves it out until it can).
- That the dated nightly builds the engine with HWASan for the device run, and which flags that takes (RUST-17).
- Whether `tombstone.proto` carries a memory dump (RUST-18).
- cinterop over the cbindgen header on iOS, and `url` plus `idna` size under WebAssembly. Neither was researched from a source.

None of these changes touches the decisions the plan dates 29 November 2026. UniFFI also needs `panic = "unwind"` to turn a panic into a Kotlin `InternalException`, so RUST-5 holds under either binding.

## Sources

Quotes, versions and fetch dates are in `research_notes/Cgat Android foundation 2026/rust_engine_android.md` and `performance_native_gaps.md`. Rules tagged `[Google]` without a link come from Google's `android-jni-security` skill (android-skills 1.0.24, updated 2026-11-19), summarised in the first file.

- https://crates.io/api/v1/crates/uniffi (versions of uniffi, jni, cargo-ndk, cargo-deny, cargo-vet, cargo-audit, cargo-fuzz were read from the crates.io API)
- https://raw.githubusercontent.com/mozilla/uniffi-rs/main/CHANGELOG.md
- https://mozilla.github.io/uniffi-rs/latest/kotlin/gradle.html
- https://mozilla.github.io/uniffi-rs/0.32/internals/rust_calls.html
- https://docs.rs/crate/uniffi-bindgen-java/0.4.1/source/benches/README.md (third-party benchmark)
- https://github.com/gobley/gobley and https://github.com/gobley/gobley/issues?q=AGP+9
- https://repo1.maven.org/maven2/net/java/dev/jna/jna/maven-metadata.xml
- https://raw.githubusercontent.com/jni-rs/jni-rs/master/CHANGELOG.md
- https://github.com/bbqsrc/cargo-ndk
- https://github.com/mozilla/rust-android-gradle
- https://github.com/android/ndk/wiki
- https://doc.rust-lang.org/rustc/platform-support/android.html
- https://doc.rust-lang.org/rustc/platform-support.html
- https://doc.rust-lang.org/std/panic/fn.catch_unwind.html
- https://github.com/johnthagen/min-sized-rust (community)
- https://docs.rs/crate/idna/latest/features and https://docs.rs/idna_adapter/latest/idna_adapter/
- https://developer.android.com/kotlin/multiplatform/plugin
- https://developer.android.com/guide/practices/page-sizes
- https://developer.android.com/ndk/guides/abis
- https://developer.android.com/ndk/guides/memory-debug
- https://developer.android.com/topic/performance/reduce-apk-size
- https://developer.android.com/topic/performance/app-optimization/keep-rules-overview
- https://source.android.com/docs/core/tests/debug
- https://developer.android.com/reference/android/app/ApplicationExitInfo
