# Cgat rule docs

> Status: working rules, with the open decisions listed below · Researched 2026-11-29, reviewed 2026-11-30

These docs are the rules Cgat is built on. They turn the build plan (not in this repository) into concrete Android, Kotlin Multiplatform, Firebase and Rust practice, checked against what Google, JetBrains, Firebase and Mozilla document as of late November 2026. This file is the decision record: what the docs decide, what is still open, and where each answer goes.

## How to use these docs

- Every rule with an ID (`ARCH-1`, `RUST-5`) is a working rule. Build to it and cite the ID in commits and comments. The tags below say how far to trust a rule; one tagged `[Verify]` still waits for a measurement, a device test or a prototype build.
- Doc 02 holds the module and package tree, and doc 13 takes it down to files and tests for both the KMP app and the Rust engine.
- "What the research found against the plan" lists facts that change something the plan had already decided.
- The open decisions are in this file:
  - "Open decisions": seven items with no safe default. Item 3, the engine binding, was decided on 2026-12-03 (hand-written JNI, RUST-1).
  - "Changes to the plan": rules that depart from the plan's wording. The docs are written with the change in; a "no" means that rule gets rewritten.
  - "Recommended defaults": proposals for smaller choices. Rows 33 and 34 propose narrowing a rule the doc currently states in the plan's stricter form.
  - "From the engine test corpus": three more gaps in the plan and nine questions about the checking rules; doc 12 says which are still open.
- Each doc's Open questions list the items that belong to it, starting with its own "Changes to the plan" list.
- If a task depends on an open item, ask before building it, in a Discussion or in the issue the task comes from. When the owner decides one, the decision goes into the doc that owns it and its row leaves this file.

## The docs

| Doc | Decides | Rule IDs |
|---|---|---|
| [01 · Stack and build](01-stack-and-build.md) | Toolchain versions, modules, Gradle settings, which libraries are allowed and why | BUILD |
| [02 · Architecture](02-architecture.md) | Layers, the module and package tree, the router path against the UI path, state, navigation, storage, HTTP | ARCH |
| [03 · Performance](03-performance.md) | Budgets, the router's thread model, Baseline Profiles, R8, app size, background work, how to measure | PERF |
| [04 · Memory and leaks](04-memory-and-leaks.md) | LeakCanary, StrictMode, Android Studio's memory tools, leak patterns to avoid | LEAK |
| [05 · Privacy](05-privacy.md) | The plan's "no footprints" and "what leaves the phone" tables mapped to platform mechanisms; where a link may live | PRIV |
| [06 · Security](06-security.md) | Intents, the router's lifecycle and failure path, the browser role, forwarding, tapjacking, Keystore, manifest hardening | SEC |
| [07 · Firebase](07-firebase.md) | Crashlytics and Performance Monitoring as opt-in, and what they do before consent | FIRE |
| [08 · Rust engine](08-rust-engine.md) | How the engine is bound, built, packaged and loaded | RUST |
| [09 · UI and accessibility](09-ui-and-accessibility.md) | Edge-to-edge, back, large screens, language, fonts, TalkBack, how an address is drawn. Platform rules only; the redesign is separate | UI |
| [10 · Quality gates](10-quality-gates.md) | Lint, the build checks the plan names, dependency vetting, tests per layer, CI, the release checklist mapped to gates | QA |
| [11 · Play compliance](11-play-compliance.md) | Dated checklist of Google Play and Android requirements | PLAY |
| [12 · Engine testing](12-engine-testing.md) | The engine's test sets, the corpus format and what gates a release | TEST |
| [13 · Project structure](13-project-structure.md) | Where every file and every kind of test goes, for the KMP modules and the Rust workspace | STRUCT |
| [14 · End-to-end flows](14-end-to-end-flows.md) | The Maestro flows: how they run, every journey by id, and the plan's release checklist mapped to tests | E2E |

Every rule has an ID, a tag and a source link. The tags say how far to trust it:

| Tag | Meaning |
|---|---|
| `[Google]` `[Firebase]` `[JetBrains]` `[Gradle]` `[Square]` `[Rust]` `[UniFFI]` `[Play]` | The vendor documents it, and the notes hold the quote |
| `[Plan]` | The build plan requires it |
| `[Our call]` | A decision or inference of ours, with the reasoning given |
| `[Verify]` | Not trusted until a measurement, a device test or a prototype build confirms it |

Supporting material:

- `research_notes/Cgat Android foundation 2026/`: ten files of cited findings with URLs and quotes, and what could not be confirmed.
- `research_notes/review-findings.md`: the 106 findings from three reviewers who checked these docs against the notes and against each other. All were applied or turned into a decision below.
- The engine's test corpus (doc 12) is in `rust/testdata/engine/`: 5,762 cases in six files, the browsers' own URL test data, and `VERIFICATION.md`, the record of an independent check of every file.

## Baseline

| | In the project | Latest stable on 2026-11-29 | Verdict |
|---|---|---|---|
| Android Gradle Plugin | 9.1.1 | 9.5.3 | Stay. 9.5 needs Gradle 9.6 and is outside what Kotlin 2.4.21 documents (AGP up to 9.3.1) |
| Gradle | 9.5.1 | | Stay |
| Kotlin | 2.4.21 | 2.4.21 | Current |
| Compose Multiplatform | 1.12.2 | 1.12.2 | Current. It maps to Material 3 `1.12.0-alpha03` |
| compileSdk and targetSdk | 37 | 37 | Current. Play requires 36 or higher |
| minSdk | 29 | | See answer 8 |

## What the research found against the plan

| # | Plan says | Research found | Where |
|---|---|---|---|
| 1 | Crash reports never contain a link, and no memory dumps are collected | Crashlytics 21.1.0 (in the current Firebase BoM) uploads heap dumps for out-of-memory issues on API 37 and later. A fix that makes uploads obey the collection switch is merged but unreleased. BoM 35.1.0 maps to Crashlytics 21.0.1, which predates the upload | FIRE-13 |
| 2 | Remote Config is never included | `firebase-perf` pulls in Remote Config, dagger, protobuf, appcompat and OkHttp 4.12.0 | FIRE-11 |
| 3 | The real app asks for no sensitive permission | True, but WorkManager is expected to add wake lock, network state, boot completed and foreground service, and Play will list them | PRIV-16 |
| 4 | minSdk 29 | Google's only stated fix for task hijacking is minSdk 30 | SEC-8 |
| 5 | Safe links try "open in app" first | The two flags that step uses need API 30, so it cannot run on Android 10 | SEC-4 |
| 6 | No Recents thumbnail; people can screenshot a warning | The no-thumbnail call exists from API 33, so on Android 10 to 12 a thumbnail is possible while the warning is the current task. At targetSdk 37 only `FLAG_SECURE` keeps the system's Content Capture service off a screen, and it also blocks screenshots | PRIV-6, PRIV-7 |
| 7 | The list's hash and signature are re-checked at every app start | That hashes 7 to 36 MB on every cold tap, likely most of the router's budget on a slow phone (unmeasured) | PERF, RUST-8 |
| 8 | The engine is bound with UniFFI | UniFFI's Kotlin bindings ride on JNA (about 0.5 MB, slower calls on desktop; no Android numbers exist), and its KMP route trails UniFFI with open AGP 9 issues | RUST-1 |
| 9 | A check that runs past 2 seconds ends as a warning | A router that checks synchronously cannot abandon its own call, and the trusted-list lookup needs a Keystore operation that must stay off the main thread | PERF-6 |
| 10 | Lookups are declared as processed ephemerally | Play's "user-initiated" exemption covers sharing, not collection. Host names sent to DNS, registry and short-link services probably count as collected | PLAY-6 |
| 11 | The router reads the raw link text with `getDataString()` | Android documents it only as `getData()` turned back into a string, so "raw" has to be proven by a test | SEC-2 |
| 12 | Trusted list cap | The plan gives two numbers: 2,000 in the threat table and 10,000 in Logic and privacy | ARCH-13 |
| 13 | Short-link reveal gets 5 seconds; all outside checks share 3 seconds | The two limits conflict on the checking sheet | PERF, PRIV-10 |

The reviewers also caught three design bugs before any code existed: the router had no failure path, so a Kotlin-side exception would crash the app that holds the browser role and links would stop opening (now SEC-20); starting the verdict screen with the wrong flag could bring back an old warning for a new link (SEC-9); and no doc had decided how the link travels from the router to the verdict screen (PRIV-1). Two structural findings shaped the module layout: the KMP Android library plugin does not build native code, so the Rust engine gets its own plain Android library module (`:engine`); and the verdict screen runs in its own task that is excluded from Recents.

## Open decisions

| # | Decision | Recommendation |
|---|---|---|
| 1 | Crashlytics and heap dump uploads (FIRE-13): pin the older version, drop Crashlytics, or wait | Pin Firebase BoM 35.1.0 (Crashlytics 21.0.1) until a release with the fix ships, then re-check on a device |
| 2 | Keep Performance Monitoring? It brings Remote Config onto the classpath, uses IP for country mapping and may add an "approximate location" row to Data safety | Drop it for v1. Android vitals gives startup and rendering numbers with no SDK |
| 4 | When the list file is re-verified: every start (plan), or at download and whenever the file changes, with a header check per start | Verify fully at download and on change, off the router path. This relaxes a security rule in the plan |
| 5 | Reference phone and budgets (doc 03): whole tap median 150 ms and p95 400 ms cold, router `onCreate` median 50 ms and p95 150 ms, home screen 1 s | Accept the numbers as starting values. Name a low-end 32-bit test phone |
| 6 | Developer verification: which account registers `id.sndirian.cgat`, and does any build ship outside Play | Open |
| 7 | Trusted list cap: 2,000 or 10,000 | 10,000, the number in Logic and privacy |
| 8 | minSdk 29 or 30 (SEC-8). This reopens a decision the plan dates 2026-11-29 | Stay at 29 with an empty `taskAffinity` on every activity. The people on Android 10 are the ones most worth protecting |

## Changes to the plan

Each row is a rule that departs from the plan's wording.

| # | Change | Why | Where |
|---|---|---|---|
| 13 | "Tanya keluarga" shares text only in v1, no image | An image needs a file that holds the site's name, a file provider and a URI grant | PRIV-19 |
| 14 | The short-link reveal runs inside the shared 3 seconds, and the sheet moves on with "tujuan belum diketahui" | Finding 13 above | PERF, PRIV-10 |
| 15 | The trusted-list table stores an expiry day. Someone with the file could work out the day of a check | The plan's 30-day and 3-day expiry needs some date; a day is the coarsest that works | ARCH-13 |
| 16 | The trusted list is wiped when its Keystore key is gone or fails to unwrap | Without the key the stored hashes match nothing | SEC-16 |
| 17 | Firebase's init provider is removed and Firebase starts only after consent, after the link is handed off. A crash during a cold check reaches Android vitals but not Crashlytics | Nothing from Firebase runs before consent, and the check is never delayed | FIRE-4, FIRE-7 |
| 18 | The Performance Gradle plugin is left out, where the plan applies it with instrumentation off | Leaving it out removes network instrumentation for good and avoids its AGP 9 risk | FIRE-3 |
| 19 | Lookups are declared as collected on the Data safety form until Play support says otherwise, and the listing does not say "no data collected" | Finding 10 above | PLAY-6 |
| 20 | The logging ban is a source scan plus an R8 strip, where the plan names a lint rule. The Logcat test passes when no line holds a scripted link or host and every line under Cgat's process has an allowlisted tag | detekt has no stable release for Kotlin 2.4, and Android itself writes lines under the app's process | QA-3 |
| 21 | No F-Droid or Firebase-free flavor in v1. Reports code sits behind an interface so the flavor is a small change later | A second flavor doubles every release check before the first build exists | BUILD-17 |
| 22 | "Open in app" is skipped on Android 10 | Finding 5 above | SEC-4 |
| 23 | The list update also waits for a battery that is not low, and the tap-triggered update may move to the next screen open if Android freezes the process first | WorkManager guidance, and Android freezes cached processes within seconds (to be measured) | PERF-22, PERF-23 |

## Recommended defaults

| # | Decision | Recommendation |
|---|---|---|
| 24 | Module and package tree in doc 02, with one `VerdictActivity` for checking, warning, block, "new or flagged" and the APK screen | Approve |
| 25 | AGP version | Stay on 9.1.1 until the prototype builds, then move to 9.3.x alone for the newer R8 tooling |
| 26 | Dependency injection | Manual constructor injection with one lazy app graph. Google prefers Hilt "when possible"; Hilt cannot serve shared code |
| 27 | SQLite driver for the trusted list | The framework driver, against Google's bundled-driver recommendation, to avoid a second native library |
| 28 | Navigation back stack | Navigation 3 with a hand-written saver, so kotlinx-serialization stays out until iOS needs it |
| 29 | Material 3 on an alpha artifact | Accept for v1; revisit when Compose Multiplatform 1.13 is stable |
| 32 | Screenshots against `FLAG_SECURE` on the verdict screen (finding 6) | Keep screenshots. First test whether excluding the Compose host from Content Capture still works at targetSdk 37 |
| 33 | Touches on a partly covered warning (SEC-10). The doc drops every touch and shows a hint, as the plan asks; that also blocks people who run a screen filter or bubble app | Narrow it: block only "Open anyway" and the trust box, so "Go back" always works |
| 34 | `accessibilityDataSensitive` (SEC-12). The doc marks the whole verdict screen, which hides it from assistive apps that are not declared accessibility tools | Narrow it to "Open anyway" and the trust box, then confirm TalkBack still reads the screen |
| 35 | Manual check field (PRIV-8) | Try Compose's Android-only text-input hook to ask the keyboard not to learn; fall back to a platform `EditText` |
| 36 | APK reader (SEC-15) | The platform's package parser on a size-capped temp copy, inside a catch-all |
| 37 | Size caps (SEC-2) | 8 KB per link, 100 KB for shared text |
| 38 | `google-services.json` | Keep it out of git. Firebase says committing it is fine, so this is taste |
| 39 | `firebase_sessions_enabled` | Set it to `false` |
| 40 | Compiler gates (BUILD-11) | Warnings fail the build from the first commit; explicit API on `:engine` only |
| 41 | Language in v1 (doc 09) | The system's per-app language setting only, no in-app picker |
| 42 | Large screens in v1 | A width-constrained phone layout |
| 43 | LeakCanary line (doc 04) | Start on stable 2.14; move to 3.0-alpha-9 if it fails on API 37 |
| 44 | Where device tests run | The owner's direction of 2026-12-02, written up as QA-17: on our own emulator or phone before each release, never per pull request on hosted runners. The caps in that rule are our proposal. Timing is measured on a real phone before each release |
| 45 | Rust library ceiling (RUST-13) and extra crate checks (RUST-19) | 2 MB per ABI as a starting value; cargo-audit and a ban on logging crates on top of the plan's cargo-deny and cargo-vet |

Light and dark themes, font weights and the screenshot-testing tool are left to the redesign step.

## From the engine test corpus

The engine's test set, with real scam samples, is in `rust/testdata/engine/`, and doc 12 says how it is used. The engine's parse step runs the browsers' URL data from it (2026-12-03); the other files have not run yet.

| File | Cases | Contents |
|---|---|---|
| `real-scams.tsv` | 3,567 | Real phishing hosts and URLs from Phishing.Database (MIT), picked by Indonesian brand and scam-word tokens, plus a general sample. Measures recall |
| `legit.tsv` | 894 | Real sites that must never be blocked: brands' own pages, real neighbours of brand names, popular Indonesian and global sites, non-Latin domains |
| `lookalikes.tsv` | 642 | Synthetic lookalikes and signal cases on 13 brand domains, each with the verdict the plan requires |
| `parser.tsv` and `wpt/` | 532 and 3,678 | Our own parser tricks, and the browsers' URL test data |
| `context.tsv` | 37 | Cases that depend on a blocklist entry, domain age, a DNS answer, a short-link reveal or a remembered site |
| `brands-seed.tsv` | 88 domains | The protected brands, each domain confirmed from two independent sources |

Three things the corpus found against the plan (doc 12, "Changes to the plan"):

- The edit-distance rule warns on 34 real Indonesian sites, such as `bnn.go.id` and `bsn.go.id` (one edit from `bkn.go.id`) and `kemendag.go.id` (from `kemenag.go.id`).
- A blocklist keyed by registrable domain would block 45 legitimate domains, including `itb.ac.id`, `google.com` and `whatsapp.com`, because the feeds list hacked subsites and user pages under them.
- Brand tokens that are ordinary words (mega, jet, pos, dana, kai and 21 more) hit 79 of the top 100,000 sites, which uses up about 0.8 of the plan's budget of 1 warning per 1,000 sites before any other rule fires.

Doc 12's first six decisions were made on 2026-12-03, among them that the Phishing.Database rows stay. On 2026-12-12 they were kept with email addresses, opaque query values of 8 or more characters and opaque path segments replaced (see `rust/testdata/engine/real-scams-sources.md`), and with the feed's full MIT notice beside them. Three questions remain open in doc 12: small real sites on plain http, dana.id's certificate holder, and the domains of two of the developer's own brands.

Missing from the corpus: real `.apk` download links (the feeds that carry them now need a free abuse.ch key), a short-link set, and lookalikes for 71 of the 84 brand domains, which a dnstwist job generates once the engine exists.

## Not verified yet

Most of what these docs describe has not been built or run yet ([CONTEXT.md](../CONTEXT.md) says which slices exist). Every setup snippet is a sketch, and the unconfirmed ones carry a `verify` comment. Some Android behaviours the reviewers relied on come from their own knowledge, not from a fetched page; those rules carry `[Verify]`. Each doc ends with the list of things the first prototype build has to measure or confirm. The ones the structure depends on:

- whole-tap cold start with the engine and a settings read on the reference phone, and the remembered-site path through `VerdictActivity`
- whether work started after hand-off finishes before Android freezes the process
- Firebase's Gradle plugins on AGP 9.1.1 with the configuration cache, and what Firebase does on a device before consent
- the verdict screen's launch flags: a second suspicious link must replace an open warning
- LeakCanary 2.14 on an API 37 device
- Baseline Profile generation for an activity that never draws a frame
- lint and UI tests on the KMP library module
