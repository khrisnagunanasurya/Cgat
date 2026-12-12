<div align="center">

# Cgat

**Cgat checks a link before you open it.**

**English** · [Bahasa Indonesia](README.id.md) · [Website](https://sndirian.id/en/cgat)

[![Status: pre-release](https://img.shields.io/badge/status-pre--release-orange)](#what-works-today-and-whats-next)
[![Android 10 or newer](https://img.shields.io/badge/Android-10%2B-3DDC84)](#when-can-i-get-it)
[![Android checks](https://github.com/khrisnagunanasurya/Cgat/actions/workflows/android.yml/badge.svg)](https://github.com/khrisnagunanasurya/Cgat/actions/workflows/android.yml)
[![Rust checks](https://github.com/khrisnagunanasurya/Cgat/actions/workflows/rust.yml/badge.svg)](https://github.com/khrisnagunanasurya/Cgat/actions/workflows/rust.yml)
[![Licence: MPL-2.0](https://img.shields.io/badge/licence-MPL--2.0-blue.svg)](LICENSE)

</div>

<p align="center"><img src="docs/assets/how-cgat-works.webp" width="300" alt="A woman on her porch gets an SMS about a bank transaction with the link https://bcа.co.id/blokir, written with a Cyrillic а so it looks like bca.co.id. She taps it, and Cgat's red block screen says 'Cgat blocked this link': its address copies a real site using letters that only look the same. She taps Close and is back in the chat."></p>

> [!WARNING]
> **Cgat isn't ready to use yet.** It's not on Google Play, and there's no build to download. Today it blocks only one kind of broken web address, and every other link gets the "can't check" warning. Cgat opens no links yet, so please don't make it your default browser.

## Why Cgat exists

A message arrives in a chat app. It says you won a prize, or your package is stuck, or your bank account has a problem. There's a link to tap.

Scam links like this copy banks, e-wallets, couriers, phone operators and government aid (*bansos*), so they look real. Cgat is being built to check every link you tap, on your phone, before any page loads.

## What you'll see

| You tap | What Cgat shows | Works today? |
|---|---|---|
| A link with a broken web address that no real site uses | A red screen, **Cgat blocked this link**, with one button, **Close** | Yes |
| Any other link | A warning, **Cgat can't read this link**, with **Don't open** and **Copy link** | Yes. For now, every other link ends here |
| A link on the scam list, or one made to look like a real site | A block screen or a warning | Not yet |
| A safe link | Nothing. It opens in your usual browser | Not yet |

## How does it work?

1. You make Cgat your default browser. You keep the browser you use now.
2. You tap a link in a chat, SMS or email app. Android sends it to Cgat first.
3. Cgat checks the link on your phone.
4. A safe link will go on to your usual browser, with no screen in between (not built yet). Anything else gets a warning or a block screen.

Later, Cgat will check links against a list of known scam sites. It will download the list in the background. The list is signed, so Cgat can tell it's genuine before it uses it.

## What does Cgat do with my links?

- **Cgat never saves a link.** No log, file, database or crash report holds it. The build fails if someone adds a logging call.
- **Today nothing leaves your phone.** The app has no internet permission.
- **Cgat can't read your messages.** It has no permission to read messages, contacts or notifications. It gets a link only when you tap one.
- **No ads and no tracking.** Cgat has no ads, analytics or attribution SDK. The build fails if one gets in.

Later, Cgat will go online for a few things. Downloading the scam list sends nothing about your links. Optional checks, such as how old a site is, send only the site's name or the short link, never the full link. For `kirim.toko.example/resi/JX8812?nama=sari`, the most that's sent is `kirim.toko.example`. The checking service still sees your IP address, like any internet connection. You can turn these checks off. Crash reports stay off until you turn them on.

The full privacy rules are in [`_shared/05-privacy.md`](_shared/05-privacy.md).

## What works today, and what's next?

- [x] Gets every web link you tap, once it's your default browser
- [x] Reads a link the same way browsers do, so Cgat checks the same site your browser would open
- [x] Blocks web addresses written in a broken form that no real site uses
- [x] The warning and block screens, in Indonesian and English
- [ ] Checking links against a list of known scam sites
- [ ] Spotting addresses made to look like real sites. One that looks identical gets blocked, and the others get a warning
- [ ] Opening safe links in your usual browser, with no screen in between
- [ ] Downloading the scam list in the background
- [ ] Settings
- [ ] Stopping other apps from drawing over Cgat's warning screen
- [ ] The first release, as an open beta here on GitHub and a launch on Product Hunt
- [ ] An iPhone version

## When can I get it?

There's no date yet. The first release will be an open beta here on GitHub, for Android 10 or newer. Cgat will also launch on Product Hunt. An iPhone version comes later.

To hear when it's out, sign in to GitHub and tap **Watch** at the top of this page. Choose **Custom**, tick **Releases** and tap **Apply**.

You can ask questions or share ideas in [Discussions](https://github.com/khrisnagunanasurya/Cgat/discussions), in Indonesian or English. There's also a page about Cgat at [sndirian.id/en/cgat](https://sndirian.id/en/cgat) ([Bahasa Indonesia](https://sndirian.id/cgat)).

## Questions

<details>
<summary>Why does Cgat want to be my default browser?</summary>

Android sends every link you tap to the default browser. That's the one place Cgat can check a link before any page loads. You keep the browser you already use, and Cgat will pass safe links on to it. That part isn't built yet, so please don't switch today.

</details>

<details>
<summary>Is it free?</summary>

Yes. Cgat is free, has no ads, and is open source under the [Mozilla Public License 2.0](LICENSE).

If you'd like to support the work, you can do it on [Trakteer](https://trakteer.id/khrisnagunanasurya).

</details>

<details>
<summary>What language is the app in?</summary>

Indonesian by default, with English as the second language.

</details>

<details>
<summary>Cgat blocked a safe site, or let a scam through. What do I do?</summary>

Use the [Wrong verdict form](https://github.com/khrisnagunanasurya/Cgat/issues/new?template=wrong_verdict.yml). Write the site's name only, with the dots in brackets (`contoh[.]com`), never the full link. Issues are public, and a link from a real message can carry your name, phone number or a one-time code.

</details>

## For developers

You can stop reading here if you only want to use Cgat. The rest is about the code.

### Under the hood

1. Android hands the link to `RouterActivity` (`androidApp/`). It has no screen of its own and uses only the engine, one settings snapshot and the intent that forwards the link (ARCH-1).
2. The router passes the link through a small hand-written JNI layer to the engine in `rust/` (RUST-1). The engine's core has no I/O, no clock and no logging (RUST-2). It parses the link the way browsers do (the WHATWG URL Standard through the `url` crate, tested against the web-platform-tests data). Today it blocks a host with a broken `xn--` label, and every other link ends in "can't check". The blocklist lookup, lookalike domains and the other signals are planned.
3. A safe link will go to the browser with no screen in between (planned). Anything else opens `VerdictActivity` with the "can't check" warning or the block screen. Today every link ends there.

The blocklist will be a signed file that the app downloads in the background. It will be built and published from a separate public repository. This repository holds only the engine that reads it and the engine's test data.

The engine's test set holds 3,567 real phishing hosts and links from one public feed, Phishing.Database (`rust/testdata/engine/real-scams.tsv`). 3,237 of them were picked because they name brands scammers copy or use scam words such as *hadiah*, *undian* or *bansos*. The other 330 are a general sample.

Besides privacy, the code aims to be fast and light. The activity that gets a link loads only the engine and a settings snapshot, and a screen appears only when there's something to warn about. A new library needs a measured case before it's added (BUILD-13).

The rules the code follows are in [`_shared/`](_shared/README.md). Each rule has an ID such as `PRIV-1`. They're still a draft under review. [`CONTEXT.md`](CONTEXT.md) says where the project stands, and [`AGENTS.md`](AGENTS.md) lists the rules that are easiest to break. Read both first.

### How the code keeps links private

- A link lives only in the router's local variables, one intent extra to `VerdictActivity` and that screen's ViewModel. No log line, file, database, exception message, analytics field or crash key holds a link, a host or typed text, in Kotlin or Rust, debug builds included (PRIV-1, PRIV-2, RUST-6).
- The `checkBannedCalls` build task fails on logging calls, and `checkDeniedDependencies` fails if an analytics, ads or attribution SDK reaches the release build.
- The app's only permission is one AndroidX defines for the app's own broadcast receivers. The build fails if the merged manifest gains a permission, content provider or exported component that isn't listed in [`permissions.allowlist`](androidApp/permissions.allowlist), [`providers.allowlist`](androidApp/providers.allowlist) or [`exported.allowlist`](androidApp/exported.allowlist). Apart from Cgat's two exported activities, every entry in those files comes from AndroidX or Compose.
- The planned list download sends nothing about links. Planned lookups send only the host name, the registrable domain or the short link, never the full link, and can be turned off (PRIV-12). Crash reports stay off until the person turns them on (FIRE-9).

The full rules are in [`_shared/05-privacy.md`](_shared/05-privacy.md).

### Build and test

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

### Repository layout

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

Bug fixes, wrong verdicts and ideas are welcome. You can write issues in Indonesian or English.

- Read [CONTRIBUTING.md](CONTRIBUTING.md) before you open a pull request.
- Ask questions and share ideas in [Discussions](https://github.com/khrisnagunanasurya/Cgat/discussions).
- If Cgat warned about a safe site or let a scam through, use the [Wrong verdict form](https://github.com/khrisnagunanasurya/Cgat/issues/new?template=wrong_verdict.yml). Write the domain only, with the dots in brackets (`contoh[.]com`), never the full link.

Everyone in the project follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## Security

Report vulnerabilities privately through [GitHub's private reporting](https://github.com/khrisnagunanasurya/Cgat/security/advisories/new), never in a public issue. [SECURITY.md](SECURITY.md) says what's in scope.

## Credits

The app uses the Plus Jakarta Sans font. The engine's tests use data from web-platform-tests, Unicode, Phishing.Database, the Majestic Million and Wikidata. [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) lists each source with its licence.

## Licence

Cgat is licensed under the [Mozilla Public License 2.0](LICENSE). Third-party files keep their own licences, listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
