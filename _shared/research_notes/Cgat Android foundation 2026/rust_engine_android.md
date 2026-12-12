# Rust engine on Android (KMP, iOS/Wasm later): binding, build, packaging, loading

Research date 2026-11-29. Research budget was about 17 tool calls, so several questions are only partly answered; see each Gaps list. Items from my own background knowledge are labelled "unverified" and are not cited findings.

## UniFFI in late 2026: version, JNA cost, KMP story, JNI backend, async, Mozilla usage

### Takeaway
UniFFI is at 0.33.0 (crates.io, 2026-11-25). Stable Kotlin bindings still use JNA (direct mapping since 0.30). An experimental JNI-based Kotlin bindgen is in the unreleased changelog block. Gobley (the KMP route) has not released since 2025-10-08 (0.3.7, built on UniFFI 0.29.x as of 0.3.1), so it lags UniFFI by four minor versions. Published JNA-vs-native call overhead numbers exist only for desktop JVM (about 1.8 us per empty call with JNA vs 4 ns with FFM), not Android.

### Cited Findings
- Latest stable `uniffi` and `uniffi_bindgen` are 0.33.0, updated 2026-11-25. `jni` is 0.22.4 (2026-03-16), `jni-sys` 0.4.1 — [crates.io API](https://crates.io/api/v1/crates/uniffi)
- Latest JNA release is 5.19.1 (lastUpdated 2026-06-12); the JNA 5.18.1 `.aar` is 522,677 bytes (Content-Length), i.e. about 510 KB for all ABIs in one AAR (measured by me with an HTTP HEAD request) — [Maven metadata](https://repo1.maven.org/maven2/net/java/dev/jna/jna/maven-metadata.xml), [jna-5.18.1.aar](https://repo1.maven.org/maven2/net/java/dev/jna/jna/5.18.1/jna-5.18.1.aar)
- Per-ABI split of JNA's `libjnidispatch.so` not measured (gap).
- UniFFI changelog: v0.30.0 (2025-10-08) "Switch to JNA direct mapping."; v0.32.0 (2026-06-30) "On the Kotlin side, call sites must now pass a *direct* `java.nio.ByteBuffer` rather than `ByteArray`." (as summarised by the fetch tool, not a raw quote); v0.31.2 (2026-06-16) fixed direct-mapped `u8`/`u16` returns on Android ARM32; v0.32.1 (2026-09-08) "Kotlin: Fixed checksum failure on aarch64." — [UniFFI CHANGELOG](https://raw.githubusercontent.com/mozilla/uniffi-rs/main/CHANGELOG.md)
- Unreleased block of the changelog: "Kotlin: Calls into Rust no longer allocate a JNA `Structure` for the call status." and "an experimental JNI-based Kotlin bindgen." Also `disable_java_cleaner` renamed to `java_8_compatible`, which gates features needing Java 9 (the fetch tool said this "implies Android minSdk 28"; that implication is the tool's, treat as unverified) — [UniFFI CHANGELOG](https://raw.githubusercontent.com/mozilla/uniffi-rs/main/CHANGELOG.md)
- v0.29.0 (2025-02-06) added opt-out of the runtime checksum checks run at library init for Kotlin and Swift — same changelog.
- A search result described `uniffi-bindgen-kotlin-jni` as experimental, using `jni_sys`, with a claimed "2-4x improvement"; I could not find the benchmark data behind it, so this is unverified — [search summary, docsearch of uniffi-rs](https://docsearch.algolia.com/mcp/docs/repo/mozilla/uniffi-rs)
- UniFFI Gradle docs: JNA 5.12.0 or greater is required with the `@aar` classifier (`implementation "net.java.dev.jna:jna:5.12.0@aar"`); and "JNA has to attach and detach a Java thread into the native thread in every function call" when a non-Java thread calls in or back, so attach threads once — [UniFFI Kotlin Gradle docs](https://mozilla.github.io/uniffi-rs/latest/kotlin/gradle.html)
- Third-party benchmark (uniffi-bindgen-java README, M4 Max, 2026-04-01, JDK 21 JNA vs JDK 25 FFM): call-only 1.83 us (JNA) vs 4.3 ns (FFM); strings 11.46 us vs 324 ns; records 11.62 us vs 371 ns. Desktop JVM, not ART; community crate — [uniffi-bindgen-java benches README](https://docs.rs/crate/uniffi-bindgen-java/0.4.1/source/benches/README.md)
- Gobley: "Currently, Android, Kotlin/JVM, and Kotlin/Native are supported." and "WASM is not supported yet."; forked from UniFFI Kotlin Multiplatform bindings: "Since the original project is no longer maintained, active development now continues here." — [Gobley README](https://github.com/gobley/gobley)
- Gobley Gradle plugins (`dev.gobley.cargo`, `dev.gobley.uniffi`, `dev.gobley.rust`) all show latest 0.3.7, lastUpdated 2025-10-08 on Maven Central; release notes 0.3.6 "Upgraded the default JNA version from 5.17.0 to 5.18.1"; 0.3.1 "Upgraded UniFFI from 0.29.3 to 0.29.4" — [Maven metadata](https://repo1.maven.org/maven2/dev/gobley/gradle/gobley-gradle/maven-metadata.xml), [Gobley releases](https://github.com/gobley/gobley/releases)
- Ubique's `ch.ubique.uniffi.plugin` reportedly supports UniFFI 0.32.0 (search snippet only) — [klibs.io](https://klibs.io/project/UbiqueInnovation/uniffi-kotlin-multiplatform-bindings)
- Async: v0.32.0 "Kotlin and Python now fail to generate bindings when there are async primary constructors." v0.31.2 fixed async functions returning external/RustBuffer types — UniFFI CHANGELOG above.

### Inferences
- With about 5 sync functions on a hot path, JNA's per-call cost (microseconds on desktop, probably worse on ART and ARM32; unmeasured here) matters less than JNA's load cost: JNA loads `libjnidispatch.so`, uses reflection, and UniFFI also runs checksum checks at init. Both hit the cold-start budget. This is my reasoning, not a measurement. Measure on a mid-range device before deciding.
- Gobley being stuck on UniFFI 0.29.x means choosing it pins you to an older UniFFI (and its Kotlin output) than 0.33; a release of 0.3.x for newer UniFFI was not found as of today.
- For about 5 functions, UniFFI's value (generated Swift + Kotlin + Python, one proc-macro interface) is mostly iOS-later convenience. It costs JNA (about 0.5 MB AAR plus init) on Android. A hand-rolled JNI layer avoids both.

### Gaps
- No published Android-device measurement of JNA vs hand-written JNI call overhead or load time was found. Needs a micro-benchmark on-device (Macrobenchmark / `System.nanoTime` around first call).
- The "2-4x" claim for the experimental JNI backend is unverified; its stability and whether it ships in 0.33 is not confirmed (it is in the "unreleased" changelog block).
- How Mozilla (application-services / Firefox Android) ships UniFFI: not retrieved (no source fetched). Unverified background: application-services uses UniFFI Kotlin with JNA and a megazord library; check github.com/mozilla/application-services.
- UniFFI panic behaviour (UniFFI wraps calls in `catch_unwind` and surfaces a panic as an `InternalException` or errors if declared) was not confirmed from the manual in this session.

## Alternatives: hand-written JNI (`jni` crate), cbindgen, Kotlin/Native cinterop, lightest path

### Takeaway
`jni` 0.22.4 is current, but 0.22 is a large API rewrite (EnvUnowned/Env split, closure-based attach, built-in panic-aware `ErrorPolicy`). For about 5 functions with strings/byte arrays in and a small struct out, a hand-written JNI shim (via `jni` crate or raw `jni-sys`) plus a plain `extern "C"` core is the lightest Android path; the same `extern "C"` core gives iOS cinterop with a cbindgen header.

### Cited Findings
- jni 0.22.0 (yanked; fixes in 0.22.2-0.22.4): "`JNIEnv` is no longer a `#[transparent]` FFI-safe pointer wrapper and has been split into `EnvUnowned`... and `Env`."; `Env` borrowed from an `AttachGuard`; "`Outcome` is like a `Result` with the addition of a third `Panic()` variant."; "`ErrorPolicy` is a trait with `on_error` and `on_panic` methods that can log native method errors or throw them as exceptions."; `ThrowRuntimeExAndDefault` and `LogErrorAndDefault` exist; macros `native_method!`, `#[jni_mangle()]`, `bind_java_type!`, `jni_str!` (MUTF-8 literals at compile time). 0.22.0 and 0.22.1 are yanked. Requires "JNI >= 1.4" — [jni-rs CHANGELOG](https://raw.githubusercontent.com/jni-rs/jni-rs/master/CHANGELOG.md)
- 0.22.2 replaced `cesu8` with `simd_cesu8` — same changelog (relevant: modified UTF-8 conversions).
- Android docs say Rust is the recommended memory-safe native language: "Rust is the best choice for memory safe native code on Android. The NDK team is not necessarily able to help you with the problems you face if you go that route" — [NDK memory-debug guide](https://developer.android.com/ndk/guides/memory-debug)
- Kotlin side: the official Android JNI skill says declare `external` methods `private` and expose a public wrapper that validates non-empty inputs and enforces maximum byte length — local file android-skills 1.0.24, `security/android-jni-security/SKILL.md` (Google LLC, last-updated 2026-11-19).

### Inferences
- Lightest design: one `extern "C"` Rust API (about 5 functions, `ptr+len` in, caller-provided or Rust-owned result buffer, `i32` error codes) -> (a) tiny JNI shim exported from the same `.so` for Android (`jni-sys` or `jni`), (b) cbindgen header for Kotlin/Native cinterop on iOS, (c) `wasm-bindgen` wrapper crate for Wasm. Keep core logic free of FFI types. Return a small struct as a packed `ByteArray` (fixed layout, e.g. little-endian fields) to avoid object construction in JNI.
- Project Panama/FFM: not available on Android. Not retrieved from a source; I did not verify ART status. Unverified.

### Gaps
- No source fetched for cbindgen current version, Kotlin/Native cinterop details, or other JNI generators (e.g. `flapigen`, Mozilla's tools). Not answered.
- `jni` 0.22 Android-specific notes: "The page contains no Android-specific notes" in the changelog.

## Building: cargo-ndk, rust-android-gradle, Gobley plugin, NDK, ABIs, jniLibs

### Takeaway
NDK r30 is the current LTS ("2026 LTS"); Rust says it supports the most recent LTS NDK. cargo-ndk is 4.1.2. The Mozilla `rust-android-gradle` README now says AGP 9.0+ / Gradle 9.1+ (plugin 0.11.0), so it is a candidate. All Rust Android targets you need are Tier 2 with std.

### Cited Findings
- NDK: "NDK r30 (2026 LTS)"; "Supported until NDK r32 is released"; NDK r31 beta 1 expected Nov 30, 2026 — [NDK wiki](https://github.com/android/ndk/wiki). (Release date of r30 not stated on the page.)
- Rust: "Rust will support the most recent Long Term Support (LTS) Android Native Development Kit (NDK). By default Rust will support all API levels supported by the NDK" — [rustc Android platform support](https://doc.rust-lang.org/rustc/platform-support/android.html)
- Targets: `aarch64-linux-android`, `armv7-linux-androideabi`, `x86_64-linux-android`, `i686-linux-android` are Tier 2 (std available); `riscv64-linux-android` is Tier 3 — [rustc platform support](https://doc.rust-lang.org/rustc/platform-support.html)
- cargo-ndk 4.1.2 (crates.io, 2025-08-09); example: "cargo ndk -t armeabi-v7a -t arm64-v8a -o ./jniLibs build --release"; env `CARGO_NDK_TARGET`, `CARGO_NDK_PLATFORM`, `CARGO_NDK_OUTPUT_PATH`; NDK autodetected or set `ANDROID_NDK_HOME`; MSRV badge 1.86 — [cargo-ndk README](https://github.com/bbqsrc/cargo-ndk), [crates.io](https://crates.io/api/v1/crates/cargo-ndk). Last cargo-ndk release is over 3 months old; not stale per se.
- rust-android-gradle README: "Requires Android Gradle Plugin 9.0 or newer and Gradle 9.1 or newer. Projects still on Android Gradle Plugin 8 can keep using the 0.10.0 release." (README example uses 0.11.0; releases page empty in the fetch) — [mozilla/rust-android-gradle](https://github.com/mozilla/rust-android-gradle). Config-cache compatibility not stated.
- ABIs: NDK supports armeabi-v7a, arm64-v8a, x86, x86_64; "Gradle ... builds for all non-deprecated ABIs by default. To restrict ... use `abiFilters`"; libraries live at `/lib/<abi>/lib<name>.so` — [NDK ABIs](https://developer.android.com/ndk/guides/abis)
- Google Play 64-bit and which ABIs matter: not confirmed from a source in this session.

### Inferences
- With minSdk 29 (Android 10), armeabi-v7a devices still exist (32-bit userspace on some low-end 64-bit chips) but x86/i686 is essentially emulators. Suggested minimal set: arm64-v8a + x86_64 (emulator), and decide on armeabi-v7a by checking Play Console device catalogue. This is my inference; note v0.31.2 UniFFI fixes show ARM32 is still a live Kotlin-bindings concern.
- Simplest robust Gradle integration: a `Exec`-style task (or small convention plugin) invoking `cargo ndk -t arm64-v8a -t x86_64 -o <buildDir>/jniLibs build --release`, declared with `@InputFiles` (Cargo.toml/lock/src) and `@OutputDirectory`, no project access at execution time to stay configuration-cache safe; wire output into `jniLibs` of `:androidApp` (or the `:shared` library). Not verified against AGP 9.1.1 and the `com.android.kotlin.multiplatform.library` plugin in this session.
- Reproducible builds: pin the Rust toolchain (`rust-toolchain.toml`), NDK version (r30 exact build number), commit `Cargo.lock`, build with `--locked`, `--remap-path-prefix`, `-C strip`. Unverified; not cited.

### Gaps
- Gobley Gradle plugin compatibility with AGP 9.x and the new KMP library plugin: not found.
- Exact NDK r30 build number and Rust-on-r30 caveats: not retrieved.
- Whether rust-android-gradle 0.11.0 is released and its last commit date: README-only evidence.

## 16 KB page size

### Takeaway
Google Play: apps targeting API 35+ must support 16 KB pages on 64-bit devices, enforced from February 1, 2027 for updates. NDK r28+ builds 16 KB aligned by default, so r30 needs no flag. Verify with APK Analyzer, `check_elf_alignment.sh`, `llvm-objdump -p`, `zipalign -c -P 16 -v 4`.

### Cited Findings
- "all apps targeting Android 15 (API level 35) and higher must support 16 KB memory page sizes on 64-bit devices on Google Play. Starting February 1, 2027, if your app updates don't support 16 KB memory page sizes, you won't be able to release these updates." — [Android 16 KB page sizes](https://developer.android.com/guide/practices/page-sizes). This page states Feb 1, 2027; I recall earlier deadlines (Nov 2025, then May 2026) from background, so treat the Feb 2027 date as the current one, as the page shows it.
- "NDK version r28 and higher compile 16 KB-aligned by default."; for r27 and lower use `-Wl,-z,max-page-size=16384` and `-Wl,-z,common-page-size=16384` — same page.
- "If you update your tools to the latest versions (AGP version 8.5.1 or higher and NDK version r28 or higher) ... your app is 16 KB compatible by default" — same page.
- Check ELF: `llvm-objdump -p lib.so | grep LOAD` must show `align 2**14` or larger; `check_elf_alignment.sh APK` prints ALIGNED/UNALIGNED for `arm64-v8a`; `zipalign -v -c -P 16 4 APK` ends with "Verification successful"; `bundletool dump config --bundle=<aab> | grep alignment` should show `PAGE_ALIGNMENT_16K` — same page.
- RELRO: when `GNU_RELRO` shares a writable LOAD segment, its end address must be 16 KB aligned or the app can SIGSEGV; "typically happens if the `.so` file was built with NDK toolchain r27 and lower without enabling the relevant flags." Check with `llvm-readelf -Wl lib.so | grep 'LOAD\|RELRO\|Type'` — same page.
- Uncompressed libs: "16 KB devices require apps that ship with uncompressed shared libraries to align them on a 16 KB zip-aligned boundary", needs AGP 8.5.1+; and with `extractNativeLibs=false` "you'll likely notice a slight increase in your app's binary size after compiling using a 16 KB ELF alignment. Optimizations to the package manager in Android 15 negate the runtime costs" — same page.
- Remove `PAGE_SIZE` assumptions; use `sysconf(_SC_PAGESIZE)`; "Look for usages of `mmap()` and other APIs that require page-aligned arguments" — same page.
- 16 KB backcompat mode exists for 4 KB aligned libs, and "In Android 17, you can also force 16 KB backcompat off for every app and cause any incompatible binary to immediately abort" — same page.

### Inferences
- Rust code that uses `memmap2` is fine (it queries page size at runtime); any hard-coded 4096 alignment for offsets of the blocklist file must be fixed (use 16384 alignment for mmap offsets, or map from offset 0 of a standalone file). Inference.
- Add a CI step: build APK, run `check_elf_alignment.sh` and `zipalign -c -P 16 -v 4`.

### Gaps
- `useLegacyPackaging=false` semantics under AGP 9 for the KMP library plugin: not retrieved.

## Binary size for Rust on Android

### Takeaway
No reported .so sizes for similar crates were found in this session. Release-profile settings below are standard Cargo knobs from my background knowledge (unverified here). Measure the actual `.so` per ABI with `cargo bloat` / `twiggy`.

### Cited Findings
- Android docs: PAC/BTI adds about 1% code size ("Enabling PAC/BTI will cause a slight increase in code size, typically 1%."); flag `-mbranch-protection=standard` for C; arm64 only — [NDK ABIs](https://developer.android.com/ndk/guides/abis). For Rust arm64 use `-C target-feature`/`-Z branch-protection` (nightly) — unverified.
- `url` 2.5.9 (2026-11-20), `idna` 1.1.0 (2025-08-21), `icu_normalizer` 2.4.0, `psl` 2.1.267 (updated 2026-11-29), `publicsuffix` 2.3.0 (2024-11-14), `ed25519-dalek` 3.0.0 (2026-07-06) — [crates.io API](https://crates.io/api/v1/crates/url)

### Inferences (unverified, not cited)
- Profile: `[profile.release] opt-level="z"` (or "s"), `lto="fat"`, `codegen-units=1`, `strip=true`, `panic="abort"` is smallest but conflicts with `catch_unwind`. Because the plan requires panics to become error codes, use `panic="unwind"` and `catch_unwind` at every FFI entry. Choose one; do not combine `panic="abort"` with a reliance on `catch_unwind`.
- `url` 2.5.x uses `idna` 1.x, which embeds ICU4X-derived normalization data; data size is a known cost (unmeasured). `psl` embeds the list at compile time as code, with the fast lookup; check its size on your target.
- Prefer a sorted-hash blocklist mmapped as data; the `.so` stays small.

### Gaps
- No measured `.so` sizes, no `build-std` evidence, no icu4x data size sources found.

## Panic and error handling at the boundary; abort, tombstones

### Takeaway
Android keeps native crash data in a tombstone and gives apps API 31+ access via `ApplicationExitInfo.getTraceInputStream()` as protobuf. Whether tombstones include memory near registers/stack that could contain URL bytes was not confirmed from an official page; plan as if it can.

### Cited Findings
- Tombstone: contains "stack traces for all the threads in the crashing process", "a full memory map", "a list of all open file descriptors" — [source.android.com debug](https://source.android.com/docs/core/tests/debug). The page did not say whether memory near registers or the stack is dumped.
- `ApplicationExitInfo`: "Beginning with API 31, tombstone traces will be returned for `REASON_CRASH_NATIVE`, with an InputStream containing a protobuf with this schema [tombstone.proto]. ... crashes may be overwritten by newer crashes (including from other applications), so this may still return null." `REASON_CRASH_NATIVE` since API 30. — [ApplicationExitInfo](https://developer.android.com/reference/android/app/ApplicationExitInfo)
- jni crate 0.22: `ErrorPolicy::on_panic` exists to throw or log panics — jni-rs CHANGELOG above.
- Local Google JNI skill: "Check `ExceptionCheck()`" and "unhandled pending JVM exceptions" are listed risks; throw `IllegalArgumentException` via `ThrowNew` on bounds failure — local SKILL.md path above.

### Inferences
- From background knowledge (unverified here): tombstones can include memory dumps around register values and stack words, so a URL pointer held in a register or buffer on the stack could appear; mitigations: avoid keeping secrets/URLs in registers longer than needed is impractical, so instead (1) `catch_unwind` everywhere so aborts are rare, (2) keep input copies zeroized via `zeroize` where cheap, (3) do not upload tombstones from apps without scrubbing; Play vitals native crashes upload stack traces. Verify in `tombstone.proto` which fields exist (`memory_dump`, etc.).
- `catch_unwind` needs `panic="unwind"`; a panic across `extern "C"` aborts by default in current Rust (unverified detail), so wrap every entry.

### Gaps
- Official statement on tombstone memory-dump contents not found; read `tombstone.proto` directly.
- UniFFI panic behaviour not confirmed from docs.

## Load-time strategy, mmap

### Takeaway
No source retrieved for `System.loadLibrary` cost, Application-vs-trampoline loading, or mmap behaviour; this section is mostly gaps. Official statement exists that with `extractNativeLibs=false` libraries are mapped from the APK.

### Cited Findings
- Package manager "copies them to `<nativeLibraryDir>/`" on install for extracted libs; with `extractNativeLibs=false` there is no extraction and the 16 KB guide notes Android 15 package-manager optimizations make the alignment size cost negligible — [NDK ABIs](https://developer.android.com/ndk/guides/abis), [16 KB page](https://developer.android.com/guide/practices/page-sizes)
- Custom allocators: Android uses scudo; on 16 KB devices a pinned page costs more RSS — [16 KB page](https://developer.android.com/guide/practices/page-sizes)
- JNI: pass file descriptors, not paths, across JNI and `pread`/`mmap` the fd; do not `close(fd)` owned by `ParcelFileDescriptor`; `dup(fd)` if you need ownership — local android-jni-security SKILL.md

### Inferences (unverified)
- Load in the trampoline activity's static init (or lazily on first use) rather than `Application.onCreate`, to avoid paying for it in other entry points; `System.loadLibrary` of a small stripped `.so` is typically sub-millisecond to a few ms, but this must be measured on-device. The blocklist file: open in app-private storage, `mmap` read-only `MAP_SHARED`, `madvise(MADV_RANDOM)` for hash lookups; cold page cache after reboot means first lookups incur page faults (flash read), so keep the filter in front.

### Gaps
- No measurements; no source for linker namespace issues, page cache warmth, low-memory behaviour of file mappings.

## JNI security and correctness, memory tagging, fuzzing

### Takeaway
Google's local skill and jni-tips give concrete rules. MTE is production-viable on supported devices via manifest opt-in; HWASan and GWP-ASan cover testing and field detection. cargo-fuzz is 0.13.2.

### Cited Findings
- Rules (Google LLC skill, 2026-11-19): validate `GetArrayLength()` and `ExceptionCheck()` after `GetByteArrayRegion`; check nullptr after `GetByteArrayElements`/`GetStringUTFChars` and release on all paths; "NEVER pass raw file or network bytes directly to `env->NewStringUTF()`" because output must be valid Modified UTF-8, or return a `jbyteArray`; call `DeleteLocalRef` in loops; `JNIEnv*` must never be shared across threads — local SKILL.md
- Guidance order from NDK team: "Always use PAC/BTI ... Always use GWP-ASan ... Use HWASan to detect memory errors during testing ... MTE is available as an option on select devices"; HWASan ~100% CPU, ~50% code size, 10-35% memory overhead; MTE false-negative 1 in 16 vs HWASan 1 in 256; "There are no commercially available devices with MTE enabled by default in 2024" (older than 2025, possibly outdated, not rechecked) — [NDK memory-debug](https://developer.android.com/ndk/guides/memory-debug)
- `cargo-fuzz` 0.13.2 (2026-06-09) — [crates.io](https://crates.io/api/v1/crates/cargo-fuzz)
- Full `jni-tips.md` (GetStringCritical, local ref limits) available locally at `.../references/android/ndk/guides/jni-tips.md`, not summarised here beyond the skill.

### Inferences
- Use `GetByteArrayRegion` into a bounded stack/heap buffer (length-capped in Kotlin and Rust), return `jbyteArray`, avoid `GetStringCritical` entirely (it blocks GC); convert Kotlin `String` to UTF-8 `ByteArray` in Kotlin to sidestep modified-UTF-8 handling.
- `memtagMode` manifest attribute details not fetched this session (`android:memtagMode="async|sync"` from background knowledge, unverified).

### Gaps
- `memtagMode` doc page and Rust-specific MTE notes not fetched.

## Supply chain: cargo-deny, cargo-vet, cargo-audit, lockfile, vendoring

### Takeaway
All three tools are actively released as of Nov 2026. No policy documents fetched; recommendations are standard practice and unverified.

### Cited Findings
- Versions: cargo-deny 0.22.2 (2026-11-27), cargo-vet 0.10.3 (2026-10-22), cargo-audit 0.23.0 (2026-11-10) — [crates.io API](https://crates.io/api/v1/crates/cargo-deny)
- REA rule in the user's global instructions requires vetting new dependencies (package name, `npm audit signatures` analogue, install scripts, static analysis) — user config, not external.

### Inferences (unverified)
- CI: `cargo deny check` (advisories, licenses, bans, sources), `cargo audit` or deny advisories, `cargo vet` with imports of Mozilla/Google audits, commit `Cargo.lock`, build `--locked`, consider `cargo vendor` for offline reproducible builds.

### Gaps
- No docs read for cargo-deny/cargo-vet; imports of third-party audit sets not checked.

## iOS and Wasm later

### Takeaway
Not researched with sources. Gobley README says Kotlin/Native is supported and Wasm is not; UniFFI generates Swift too.

### Cited Findings
- Gobley: "Currently, Android, Kotlin/JVM, and Kotlin/Native are supported." "WASM is not supported yet." — [Gobley README](https://github.com/gobley/gobley)
- Rust iOS/Wasm targets: `wasm-bindgen` latest 0.2.130 (2026-10-30) — [crates.io](https://crates.io/api/v1/crates/wasm-bindgen)

### Inferences (unverified)
- Keep the core crate `no FFI types, no JNI, no std::fs/mmap in the public core` behind a trait or feature flag so Wasm can swap the blocklist storage; keep a thin `ffi_c` crate (`crate-type = ["cdylib","staticlib"]`) and a separate `wasm` crate; avoid threads, `std::time`, and file mmap in the core. cinterop over a cbindgen header and an XCFramework is the standard path; not sourced.

### Gaps
- No sources for cinterop, XCFramework packaging, or wasm-bindgen with the `url`/`idna` crates (Wasm size).
