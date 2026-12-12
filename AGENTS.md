# Cgat

Cgat is an Android app (iOS later) that checks a link before the browser opens it. It holds the browser role, runs every check on the phone in a Rust engine fed by a signed blocklist, and shows nothing when the link is safe. Privacy, speed and low weight are the product. Indonesian is the default language.

Start every task with [CONTEXT.md](CONTEXT.md): where the project stands and how to work here. Rules have IDs (`ARCH-1`, `RUST-5`); cite the ID in commits and comments instead of restating the rule.

## Rules that are easy to break

This file mostly points to the docs. These ten rules stay here anyway, because this is the one file every session loads, and breaking one leaks a link or costs money before anyone opens a doc. Each rule's home is the doc its ID names.

- **A link is never written anywhere.** No logging call, `println`, exception message, file, database, analytics field or crash key may hold a link, a host or typed text. Errors are codes. This covers Kotlin and Rust, debug builds included (PRIV-1, PRIV-2, RUST-6).
- **The router path stays empty.** Until `RouterActivity` has handed the link off, it may reference `:engine`, one settings snapshot and the forwarding intent, and nothing from Compose, Navigation, ViewModel, OkHttp, the Keystore, the database, WorkManager or Firebase (ARCH-1). `Application` does no work at start (PERF-3).
- **Modules depend one way.** `:androidApp` uses `:shared` and `:engine`; those two use nothing of ours and never each other (ARCH-3). In `:shared`, `domain` and `data` never import Compose (ARCH-6).
- **Firebase appears in one file** and starts only after the person turns reporting on (FIRE-9).
- **Versions live in `gradle/libs.versions.toml` only.** No annotation processors, no convention plugins, no new library without BUILD-13's measured case (BUILD-7, BUILD-15). Warnings fail the build (BUILD-11).
- **Rust:** `cgat-core` has no `unsafe`, no I/O, no clock and no logging; every export in `cgat-ffi` wraps its body in `catch_unwind`; our crates have no build scripts; every crate change passes cargo-deny and cargo-vet (RUST-2, RUST-5, RUST-17, RUST-19, STRUCT-11).
- **Engine test cases are rows, and ids never change.** Add a row, not a test function. Never renumber or reuse an id (TEST-1, TEST-2).
- **Nobody opens a scam link.** Read the corpus and feed files as text only; never fetch, resolve or probe a host from them. Run Python that reads them with `-I` (TEST-9).
- **CI never starts an emulator on a pull request, and Maestro runs on our own machine only.** Hosted runners run host checks only. Device tests and the Maestro flows in `maestro/` (doc 14) run locally before a release and before merging a change to an activity, a worker or a screen (QA-17). Hosted emulators are slow and flaky, and release builds carry ARM libraries only, so QA-17 keeps device runs local. The owner asked for the Maestro plan on 2026-12-03.
- **Text on screen** comes from `composeResources`, Indonesian in `values/` and English in `values-en/`, never a string literal in a composable (UI-6).

## Where things live

| Folder | What it holds |
|---|---|
| `androidApp/` | `id.sndirian.cgat`: activities, workers, the app graph, Firebase. Wiring only. |
| `shared/` | `id.sndirian.cgat.shared`: `domain/`, `data/<source>/`, `ui/<screen>/`. A screen is `XScreen.kt`, `XViewModel.kt`, `XUiState.kt`. |
| `engine/` | `id.sndirian.cgat.engine`: the Kotlin wrapper over the native library |
| `rust/` | cargo workspace: `crates/cgat-core` (the checks), `crates/cgat-ffi` (C API and JNI), `testdata/` |
| `maestro/` | the end-to-end flows (doc 14) |
| `_shared/` | the rule docs and the research notes behind them; open items in [_shared/README.md](_shared/README.md) |
| `_tools/` | every build, test and gate command, and `e2e.sh` |

## Read before you touch

| Working on | Read |
|---|---|
| Where any file or test goes | [13-project-structure](_shared/13-project-structure.md) |
| Gradle, versions, adding a library | [01-stack-and-build](_shared/01-stack-and-build.md) (BUILD-13 before any new dependency, then QA-16) |
| Layers, the router path, state, navigation, storage, HTTP | [02-architecture](_shared/02-architecture.md) |
| Startup and tap time, R8, Baseline Profiles | [03-performance](_shared/03-performance.md) |
| Leaks, LeakCanary, StrictMode | [04-memory-and-leaks](_shared/04-memory-and-leaks.md) |
| Anything that reads, holds or sends a link | [05-privacy](_shared/05-privacy.md) (PRIV-1 says where a link may live) |
| Intents, the browser role, forwarding, the manifest | [06-security](_shared/06-security.md) |
| Crash and performance reporting | [07-firebase](_shared/07-firebase.md) |
| The Rust engine, JNI, the cargo build | [08-rust-engine](_shared/08-rust-engine.md) |
| Screens, accessibility, language | [09-ui-and-accessibility](_shared/09-ui-and-accessibility.md) |
| Lint, build gates, CI, tests per layer | [10-quality-gates](_shared/10-quality-gates.md) |
| Play Store requirements | [11-play-compliance](_shared/11-play-compliance.md) |
| Engine test cases and release gates | [12-engine-testing](_shared/12-engine-testing.md) |
| Maestro flows, end-to-end journeys | [14-end-to-end-flows](_shared/14-end-to-end-flows.md) |
| Building, testing, running a gate | [_tools/CONTEXT.md](_tools/CONTEXT.md) |
