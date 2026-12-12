# 13 · Project structure
> Status: draft for review · Researched 2026-12-01 · Applies to: every folder in the repository

Docs 01, 02 and 08 decide the modules, the layers and the two Rust crates. This doc decides where each file goes inside them and where each kind of test lives, so that a file's path says what it is and what may depend on it. It owns paths: where another doc shows a different path, this one is right, and "Changes to the other docs" lists the four places.

The first slice was built on 2026-12-02: `:shared` and `:androidApp` in their packages, with one screen. `rust/` and `:engine` followed on 2026-12-03 with the entry rules of the check and the JNI shim. The router and the verdict activity followed the same day, with one warning screen. `:benchmark` does not exist yet. Paths marked `[Verify]` are checked when the folder is first created.

Tags: `[Google]` `[JetBrains]` `[Rust]` say whose guidance a rule follows · `[Our call]` our decision · `[Verify]` not trusted until the build has run.

## Rules

### STRUCT-1 · A file's package names its module `[Our call]`
`:androidApp` is `id.sndirian.cgat.*`, `:shared` is `id.sndirian.cgat.shared.*`, `:engine` is `id.sndirian.cgat.engine`, `:benchmark` is `id.sndirian.cgat.benchmark`. The folder path under `kotlin/` equals the package. **Why:** an import line then tells you which module a class comes from. The template puts shared code in `id.sndirian.cgat`, the app's own package, so the template files move when the structure is built.

### STRUCT-2 · In `:shared`, layer first, then one folder per screen or data source `[Google]` `[Our call]`
`domain/` is flat. `data/<source>/` holds one data source with its repository. `ui/<screen>/` holds everything one screen needs. A screen folder never imports from another screen folder; something two screens share moves to `ui/components/` or down into `domain/`. **Why:** Google allows packages in place of modules: "In small apps, you can choose to place data layer types in a data package or module." With ten screens, a folder per screen is the smallest unit that can be read, tested and deleted alone. **Source:** [Architecture recommendations](https://developer.android.com/topic/architecture/recommendations)

### STRUCT-3 · Every screen is the same three files `[Google]` `[Our call]`
`HomeScreen.kt` (the `HomeRoute` composable that owns the ViewModel, the stateless `HomeScreen`, and its previews), `HomeViewModel.kt` and `HomeUiState.kt`. Route keys, the back stack and the one `NavDisplay` for all screens sit in `ui/navigation/`. Outside screens, one public type per file, named after it. **Why:** Now in Android names files the same way (`BookmarksScreen.kt`, `BookmarksViewModel.kt`, `BookmarksViewModelTest.kt`). It keeps a `navigation/` folder per feature because its features are modules; ours are folders, so one is enough, and JetBrains says the same for routes: "For small projects where all routes exist in one module, use a sealed interface." Now in Android gives a UI state its own file only when it is a type of its own; always doing so is our call, for the sake of one fixed shape. **Source:** [Now in Android](https://github.com/android/nowinandroid) file listing, read 2026-12-01; [Navigation 3 in Compose Multiplatform](https://kotlinlang.org/docs/multiplatform/compose-navigation-3.html)

### STRUCT-4 · Names say what a class is `[Google]`
An interface in `commonMain` gets the plain name (`Fetcher`). Its Android implementation is named for its mechanism (`OkHttpFetcher`, `KeystoreSiteHasher`) and sits in the same package under `androidMain`. Fakes are `Fake…`. An `actual` goes in `Name.android.kt` beside the `Name.kt` that declares it, as the template does. **Why:** "Use meaningful names for the implementations of interfaces" and "Prefix fake implementations with Fake, as in FakeAuthorsRepository." **Source:** [Architecture recommendations](https://developer.android.com/topic/architecture/recommendations), Naming conventions

### STRUCT-5 · A test sits at the same path as the file it tests `[Our call]`
`…/ui/home/HomeViewModel.kt` is tested by `…/ui/home/HomeViewModelTest.kt` in the test source set. Fakes for `:shared` live in one package, `shared/src/commonTest/…/shared/testing/`. `:androidApp`'s tests cannot see that folder, so they keep their own few fakes in `androidApp/src/test/…/testing/`. A separate `:testing` module (Now in Android's `core:testing`) is added only when a third copy of a fake would be needed. **Why:** nobody has to search for a test, and four modules stay four (BUILD-3).

### STRUCT-6 · Logic lives in the lowest place that can test it without a device `[Our call]`
Ask in this order: is it a check on a link (then Rust, `cgat-core`); can it be common Kotlin (`commonMain`, tested on the JVM); does it need the Android SDK (`androidMain`); does it need an Activity, an intent or `:engine` (`:androidApp`). Activities and workers hold wiring only. Two consequences: the router's "forward or show a screen" decision is a pure function in `router/RouteDecision.kt` with a host test, and the decoder for the engine's byte reply is common code in `data/check/`, so the iOS app reuses it. **Why:** device tests are the slowest and flakiest we have, and QA-10 already sends each layer to its cheapest test.

### STRUCT-7 · Screen tests go in `androidDeviceTest`, not `commonTest` `[JetBrains]` `[Our call]` `[Verify]`
Tests that call `runComposeUiTest` live in `shared/src/androidDeviceTest/`. `commonTest` holds only tests that pass on the JVM. **Why:** QA-11 quotes JetBrains that common Compose tests cannot run in Android host tests, and `:shared:testAndroidHostTest` compiles `commonTest` too, so a screen test placed there fails every pull request. The tests use the common API, so they move to a shared folder unchanged when the iOS app starts. JetBrains also requires the folder for another reason: "the androidDeviceTest directory should have at least the AndroidManifest.xml file that points to the general activity that the tests will use". **Source:** [Testing Compose Multiplatform UI](https://kotlinlang.org/docs/multiplatform/compose-test.html)

### STRUCT-8 · The Rust workspace is a virtual manifest with its crates under `crates/` `[Rust]` `[Our call]`
`rust/Cargo.toml` has no `[package]`. It sets `members = ["crates/*", "xtask"]`, `resolver = "3"`, and the shared `[workspace.package]` (edition 2024, `rust-version`, `publish = false`, `license = "MPL-2.0"`), `[workspace.dependencies]`, `[workspace.lints]` and `[profile.release]`. Members inherit with `workspace = true`. The toolchain pin, `Cargo.lock`, `deny.toml` and cargo-vet's `supply-chain/` all sit in `rust/`, and every cargo command runs from there. **Why:** Cargo says a virtual manifest is for when "you want to keep all the packages organized in separate directories", and that "resolver must be set explicitly in virtual workspaces as they have no package.edition to infer it from". A wasm crate and a tools crate are already planned, and the flat `crates/` layout makes adding one a new folder and nothing else. matrix-rust-sdk and Bitwarden's SDK use `crates/`, and libsignal's root manifest sets the same `resolver = "3"`, `[workspace.package]` and edition 2024. rustup finds `rust-toolchain.toml` "by walking up the directory tree", so the pin applies only to commands run inside `rust/`. **Source:** [Cargo workspaces](https://doc.rust-lang.org/cargo/reference/workspaces.html), [Cargo resolver](https://doc.rust-lang.org/cargo/reference/resolver.html), [Large Rust Workspaces](https://matklad.github.io/2021/08/22/large-rust-workspaces.html) (2021), [rustup overrides](https://rust-lang.github.io/rustup/overrides.html)

### STRUCT-9 · `cgat-core` has one file per step a link passes through `[Our call]`
`lib.rs` holds the public API and `#![forbid(unsafe_code)]`, and nothing else. Every other file is a private module named for its step, in the order the tree below lists them. A module that outgrows one file becomes `step.rs` plus a `step/` folder; no `mod.rs`. **Why:** someone chasing a wrong verdict follows the link through the files in order. The step names follow the plan and may change with the engine's design; the rule is one step per file and an API-only `lib.rs`.

### STRUCT-10 · One integration test binary per crate; unit tests only for private code `[Rust]` `[Our call]`
Each crate's tests are modules of one binary, `tests/it/main.rs`, and reach the crate through its public API. They find the case files with `env!("CARGO_MANIFEST_DIR")` and a relative path to `rust/testdata/`. A `#[cfg(test)] mod tests` at the bottom of a source file is for a private helper the public API cannot reach. **Why:** "rustc needs to repeatedly re-link the library crate with each of the integration tests. That is why I recommend that large projects should have only one integration test crate with several modules." Doc 12's seven test files stay as they are and become seven modules. This is the less common form: of five Rust projects like ours, only matrix-rust-sdk uses it, and the rest keep one file per test binary. We take it because every test here shares one reader for the case files, which a single binary shares as a plain module. **Source:** [Delete Cargo Integration Tests](https://matklad.github.io/2021/02/27/delete-cargo-integration-tests.html) (2021), [Cargo project layout](https://doc.rust-lang.org/cargo/guide/project-layout.html)

### STRUCT-11 · Generated tables are checked in and rebuilt by `xtask`; no build scripts `[Our call]` `[Verify]`
A table compiled into the engine (the Public Suffix List, the confusables map) is a generated `.rs` file under `crates/cgat-core/src/data/`, written by `cargo xtask gen-tables` from the pinned source files in `rust/data/`. CI runs the command and fails when the output differs from what is committed. `xtask` is an ordinary unpublished binary crate; it also writes the 5-million-entry test list (RUST-15). **Why:** RUST-19 refuses build scripts without review, a build script would run on every build of the shipped library, and a checked-in table shows its diff in the pull request that changes it. Which tables are compiled in and which travel in the signed list is doc 08's question.

### STRUCT-12 · Fuzz targets sit in a `fuzz/` package inside the crate they fuzz `[Rust]`
`crates/cgat-core/fuzz/` holds the core's targets and carries its own `[workspace]` table, which keeps it out of the main workspace. `cgat-ffi` gets its own when its first target is written. The `corpus/`, `artifacts/` and `coverage/` folders are not committed. **Why:** cargo-fuzz 0.13.2 writes exactly that for a crate inside a workspace ("Use independent workspace for fuzzers") and ignores those three folders, because the targets need the nightly toolchain and the sanitiser flags that the shipped build must not get (RUST-17). This is where `cargo fuzz init` puts it, and libsignal, the closest project to ours, does the same (`rust/protocol/fuzz`). Each fuzz package has its own lockfile, which cargo-deny and cargo-vet must cover too. **Source:** [cargo-fuzz templates](https://github.com/rust-fuzz/cargo-fuzz/blob/main/src/templates.rs), [structure-in-the-wild.md](research_notes/structure-in-the-wild.md)

### STRUCT-13 · A folder appears with its first real file `[Our call]`
The trees below say where a thing goes when it exists. Building the structure creates the modules, the build files, the manifest entries and the entry points, and no empty package or placeholder class. `benches/`, a C header, `cgat-wasm`, `iosMain` and `:testing` arrive with their first use. **Why:** an empty folder tells a reader something exists that does not.

## Setup

File names inside a package are the expected ones, not a contract; the folders and the naming rules are.

### Repository

```
Cgat/
├── README.md               what Cgat is, how to build and test it, the repository layout
├── README.id.md            a short Indonesian README
├── LICENSE                 MPL-2.0, for everything not listed in THIRD_PARTY_NOTICES.md
├── THIRD_PARTY_NOTICES.md  the licences of the test data, font, icon and build files others made
├── CONTRIBUTING.md         how to send a pull request: forks, commits, tests, the required checks
├── SECURITY.md             how to report a vulnerability privately
├── CODE_OF_CONDUCT.md      Contributor Covenant 2.1
├── AGENTS.md               entry file for every agent: the rules that break silently and where to go
├── CONTEXT.md              where the project stands and how to work in it
├── CLAUDE.md               one line, @AGENTS.md, so Claude Code loads the entry file
├── _shared/                these docs and the research notes
├── _tools/                 CONTEXT.md (the commands) and e2e.sh, which runs the Maestro flows on one local device (E2E-1)
├── settings.gradle.kts     includes the four modules
├── build.gradle.kts        plugin versions and the gate tasks of doc 10 (QA-3, QA-4)
├── gradle/                 libs.versions.toml, verification-metadata.xml, daemon JVM, wrapper
├── androidApp/  shared/  engine/  benchmark/
├── rust/                   cargo workspace, its test data and tools
├── maestro/                config.yaml and flows/e2eNN-*.yaml (doc 14)
└── .github/
    ├── workflows/          pull request, nightly and release jobs (QA-14)
    ├── ISSUE_TEMPLATE/     issue forms (bug, feature, wrong verdict); questions go to Discussions, vulnerabilities to private reporting
    ├── pull_request_template.md  the checklist every pull request fills in
    ├── CODEOWNERS          requests the maintainer's review on every pull request
    ├── FUNDING.yml         the links behind the Sponsor button
    └── dependabot.yml      a weekly pull request that updates the SHA-pinned actions
```

### `:androidApp`

```
androidApp/
├── build.gradle.kts · proguard-rules.pro · lint.xml
└── src/
    ├── main/
    │   ├── AndroidManifest.xml
    │   ├── kotlin/id/sndirian/cgat/
    │   │   ├── CgatApp.kt · AppGraph.kt
    │   │   ├── router/     RouterActivity · RouteDecision (pure) · LinkForwarder · AfterHandOff
    │   │   ├── verdict/    VerdictActivity
    │   │   ├── main/       MainActivity
    │   │   ├── entry/      share, selected-text and .apk activities
    │   │   ├── platform/   EngineLinkChecker (calls :engine, hands the bytes to :shared's decoder)
    │   │   ├── update/     ListUpdateWorker
    │   │   ├── role/       browser-role request, role-check worker
    │   │   └── reports/    Reports (interface) · FirebaseReports (the only file that imports Firebase, FIRE-9)
    │   └── res/            launcher icon, app name, the router's no-window theme
    ├── debug/              debug-only manifest switches (doc 07)
    ├── test/kotlin/id/sndirian/cgat/          host tests, same packages; testing/ for fakes
    └── androidTest/kotlin/id/sndirian/cgat/   device tests: router end to end, intents, leaks, accessibility
```

### `:shared`

```
shared/
├── build.gradle.kts
└── src/
    ├── commonMain/
    │   ├── kotlin/id/sndirian/cgat/shared/
    │   │   ├── domain/         Verdict · Reason · CheckResult · LinkChecker · ErrorCode
    │   │   ├── data/
    │   │   │   ├── check/      EngineReply (decodes the engine's bytes into a CheckResult)
    │   │   │   ├── settings/   Settings · SettingsRepository
    │   │   │   ├── trusted/    TrustedSitesRepository · SiteHasher
    │   │   │   ├── lookup/     Fetcher and the reputation, domain-age and short-link lookups
    │   │   │   ├── list/       list update steps and state
    │   │   │   └── directory/  official contacts and help content
    │   │   └── ui/
    │   │       ├── theme/ · components/
    │   │       ├── navigation/ Routes · BackStack · AppNavDisplay
    │   │       └── home/       HomeScreen · HomeViewModel · HomeUiState
    │   │           (the same three files in checking/ warning/ blocked/ onboarding/ apk/ contacts/ help/ settings/)
    │   └── composeResources/   values/ (Indonesian) · values-en/ · font/ · drawable/
    ├── androidMain/kotlin/id/sndirian/cgat/shared/data/
    │       settings/SettingsStore.android.kt · trusted/KeystoreSiteHasher · lookup/OkHttpFetcher
    ├── commonTest/kotlin/id/sndirian/cgat/shared/
    │       testing/ (FakeLinkChecker, FakeSettingsRepository, FakeFetcher) · then the same paths as commonMain
    ├── androidHostTest/kotlin/…     Android classes on the JVM: the SQLite table, the DataStore file
    └── androidDeviceTest/           AndroidManifest.xml · screen tests · the Keystore hasher
```

JetBrains fixes the resource folder names: "Images should be in the drawable directory", "Fonts should be in the font directory", "Strings should be in the values directory", and a language is a suffix on the folder name. Previews sit in the screen's own file in `commonMain`: since Compose Multiplatform 1.10 "the original AndroidX annotation is now fully multiplatform".

### `:engine` and `:benchmark`

```
engine/
├── build.gradle.kts        the cargo-ndk task (RUST-9)
└── src/
    ├── main/kotlin/id/sndirian/cgat/engine/Engine.kt
    └── androidTest/kotlin/id/sndirian/cgat/engine/   EngineTest (loads the library, the limits, a sample of corpus rows) · ListSpeedTest (RUST-15)

benchmark/
└── src/main/kotlin/id/sndirian/cgat/benchmark/       RouterTapBenchmark · StartupBenchmark · BaselineProfileGenerator
```

`:engine` has no host tests: `Engine` loads the native library when first touched, and that library exists only for Android targets.

### `rust/`

```
rust/
├── Cargo.toml              virtual manifest (STRUCT-8)
├── Cargo.lock              committed (RUST-19)
├── rust-toolchain.toml     the stable pin
├── deny.toml · clippy.toml · supply-chain/
├── .cargo/config.toml      alias: xtask = "run -p xtask --"
├── crates/
│   ├── cgat-core/
│   │   ├── src/
│   │   │   ├── lib.rs        public API only: check, the list type, Verdict, Reason, error codes
│   │   │   ├── parse.rs      1 · WHATWG parse and the refuse rules
│   │   │   ├── host.rs       2 · UTS46, Punycode, IP forms
│   │   │   ├── suffix.rs     3 · Public Suffix List, registrable domain
│   │   │   ├── skeleton.rs   4 · UTS39 confusable skeleton
│   │   │   ├── lookalike.rs  5 · brand comparison
│   │   │   ├── list.rs       6 · the signed list over &[u8]: header, filter, lookup, and the writer the tools use
│   │   │   ├── signals.rs    7 · context and the readers for lookup replies
│   │   │   ├── verdict.rs    8 · signals to a verdict with reasons
│   │   │   ├── reply.rs      9 · the byte reply Kotlin decodes (RUST-3)
│   │   │   └── data/         generated tables (STRUCT-11)
│   │   ├── fuzz/             Cargo.toml with its own [workspace] · fuzz_targets/   (STRUCT-12)
│   │   └── tests/it/
│   │       ├── main.rs       module list only
│   │       ├── corpus.rs     reads a case file, decodes \u{XXXX}, collects failures
│   │       ├── json.rs       reads the WPT files, lone surrogates included (no dependency)
│   │       ├── parity_wpt.rs · parity_tricks.rs · lookalikes.rs · context.rs · false_positives.rs · recall.rs   (doc 12)
│   │       ├── list.rs       every entry is found, random names are not (TEST-10)
│   │       └── reply.rs      the reply fixtures
│   └── cgat-ffi/
│       ├── src/
│       │   ├── lib.rs        the empty panic hook and the module list
│       │   ├── capi.rs       extern "C" exports, each inside catch_unwind
│       │   ├── jni.rs        the Android shim (compiled for Android only)
│       │   └── map.rs        duplicate the descriptor, map it read-only
│       └── tests/it/main.rs  the C API called from Rust: null, empty, over the cap, a panic becomes a code
├── xtask/src/main.rs       gen-tables, gen-list; never shipped
├── data/                   pinned sources for the generated tables
└── testdata/
    ├── engine/             the corpus (doc 12, TEST-1)
    └── reply.tsv           reply fixtures as hex, one row per case
```

The list writer sits beside the reader in `list.rs` so that the property test, the test-list generator and the list pipeline all use the one implementation the phone reads with. Link-time optimisation drops it from the shipped library because nothing in `cgat-ffi` calls it.

Root manifest, replacing the first block in doc 08's Setup (the profile and lint entries there are unchanged):

```toml
[workspace]
members = ["crates/*", "xtask"]
resolver = "3"

[workspace.package]
edition = "2024"
rust-version = "1.100"   # verify: lowest version the pinned crates accept
publish = false
license = "MPL-2.0"
```

`cgat-core` keeps `#![forbid(unsafe_code)]` in `lib.rs` instead of a workspace lint, because `cgat-ffi` inherits the same lint table and needs `unsafe`.

### What is tested where

| What | Test lives in | Runs on | Command |
|---|---|---|---|
| Every link check: parsing, lookalikes, verdicts, recall | `rust/crates/cgat-core/tests/it/` over `rust/testdata/engine/` | Host | `cargo test` in `rust/` |
| List format | `tests/it/list.rs` | Host | same |
| C API safety | `cgat-ffi/tests/it/`, each crate's `fuzz/` | Host; nightly job, 10 minutes (QA-17) | `cargo test`; `cargo +nightly fuzz run <target>` |
| Reply layout, Rust side and Kotlin side | `tests/it/reply.rs` and `shared/src/androidHostTest/…/data/check/` over the same `reply.tsv` | Host | both commands |
| ViewModels, repositories, lookups, list update steps | `shared/src/commonTest/` | JVM | `./gradlew :shared:testAndroidHostTest` |
| SQLite table, DataStore file | `shared/src/androidHostTest/` | JVM, Robolectric | same |
| Screens, Keystore hasher | `shared/src/androidDeviceTest/` | Device, run locally (QA-17) | `./gradlew :shared:connectedAndroidDeviceTest` |
| Router decision, adapters | `androidApp/src/test/` | JVM | `./gradlew :androidApp:testDebugUnitTest` |
| Router end to end, intents, role, leaks, accessibility | `androidApp/src/androidTest/` | Device, run locally | `./gradlew :androidApp:connectedDebugAndroidTest` |
| JNI shim and the packaged library, list speed | `engine/src/androidTest/` | Device, run locally | `./gradlew :engine:connectedDebugAndroidTest` |
| What a person sees across the whole app: taps, screens, buttons | `maestro/flows/` | Device, run locally (doc 14) | `_tools/e2e.sh <serial>` |
| Tap and startup time | `benchmark/` | Real phone | doc 03 |

### Where does a new file go

| You are adding | It goes in |
|---|---|
| A rule that decides whether a link is safe | `rust/crates/cgat-core/src/`, in the file for its step, with rows in `rust/testdata/engine/` |
| A test case for the engine | A row in a `rust/testdata/engine/*.tsv` file; no Rust change (TEST-1) |
| A screen | `shared/…/ui/<screen>/` with its three files, a route in `ui/navigation/`, strings in both `values` folders |
| Something the app stores or fetches | An interface and repository in `shared/…/data/<source>/`, its Android part in the same package under `androidMain`, a fake in `testing/` |
| Code that needs an Activity, an intent, WorkManager or Firebase | `androidApp/…/<package for that job>/` |
| A new native entry point | `cgat-ffi/src/capi.rs` and `jni.rs`, the private `external` function and its public wrapper in `Engine.kt`, a fuzz target |
| A library | Nowhere until BUILD-13 and QA-16 are answered; then `gradle/libs.versions.toml` or `[workspace.dependencies]` |

## How we check it

| Rule | Check | When |
|---|---|---|
| STRUCT-1 | The banned-calls scan (QA-3) gains one pattern: a `package` line that does not match the file's module | Every pull request |
| STRUCT-2, ARCH-6 | The same scan: no `androidx.compose` import under `domain/` or `data/`, no import of one `ui/<screen>` package from another | Every pull request |
| STRUCT-7 | `:shared:testAndroidHostTest` passes, which it cannot with a screen test in `commonTest` | Every pull request |
| STRUCT-9, STRUCT-10 | Review: `lib.rs` declares modules and exports, no logic; one `tests/it/` per crate | Every pull request |
| STRUCT-11 | `cargo xtask gen-tables` followed by `git diff --exit-code` | Every pull request |
| STRUCT-13 | Review | Every pull request |

## Open questions

### Changes to the other docs
Approving this doc approves these four edits, which are not made yet:
1. Done on 2026-12-03, when the workspace was built this way: doc 08 Setup points at the real manifest, and RUST-2 says `rust/crates/cgat-core`.
2. Doc 12 Setup: the seven files under `tests/` move to `tests/it/`, and `recall-baseline.tsv` moves to `rust/testdata/engine/`.
3. Doc 10's test table: "Compose UI: `shared/src/commonTest`" becomes `shared/src/androidDeviceTest` (STRUCT-7).
4. Doc 02's tree gains `data/check/` in `:shared`, and its `shared/androidMain` line gains the `data/<source>/` packages.

### Decided
- Decided by the owner on 2026-12-03: the engine stays in this repository's `rust/` workspace, and the corpus scripts move with the corpus, one-off helpers included, to be pruned once the engine runs on the corpus.

### Verify in the first build
- That a host test in `:shared` can read `../rust/testdata/reply.tsv` by a relative path; if not, the Kotlin side reads a copy checked by CI.
- That a crate inheriting `[lints] workspace = true` cannot add its own entries, which is why `forbid(unsafe_code)` stays in `lib.rs`.
- Stable Rust on 2026-12-01 is 1.100.1; the pin is the newest stable that `jni` 0.22.4 and the audit tools accept.

### Checked in the first build (2026-12-02)
- `:shared:testAndroidHostTest` runs the tests in `commonTest` as well as those in `androidHostTest`: the template's sample test in each folder ran. STRUCT-5 and STRUCT-7 rest on it.
- `:shared:connectedAndroidDeviceTest` and `:androidApp:connectedDebugAndroidTest` exist under AGP 9.1.1 (read from the task list; neither has been run).
- `allWarningsAsErrors` and `extraWarnings` (BUILD-11) pass on both modules.
- The release build with R8 and resource shrinking passes (1.5 MB unsigned), with its lint step. `:androidApp:lintDebug` reports no errors and 19 warnings, listed in doc 10.
- The debug app ran on 2026-12-03 on an API 35 emulator and a low-end arm64 phone (API 37): the home screen shows in Indonesian and in English, in light and dark, with no crash line.
- Rust 1.100.1, cargo-ndk 4.1.2 and NDK 30.0.16248370 are installed; doc 08 has what a test library showed.

### Checked when the engine was built (2026-12-03)
- `:engine:connectedDebugAndroidTest` runs under AGP 9.1.1 on both devices at once; doc 08 has the result.
- `members = ["crates/*"]` for now: `xtask` joins the list with its first command (STRUCT-13).
- The corpus sits in `rust/testdata/engine/`, beside the parse step's tests.

### Checked when the router was built (2026-12-03)
- `:androidApp:testDebugUnitTest` runs `RouteDecisionTest` (4 tests) on the JVM with `kotlin-test-junit`; CI runs it.
- `:androidApp:connectedDebugAndroidTest` runs `RouterActivityTest` (3 tests) and passed on an API 37 phone. It removes the app from the device when it ends.
- `ui/warning/` has `WarningScreen.kt` (with its route) and `WarningViewModel.kt`. There is no `WarningUiState.kt`, because nothing on the screen changes yet (STRUCT-13).

### Not decided here
Screenshot tests (QA-12, during the redesign), the benchmark harness for the host, where a cbindgen header is kept, and the iOS source sets.

## Sources
- Google: [Architecture recommendations](https://developer.android.com/topic/architecture/recommendations) (updated 2026-11-23), [Android KMP library plugin](https://developer.android.com/kotlin/multiplatform/plugin) (updated 2026-11-25), [Now in Android](https://github.com/android/nowinandroid)
- JetBrains: [Testing Compose Multiplatform UI](https://kotlinlang.org/docs/multiplatform/compose-test.html), [Compose resources setup](https://kotlinlang.org/docs/multiplatform/compose-multiplatform-resources-setup.html), [Compose previews](https://kotlinlang.org/docs/multiplatform/compose-previews.html), [Navigation 3](https://kotlinlang.org/docs/multiplatform/compose-navigation-3.html)
- Rust: [Cargo workspaces](https://doc.rust-lang.org/cargo/reference/workspaces.html), [Cargo resolver](https://doc.rust-lang.org/cargo/reference/resolver.html), [Cargo project layout](https://doc.rust-lang.org/cargo/guide/project-layout.html), [rustup overrides](https://rust-lang.github.io/rustup/overrides.html), [stable channel manifest](https://static.rust-lang.org/dist/channel-rust-stable.toml), [cargo-fuzz templates](https://github.com/rust-fuzz/cargo-fuzz/blob/main/src/templates.rs)
- Community, both 2021: [Large Rust Workspaces](https://matklad.github.io/2021/08/22/large-rust-workspaces.html), [Delete Cargo Integration Tests](https://matklad.github.io/2021/02/27/delete-cargo-integration-tests.html)
- Comparable projects: [structure-in-the-wild.md](research_notes/structure-in-the-wild.md), eight public repositories read on 2026-12-02 (libsignal, Mullvad, matrix-rust-sdk, Bitwarden SDK, Mozilla application-services, Element X Android, KotlinConf, URLCheck)
- Notes: [structure-rust.md](research_notes/structure-rust.md) and [structure-kmp.md](research_notes/structure-kmp.md). The quotes in this doc were read from the pages on 2026-12-01. The Rust notes are search summaries with a checked section at the end; the KMP notes tag each quote as read from a page, a repository or a search summary.
