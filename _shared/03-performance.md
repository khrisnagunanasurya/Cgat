# 03 · Performance
> Status: draft for review · Researched 2026-11-29 · Applies to: `:androidApp`, `:shared`, `:engine`, `:benchmark`

Most Cgat launches are the router: a tapped link arrives, the engine checks it, the browser gets it, and no frame is drawn. This doc sets the time and size budgets for that path, the rules that keep everything else off it, and how each budget is measured. It owns the router's thread model (PERF-6); the router's lifecycle, failure path and skeleton are in [06 · Security](06-security.md) (SEC-9, SEC-20). Compose rules for the screens, R8, app size and the background work are here too. The Rust side of the same budgets is in [08 · Rust engine](08-rust-engine.md).

## Budgets

| What | Budget | Enforced or measured in | Origin |
|---|---|---|---|
| List lookup, cold start, low-end phone, 5-million-entry list | 95% under 5 ms; slower blocks the release | Device benchmark in `:engine` against a generated list (RUST-15) | Plan |
| Checking sheet | Shown while outside checks run, or when any check passes 300 ms | `VerdictActivity`; the router never shows a sheet | Plan |
| Engine run (the plan: "the engine fails or runs past 2 seconds") | 2 s, then the tap ends as a warning with "Open anyway" | `VerdictActivity`, off the main thread. The router's own call cannot be abandoned, so RUST-7's bounds stand in there | Plan; the router part is a change (PERF-6) |
| Outside lookups | One shared 3 s budget; the sheet moves on with what it has | `VerdictActivity` | Plan |
| Short-link reveal | At most 5 hops, inside the same 3 s; then the sheet moves on with "tujuan belum diketahui" | `VerdictActivity` | The plan says 5 s in total; the 3 s is our pick and still open |
| Whole tap, cold process, safe well-known link: from the process's `bindApplication` slice (or the system's activity start for `RouterActivity`) to the end of the `router` section | Median 150 ms, p95 400 ms on the reference phone | Perfetto trace from the router benchmark (PERF-7, PERF-24) | `[Our call]` starting values |
| Router `onCreate`, cold (our code only): the `router` trace section, from the start of `onCreate` to `startActivity` returning | Median 50 ms, p95 150 ms on the reference phone | `TraceSectionMetric("router")` | `[Our call]` starting values |
| Router `onCreate`, warm process | Median 10 ms | Same | `[Our call]` starting value |
| Home screen cold start (TTID) | Median 1 s on the reference phone | `StartupTimingMetric` | `[Our call]`; Play flags 5 s |
| App download | 12 to 18 MB app, about 25 MB fresh install at 1 million entries | APK Analyzer | Plan estimate |
| Compiled Baseline Profile | Under 1.5 MB | Size of `baseline.prof` | Google |

## Rules

### PERF-1 · Treat the budgets as release gates `[Plan]` `[Our call]`
A release that misses a Plan budget does not ship; the table says where each one is enforced. The `[Our call]` budgets start as targets and become gates after the first prototype measures them on the reference phone. **Why:** the plan already blocks a release on list speed, and the cold-start numbers have no measurement behind them yet.

### PERF-2 · Optimise for cold start `[Google]`
Design and measure every entry point as if the process does not exist yet. **Why:** Google says optimising for cold start can improve warm and hot starts as well, and a link tap after a reboot or a battery-saver kill is always cold. **Source:** [App startup time](https://developer.android.com/topic/performance/issues/launch-time)

### PERF-3 · Keep `Application` empty `[Google]` `[Our call]`
In release the `Application` class has an empty constructor and `onCreate`, and exists only to implement `Configuration.Provider` for WorkManager and to hold the app graph in a lazy property (ARCH-11). Objects are created the first time something needs them. The debug source set may install StrictMode from `onCreate` (LEAK-9 owns the detectors). **Why:** Google names eager work in `Application` subclasses as wasted startup time and recommends lazy initialization; "empty" is our reading of that for a process whose usual job takes milliseconds. **Source:** [App startup time](https://developer.android.com/topic/performance/issues/launch-time)

### PERF-4 · Let no library initialise itself at process start `[Google]` `[Verify]`
Remove `androidx.work.WorkManagerInitializer` from the merged manifest, remove `FirebaseInitProvider` (FIRE-4 in [07 · Firebase](07-firebase.md)), and treat the release manifest's `<provider>` list as an allowlist. Any initializer the screens need runs lazily through `AppInitializer`. The one manifest gate, QA-5 in [10 · Quality gates](10-quality-gates.md), checks the provider list and both removals. **Why:** Google says content providers "are expensive to instantiate and can slow down the startup sequence unnecessarily". No source gives a cost in milliseconds, and which providers our dependencies add is unknown until the first build. **Source:** [App Startup](https://developer.android.com/topic/libraries/app-startup), [WorkManager custom configuration](https://developer.android.com/develop/background-work/background-tasks/persistent/configuration/custom-configuration)

### PERF-5 · Prove that nothing but the engine loads before hand-off `[Our call]`
What the router may reference is ARCH-1 in [02 · Architecture](02-architecture.md): before hand-off, no class from Compose, a DI container, Firebase, WorkManager, navigation or the HTTP client; after `startActivity` returns, only `AfterHandOff`. This doc keeps the measurement: a Perfetto trace of one cold tap shows none of those libraries before the `router` section ends. **Why:** Google places Compose's startup cost in the initial composition at `setContent`. Skipping class loading for those libraries is our inference; no Google page says it for trampolines. **Source:** [App startup time](https://developer.android.com/topic/performance/issues/launch-time)

### PERF-6 · The router runs the engine and one settings read, and nothing else `[Our call]` `[Verify]`
In `onCreate` the router runs the engine call and one settings snapshot synchronously. It never touches the Keystore, the trusted-list database or the network. When the engine's verdict is safe and the domain is in the well-known filter, the router forwards. In every other case it starts `VerdictActivity`, which does the trusted-list lookup off the main thread and forwards without drawing a frame when it hits; it calls `setContent` only when a screen is needed. The plan's 300 ms checking-sheet rule, the 2 s engine limit and the 3 s lookup budget are enforced inside `VerdictActivity`, where work runs off the main thread, so SEC-16 (Keystore off the main thread) holds. Lifecycle, launch flags and the failure path are SEC-9 and SEC-20. The theme is `Theme.NoDisplay`, which Android documents for activities that finish before being resumed. **Why:** a blocked main thread cannot show a sheet, abandon its own call or wait on a Keystore unwrap without risking an ANR, so the router keeps only work that is bounded by construction (RUST-7). This changes the plan; the owner approved it on 2026-12-03. Google confirms an activity that finishes before drawing needs no splash-screen condition. No Google source says `Theme.NoDisplay` beats `Theme.Translucent.NoTitleBar` on launch latency, or that Android 12+ skips the system splash for it, so the prototype measures both. **Source:** [Splash screens](https://developer.android.com/develop/ui/views/launch/splash-screen)

### PERF-7 · Wrap the router in one trace section `[Google]` `[Verify]`
The body of the router's `onCreate` runs between `Trace.beginSection("router")` and `Trace.endSection()`, with the engine call in a nested `engine` section and the settings read in a nested `settings` section. Use `android.os.Trace`, which adds no dependency. Section names are fixed strings and never contain a link. The whole-tap number in the Budgets table is read from the same trace, because the `router` section starts after process start, `bindApplication` and the content providers, which is the time PERF-3 and PERF-4 exist to save. **Why:** `StartupTimingMetric` is defined on the first rendered frame, which the router never draws; `TraceSectionMetric` reads sections bounded by `Trace.beginSection`. Google marks the metric Experimental, and no source shows it returning data for an activity that never draws, or a ready-made metric from `bindApplication` to a section's end, so the first benchmark run has to prove both. **Source:** [Macrobenchmark metrics](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-metrics)

### PERF-8 · Measure the settings read before trusting it `[Our call]` `[Verify]`
The router reads one snapshot from DataStore Preferences and uses three settings from it: chosen browser, open-in-app and the report switch (for `AfterHandOff`, ARCH-1). `VerdictActivity` reads automatic lookups and remember sites. A failed read falls back to defaults and never aborts the tap (SEC-20). If the read adds more than 10 ms to the median `router` section, those settings move to a store that reads synchronously; ARCH-12 owns the replacement. **Why:** the read sits on the critical path and its cost on a low-end phone is unmeasured.

### PERF-9 · Ship a Baseline Profile and a Startup Profile `[Google]`
Apply `androidx.baselineprofile` 1.5.0 to `:androidApp`, generate from `:benchmark`, and add ProfileInstaller 1.4.1. The plugin generates from an unminified variant; the release consumes the profile with R8 fully on, which DEX layout optimisation requires. **Why:** Google reports about 30% faster code from the first launch with a Baseline Profile and about 15% more startup gain from a Startup Profile, and recommends both. **Source:** [Baseline Profiles overview](https://developer.android.com/topic/performance/baselineprofiles/overview)

### PERF-10 · Profile two startup journeys and keep them narrow `[Google]` `[Verify]`
The generator has two startup journeys with `includeInStartupProfile = true`: a `VIEW` intent on an https link sent to the router, and a launcher start to the home screen. Journeys that are not startup stay out of the Startup Profile. **Why:** Google warns that broad rules slow startup through extra disk access and caps the compiled profile at 1.5 MB. Generating from a custom intent for a no-draw activity, and coverage of `:shared` code, have no Google source; the prototype checks `baseline-prof.txt` for the router, the engine wrapper and one `:shared` class. **Source:** [Create Baseline Profiles](https://developer.android.com/topic/performance/baselineprofiles/create-baselineprofile.md.txt), [Configure Baseline Profiles](https://developer.android.com/topic/performance/baselineprofiles/configure-baselineprofiles)

### PERF-11 · Run R8 with code and resource shrinking in every release `[Google]`
Release sets `isMinifyEnabled = true`, `isShrinkResources = true` and `proguard-android-optimize.txt`, with no `android.enableR8.fullMode=false`. On AGP 9.1.1 this is the legacy DSL; the `optimization {}` block and the R8 Configuration Analyzer arrive with AGP 9.3. **Why:** Google says to always enable both settings, and names faster startup, lower memory use and fewer ANRs as the result. Full mode has been the default since AGP 8.0 and optimized resource shrinking since 9.0. **Source:** [Enable app optimization](https://developer.android.com/topic/performance/app-optimization/enable-app-optimization)

### PERF-12 · Write narrow keep rules `[Google]`
No package-wide or `**` rules, no `-keep` without modifiers, and `-keepclassmembers` where a rule is needed at all. `:engine` and `:shared` publish consumer rules with no global options. **Why:** Google ties broad keep rules to "bloated DEX binaries, increased app memory footprint, slower startup times (TTID and TTFD), and higher ANR rates", and AGP 9 fails library publishing on global options in consumer rules. **Source:** [Keep rules overview](https://developer.android.com/topic/performance/app-optimization/keep-rules-overview), [Add keep rules](https://developer.android.com/topic/performance/app-optimization/add-keep-rules.md.txt), [Optimization for library authors](https://developer.android.com/topic/performance/app-optimization/library-optimization.md.txt)

### PERF-13 · Protect the JNI entry points with one targeted rule `[Google]` `[Verify]`
R8 must not rename the engine wrapper's `external` functions. Check first whether the default Android rules already keep them; if not, `:engine` ships one consumer rule for exactly that class. Rust never calls back into Kotlin, so no other JNI keep rule exists. **Why:** Google says JNI calls resolve by name at run time, R8 cannot see them, and calls from native code into Kotlin should be avoided. No Google page shows a `native <methods>` rule, so the rule in Setup is untested. **Source:** [Keep rules overview](https://developer.android.com/topic/performance/app-optimization/keep-rules-overview)

### PERF-14 · Never commit `-dontoptimize` or `-dontobfuscate` `[Google]`
Both flags are for a local debugging session and never reach `main`. **Why:** Google recommends them only temporarily to pinpoint a problem, and the Startup Profile's DEX layout needs an obfuscated, optimised release. **Source:** [Test and troubleshoot the optimization](https://developer.android.com/topic/performance/app-optimization/test-and-troubleshoot-the-optimization.md.txt)

### PERF-15 · Judge Compose performance on release builds only `[Google]`
Profile and benchmark a non-debuggable, minified build with the Baseline Profile installed. **Why:** Google's Compose performance guidance says never to profile debuggable builds because ART verification degrades them severely.

### PERF-16 · Make composables cheap before making them skippable `[Google]`
Strong skipping is on by default (Kotlin 2.0.20+). Do not add `@Immutable`, `@Stable` or immutable collections by reflex, and never annotate a model that holds a collection. Flat data classes of `val` primitives and strings are already stable. **Why:** Google's guidance says skipping is not free and most of the cost is scheduling the recomposition. **Source:** [Strong skipping](https://developer.android.com/develop/ui/compose/performance/stability/strongskipping)

### PERF-17 · Defer fast-changing reads and key every lazy item `[Google]`
Values that change per frame are read in lambdas (`Modifier.offset { }`, `Modifier.graphicsLayer { }`). Every `LazyColumn` item (official contacts, browser list) has a primitive `key` and a `contentType`; lists of ten items or fewer use `Column`. Use `remember { derivedStateOf { } }`; `computedStateOf` needs Compose 1.13 and Compose Multiplatform 1.12.2 maps to 1.12. **Why:** Google says omitting `contentType` prevents slot reuse while scrolling.

### PERF-18 · Keep the first composition of a verdict screen light `[Google]`
Warning, block and checking screens compose their headline, reasons and buttons first; details and help content compose after the first frame. **Why:** someone waiting on a link sees this screen cold, and Google asks for the initial composition to be as light as possible. **Source:** [App startup analysis](https://developer.android.com/topic/performance/appstartup/analysis-optimization)

### PERF-19 · Ship an App Bundle with two languages and no unused resources `[Google]` `[Our call]` `[Verify]`
Publish an AAB, filter resources to English and Indonesian, and disable language splits so both languages ship in the base APK. **Why:** Google says an AAB saves size immediately, and that an app with an in-app language picker must disable language splits (or download languages on demand) to avoid crashes from missing resources. Cgat has no picker in v1 (UI-8) and the notes do not cover the system per-app language setting, so disabling splits here is our call. The `localeFilters` DSL has no primary source; [09 · UI and accessibility](09-ui-and-accessibility.md) owns the question of `in` against `id`. **Source:** [Reduce app size](https://developer.android.com/topic/performance/reduce-apk-size), [Configure the base module](https://developer.android.com/guide/app-bundle/configure-base), [Per-app language preferences](https://developer.android.com/guide/topics/resources/app-languages)

### PERF-20 · Package the engine for two ABIs, uncompressed and 16 KB aligned `[Google]` `[Our call]`
RUST-10 to RUST-12 in [08 · Rust engine](08-rust-engine.md) own the ABIs, the alignment and the packaging, with their sources and checks. This doc keeps the app module's Gradle lines (Setup) and the size budget.

### PERF-21 · Create WorkManager on demand, never at startup `[Google]`
With its initializer removed, WorkManager is built the first time code calls `WorkManager.getInstance(context)`, which the router never does before hand-off. **Why:** Google says this "moves WorkManager off your critical startup path". **Source:** [WorkManager custom configuration](https://developer.android.com/develop/background-work/background-tasks/persistent/configuration/custom-configuration)

### PERF-22 · Run two unique periodic works, never expedited `[Google]` `[Plan]` `[Our call]` `[Verify]`
There are two unique `PeriodicWorkRequest`s, both enqueued from the app's own screens. The list update runs every 6 hours with a flex window, `NetworkType.CONNECTED` (`UNMETERED` when the Wi-Fi-only setting is on), battery not low, a random initial delay and backoff on failure. Its worker holds no wake lock beyond the download. The role check (SEC-6) is its own work with no constraints, so it still runs offline and on a low battery. **Why:** the plan sets the interval, the random delay and the Wi-Fi-only choice; Google reserves expedited work for short user-initiated tasks, and Play's bad-behaviour threshold for partial wake locks is 5%. The flex window, battery constraint and backoff are our call. An initial delay alone leaves each install on a fixed phase, so whether it plus the flex window meets the plan's "no fixed schedule ties requests to a person" is unverified; the worker may need its own delay on each run. **Source:** [Define work requests](https://developer.android.com/develop/background-work/background-tasks/persistent/getting-started/define-work), [Android vitals](https://developer.android.com/topic/performance/vitals)

### PERF-23 · Start the tap-triggered update after hand-off `[Plan]` `[Verify]`
When a tap finds the list more than six hours old, `AfterHandOff.run(appContext)` (ARCH-1) enqueues a one-time update from a background executor, after `startActivity` has returned. **Why:** the plan makes the tap the dependable trigger because battery savers stop periodic jobs. Two things are unmeasured: building WorkManager competes with the browser's launch for CPU on a slow phone, and the router has already finished, so the process is cached and Android (API 30 and up) may freeze it before the work completes. If the prototype shows a freeze, the enqueue and the Firebase start both move to the next time a screen opens.

### PERF-24 · Measure on a physical reference phone with Macrobenchmark `[Google]`
`:benchmark` uses Macrobenchmark 1.5.0 with `StartupMode.COLD`, `TraceSectionMetric("router")` for the router (the whole-tap number comes from the same trace, PERF-7) and `StartupTimingMetric` for the home screen, against a profileable, non-debuggable, minified build, in `CompilationMode.Partial()` and `CompilationMode.None()`. **Why:** Google discourages emulators, Macrobenchmark returns an error on one, and the target must be as close to release as possible. **Source:** [Write a Macrobenchmark](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview), [Benchmark in CI](https://developer.android.com/topic/performance/benchmarking/benchmarking-in-ci.md.txt)

### PERF-25 · Treat Play's thresholds as the outer guard `[Google]`
The thresholds Play acts on are in the vitals table of [11 · Play compliance](11-play-compliance.md) (PLAY-9), and only there. **Why:** they are far looser than our budgets, and the startup vital probably records nothing for a router that never draws (inference; no source), so crash and ANR rates are the vitals that describe it. **Source:** [App startup time in Android vitals](https://developer.android.com/google/play/vitals/launch-time.md.txt), [Android vitals](https://developer.android.com/topic/performance/vitals)

## Setup

`androidApp/build.gradle.kts` (additions; versions go in `gradle/libs.versions.toml`):

```kotlin
plugins {
    alias(libs.plugins.androidApplication)
    alias(libs.plugins.baselineprofile)          // androidx.baselineprofile 1.5.0
}

android {
    defaultConfig { ndk { abiFilters += listOf("arm64-v8a", "armeabi-v7a") } }   // RUST-10 owns the ABI list
    androidResources { localeFilters += listOf("en", "in") }       // builds on AGP 9.1.1; "in" vs "id" is doc 09's question
    buildTypes {
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
        debug { ndk { abiFilters += "x86_64" } }                   // adds to defaultConfig's list (checked 2026-12-03)
    }
    packaging { jniLibs { useLegacyPackaging = false } }           // RUST-12; already the default on AGP 9.1.1 with minSdk 29
    bundle { language { enableSplit = false } }
}

dependencies {
    implementation(libs.androidx.profileinstaller)                 // 1.4.1
    baselineProfile(project(":benchmark"))                         // verify: configuration name is not in the notes
}
```

`androidApp/src/main/AndroidManifest.xml` (WorkManager off the startup path; Google's snippet):

```xml
<provider
    android:name="androidx.startup.InitializationProvider"
    android:authorities="${applicationId}.androidx-startup"
    android:exported="false"
    tools:node="merge">
    <meta-data
        android:name="androidx.work.WorkManagerInitializer"
        android:value="androidx.startup"
        tools:node="remove" />
</provider>
```

The router skeleton is in [06 · Security](06-security.md) Setup, and only there (SEC-9, SEC-20). This doc adds three trace calls to it: `Trace.beginSection("router")` straight after `super.onCreate`, `Trace.endSection()` in the `finally` block before `finish()`, and nested `engine` and `settings` sections around those two calls. `AfterHandOff.run` is called after the `router` section has ended.

`engine/consumer-rules.pro`, only if `-printconfiguration` shows the default rules do not cover it:

```proguard
# verify: untested form built from Google's modifiers
-keepclasseswithmembers,allowoptimization class id.sndirian.cgat.engine.Engine { native <methods>; }
```

`:benchmark` measure block for the router:

```kotlin
rule.measureRepeated(
    packageName = "id.sndirian.cgat",
    metrics = listOf(TraceSectionMetric("router", TraceSectionMetric.Mode.Sum)),
    startupMode = StartupMode.COLD,
    compilationMode = CompilationMode.Partial(),
    iterations = 20,
) {
    // verify: startActivityAndWait(intent) waits for a frame the router never draws
    device.executeShellCommand("am start -W -a android.intent.action.VIEW -d https://example.com id.sndirian.cgat")
}
// verify: the whole-tap number (bindApplication start to the end of "router") needs a custom
// metric over the same trace; until one works, read it from the Perfetto trace by hand
```

## How we check it

No check exists yet. This is the list to build with the first prototype.

| Rule | Check | Runs |
|---|---|---|
| PERF-1, 7, 24 | Macrobenchmark `router` section and the whole-tap number from the same trace, cold, on the reference phone; median and p95 compared with the budgets by hand | Before every release |
| PERF-1 | Plan's list-speed test as a device benchmark in `:engine`: a generated 5-million-entry list (RUST-15 names the generator), cold start, 95% of lookups under 5 ms | Before every release |
| PERF-3, 4, 21 | QA-5's manifest gate: provider allowlist, `WorkManagerInitializer` and `FirebaseInitProvider` absent | As QA-5 says |
| PERF-5 | Perfetto trace of one cold tap shows no Compose, Firebase or WorkManager slice before `router` ends | Before every release, manual |
| PERF-6 | Device tests on `VerdictActivity`: a remembered site is forwarded with no frame drawn; a fake check that takes 400 ms shows the sheet; a fake engine call that never returns ends as a warning at 2 s. The trace of a remembered-site tap shows no Keystore or SQLite call on the main thread. SEC-20's tests cover the failure path | Every CI build with a device; trace before every release |
| PERF-8 | Nested `settings` trace section, same benchmark | With the first prototype |
| PERF-9, 10 | `baseline-prof.txt` holds router, engine wrapper and one `:shared` class; `assets/dexopt/baseline.prof` under 1.5 MB | When the profile is regenerated |
| PERF-11, 12, 14 | `configuration.txt` from `-printconfiguration` reviewed for broad rules; grep for the two banned flags | Every CI build (grep), every release (review) |
| PERF-13 | Release build runs one tap on a device with no `UnsatisfiedLinkError` | Every release |
| PERF-15 to 18 | `FrameTimingMetric` on the contacts list and a warning screen | When those screens change |
| PERF-19 | `aapt2 dump badging` lists exactly `en` and `in`; APK Analyzer size against the budget | Every release |
| PERF-20 | RUST-11's alignment check | Every CI build |
| PERF-22 | None yet. Candidate: a WorkManager test-driver test that asserts both unique works, the list update's constraints with the Wi-Fi-only setting on and off, and no constraint on the role check | |
| PERF-23 | Prototype, API 30 and up: a tap with a stale list leaves the one-time update enqueued after `AfterHandOff` ran in the cached process | With the first prototype |
| PERF-25 | Play Console Android vitals (PLAY-9) | Weekly after launch |

## Open questions

Decided by the owner on 2026-12-03: PERF-6's router model. The router does only the engine call and the settings read, and the trusted-list lookup with its Keystore unwrap runs in `VerdictActivity`, off the main thread. The cost, one activity start that draws nothing for a remembered site, is not measured yet; the router benchmark measures it, and the model is looked at again if that number is bad.

Changes to the plan (each still open):
- Budgets table, short-link reveal: the plan gives the reveal 5 s in total and all outside checks one shared 3 s. Our pick is that the reveal runs inside the same 3 s and the sheet moves on with "tujuan belum diketahui".
- PERF-22: the list update also waits for a battery that is not low, and gets a flex window and backoff. Periodic updates pause on a low battery. The role check becomes a second periodic work with no constraints (SEC-6).
- PERF-23: if the prototype shows Android freezes the cached process before `AfterHandOff` finishes, the tap-triggered update moves to the next time a screen opens, which weakens the plan's "the tap is the dependable trigger".
- RUST-8 and the list check at start: the plan re-verifies the list's hash and signature at app start, and the engine's init reads a header only. The decision is below.
- Budgets table: the whole-tap, router `onCreate` and home-screen numbers are additions; the plan has none.

Open decisions:
- The whole-tap budget (median 150 ms, p95 400 ms, cold), the router `onCreate` budget (median 50 ms, p95 150 ms) and the home-screen budget (1 s) are my starting values. Confirm or replace them, and name the reference phone (a low-end 32-bit phone people in Indonesia still use).
- The plan re-verifies the list file's hash and signature at app start. Hashing 7 to 36 MB on every cold tap would likely take most of the router budget on a slow phone (unmeasured). Options: verify after hand-off on a background thread, once per boot, or once per list version with a cheap header check per start. This changes a security rule in the plan, and the engine API (doc 08) depends on the answer.
- DataStore or `SharedPreferences` for settings. I recommend letting PERF-8's measurement decide (move if the read adds more than 10 ms to the median). The fallback file sits in `shared_prefs/` and rests on PRIV-5's backup exclusion (ARCH-12).
- PERF-22's battery-not-low constraint on the list update: keep it, or drop it so updates run on a low battery too.
- PERF-19 disables language splits. It costs a few kilobytes and removes the missing-resource risk; say if you would rather keep splits.

Asked in another doc: when Firebase starts, and that a crash inside the check reaches Android vitals but not Crashlytics (doc 07); 32-bit ARM in release and the `useLegacyPackaging` default (doc 08); the language picker and `in` against `id` (doc 09); AGP 9.1.1 against 9.3 (doc 01).

Verify in the first prototype build:
- `Theme.NoDisplay` against `Theme.Translucent.NoTitleBar`: `am start -W` total time and a Perfetto trace for each, and whether Android 12+ shows a system splash for either. This doc owns the choice; doc 06 uses the result.
- Whether `TraceSectionMetric` returns data for a no-draw activity, how to launch it (`am start` or `startActivityAndWait(intent)`), and how to get the whole-tap number from the trace.
- DataStore first-read time on the router path (PERF-8), and `System.loadLibrary` plus first engine call time (doc 08).
- A remembered-site tap end to end: `VerdictActivity` start, Keystore unwrap, lookup and forward, with no frame drawn and no splash. It has no budget yet; compare it with the unwrap-on-main-thread alternative, and check whether this path needs its own startup journey in PERF-10.
- `VerdictActivity`'s starting window. Seen on 2026-12-04 on the API 35 emulator (swiftshader, cold tap): the new task zooms in as a plain light window from the app theme, stays about 0.6 s, then the red block screen fades in over it. `overrideActivityTransition(OVERRIDE_TRANSITION_OPEN, 0, 0)` did not stop either animation for this cross-task launch; the router's `overridePendingTransition(0, 0)` below API 34 is untested. Still open: the time on a real phone, and whether a theme per verdict or no starting window at all is better.
- Whether `AfterHandOff`'s background work completes before the cached process is frozen on API 30 and up (PERF-23).
- The merged release manifest's provider list, read from the first release APK on 2026-12-02: `org.jetbrains.compose.resources.AndroidContextProvider` (Compose resources) and `androidx.startup.InitializationProvider` carrying the emoji2, lifecycle and ProfileInstaller initializers. Both run on every process start, a router tap included. Still open: which of them can be removed, and what each costs.
- `androidx.baselineprofile` 1.5.0 on AGP 9.1.1 with a KMP library dependency: the docs only say "AGP 8.0 or higher".
- The `localeFilters` DSL and its place directly under `android {}`.
- Whether the default Android keep rules cover `external` functions (PERF-13).
- Whether Play records any startup sample for the router: compare Play Console sample counts after launch.
- Real app size from APK Analyzer against the plan's 12 to 18 MB estimate.

## Sources

Quotes and fetch dates are in `research_notes/Cgat Android foundation 2026/startup_performance_r8.md` and `performance_native_gaps.md`. The Compose rules without a link come from Google's `jetpack-compose-performance` skill (android-skills 1.0.24, updated 2026-11-18), quoted in the first file.

- https://developer.android.com/topic/performance/issues/launch-time
- https://developer.android.com/topic/performance/appstartup/analysis-optimization
- https://developer.android.com/google/play/vitals/launch-time.md.txt
- https://developer.android.com/topic/performance/vitals
- https://developer.android.com/topic/libraries/app-startup
- https://developer.android.com/develop/background-work/background-tasks/persistent/configuration/custom-configuration
- https://developer.android.com/develop/background-work/background-tasks/persistent/getting-started/define-work
- https://developer.android.com/develop/ui/views/launch/splash-screen
- https://developer.android.com/topic/performance/baselineprofiles/overview
- https://developer.android.com/topic/performance/baselineprofiles/configure-baselineprofiles
- https://developer.android.com/topic/performance/baselineprofiles/create-baselineprofile.md.txt
- https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview
- https://developer.android.com/topic/performance/benchmarking/macrobenchmark-metrics
- https://developer.android.com/topic/performance/benchmarking/benchmarking-in-ci.md.txt
- https://developer.android.com/topic/performance/app-optimization/enable-app-optimization
- https://developer.android.com/topic/performance/app-optimization/keep-rules-overview
- https://developer.android.com/topic/performance/app-optimization/add-keep-rules.md.txt
- https://developer.android.com/topic/performance/app-optimization/library-optimization.md.txt
- https://developer.android.com/topic/performance/app-optimization/test-and-troubleshoot-the-optimization.md.txt
- https://developer.android.com/develop/ui/compose/performance/stability/strongskipping
- https://developer.android.com/topic/performance/reduce-apk-size
- https://developer.android.com/guide/app-bundle/configure-base
- https://developer.android.com/guide/topics/resources/app-languages
