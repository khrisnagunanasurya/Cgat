# 10 · Quality gates
> Status: draft for review · Researched 2026-11-29 · Applies to: all modules, CI

This doc lists the checks that stop a bad build: static analysis, the plan's four build checks, dependency verification, and the tests each layer gets. Every gate is a Gradle task, a CI step or a named manual step, and the last table maps each line of the plan's release checklist to the gate that covers it. Where a tool is unconfirmed on the KMP library plugin, the gate runs in `:androidApp` instead.

Tags: `[Google]` `[JetBrains]` `[Gradle]` `[Square]` `[Plan]` sourced or required by the build plan · `[Our call]` our decision or inference · `[Verify]` not trusted until a prototype build confirms it.

## Rules

### QA-1 · Run Android Lint in CI on `:androidApp`, with warnings as errors and no baseline `[Google]` `[Our call]` `[Verify]`
Run `:androidApp:lintRelease` with `checkDependencies` on, so the app's lint run also reads the modules it depends on. Start with no baseline file: the project is new, so every finding gets fixed or disabled by name with a reason. **Why:** "Lint isn't automatically run as part of your build. We strongly recommend that you explicitly run lint as part of a continuous integration build." No primary source says lint runs on a `com.android.kotlin.multiplatform.library` module, so we do not count on `:shared:lint`. **Source:** [Improve your code with lint checks](https://developer.android.com/studio/write/lint), [Android KMP plugin](https://developer.android.com/kotlin/multiplatform/plugin)

### QA-2 · Compiler gates are BUILD-11 `[Our call]`
Doc 01 owns the Kotlin compiler settings: warnings as errors from the first commit, and `explicitApi()` on `:engine` only (BUILD-11).

### QA-3 · Ban logging calls with a source scan, strip `Log` in R8, and read Logcat `[Plan]` `[Our call]` `[Verify]`
PRIV-2 owns the rule; this is its pattern list and its test. A Gradle task, `checkBannedCalls`, scans main source sets and fails on `android.util.Log`, `Log.v(` through `Log.wtf(`, `println(`, `print(`, `printStackTrace(`, `System.out` and `System.err` in Kotlin, and on `println!`, `eprintln!`, `print!` and `dbg!` in the `rust/` workspace (cargo-deny refuses logging crates, RUST-19). The same task fails on a `com.google.firebase` import outside `Reports.kt` (FIRE-9) and on the Performance Gradle plugin's ID in a build file or the version catalog (FIRE-3). R8 also removes `android.util.Log` calls from release builds.

The Logcat test has two parts. First, no line in the log contains a scripted link, path or host, apart from the domain the plan concedes the system log can show on hand-off. Second, every line under Cgat's PID carries a tag from a reviewed allowlist checked into the repo. The second part exists because the runtime and the framework write lines under the app's PID that no app code controls (the cross-doc reviewer's judgement, unmeasured). It reads the plan's "Logcat shows no line from Cgat's process" as "no line that Cgat's code wrote", which the owner should confirm.

**Why:** the plan wants a lint rule that fails the build. detekt's `ForbiddenMethodCall` is the proper tool, but detekt 2.x is alpha only and 1.23.8 stops at Kotlin 2.0.21. A text scan is the simplest gate that works today; it misses calls through aliases, which the R8 rule and the Logcat test then catch. **Source:** [detekt compatibility](https://detekt.dev/docs/introduction/compatibility/), [detekt style rules](https://detekt.dev/docs/rules/style/)

### QA-4 · Fail the build on a denied dependency `[Plan]` `[Our call]`
`checkDeniedDependencies` resolves `:androidApp`'s release runtime classpath and fails on any denied group or module: `com.squareup.leakcanary`, `com.squareup.okhttp3:logging-interceptor` (PRIV-10 allows no request log), `play-services-measurement`, `play-services-ads`, `com.android.installreferrer`, `com.facebook`, `io.sentry`, `com.bugsnag`, `com.appsflyer`, `com.adjust.sdk`, and everything under `com.google.firebase` that is not on a reviewed allowlist file. The allowlist starts as Crashlytics, Performance and exactly what they pull in today (doc 07, FIRE-11); a new Firebase module fails the build until someone reviews it. That starting set contains `firebase-config` (Remote Config), which the plan lists under "never included"; doc 07 holds the decision. **Why:** the plan's dependency denylist. Gradle has no ready-made task for this; the design is ours.

### QA-5 · One manifest gate, on every pull request and on the release APK `[Plan]` `[Google]` `[Our call]` `[Verify]`
This is the only manifest check. PERF-4, PRIV-16, SEC-1, SEC-19, FIRE-4, FIRE-5, FIRE-12, FIRE-16 and PLAY-7 cite it and set no cadence of their own. `checkManifest` reads the release variant's merged manifest, which needs no full build, and fails unless all of these hold:
- permissions match `androidApp/permissions.allowlist` line for line;
- `<provider>` entries match `androidApp/providers.allowlist`, with no `FirebaseInitProvider` and no `androidx.work.WorkManagerInitializer` entry;
- exported components match `androidApp/exported.allowlist` (SEC-1 names them);
- the three Firebase collection flags are `false`;
- no component has an `android:process` attribute;
- the application is not debuggable.

At release the same lists are checked again on the built APK with `apkanalyzer`. A `FileProvider` joins the provider list only if PRIV-19's image share is approved. **Why:** libraries add permissions and components at merge time, and nine rules in five other docs lean on this gate, so it has one definition. The plan asks for the permission allowlist; the provider and exported-component lists and the pull-request run are ours. **Source:** [apkanalyzer](https://developer.android.com/tools/apkanalyzer)

### QA-6 · Scan the release APK for trackers `[Plan]` `[Verify]`
Run Exodus Privacy's standalone scanner against the release APK in CI. It must report nothing beyond the two allowed Firebase libraries. **Why:** the plan's tracker scan. The tool runs from a Docker image on x86_64 Linux and is AGPL-3.0; its last activity could not be established, so pin the image by digest and confirm it still works before relying on it. **Source:** [exodus-standalone](https://github.com/Exodus-Privacy/exodus-standalone)

### QA-7 · Prove the network claims at two levels `[Plan]` `[Our call]`
Level one, on a device: run the scripted session on an emulator whose traffic goes through a recording proxy, and compare the hosts it saw with the allowlist. Host names are visible without breaking TLS, and this level also sees traffic from Firebase and WorkManager. Level two, in host tests: every Cgat request goes through one HTTP client (PRIV-10 owns its configuration), so tests point it at a fake server and assert the exact path, headers and body, which is how "only the host name is sent" gets proved. One allowlist feeds both the test and the "Layanan yang dipakai Cgat" screen. **Why:** the plan's network test needs both "which hosts" and "what was sent", and a proxy alone cannot show the second.

### QA-8 · Verify every dependency's checksum `[Gradle]` `[Plan]`
Commit `gradle/verification-metadata.xml` with SHA-256 checksums and keep verification in the default strict mode. Regenerate it in the same commit as any version change. **Why:** the plan's "Gradle dependency verification". Gradle notes that checksums "verify integrity but not authenticity"; PGP verification can be added later with `sha256,pgp`. **Source:** [Gradle dependency verification](https://docs.gradle.org/9.5.1/userguide/dependency_verification.html)

### QA-9 · Lock dependency versions `[Our call]` `[Verify]`
BUILD-7 owns the version catalog and the ban on dynamic versions. This rule adds Gradle dependency locking, switched on once the first real dependency set exists. **Why:** the plan asks for committed lockfiles; the locking doc was not fetched, so the exact setup needs checking first.

### QA-10 · Test each layer where it runs cheapest `[Google]` `[Our call]`
Logic goes to `commonTest`, Android glue to host tests, anything that needs a real system (intents, role, overlays, Keystore, backups) to device tests in `:androidApp`. Prefer fakes over mocks; Google's testing skill keeps MockK for cases where it is clearly necessary. The table under Setup lists tools and versions.

### QA-11 · Compose UI tests run on a device `[JetBrains]` `[Verify]`
Common Compose tests use `runComposeUiTest` and run through `:shared:connectedAndroidDeviceTest`, the one task name these docs use for `:shared`'s device tests (the task exists under AGP 9.1.1, read from the task list on 2026-12-02; it has not been run). **Why:** "Currently, you cannot run common Compose Multiplatform tests using android (local) test configurations", and the API is experimental. `:shared` already sets `sourceSetTreeName = "test"` on its device tests. **Source:** [Testing Compose Multiplatform UI](https://kotlinlang.org/docs/multiplatform/compose-test.html)

### QA-12 · Pick the screenshot tool during the redesign `[Our call]`
Not chosen yet. Candidates and what is known:
- AGP screenshot test suites: Google's current path, experimental, needs AGP 9.5.0-alpha03 or newer, which conflicts with staying on AGP 9.1.1.
- The standalone Compose Preview Screenshot plugin (`0.0.1-alpha16`): works on lower AGP, deprecated per Google's testing skill.
- Roborazzi 1.79.0: runs on Robolectric native graphics; support for AGP 9 and the KMP library plugin is not stated, so it would live in `:androidApp`.
- Paparazzi 1.3.5 (2.0.0-alpha05): a community report says it needed a fork for the KMP library plugin.
- Dropshots 0.6.0: screenshots on a real device.

### QA-13 · Device tests fail on leaks; benchmarks gate the release `[Square]` `[Plan]`
LEAK-5 owns the leak rule: device tests in `:androidApp` carry LeakCanary's `DetectLeaksAfterTestSuccess`. `:benchmark` holds the Macrobenchmark gates (doc 03). The plan's list-speed gate is a per-lookup percentile, which Macrobenchmark does not measure, so it runs as a device benchmark in `:engine` (QA-15).

### QA-14 · Pin CI actions to commit SHAs and give CI no secrets it does not need `[Plan]` `[Our call]`
Every GitHub Action is referenced by full commit SHA, the default token is read-only, and pull-request jobs run without signing keys or Firebase credentials. The first two are the plan's repository hardening; keeping secrets out of pull-request jobs is ours.

### QA-15 · Gate every engine change on the plan's test sets, built from real samples `[Plan]` `[Our call]`
The Rust engine's CI runs each set below against the plan's gate:
- Browser-parity corpus, the web-platform-tests URL cases plus our own trick URLs: 100% match.
- Lookalike corpus, dnstwist permutations of every protected domain, generated offline: identical-skeleton variants come out dangerous and the rest at least suspicious.
- False-positive corpus, the top million sites worldwide, the most-visited sites in Indonesia, every protected brand's real domains and legitimate non-Latin domains: zero dangerous verdicts, and warnings on fewer than 1 site in 1,000 (a starting target).
- Fuzzing with cargo-fuzz on the parser and every check: every night on the dated nightly toolchain (RUST-9), and any crash blocks the release (RUST-17).
- Real-scam recall, fresh confirmed Indonesian scam links not yet in the list, collected every week: tracked weekly, and a drop blocks the release.
- List speed against a 5-million-entry blocklist on a low-end phone from a cold start: 95% of lookups under 5 ms (doc 03 owns the budget). It is a device benchmark in `:engine`'s device tests that times each lookup. Its fixture is a generated list of 5 million synthetic entries, built from a fixed seed at test time and never committed.

The weekly red-team job runs registered dnstwist lookalikes and the week's newly registered domains through the engine; a registered lookalike it misses opens an issue. The plan's job also asks an LLM for new evasion ideas and adds each one as a test case. The plan's other four test sets (end-to-end taps, lookup safety, intent abuse, memory) are app-level and sit in the checklist table below.

Real scam samples are kept in the repo only from sources whose terms allow redistribution, each row with its source. Doc 12 owns the corpus, which is in `rust/testdata/engine/` with the source and licence recorded per file. No sample is packaged in the APK (our call). **Why:** the plan requires these for every engine change, and doc 08 covers only fuzzing, sanitisers and crate audits, so the corpora had no rule. The plan leaves open which of its pipeline feeds (OpenPhish, PhishTank, URLhaus) allow reuse; the corpus notes answer that per source. **Source:** build plan, "Testing and red-teaming"

### QA-16 · Vet every new or upgraded dependency before it lands `[Our call]`
This covers Gradle artifacts and Rust crates. The pull request that adds or upgrades one records five checks: the coordinates and maintainer match the official repository; signatures or provenance, where the registry offers them; the publish date of that version; its install or build scripts (a Gradle plugin's applied code, a crate's `build.rs` and proc macros); and a static look at what the package runs at start and what it contacts. BUILD-13 and RUST-19 cite this rule. **Why:** the denylist and checksums catch a banned or altered artifact and say nothing about a new one. The plan answers "a compromised Rust crate or Gradle dependency" with cargo-deny, cargo-vet, dependency verification and lockfiles; the vetting step is our addition.

### QA-17 · CI runs host checks only; device tests run on our own devices `[Our call]`
The owner asked for this on 2026-12-02. The numbers and the split below are our proposal for doing that.
- **Pull requests never start an emulator.** They run the host checks in the CI outline below, on Linux runners.
- **Every job is filtered and capped.** The `android` job skips its work when a change touches only `rust/`, `_shared/` or Markdown, and the `rust` job works only when `rust/**` changes. Both still start on every pull request, because both are required checks. A new push cancels the previous run for the same pull request, and each job has a 15-minute timeout (a starting number).
- **Device tests run from one local command** on the developer's emulator or phone: before every release, and before merging a change to an activity, a worker or a screen. For a pull request from a fork, the maintainer runs it before merging. That command covers the `connected…` tasks with the leak rule, the level-one network session with the Logcat test, the HWASan run and the list-speed test. A workflow that runs them on a hosted emulator may exist, started by hand only (`workflow_dispatch`), with no schedule and no pull-request trigger.
- **End-to-end flows run in Maestro, on our own machine only.** The owner asked for a Maestro plan with thorough flows on 2026-12-03; doc 14 holds it. `_tools/e2e.sh` runs `maestro/` on a local emulator or phone, at the same times as the device tests. No workflow runs Maestro: not on a pull request, not on a schedule, not by hand on a hosted runner. The script turns Maestro's analytics off. A flow checks only what needs the whole app on a device (a tap from another app, the browser role, Recents, the language, process death); logic still goes to host tests first (STRUCT-6).
- **Scheduled jobs carry a time cap.** The plan's nightly fuzz run stays, capped at 10 minutes a night: about 300 runner minutes a month.

Where another doc's table says a device test runs nightly (LEAK-5, RUST-17's HWASan run), read "before every release". **Why:** Run time: a hosted emulator has to boot before the first test, so a device run takes far longer than the host checks and would hold up every pull request. Flakiness: hosted emulators fail for reasons unrelated to the change (slow boots, timeouts), and a check that goes red at random teaches people to rerun it instead of reading it. Real hardware: release builds carry ARM libraries only, so on an x86_64 hosted emulator every link ends as "can't check" (doc 14), and the timing budgets in doc 03 mean something only on a real phone. Runner cost comes last: standard hosted runners are free on a public repository, but an emulator run still uses far more runner minutes than the host checks, which counts on private forks and larger runners. Projects like ours do the same: libsignal runs its emulator tests only on a schedule or by hand, and Mullvad runs its Android tests on its own machines. Element X runs Maestro on every pull request, on GitHub's free standard runners. The cost is that a leak or a network regression is caught at the next local run instead of the next morning. **Source:** [Actions runner pricing](https://docs.github.com/en/billing/reference/actions-runner-pricing), [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [structure-in-the-wild.md](research_notes/structure-in-the-wild.md)

## Setup

The four gates are code now (built 2026-12-03), and the files are the reference:

| Gate | Where | Proven by a seeded failure |
|---|---|---|
| QA-1 lint | `lint { }` in `androidApp/build.gradle.kts`, named disables in `androidApp/lint.xml` | `:androidApp:lintRelease` reports "No issues found". Not proven yet: a lint error seeded in `:shared` |
| QA-3 `checkBannedCalls` | root `build.gradle.kts` | A `println` in each Kotlin module, a `println!` in `rust/`, a Firebase import and the Performance plugin's ID were all reported |
| QA-3 R8 backstop | `androidApp/proguard-rules.pro` | The release dex had 27 `android.util.Log` call sites before the rule and 0 after |
| QA-4 `checkDeniedDependencies` | `androidApp/build.gradle.kts` | A library already on the classpath, put on the list for one run, failed the task |
| QA-5 `checkManifest` | `androidApp/build.gradle.kts`, with `permissions.allowlist`, `providers.allowlist` and `exported.allowlist` beside it | A removed allowlist line and a seeded `android:process` were both reported |

What differs from the first sketches of this doc:
- The Firebase import rule exempts `FirebaseReports.kt`, the name doc 13 gives the one file.
- `checkDeniedDependencies` denies all of `com.google.firebase` and has no allowlist file. The allowlist arrives with Firebase (doc 07).
- `checkManifest` does not check the three Firebase collection flags yet, for the same reason. It reads the manifest through AGP's `SingleArtifact.MERGED_MANIFEST`, which runs manifest merging and no compile step.
- Lint's named disables: the two version notices (versions are pinned, BUILD-7), `ChromeOsAbiSupport` (release ships no `x86_64` library, RUST-10) and `MonochromeLauncherIcon` (until the redesign replaces the template icon).
- The structure patterns doc 13 adds to the scan (STRUCT-1, STRUCT-2) are not in it yet.

The release job repeats the manifest checks on the built APK, with the tracker scan (`$APK` is the release APK):

```sh
apkanalyzer manifest permissions "$APK" | sort | diff -u androidApp/permissions.allowlist -
test "$(apkanalyzer manifest debuggable "$APK")" = "false"
# verify: `manifest print` is not in the research notes; the provider, exported-component, flag and
# android:process checks read its output with the same code as checkManifest
apkanalyzer manifest print "$APK" > build/release-manifest.xml
docker run -v "$PWD":/app --rm -i exodusprivacy/exodus-standalone "/app/$APK"   # pin by digest
```

The three list files hold the first release build's output (one library permission, two providers, the launcher activity and the profile installer's receiver) and each new line is reviewed. For permissions, the plan allows `INTERNET`, `HIDE_OVERLAY_WINDOWS`, `POST_NOTIFICATIONS` and whatever WorkManager, Crashlytics and Performance declare. Firebase's share is `INTERNET` and `ACCESS_NETWORK_STATE` (FIRE-12). WorkManager is expected to add `WAKE_LOCK`, `ACCESS_NETWORK_STATE`, `RECEIVE_BOOT_COMPLETED` and `FOREGROUND_SERVICE` (PRIV-16, to confirm against the merged manifest).

Dependency verification:

```sh
./gradlew --write-verification-metadata sha256 help      # writes gradle/verification-metadata.xml
./gradlew --write-verification-metadata sha256 help --dry-run   # preview file, for review
```

Testing stack:

| Layer | Where | Tools and versions | Status |
|---|---|---|---|
| Pure logic, presentation | `shared/src/commonTest` | kotlin-test 2.4.21, kotlinx-coroutines-test 1.11.0, Turbine 1.2.1 | Confirmed versions |
| Android glue without a device | `shared/src/androidHostTest`, `androidApp/src/test` | JUnit 4 (version not in the notes), Robolectric 4.18.1 | No explicit "SDK 37 supported" statement; 4.19-beta-1 carries API 37 fixes. Verify |
| Compose UI | `shared/src/commonTest`, run via `androidDeviceTest` | `org.jetbrains.compose.ui:ui-test` 1.12.2, `runComposeUiTest` | Experimental API; device only (QA-11) |
| System behaviour | `androidApp/src/androidTest` | androidx.test ext-junit 1.3.0, runner 1.7.0, LeakCanary instrumentation 2.14 | Confirmed versions |
| Accessibility checks | `androidApp/src/androidTest` | `enableAccessibilityChecks()` on the Android Compose test rule, from `androidx.compose.ui:ui-test-junit4-accessibility` (UI-17) | Android rule only. The artifact's version is not in the notes and it is not yet on doc 01's approved list. Verify |
| Screenshots | Decided in the redesign | See QA-12 | Open |
| Startup | `:benchmark` | Macrobenchmark 1.5.0 (doc 03) | Real device |
| List speed | `:engine` device tests | A timed loop over a generated 5-million-entry list (QA-15); no benchmark library chosen | Real device. To build |
| Rust engine | `rust/` workspace | `cargo test` over the QA-15 corpora, cargo-fuzz, cargo-deny, cargo-vet (doc 08) | QA-15 for the test sets; doc 08 for fuzzing and crate audits |

CI outline (GitHub Actions, QA-14):

1. Pull request and push to `main`: two required jobs, `android` (`.github/workflows/android.yml`) and `rust` (`rust.yml`). Both start on every pull request and skip their heavy steps when nothing relevant to them changed (QA-17). `android` validates the Gradle wrapper and runs `checkBannedCalls`, `checkDeniedDependencies`, `checkManifest`, `:androidApp:lintRelease`, `:shared:testAndroidHostTest` and `:androidApp:testDebugUnitTest`. `rust` runs `cargo fmt`, clippy for the host and for the Android target, `cargo test`, `cargo deny check`, `cargo vet` and the corpus format check (`rust/testdata/engine/scripts/verify/check1_format.py`, TEST-1 and TEST-2). The Gradle job passes `-x :engine:cargoNdk`, because none of its checks reads the native library, so the runner needs no NDK. Still to add: the 16 KB alignment check (RUST-11) and dependency verification (QA-8).
2. Nightly, capped at 10 minutes: engine fuzzing. Weekly and on every pull request and push to `main`: CodeQL (`codeql.yml`) for Kotlin, Rust and the workflows. It is not a required check. It builds the app itself (`:androidApp:assembleDebug` with no build cache) because GitHub's default setup can't build this project. No emulator runs on hosted runners (QA-17).
3. Local, before a release and before merging a change to an activity, a worker or a screen: device tests with the leak rule (`:shared:connectedAndroidDeviceTest` and `:androidApp`'s), and the level-one network test with the Logcat test (QA-3).
4. Release tag: release build, the QA-5 checks again on the APK, QA-6 tracker scan, mapping upload, then the manual real-phone session and the benchmarks.

## How we check it

| Rule | Check | When |
|---|---|---|
| QA-1 | `:androidApp:lintRelease`; proven once by seeding a lint error in `:shared` and seeing it reported | Every PR |
| QA-2 | See BUILD-11 | Every build |
| QA-3 | `checkBannedCalls`; proven once by seeding a `println` in each module and in `rust/`, and the Performance plugin's ID in a build file. Logcat test in two parts after the scripted session, with the tag allowlist in the repo | Every PR; Logcat test nightly and every release |
| QA-4 | `checkDeniedDependencies`; proven once by adding LeakCanary as `implementation` | Every PR |
| QA-5 | `checkManifest` on the release variant's merged manifest; the same checks on the built APK. Proven once by adding a permission, a provider and an exported activity | Every PR; every release build |
| QA-6 | CI tracker scan | Every release build |
| QA-7 | Proxy session on an emulator; host tests against a fake server | Every release, run locally (QA-17); every PR |
| QA-8 | Gradle fails the build on a checksum mismatch | Every build |
| QA-9 | Lock state check once locking is on; none until then (BUILD-7 covers the catalog) | Every PR |
| QA-10, QA-11 | Test tasks in the CI outline | As listed |
| QA-12 | None yet | After the redesign |
| QA-13 | Leak rule in device tests (LEAK-5); Macrobenchmark thresholds in doc 03; list-speed benchmark in `:engine` | Every release, run locally (QA-17) |
| QA-14 | Review; GitHub's org policy for SHA-pinned actions | Every workflow change |
| QA-15 | Engine CI jobs, one per test set. None exist yet; the corpus exists (doc 12). Review that every real-sample row names its source | Every engine change; nightly fuzzing; weekly recall and red-team run |
| QA-17 | Review of every workflow file: no emulator step outside the hand-started workflow, a path filter, a timeout and `cancel-in-progress` on each job | Every change under `.github/` |
| QA-16 | None automated. Pull-request template section with the five checks, reviewed by hand | Each dependency pull request |

The plan's release checklist, mapped:

| Release checklist item | Gate |
|---|---|
| Engine corpora, fuzzing, real-scam recall | QA-15; fuzzing detail in doc 08 (RUST-17). The corpus exists (doc 12) |
| Taps from WhatsApp, SMS, Gmail, Telegram reach Cgat and open in the chosen browser | Manual real-phone session; device tests cover the intent path only |
| Network: only listed hosts, never a destination | QA-7 level one |
| Logs: no Logcat line from Cgat's process | QA-3's scan and its two-part Logcat test, which reads this line as "no line that Cgat's code wrote" (owner to confirm) |
| Disk: data folder unchanged apart from settings and keyed hashes | Device step on a rooted emulator: hash the data folder before and after the session. None automated yet |
| Backup and device transfer exclude the app | Manual device test (doc 05) |
| Recents shows no entry or thumbnail after a block | Manual; none automated yet. PRIV-6 says what is promised per API level |
| Overlay: covered screens ignore touches, 2-second delay | Device test with a test overlay app (doc 06) |
| Intent abuse: only a clean http or https hand-off | Device tests firing hostile intents at the router (doc 06), with SEC-20's failure-path tests (the `.so` missing, a corrupt settings file) |
| Lookups: off means none; on sends only a host name or registrable domain | QA-7 levels one and two |
| Crash: no link in a report, nothing sent before consent, opt-out deletes | Device tests in doc 07 (FIRE-4, FIRE-8, FIRE-9). FIRE-13 (heap dump uploads) blocks this line until the owner decides it; doc 07 recommends holding the Firebase BoM at 35.1.0 |
| Build checks: denylist, permission allowlist, tracker scan | QA-4, QA-5, QA-6 |
| Google Play Data safety form still matches | Manual review against docs 05, 07 and 11 |

## Open questions

Changes to the plan
- QA-3: the logging gate is a text scan with an R8 strip. The plan names a lint rule.
- QA-3: the Logcat test passes when no line holds a scripted link, path or host and every line under Cgat's PID has an allowlisted tag. The plan's checklist says "no line from Cgat's process".
- QA-4: the denylist adds LeakCanary and OkHttp's logging interceptor, and its Firebase allowlist starts with Remote Config, which the plan lists under "never included" (doc 07 holds that decision).
- QA-5: the manifest gate adds a provider list and an exported-component list to the plan's permission allowlist, and runs on every pull request.
- QA-7: host tests against a fake server are added to the plan's proxy test.
- QA-9: the plan asks for committed lockfiles; Gradle locking waits for the first real dependency set.
- QA-14: pull-request jobs get no signing keys or Firebase credentials. The plan does not ask for it.
- QA-15: real scam samples are kept in the repo, only from sources whose terms allow redistribution, each with its source (doc 12). None is packaged in the APK.
- QA-16: every new or upgraded dependency is vetted. The plan has no vetting step.

Open decisions
- The logging gate is a text scan, not the lint rule the plan names. Accept it until detekt has a stable release for Kotlin 2.4, or adopt detekt 2.0.0-alpha.6 now (its table lists Kotlin 2.4.10 and AGP 9.3.1, not our exact pair)? This hangs on doc 01's AGP question.
- The Logcat test's reading of the plan's checklist line (QA-3): confirm that "no line that Cgat's code wrote, and no scripted link, path or host anywhere" is what the line means.
- Screenshot testing tool (QA-12). The Google path needs AGP 9.5, which doc 01's AGP decision rules out for now.
- Dependency update bot: Renovate or Dependabot. Not researched.
- Settled by QA-17: device tests run locally, not in CI. Still open: whether the hand-started workflow is worth having at all.
- Compiler gates (warnings as errors, `explicitApi()`) are doc 01's question. Remote Config on the Firebase allowlist is doc 07's.

Verify in the first prototype build
- `./gradlew :shared:lint` either does not exist or reports nothing useful, and `:androidApp:lintRelease` with `checkDependencies` reports a violation seeded in `:shared`.
- Checked on 2026-12-03: the `lint` block compiles as written. The 19 warnings of the first lint run are gone: `tools:targetApi="36"` covers the two `UnusedAttribute` findings, the icon files moved out of the versioned folders, and the rest are named disables.
- BUILD-11's `allWarningsAsErrors` does not trip on warnings from generated code (Compose resources, later UniFFI or JNI bindings).
- Checked on 2026-12-03: the three gate tasks run with the configuration cache on, and `checkManifest` needs no compile step.
- The two workflows have not run yet; the first push that touches their paths is their test.
- Which tags appear under Cgat's PID in Logcat during the scripted session; that list becomes the first tag allowlist (QA-3).
- Robolectric 4.18.1 runs host tests with compileSdk 37.
- The task names `:shared:testAndroidHostTest` and `:shared:connectedAndroidDeviceTest`, which the notes do not contain.
- The list-speed benchmark in `:engine` can generate and load its 5-million-entry list on the reference phone, and whether it needs a benchmark library (a new dependency under BUILD-13).
- Exodus standalone still runs, and what names it gives Crashlytics and Performance.
- A proxy-routed emulator sees Firebase's and WorkManager's traffic as well as Cgat's own client.
- Gradle dependency locking setup (`dependencyLocking`, `--write-locks`) for a KMP project.

## Sources

- Lint and Kotlin: [lint checks](https://developer.android.com/studio/write/lint), [Kotlin Gradle compiler options](https://kotlinlang.org/docs/gradle-compiler-options.html), [detekt compatibility](https://detekt.dev/docs/introduction/compatibility/), [detekt style rules](https://detekt.dev/docs/rules/style/)
- Build checks: [apkanalyzer](https://developer.android.com/tools/apkanalyzer), [exodus-standalone](https://github.com/Exodus-Privacy/exodus-standalone), [Gradle dependency verification](https://docs.gradle.org/9.5.1/userguide/dependency_verification.html)
- Testing: [Testing Compose Multiplatform UI](https://kotlinlang.org/docs/multiplatform/compose-test.html), [Android KMP plugin](https://developer.android.com/kotlin/multiplatform/plugin), [Robolectric releases](https://api.github.com/repos/robolectric/robolectric/releases?per_page=4), [Roborazzi](https://github.com/takahirom/roborazzi), [LeakCanary UI tests](https://square.github.io/leakcanary/ui-tests/)
- Quotes and the full evidence trail: `research_notes/Cgat Android foundation 2026/memory_leaks_tooling.md` and section 8 of `compose_ui_build_gaps.md`. The Gradle tasks, the manifest gate, the two-part Logcat test, the vetting list and the two-level network test are our own designs, not documented features. The Gradle and Kotlin quotes came through a summarising fetch tool; check the page before reusing them.
