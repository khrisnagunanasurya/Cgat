# Android startup performance, runtime performance and app size: Google guidance as of 2026-11-29

Method note: pages were fetched from developer.android.com on 2026-11-29 (fetch tool summarizes pages; quotes below were copied from the returned text). Versions come from dl.google.com Maven metadata fetched the same day. Local Google skill files (android-skills 1.0.24) are cited as file paths. Fetch/search budget (about 15 calls) was reached; gaps are listed per section.

## Current versions (Maven metadata, fetched 2026-11-29)

### Takeaway
Stable: Macrobenchmark and benchmark-junit4 1.5.0, baselineprofile Gradle plugin 1.5.0, ProfileInstaller 1.4.1, WorkManager 2.12.0, App Startup 1.2.0, core-splashscreen 1.2.0, tracing-perfetto 1.0.1. Pre-release: Macrobenchmark/plugin 1.6.0-alpha02. AGP stable is 9.5.1 (project is on 9.1.1; AGP 9.5 needs Gradle 9.6.0, project has 9.5.1).

### Cited Findings
- benchmark-macro-junit4 versions end `1.5.0`, `1.6.0-alpha01`, `1.6.0-alpha02`. Latest stable 1.5.0 (rc01, rc02 preceded it); latest pre-release 1.6.0-alpha02. benchmark-junit4 identical: stable 1.5.0, pre-release 1.6.0-alpha02 — [Maven metadata](https://dl.google.com/dl/android/maven2/androidx/benchmark/benchmark-macro-junit4/maven-metadata.xml)
- `androidx.baselineprofile` Gradle plugin: latest stable 1.5.0, pre-release 1.6.0-alpha02 — [Maven metadata](https://dl.google.com/dl/android/maven2/androidx/baselineprofile/androidx.baselineprofile.gradle.plugin/maven-metadata.xml)
- profileinstaller: latest 1.4.1 (stable; last entries `1.4.0`, `1.4.1`) — [Maven metadata](https://dl.google.com/dl/android/maven2/androidx/profileinstaller/profileinstaller/maven-metadata.xml)
- work-runtime: latest stable 2.12.0 (previous 2.11.2); startup-runtime: latest stable 1.2.0; core-splashscreen: latest stable 1.2.0; tracing-perfetto: latest stable 1.0.1 — [work](https://dl.google.com/dl/android/maven2/androidx/work/work-runtime/maven-metadata.xml), [startup](https://dl.google.com/dl/android/maven2/androidx/startup/startup-runtime/maven-metadata.xml), [splash](https://dl.google.com/dl/android/maven2/androidx/core/core-splashscreen/maven-metadata.xml), [perfetto](https://dl.google.com/dl/android/maven2/androidx/tracing/tracing-perfetto/maven-metadata.xml)
- Google's baseline-profile overview lists minimum recommended stable versions: "Android Gradle plugin: `com.android.tools.build:8.0.0`", "Macrobenchmark library: `androidx.benchmark:benchmark-macro-junit4:1.5.0`", "Profile Installer: `androidx.profileinstaller:profileinstaller:1.4.1`" — [Baseline Profiles overview](https://developer.android.com/topic/performance/baselineprofiles/overview)
- AGP release page now describes AGP 9.5: "Android Gradle plugin 9.5 is a minor release"; compatibility: Gradle min/default 9.6.0, SDK Build Tools 36.0.0, JDK 17, max API level 37. Fixed-issues list includes 9.5.1 and 9.5.0 stable — [AGP releases](https://developer.android.com/build/releases/gradle-plugin)
- KMP library plugin doc's example catalog uses `androidGradlePlugin = "9.5.0"` — [KMP plugin](https://developer.android.com/kotlin/multiplatform/plugin)
- Compose Multiplatform Gradle plugin latest on Maven Central: `1.13.0-rc01` (release tag also rc01 in metadata) — [metadata](https://repo1.maven.org/maven2/org/jetbrains/compose/compose-gradle-plugin/maven-metadata.xml). Stable 1.12.2 is the project's version; not verified as latest stable (metadata `latest` is the RC).

### Inferences
- Project AGP 9.1.1 predates the `optimization {}` DSL (9.3) and the R8 Configuration Analyzer task (9.3). Upgrading to 9.3+ (ideally 9.5.1 with Gradle 9.6.0) unlocks both. Inference from the tables below.
- Gradle 9.5.1 is below AGP 9.5's minimum (9.6.0), so an AGP upgrade to 9.5.x also needs a Gradle bump.

### Gaps
- Exact stable-vs-pre-release split for Compose Multiplatform 1.12.x was not checked beyond the metadata `latest` tag.
- Version-to-date mapping (release dates) not retrieved.

## Baseline Profiles and Startup Profiles

### Takeaway
Use the `androidx.baselineprofile` plugin (1.5.0) with Macrobenchmark 1.5.0 and ProfileInstaller 1.4.1, both a Baseline Profile and a Startup Profile, generated from an unobfuscated variant and consumed by an R8-optimized release. Profiles attach to the `com.android.application` module (:androidApp); no source says the KMP library plugin hosts them, and the doc's own plugin list does not mention profiles for it (my inference: put the profile in :androidApp).

### Cited Findings
- "Baseline Profiles improve code execution speed by about 30% from the first launch by avoiding interpretation and just-in-time (JIT) compilation steps for included code paths." — [Overview](https://developer.android.com/topic/performance/baselineprofiles/overview)
- Startup profiles: "Startup profiles are similar to Baseline Profiles, but they are used at compile time to optimize DEX layout for faster startup times, rather than for on-device optimization." And "We recommend using both Baseline Profiles and startup profiles to fully optimize app startup." — [Overview](https://developer.android.com/topic/performance/baselineprofiles/overview)
- AGP 8.2 row: R8 rewrites profile rules so profiles generated from an unminified build apply to a minified release; "Increases Baseline Profile coverage of methods by ~30% and increases app performance by ~15%"; Startup Profiles "Increases startup performance by an additional ~15%, or significantly more for large apps." AGP 9.1 row: full source-set directory support for library modules — [Overview](https://developer.android.com/topic/performance/baselineprofiles/overview) (table dated across 2023-2026; AGP 9.1 row is recent)
- Generation vs release: "your app must not be obfuscated... You achieve this by setting `isMinifyEnabled = false` for the profile generation build variant"; the plugin "automatically handles this configuration for you". For release: "If you want DEX layout optimization (driven by Startup Profiles) to work, your release app must be obfuscated and use R8 with all optimizations enabled." — [Overview](https://developer.android.com/topic/performance/baselineprofiles/overview)
- Plugin requirement: "AGP 8.0 or higher" — [Configure](https://developer.android.com/topic/performance/baselineprofiles/configure-baselineprofiles). No mention of AGP 9 or KMP there (docs say plugin warns when AGP is above max tested version: `warnings { maxAgpVersion = true }`).
- Plugin config options (verbatim names): `mergeIntoMain` ("By default, `mergeIntoMain` is set to `true` for libraries and `false` for apps"), `automaticGenerationDuringBuild = true` (adds double build + instrumentation tests to every release assemble), `saveInSrc = true` (stores under `src/<variant>/generated/baselineProfiles`), `managedDevices += "pixel6Api31"` with `useConnectedDevices = false`, `filter { include(...) }` — [Configure](https://developer.android.com/topic/performance/baselineprofiles/configure-baselineprofiles)
- The plugin creates `nonMinifiedRelease` and `benchmarkRelease` build types; from plugin 1.2.4 properties such as `isMinifyEnabled = false`, `isProfileable = true` are always overridden — [Configure](https://developer.android.com/topic/performance/baselineprofiles/configure-baselineprofiles)
- Size and breadth limits: "Compiled Baseline Profiles must be smaller than 1.5 MB." and "Broad rules that compile too much of the application can slow down startup due to increased disk access." Verify at `assets/dexopt/baseline.prof` (APK) or `BUNDLE-METADATA/com.android.tools.build.profiles/baseline.prof` (AAB) — [Configure](https://developer.android.com/topic/performance/baselineprofiles/configure-baselineprofiles)
- Generator sample (current API, UI Automator DSL): `baselineProfileRule.collect(packageName = PACKAGE_NAME) { uiAutomator { startApp(PACKAGE_NAME) ... } }` — [Overview](https://developer.android.com/topic/performance/baselineprofiles/overview)
- Cloud profiles: "they take several hours to days after an update to be distributed... only support Android devices running Android 9 (API level 28) or higher, and only scale well for apps that have a sufficiently large user base." Play applies Baseline Profiles at install on API 28+; ProfileInstaller installs them on first run for API 24-27 — [Overview](https://developer.android.com/topic/performance/baselineprofiles/overview)
- Known issue: "Non-Google-Play-Store app distribution channels might not support using Baseline Profiles at installation... likely overnight." and internal app sharing does not support them, internal testing track does — [Overview](https://developer.android.com/topic/performance/baselineprofiles/overview)
- Android vitals "DEX Code Optimization" check: apps with more than 10 MB of DEX must have at least 25% "Optimization, Obfuscation, and Shrinking"; "Apps exceeding the thresholds for memory usage, bitmap memory usage, or code optimization may see store visibility impact starting from February 2027" — [Android vitals](https://developer.android.com/topic/performance/vitals)
- Local Google skill: "Generate baseline profiles for critical user journeys (cold start, key scrolling feeds) so the ART VM pre-compiles and preloads classes ahead of time." — android-skills 1.0.24, `jetpack-compose/jetpack-compose-performance/SKILL.md`
- KMP library plugin has a single variant ("removing support for product flavors and build types") and "omit[s] support for Android-specific native builds" — [KMP plugin](https://developer.android.com/kotlin/multiplatform/plugin). The `nonMinifiedRelease`/`benchmarkRelease` build types the baseline plugin adds need build types, which a KMP library module lacks.

### Inferences
- Trampoline generation recipe (my inference, no Google source for a no-UI activity): in a `:baselineprofile` `com.android.test` module, write a `BaselineProfileRule.collect` that fires a VIEW intent for an https URL at the router activity (`startActivityAndWait(intent)` in the Macrobenchmark `MacrobenchmarkScope`), then waits for the forwarded browser to take focus (the router finishes without drawing). `includeInStartupProfile = true` for this journey. Because the router never draws a frame, `StartupTimingMetric` does not produce TTID for it; time with a custom metric/trace section or `TraceSectionMetric` (see Measurement section).
- A trampoline with no UI means the profile mostly covers Application init, the Rust JNI loader, URL parsing and intent forwarding; keep the profile tiny (the doc's warning about broad rules compiling too much applies).
- Shared KMP code in :shared is compiled into :androidApp's dex, so the app-module profile covers it when generated from the app's process.

### Gaps
- No Google source found on baseline-profile plugin support under AGP 9.x explicitly beyond "AGP 8.0 or higher" and the AGP 9.1 row in the overview; no source on whether it works with a project using the KMP library plugin in a dependency module (expected to work since profile applies to the final app).
- Startup-profile DEX layout page (`dex-layout-optimizations`) not fetched; plugin DSL for `includeInStartupProfile` only seen in prose.
- Cloud profile behavior for tiny-install-base apps beyond the quoted limitation was not found.

## R8 in AGP 9

### Takeaway
Full mode has been default since AGP 8.0; optimized resource shrinking is default since AGP 9.0; classes are repackaged by default since 9.1; AGP 9.3 adds the `optimization { enable = true }` DSL (code + resource shrinking + default Android rules), `src/<variant>/keepRules/*.keep` files, and the R8 Configuration Analyzer. On 9.1.1 use the legacy DSL with `proguard-android-optimize.txt`.

### Cited Findings
- "Since 8.12.0 version of Android Gradle Plugin (AGP), R8 also optimizes resources" and "If you are using AGP 9.0.0 or a newer version, you don't need to set `android.r8.optimizedResourceShrinking=true`. Optimized resource shrinking is automatically applied when `isShrinkResources = true` is enabled" — [Enable app optimization](https://developer.android.com/topic/performance/app-optimization/enable-app-optimization) (local copy: `.../performance/r8-analyzer/references/android/topic/performance/app-optimization/enable-app-optimization.md`)
- AGP/R8 behavior table: 9.3 "New `optimization {}` block ... optimized resource shrinking is always enabled, default Android keep rules are opt-out"; "If you use the new DSL, you must place your keep rules in the `src/<variant>/keepRules` source set, in files with the suffix `.keep`"; "KMP (Kotlin MultiPlatform) consumer rules: KMP no longer requires setting `publish = true`". 9.1 "Classes repackaged by default: R8 repackages classes (moving them to the unnamed package, at the top level) to compact DEX further, eliminating the need to specify `-repackageclasses`". 9.0 optimized resource shrinking on by default. 8.0 "Full mode by default". 8.6 improved retracing — same page
- New DSL snippet: `android { buildTypes { release { optimization { enable = true } } } }` and "The updated DSL enables both code and resource optimization. It also includes a set of default keep rules for the Android platform, equivalent to 'proguard-android-optimize.txt'" — same page
- Legacy DSL (AGP < 9.3): `isMinifyEnabled = true`, `isShrinkResources = true`, `proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), ...)`; "We recommend that you always enable both settings." — same page
- Remove `android.enableR8.fullMode=false` from gradle.properties if present — same page and local skill android-skills 1.0.24, `performance/r8-analyzer/SKILL.md` ("Verify `android.enableR8.fullMode=false` is removed")
- AGP 9.0 release notes defaults flipped: `android.r8.strictFullModeForKeepRules` false -> true ("`-keep class A` no longer implies `-keep class A { <init>(); }`"); `android.r8.proguardAndroidTxt.disallowed` true ("`getDefaultProguardFile()` will only support `proguard-android-optimize.txt` rather than `proguard-android.txt`"); `android.r8.globalOptionsInConsumerRules.disallowed` true (library consumer files with `-dontoptimize` or `-dontobfuscate` fail publishing; apps silently ignore such options from dependencies); `android.proguard.failOnMissingFiles` true; `android.r8.integratedResourceShrinking` always on, previous implementation removed — local android-skills 1.0.24, `build-system/agp/agp-9-upgrade/references/android/build/releases/agp-9-0-0-release-notes.md`
- Also AGP 9.0: source file attribute defaults to `r8-map-id-<MAP_ID>` when obfuscation/optimization is on; new R8 option `-processkotlinnullchecks` — same file
- Best practices for max benefit: "Enable R8 in full mode", "Enable obfuscation, optimization, and shrinking", "Enable resource shrinking and optimized resource shrinking", "Refine keep rules to allow maximum optimization of classes, fields and methods." — [Enable app optimization](https://developer.android.com/topic/performance/app-optimization/enable-app-optimization)
- R8 Configuration Analyzer: "available in AGP version 9.3.0-alpha05 or from R8 version 9.3.7-dev". It "Find[s] the broadest keep rules"; standalone Gradle task on AGP >= 9.3: `./gradlew :app:analyzeReleaseR8Config`, report in `<module>/build/reports/r8/`; for AGP < 9.3 pin R8 9.4.34 or later in settings.gradle(.kts) temporarily — same page and local r8-analyzer SKILL.md (skill last-updated 2026-11-11)
- Perf benefits claimed: "Faster startup time, Reduced memory usage, Improved rendering and runtime performance, Fewer ANRs"; class merging "lower[s] memory pressure and improv[es] startup speed" — [Enable app optimization](https://developer.android.com/topic/performance/app-optimization/enable-app-optimization)
- Caution: "Tools that replace or modify R8's output can negatively impact runtime performance... other tools producing or modifying DEX files can break [DEX layout / baseline profile] optimizations" — same page
- Recommended: "should always enable optimization for your app's release build; however, you probably don't want to enable it for tests or libraries." Libraries: see "Optimization for library authors" — same page
- Optimized-resource-shrinking bug note in AGP 9.0 fixed list: "R8 optimized resource shrinking silently fails if using final resource IDs" (Issue 454927488) — AGP 9.0 release notes (local file above)
- AGP 9.5.0-alpha06 fixed: "AGP 9.3.0's new `optimization { enable = true }` DSL does not set `isMinifyEnabled` in the ApplicationVariant object" (Issue 556343682) — [AGP releases](https://developer.android.com/build/releases/gradle-plugin). Relevant to tooling that reads `isMinifyEnabled`.
- KMP library plugin consumer rules (pre-9.3 doc text): `kotlin { android { optimization { consumerKeepRules.apply { publish = true; file("consumer-proguard-rules.pro") } } } }` — [KMP plugin](https://developer.android.com/kotlin/multiplatform/plugin). The R8 page says 9.3+ drops the `publish = true` requirement (conflict in recency; trust the 9.3 table for AGP >= 9.3).

### Inferences
- Recommended release config on current AGP 9.1.1: legacy DSL block above, no `android.enableR8.fullMode` flag, `proguard-android-optimize.txt` only. After upgrade to 9.3+, switch to `optimization { enable = true }` and put rules in `src/main/keepRules/*.keep`.
- For the trampoline: write narrow keep rules only for what the Rust JNI bridge needs (JNI-called classes/methods named in `-keepclasseswithmembernames` style); avoid package-wide keeps. Keep rules for JNI are my inference; local INSPECT-RULES.md in the r8-analyzer skill covers redundant/broad patterns (not read in detail).
- Run the analyzer after each keep-rule change; goal is to shrink the "keep radius".

### Gaps
- keep-rules-best-practices and library-optimization pages not fetched; no verbatim quote on consumer-rule guidance beyond the AGP 9.0 notes.
- Startup-impact numbers specific to R8 were not found (only qualitative claims above).
- The Compose Multiplatform + R8 specific rules (e.g. resources, skiko) were not researched.

## App startup: Application.onCreate, providers, splash, reportFullyDrawn, vitals thresholds

### Takeaway
Google: optimize for cold start; keep Application.onCreate empty via lazy init; replace init ContentProviders with App Startup (1.2.0); measure with Macrobenchmark StartupTimingMetric. Android vitals: crash 1.09% and ANR 0.47% overall bad-behavior thresholds, 8% per phone model for both.

### Cited Findings
- "We recommend that you always optimize based on an assumption of a cold start. Doing so can improve the performance of warm and hot starts as well." — [Launch time](https://developer.android.com/topic/performance/issues/launch-time)
- Definitions: cold start "refers to an app's starting from scratch... the system's process creates the app's process"; warm start "encompasses a subset of the operations that take place during a cold start" (e.g. user backs out then relaunches, activity recreated via `onCreate`); hot start "has lower overhead than a cold start... the system brings your app's host activity to the foreground." — [Launch time](https://developer.android.com/topic/performance/issues/launch-time)
- "Your app might waste time during startup if your `Application` subclasses perform initializations that don't need to be done yet." Solution: "lazy initialization. In other words, only initialize objects that are immediately needed. Instead of creating global static objects, move to a singleton pattern where the app initializes objects only the first time it needs them." — [Launch time](https://developer.android.com/topic/performance/issues/launch-time)
- "If your app uses content providers to initialize app components at startup, consider using the App Startup library instead." — [Launch time](https://developer.android.com/topic/performance/issues/launch-time)
- Startup improvement list: "Load content lazily and asynchronously", "Minimize calling functions that make binder calls", "Create and add a startup profile", "Use the Jetpack App Startup library to streamline the initialization of components" — [Startup analysis](https://developer.android.com/topic/performance/appstartup/analysis-optimization)
- "For a general start, look at all operations that take longer than 20ms." and use `StrictMode.ThreadPolicy` in debug builds (`detectAll().penaltyDeath()`) — [Startup analysis](https://developer.android.com/topic/performance/appstartup/analysis-optimization)
- TTID is "reported automatically for every app by the Android Framework"; TTFD requires `reportFullyDrawn`: "If you don't call `reportFullyDrawn`, no TTFD value is reported." and "Don't call `reportFullyDrawn` before the first activity's window is first drawn" (else TTID == TTFD). Compose helpers: `ReportDrawn`, `ReportDrawnWhen`, `ReportDrawnAfter`; `FullyDrawnReporter` for multiple async tasks — [Launch time](https://developer.android.com/topic/performance/issues/launch-time)
- Logcat `Displayed` line: "The `total` time measurement ... can include another activity that is started first but doesn't display anything to the screen." — [Launch time](https://developer.android.com/topic/performance/issues/launch-time) (describes trampoline-like flows)
- Splash screen: "Starting in Android 12, apps launch with a system splash screen"; "The splash screen never shows during a hot start." Custom splash via `windowDisablePreview` or a dedicated Activity "might see extra time added during startup... Starting with Android 12, migrating to the SplashScreen API is required." core-splashscreen 1.2.0 (`implementation("androidx.core:core-splashscreen:1.2.0")`), `installSplashScreen()` before `super.onCreate()` — [Splash screen](https://developer.android.com/develop/ui/views/launch/splash-screen), [Launch time](https://developer.android.com/topic/performance/issues/launch-time)
- "If your starting activity finishes before drawing---for example, by not setting the content view and finishing before `onResume`---you don't need to set a condition." — [Splash screen](https://developer.android.com/develop/ui/views/launch/splash-screen)
- Conditional composition tip for deferring UI: `var shouldLoad by remember {mutableStateOf(false)}` ... `LaunchedEffect(Unit) { shouldLoad = true }` — [Startup analysis](https://developer.android.com/topic/performance/appstartup/analysis-optimization)
- Android vitals thresholds (page current as of 2026): "User-perceived crash rate: Overall 1.09%, per phone model 8%, per watch 4%"; "User-perceived ANR rate: 0.47%, 8%, 5%"; "Excessive partial wake locks 5%"; "Play uses the last 28 days of data"; "Android vitals flags 'emerging issues'---problems affecting devices for over 7 days for crashes and ANRs." Core vitals now also include memory usage and bitmap memory usage (store-visibility effect from February 2027) — [Android vitals](https://developer.android.com/topic/performance/vitals)
- Local ANR skill exists for diagnosis (not read in detail): android-skills 1.0.24, `performance/anr-audit-and-fix/`

### Inferences
- "App startup time" is listed under "All other vitals" (not core vitals) in the 2026 page; I did not retrieve its cold/warm/hot threshold page (`/google/play/vitals/launch-time`). Older knowledge (not verified, possibly outdated before 2025): excessive cold start 5 s, warm 2 s, hot 1.5 s (older docs said 1.5 s for hot). Treat as unverified.
- For a router that never draws, Play's startup metric (based on first frame / TTID) may not capture it; Android vitals' ANR and crash rates matter more. Inference.
- Application.onCreate should do nothing for the router: no DI graph, no Compose, no analytics, no WorkManager init (WorkManager auto-init via App Startup provider can be disabled/lazy). Inference from lazy-init guidance.

### Gaps
- Android vitals startup thresholds in seconds not retrieved.
- No verbatim Google text on ContentProvider startup cost in ms or on `Application.onCreate` time budgets.
- App Startup library docs (`androidx.startup` 1.2.0 features) not fetched.

## Trampoline activities, Theme.NoDisplay, translucent themes, Compose in a no-UI activity

### Takeaway
Google's performance docs warn that an activity that immediately starts another is startup overhead, and there is no Google source recommending `Theme.NoDisplay` or `Theme.Translucent.NoTitleBar` as a latency fix. The documented safe pattern: finish before drawing without `setContent`, so there is no splash condition and no Compose at all.

### Cited Findings
- Web search did not return Google text endorsing a NoDisplay trampoline; it surfaced Google docs describing "trampoline activities" as a possible unnecessary startup cost (the specific page was not fetched in full) — [search result list](https://developer.android.com/topic/performance/launch-time); see also [App startup analysis](https://developer.android.com/topic/performance/appstartup/analysis-optimization)
- AOSP framework commit says a trampoline that starts another activity from `onCreate` has "no such problem if the trampoline activity finishes itself right after starting next activity" (extra-draw issue, community/AOSP source, paraphrased from search snippet; not verified in the commit text) — [AOSP commit listing](https://android.googlesource.com/platform/development/+/176a80c97)
- An /e/OS (custom ROM) framework commit shows a trampoline using `Theme_NoDisplay` and notes trampolines may not always declare it (community source, not Google) — [e Foundation commit](https://gitlab.e.foundation/e/os/android_frameworks_base/-/commit/0200027db119be5d343680453404f74c7b46cd0f)
- Google's Jetpack Glance defines `InvisibleActionTrampolineActivity` for widget actions, i.e. a no-UI trampoline is a standard Jetpack pattern — [Glance reference](https://developer.android.com/reference/kotlin/androidx/glance/appwidget/action/InvisibleActionTrampolineActivity)
- Splash doc: finishing before drawing needs no splash keep-condition (quote in previous section) — [Splash screen](https://developer.android.com/develop/ui/views/launch/splash-screen)
- Compose cost sits in `setContent`: "In a Jetpack Compose app, the `onCreate` method's overhead often comes from the initial composition. This happens when your app calls `setContent`" — [Launch time](https://developer.android.com/topic/performance/issues/launch-time)

### Inferences
- Do not use Compose in the router: skip `ComponentActivity.setContent`, extend plain `android.app.Activity` (or `ComponentActivity` without setContent), no ViewModel, no AppCompat. Avoiding Compose classes loading in the router path is my inference from "overhead comes from initial composition" plus the class-loading principle; no Google doc states "avoid loading Compose in a trampoline".
- Theme choice (my inference, not a Google recommendation): `Theme.NoDisplay` requires finishing in `onCreate` (before onResume) or the platform throws "Activity ... did not call finish() prior to onResume() completes". With NoDisplay the system still builds a starting window unless windowDisablePreview; on Android 12+ the splash screen may still appear for cold starts of a NoDisplay activity (not verified). The fix is to measure: compare NoDisplay vs `Theme.Translucent.NoTitleBar` on a real device using `am start -W` TotalTime and a Perfetto trace. No source gives a winner.
- `launchMode`/`excludeFromRecents`/`noHistory` and `taskAffinity=""` are common trampoline settings, but no source fetched covers them.

### Gaps
- No official guidance found on `Theme.NoDisplay` vs translucent windows for launch latency, or on whether Android 12+ splash screen is skipped for them.
- Google's own "trampoline" docs page (named in search result: launch-time page text) was not read in full, so the exact wording is missing.

## Compose performance

### Takeaway
Strong skipping is on by default in Kotlin 2.0.20+, so the guidance is "make composables cheap, defer state reads to layout/draw, give lazy items `key` and `contentType`, and benchmark release builds." The newest local Google skill (updated 2026-11-18) adds `computedStateOf` (Compose 1.13+) and keyed `SideEffect` (1.12+).

### Cited Findings
- "Strong Skipping is enabled by default in Kotlin 2.0.20." — local strongskipping.md (android-skills 1.0.24, `jetpack-compose/jetpack-compose-performance/references/android/develop/ui/compose/performance/stability/strongskipping.md`) (original: https://developer.android.com/develop/ui/compose/performance/stability/strongskipping)
- Release-mode rule: "Never profile or benchmark debuggable builds; ART runtime verification severely degrades performance." Also "Keep R8 enabled" and use Baseline Profiles — local `jetpack-compose-performance/SKILL.md` (Google, last-updated 2026-11-18)
- "Do not fixate on stability or treat `@Immutable`, `@Stable`, or `ImmutableList` as default solutions. Skipping a composable is not free"; "never add `@Immutable` or `@Stable` to models containing collections"; "Flat data classes with val primitive/String properties in Compose modules are already inferred as stable" — same SKILL.md
- "Make Composables Cheaper Instead of Forcing Skipping: ... scheduling and starting the recomposition pass is the bulk of the cost" — same SKILL.md
- Phase deferral: "Wrap frequently changing state reads in lambdas (such as `Modifier.offset` or `Modifier.graphicsLayer`) so reads occur in Layout or Draw phase"; animations: `Modifier.graphicsLayer { ... }`, `Modifier.offset { IntOffset(...) }` — same SKILL.md
- Lazy lists: "Always specify both primitive `key`s (`Int`, `Long`, `String`) and `contentType`s for all items in lazy layouts... Omitting `contentType` prevents Compose from reusing composition slots during scrolling." "Use standard `Row` or `Column` ... for small or bounded collections (e.g. 1 to 10 items)." Hoist CompositionLocal reads and flow collection out of items; use `Modifier.onVisibilityChanged` rather than `LaunchedEffect` for impressions — same SKILL.md
- "On Compose 1.13+, use `computedStateOf` for simple condition checks ... (on Compose < 1.13, use `remember { derivedStateOf { ... } }`)"; "Prefer plain custom Kotlin getters over `derivedStateOf`... for simple boolean expressions"; "In Compose 1.12+, `SideEffect(keys) { ... }` supports keys directly" — same SKILL.md
- `Modifier.onVisibilityChanged`, `onLayoutRectChanged` replace `onGloballyPositioned` — same SKILL.md
- Startup-specific: defer non-visible UI with conditional composition; "Make your initial composition as lightweight as possible"; Compose composition tracing shows `Compose:recompose`, `Compose:layout`, `Compose:draw` slices under `Choreographer#doFrame` — [Startup analysis](https://developer.android.com/topic/performance/appstartup/analysis-optimization), [Launch time](https://developer.android.com/topic/performance/issues/launch-time)
- Frame measurement methods: JankStats, Macrobenchmark, Perfetto FrameTimeline (API 31+), Studio profiler jank detection, `dumpsys gfxinfo` — [Startup analysis](https://developer.android.com/topic/performance/appstartup/analysis-optimization)
- Compose metrics/reports compiler flags were not retrieved (see Gaps).

### Inferences
- Rules for the project: build UI in release or `benchmarkRelease`-style variants for perf checks; pass lambdas for fast-changing values; always `key` and `contentType` in `LazyColumn`; do not add `@Immutable` to list-holding models. Compose Multiplatform 1.12.2 maps to a given androidx Compose runtime version that I did not verify; check before using `computedStateOf` (1.13+).
- Pausable composition / prefetch changes of 2025-2026 are not confirmed by any fetched source; do not state them as facts in rules.
- CMP on Android compiles to the same Compose runtime as Jetpack Compose on Android; Android-specific tools (Layout Inspector, composition tracing) apply. Inference.

### Gaps
- Compose compiler metrics/reports flags (`-P plugin:...reportsDestination`), stability config file docs, pausable composition, `LazyLayoutPrefetch` changes: not fetched, no source.
- Compose Multiplatform-specific Android performance guidance (JetBrains docs) not retrieved.
- Compose to Compose-Multiplatform version mapping not verified.

## App size

### Takeaway
Ship an AAB, enable R8 plus resource shrinking, restrict locales to `en`/`id`, keep the Rust `.so` uncompressed (`useLegacyPackaging = false`), build it 16 KB-aligned (NDK r28+ default) before the 2027-02-01 Play deadline, and verify in APK Analyzer.

### Cited Findings
- "Upload your app as an Android App Bundle to immediately save app size"; Play enforces "a compressed download size restriction of 200 MB for apps published with app bundles" — [Reduce APK size](https://developer.android.com/topic/performance/reduce-apk-size)
- Shrinking: "To use `shrinkResources`, enable code shrinking. During the build process, R8 first removes unused code. Then, the Android Gradle plugin removes the unused resources." — [Reduce APK size](https://developer.android.com/topic/performance/reduce-apk-size) (page's snippet uses `minifyEnabled` and `proguard-android.txt`: outdated naming; AGP 9 only accepts `proguard-android-optimize.txt`)
- Locale filtering: "In Android Gradle Plugin 7.0 and later, you can declare the configurations that your app supports... resourceConfigurations" — [Reduce APK size](https://developer.android.com/topic/performance/reduce-apk-size). Page text is the legacy `resourceConfigurations`; the AGP 9.0 issue list includes "empty resConfigs value leads to obscure aapt error" (AGP 9.0 notes (android-skills 1.0.24, `build-system/agp/agp-9-upgrade/references/android/build/releases/agp-9-0-0-release-notes.md`)). The replacement DSL `androidResources { localeFilters += listOf("en", "id") }` was not verified in a fetched source (my recollection; confirm).
- Native libs: "package uncompressed `.so` files in the APK by setting `useLegacyPackaging` to `false`... Disabling this flag prevents PackageManager from copying `.so` files from the APK to the filesystem during installation. This method makes updates of your app smaller." and "Remove debug symbols" — [Reduce APK size](https://developer.android.com/topic/performance/reduce-apk-size)
- AAB serves only the device ABI automatically ("users get smaller, more optimized downloads"); ABI splits matter only for APK distribution outside Play — [Reduce APK size](https://developer.android.com/topic/performance/reduce-apk-size)
- Other: `shrinkResources`, use vectors for small images, WebP, "A single enum can add about 1.0 to 1.4 KB to your app's `classes.dex`", generated protobuf code "can double or triple the size", `drawable-nodpi` with at least `xxhdpi` — [Reduce APK size](https://developer.android.com/topic/performance/reduce-apk-size)
- 16 KB: "all apps targeting Android 15 (API level 35) and higher must support 16 KB memory page sizes on 64-bit devices on Google Play. Starting February 1, 2027, if your app updates don't support 16 KB memory page sizes, you won't be able to release these updates." — [Page sizes](https://developer.android.com/guide/practices/page-sizes)
- "NDK version r28 and higher compile 16 KB-aligned by default." For r27 and lower: `-Wl,-z,max-page-size=16384` and `-Wl,-z,common-page-size=16384`. "AGP version 8.5.1 or higher and NDK version r28 or higher ... your app is 16 KB compatible by default." Prebuilt shared libraries (e.g. a Rust `.so`) "must also recompile them in the same way and reimport" — [Page sizes](https://developer.android.com/guide/practices/page-sizes)
- Verification: APK Analyzer Alignment column; `check_elf_alignment.sh APK_NAME.apk`; `zipalign -v -c -P 16 4 APK_NAME.apk` ("Verification successful"); `bundletool dump config --bundle=<aab> | grep alignment` expecting `PAGE_ALIGNMENT_16K`; ELF `LOAD` align should be `2**14`; also GNU_RELRO end must be 16 KB aligned — [Page sizes](https://developer.android.com/guide/practices/page-sizes)
- Perf benefits: "Lower app launch times while the system is under memory pressure: 3.16% lower on average"; "Reduced power draw during app launch: 4.56%" — [Page sizes](https://developer.android.com/guide/practices/page-sizes)
- AGP 9.5 default NDK is 28.2.13676358 — [AGP releases](https://developer.android.com/build/releases/gradle-plugin)
- Android Studio: lint and APK Analyzer warn on non-16-KB-aligned libs — [Page sizes](https://developer.android.com/guide/practices/page-sizes)
- Compiled baseline profile limit 1.5 MB (see profiles section).

### Inferences
- For a Rust library: build with `cargo-ndk` using NDK r28+ (or pass `-C link-arg=-Wl,-z,max-page-size=16384` for older NDKs) per ABI; ship only `arm64-v8a` (+`x86_64` if emulators matter) via `ndk.abiFilters`; AAB already splits per ABI for Play users; apply `strip`/`-C strip=symbols` and `opt-level="z"`/LTO for size. The Rust flags are my inference, not from the fetched pages.
- Because the router has no UI, resource and locale savings are small; the native `.so`, Kotlin stdlib/Compose runtime (R8 removes unused), and Skiko/Compose Multiplatform libs likely dominate size. Inference; measure with APK Analyzer.

### Gaps
- `localeFilters` DSL not confirmed in a source; `shrink-code` page not fetched.
- Play base module download size current numbers beyond 200 MB not checked.
- Compose Multiplatform-specific size guidance (Skiko native libs on Android) not researched.

## Measurement: Macrobenchmark, Microbenchmark, Perfetto, Studio, CI

### Takeaway
Macrobenchmark 1.5.0 `StartupTimingMetric` and `FrameTimingMetric` on a release-like `benchmarkRelease` variant, plus Perfetto traces; Android Studio profiler and the Google android-profiler skill cover trace analysis.

### Cited Findings
- "We recommend using the Macrobenchmark library to measure startup." Recommended steps: system traces, Perfetto, Android Studio Profilers — [Startup analysis](https://developer.android.com/topic/performance/appstartup/analysis-optimization)
- "Measure activity and app launches using `StartupTimingMetric` with the Macrobenchmark library." — [Startup analysis](https://developer.android.com/topic/performance/appstartup/analysis-optimization)
- Frame collection: JankStats, "In tests using Macrobenchmark (Perfetto under the hood)", Perfetto FrameTimeline ("On Android 12 (API level 31) or higher"), Studio Profiler jank detection — [Startup analysis](https://developer.android.com/topic/performance/appstartup/analysis-optimization)
- Custom trace events help: "Investigate each warning from Perfetto... by adding custom trace events" — [Startup analysis](https://developer.android.com/topic/performance/appstartup/analysis-optimization). `androidx.tracing:tracing-perfetto` 1.0.1 stable (versions section).
- Studio can show Perfetto "Android App Startups derived metric" slice for a startup in Perfetto UI — [Launch time](https://developer.android.com/topic/performance/issues/launch-time)
- Measuring a plain `adb shell am start -S -W com.example.app/.MainActivity` prints `ThisTime`, `TotalTime`, `WaitTime` — [Launch time](https://developer.android.com/topic/performance/issues/launch-time)
- Android Studio android-profiler skill from Google (Perfetto SQL and trace analysis workflows) exists locally: android-skills 1.0.24, `profilers/android-profiler/` (SKILL.md and analysis/workflows/perfetto-sql, perfetto-trace-analysis not read in detail)
- Studio features named in fetched pages: Perfetto in profilers, "Android Studio Profiler for jank detection", App Quality Insights with Gemini crash insights ("from Android Studio Meerkat") — [Startup analysis](https://developer.android.com/topic/performance/appstartup/analysis-optimization), [Android vitals](https://developer.android.com/topic/performance/vitals)
- Baseline Profile generation via Gradle Managed Devices is documented for CI (`managedDevices += "pixel6Api31"`, `useConnectedDevices = false`); known issue: generation on some devices fails due to permission monitoring (OnePlus), battery optimizations (Huawei) — [Configure](https://developer.android.com/topic/performance/baselineprofiles/configure-baselineprofiles), [Overview](https://developer.android.com/topic/performance/baselineprofiles/overview)

### Inferences
- A trampoline never draws a frame, so `StartupTimingMetric` (which keys off first frame/TTID of the target activity) may report nothing for the router. Use a `TraceSectionMetric` around custom `Trace.beginSection("router")`, or measure the time to the browser's activity resume from a Perfetto trace; verify empirically.
- Microbenchmark (`benchmark-junit4` 1.5.0) fits the Rust URL check path, not startup.

### Gaps
- No fetched source for Macrobenchmark CompilationMode defaults, `StartupMode` options, `FrameTimingMetric` details, or CI guidance (regression gating).
- Studio late-2026 profiler feature list (release notes) not fetched.

## WorkManager for a periodic 6-hour download job

### Takeaway
Use a unique `PeriodicWorkRequest` (6 h interval, flex window) with network (and battery-not-low, optionally unmetered/charging) constraints, not expedited work; current stable work-runtime is 2.12.0.

### Cited Findings
- "The minimum repeat interval that can be defined is 15 minutes (same as the JobScheduler API)." "The interval period is defined as the minimum time between repetitions. The exact time that the worker is going to be executed depends on the constraints... and on the optimizations performed by the system." — [Define work](https://developer.android.com/develop/background-work/background-tasks/persistent/getting-started/define-work)
- Flex: "The flex period begins at `repeatInterval - flexInterval`, and goes to the end of the interval"; `PeriodicWorkRequestBuilder<W>(6, TimeUnit.HOURS, 30, TimeUnit.MINUTES)` pattern from the doc's 1h/15min example — same page
- Constraints: `NetworkType`, `BatteryNotLow`, `RequiresCharging`, `DeviceIdle`, `StorageNotLow`; "When multiple constraints are specified, your work will run only when all the constraints are met." For periodic work with constraints "the work ... could cause a particular run of your work to be delayed, or even skipped" — same page
- Expedited work "suits tasks which are important to the user or are user-initiated... best fits short tasks that start immediately and complete within a few minutes", is subject to a quota, and "The quotas used for expedited work are more restrictive than the ones used for other types of background jobs." — same page. (Expedited work cannot be periodic: inference from the page's `OneTimeWorkRequestBuilder` only usage.)
- Retry/backoff: `Result.retry()`; default policy `EXPONENTIAL` with a 30 s delay; minimum backoff 10 s — same page
- work-runtime latest stable 2.12.0 (Maven metadata above). Release notes not fetched.

### Inferences
- Config: `enqueueUniquePeriodicWork("list-update", ExistingPeriodicWorkPolicy.KEEP, request)` (API name from memory of WorkManager, not from the fetched page; verify), constraints `NetworkType.CONNECTED` (or `UNMETERED` if the list is large), `setRequiresBatteryNotLow(true)`, and backoff linear 30 min on failures. Enqueue from a deferred path (not Application.onCreate), since WorkManager initialization via App Startup adds startup work; schedule after the first non-router launch or via a lazy initializer. Inference.
- Disable WorkManager's auto-init provider (`androidx.work.WorkManagerInitializer` removal via manifest `tools:node="remove"`) so the router cold start does not initialize it. This is a recommended pattern for custom initialization; not confirmed in a fetched source.
- Never run expedited for a periodic job; the Android vitals "excessive partial wake locks" threshold is 5% (see vitals section), so keep the worker short and avoid wake locks.

### Gaps
- No fetched source for WorkManager 2.12.0 release notes, battery-impact docs (App Standby buckets) or `enqueueUniquePeriodicWork`/`UPDATE` policy wording.
- No source on whether the default-browser role changes background-execution privileges.

## Source index (primary)
- https://developer.android.com/topic/performance/appstartup/analysis-optimization
- https://developer.android.com/topic/performance/issues/launch-time
- https://developer.android.com/topic/performance/baselineprofiles/overview
- https://developer.android.com/topic/performance/baselineprofiles/configure-baselineprofiles
- https://developer.android.com/topic/performance/vitals
- https://developer.android.com/build/releases/gradle-plugin
- https://developer.android.com/kotlin/multiplatform/plugin
- https://developer.android.com/topic/performance/reduce-apk-size
- https://developer.android.com/guide/practices/page-sizes
- https://developer.android.com/develop/ui/views/launch/splash-screen
- https://developer.android.com/develop/background-work/background-tasks/persistent/getting-started/define-work
- https://developer.android.com/topic/performance/app-optimization/enable-app-optimization (via local copy in android-skills 1.0.24 r8-analyzer)
- Local: android-skills 1.0.24 (r8-analyzer, jetpack-compose-performance, agp-9-upgrade; android-profiler and anr-audit-and-fix listed only)
