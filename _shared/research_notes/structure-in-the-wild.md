# How comparable projects lay out their code and run device tests (2026-12-02)

Read on 2026-12-02 from the public repositories themselves: a file listing of each default branch (`git ls-tree`) plus the few files quoted below. No code was run. This is a survey of eight projects, not a statistic.

| Project | Commit | Why it is comparable |
|---|---|---|
| signalapp/libsignal | `68ba4f5` | Rust core with a hand-written JNI bridge, shipped inside an Android app |
| mullvad/mullvadvpn-app | `2de18c5` | Rust core, JNI crate, Android app in one repository |
| matrix-org/matrix-rust-sdk | `0063d31` | Rust core with FFI crates, used by an Android app |
| bitwarden/sdk-internal | `6a90126` | Rust core with FFI crates for mobile apps |
| mozilla/application-services | `2f1a8df` | Rust components shipped in Firefox for Android |
| element-hq/element-x-android | `b3f6920` | Compose app built on a Rust SDK, heavy on tests and fakes |
| JetBrains/kotlinconf-app | `146e891` | JetBrains' own Compose Multiplatform app |
| TrianguloY/URLCheck | `c2d5630` | The open-source link checker the plan cites for the browser-role pattern |

## Rust layout

| Question | What they do |
|---|---|
| Where crates live | `crates/` in matrix-rust-sdk and bitwarden; `rust/<name>` in libsignal; `components/` in Mozilla; the repository root in Mullvad |
| Root manifest | libsignal: a virtual workspace with `resolver = "3"`, `[workspace.package]` and `edition = "2024"` |
| Where the JNI code sits | Its own crate, apart from the core: `rust/bridge/jni` (libsignal, beside `bridge/ffi` for Swift and a `bridge/shared`), `mullvad-jni` (Mullvad). The other three generate bindings with UniFFI in a `…-ffi` or `…-uniffi` crate |
| Integration tests | One file per test binary almost everywhere: 30 files in libsignal, 39 in matrix-rust-sdk, 46 in bitwarden, 25 in Mullvad, 40 in Mozilla. Only matrix-rust-sdk has the single-binary form (`tests/<dir>/main.rs`, twice). Crates with many files exist: 16 in one matrix crate, 19 in one Mullvad crate |
| Fuzzing | libsignal only: `fuzz/` inside each fuzzed crate (`rust/protocol/fuzz`, `rust/attest/fuzz`), each with its own `[workspace]` table ("Prevent this from interfering with workspaces") |
| Helper tooling | `xtask/` at the root in matrix-rust-sdk; a `justfile` and `bin/` in libsignal |
| Build scripts | Common: 16 `build.rs` files in libsignal, 17 in Mozilla, 11 in Mullvad, 4 in matrix-rust-sdk, 1 in bitwarden |
| Test data | Beside the crate that reads it (`fixtures/` or `test-data/` under the crate) |

## Kotlin layout

| Question | What they do |
|---|---|
| Screens | Element X: one module trio per feature (`api`, `impl`, `test`), each screen as `…Presenter`, `…State`, `…Events`, `…View`. KotlinConf: one flat `screens/` package of 39 files, plus `ui/components`, `navigation`, `storage`, `network`, `di` |
| Tests | Element X: the test file sits in the same package as the class (`LogoutPresenter.kt`, `LogoutPresenterTest.kt`). KotlinConf has two test files in its app code, so it is no guide for testing |
| Fakes | Element X: 369 classes named `Fake…` and 14 named `InMemory…`, kept in each feature's `test` module |
| URLCheck | One `app` module in Java, packaged by kind (`activities`, `modules`, `utilities`) |

## Where device tests run

| Project | Repository | Emulator or device tests |
|---|---|---|
| libsignal | Public | Only in `slow_tests.yml`, triggered by `schedule` and `workflow_dispatch`. Not on pull requests |
| Mullvad | Public | `android-app.yml` runs on the project's own machines (`runs-on: [self-hosted, …]`) |
| Element X | Public | Maestro on every pull request (`maestro-local.yml`, `on: pull_request`), 90-minute timeout, one run at a time. |
| matrix-rust-sdk, Mozilla | Public | No emulator workflow found |

## What GitHub charges (docs.github.com, read 2026-12-02)

- "Standard GitHub-hosted runners in public repositories" remain free. For private repositories "the runner cost draws from your account or organization's included compute usage".
- Per-minute rates: Linux 2-core x64 $0.006, macOS 3-core or 4-core $0.062.
- Included compute usage per month: $12 on GitHub Free, $18 on GitHub Pro. At the Linux rate that is 2,000 and 3,000 minutes.
- Sources: https://docs.github.com/en/billing/reference/actions-runner-pricing and https://docs.github.com/en/billing/concepts/product-billing/github-actions

