# Cgat

[![Android checks](https://github.com/khrisnagunanasurya/Cgat/actions/workflows/android.yml/badge.svg)](https://github.com/khrisnagunanasurya/Cgat/actions/workflows/android.yml)
[![Rust checks](https://github.com/khrisnagunanasurya/Cgat/actions/workflows/rust.yml/badge.svg)](https://github.com/khrisnagunanasurya/Cgat/actions/workflows/rust.yml)
[![Licence: MPL-2.0](https://img.shields.io/badge/licence-MPL--2.0-blue.svg)](LICENSE)

Cgat checks a link on your phone before your browser opens it.

[Baca dalam Bahasa Indonesia](README.id.md)

Once you make Cgat your default browser, every link you tap in a chat, SMS or email app goes to Cgat first. A Rust engine checks the link on the phone against a signed blocklist. A safe link goes on to your usual browser with nothing shown; anything else gets a warning. The app's text is in Indonesian by default, with English as the second language. An iOS version comes later.

**Status:** pre-release, for Android 10 (API 29) and later. Cgat is not on Google Play yet and no builds are published. It does not check links or open them in a browser yet; see [Status](#status).

## Why

Scam links sent to Indonesians imitate banks, e-wallets, couriers, phone operators and government aid programmes. The engine's test set holds 3,237 real phishing hosts and links, picked from a public feed because they name such brands or use scam words such as *hadiah*, *undian* or *bansos* (`rust/testdata/engine/real-scams.tsv`).

Cgat is built around three constraints:

- **Privacy.** The link is checked on the phone, and no log, file, database or crash report holds it.
- **Speed.** The activity that receives a link loads only the engine and a settings snapshot, and a screen appears only when there is something to warn about.
- **Low weight.** No analytics, ads or attribution SDK, and a new library needs a measured case before it is added (BUILD-13).

## Status

Works today:

- Cgat registers for `http` and `https` links, so Android can send it any web link.
- `RouterActivity` receives the link and asks the engine.
- The engine parses the link the way browsers do (the WHATWG URL Standard through the `url` crate, tested against the web-platform-tests data). It blocks a host with a broken `xn--` label. Every other link ends in "can't check".
- `VerdictActivity` shows either the "can't check" warning, with "Don't open" and "Copy link", or the block screen with "Close".
- The home screen, and build gates for lint, logging calls, denied libraries and the manifest.

Not built yet:

- the checks themselves: blocklist lookup, lookalike domains and the other signals
- handing a safe link to a browser
- downloading the blocklist
- settings, overlay protection on the warning, and benchmarks

Don't make Cgat your default browser yet. It opens no links, so every link you tap ends on a warning.

The rules the code follows are in [`_shared/`](_shared/README.md). They are still a draft under review.

## How it works

1. You tap a link. Android hands it to `RouterActivity` (`androidApp/`), which has no screen of its own and uses only the engine, one settings snapshot and the intent that forwards the link (ARCH-1).
2. The router passes the link through a small hand-written JNI layer to the engine in `rust/` (RUST-1). The engine's core has no I/O, no clock and no logging (RUST-2). It parses the link as a browser would, then checks it against the blocklist and the other signals (planned).
3. A safe link goes to your browser with no screen in between (planned). Anything else opens `VerdictActivity` with a warning or a block screen; today every link ends there.

The blocklist is a signed file the app will download in the background. It will be built and published from a separate public repository. This repository holds only the engine that reads the list and the engine's test data.

## Privacy

- **A link is never written anywhere.** It lives only in the router's local variables, one intent extra to `VerdictActivity` and that screen's ViewModel. No log line, file, database, exception message, analytics field or crash key holds a link, a host or typed text, in Kotlin or Rust, debug builds included (PRIV-1, PRIV-2, RUST-6). The `checkBannedCalls` build task fails on logging calls, and `checkDeniedDependencies` fails if an analytics, ads or attribution SDK reaches the release build.
- **Today nothing leaves the phone.** The app has no internet permission. Its only permission is one AndroidX defines for the app's own broadcast receivers. The build fails if the merged manifest gains a permission, content provider or exported component that is not listed in [`permissions.allowlist`](androidApp/permissions.allowlist), [`providers.allowlist`](androidApp/providers.allowlist) or [`exported.allowlist`](androidApp/exported.allowlist). Apart from Cgat's two exported activities, every entry in those files comes from AndroidX or Compose.
- **Planned network use.** The list download will send nothing about your links. Optional lookups, such as a domain's age or a short link's destination, will send only the host name, the registrable domain or the short link, never the full link, and can be turned off (PRIV-12). Crash reports will stay off until you turn them on (FIRE-9).

The full rules are in [`_shared/05-privacy.md`](_shared/05-privacy.md).

## Build and test

You need:

- JDK 21
- the Android SDK with platform 37 and NDK `30.0.16248370`, found through `ANDROID_HOME` or `sdk.dir` in `local.properties`
- Rust through rustup. `rust/rust-toolchain.toml` pins Rust 1.100.1 with the three Android targets; run `rustup toolchain install` in `rust/` to get it.
- cargo-ndk 4.1.2: `cargo install cargo-ndk --version 4.1.2 --locked`

Gradle runs `cargo ndk` itself, so `cargo` must be on the Gradle daemon's `PATH`. After you install Rust, run `./gradlew --stop` once.

```sh
./gradlew :androidApp:assembleDebug   # debug APK
cd rust && cargo test --locked        # the engine; run every cargo command from rust/
```

[`_tools/CONTEXT.md`](_tools/CONTEXT.md) lists every other command: the JVM tests, the gates CI runs, the crate audits and the corpus format check. Device tests and the Maestro flows run on a local phone or emulator, never in CI (QA-17).

## Repository layout

| Path | What it holds |
|---|---|
| `androidApp/` | Activities and the manifest allowlists. Wiring only |
| `shared/` | Kotlin Multiplatform code: domain, data and screens |
| `engine/` | The Kotlin wrapper over the native library |
| `rust/` | The engine: `cgat-core` (the checks), `cgat-ffi` (C API and JNI) and `testdata/` |
| `maestro/` | End-to-end flows |
| `_shared/` | The rule docs, each rule with an ID such as `PRIV-1`, and the research behind them |
| `_tools/` | Every build, test and gate command |
| `AGENTS.md`, `CONTEXT.md` | The rules that are easiest to break, and where the project stands. Read these first |

## Contributing

Bug fixes, wrong verdicts and ideas are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before you open a pull request. You can write issues in Indonesian or English.

- Questions and ideas go to [Discussions](https://github.com/khrisnagunanasurya/Cgat/discussions).
- If Cgat warned about a safe site or let a scam through, use the "Wrong verdict" issue form. Write the domain only, broken with brackets (`contoh[.]com`), never the full link.

Everyone in the project follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## Security

Report vulnerabilities privately through [GitHub's private reporting](https://github.com/khrisnagunanasurya/Cgat/security/advisories/new), never in a public issue. [SECURITY.md](SECURITY.md) says what is in scope.

## Credits

The app uses the Plus Jakarta Sans font. The engine's tests use data from web-platform-tests, Unicode, Phishing.Database, the Majestic Million and Wikidata. [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) lists each source with its licence.

## Licence

Cgat is licensed under the [Mozilla Public License 2.0](LICENSE). Third-party files keep their own licences, listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
