# Memory-leak detection, debugging and code-quality tooling for Android / KMP (as of 2026-11-29)

Method note: versions below come from Maven metadata fetched on 2026-11-29 (repo1.maven.org, dl.google.com/dl/android/maven2) unless a URL says otherwise. "Stable" = no alpha/beta/rc suffix. Quotes marked (paraphrased by fetch tool) were summarized by the fetch tool rather than copied; verify before quoting in rules. Nothing here is older than 2025 unless flagged.

## LeakCanary: versions, setup, test detection, cost, Compose, KMP, 3.x

### Takeaway
LeakCanary latest stable is still 2.14 (2024-04-17); 3.0-alpha-9 (2026-06-25) is the only newer line and is alpha. The repo is active (commits Oct 2026) and an unreleased changelog section already says it is built with Kotlin 2.4. Use `debugImplementation` only, `androidTestImplementation` for the instrumentation artifact, and keep it out of benchmark/release-like variants. There is no KMP story: it is Android-only.

### Cited Findings
- Maven metadata: `<latest>` for leakcanary-android is `3.0-alpha-9`; last stable versions listed are 2.12, 2.13, 2.14. Same for leakcanary-android-instrumentation, -process, plumber-android. — [maven-metadata.xml](https://repo1.maven.org/maven2/com/squareup/leakcanary/leakcanary-android/maven-metadata.xml)
- Changelog dates: 2.14 = 2024-04-17 ("the page's current stable release"), 3.0 Alpha 9 = 2026-06-25, Alpha 8 = 2024-06-04; changelog also has an "Unreleased" section. — [Changelog](https://square.github.io/leakcanary/changelog/) ; GitHub releases confirm v3.0-alpha-9 published 2026-06-25T08:24:59Z, flagged `prerelease: false` on GitHub despite being alpha — [GitHub API](https://api.github.com/repos/square/leakcanary/releases?per_page=6)
- Alpha 9: "Raise the minimum SDK to API 26 (Android 8.0 Oreo) and remove the now obsolete `AndroidLeakFixes`." (minSdk 29 is fine.) Also: "Fix the `COMPOSITION_IMPL` inspector for the new Compose state field structure." — [Changelog](https://square.github.io/leakcanary/changelog/) (paraphrased by fetch tool)
- Unreleased section: "LeakCanary is now built with Kotlin 2.4, which raises the minimum Kotlin version for consumers to 2.3." and "The deobfuscation Gradle plugin moved to the Android Gradle Plugin Variant API and now requires AGP 8.0 or newer." — [Changelog](https://square.github.io/leakcanary/changelog/) (paraphrased by fetch tool; unreleased, so not available in 2.14)
- Alpha 4 added `leakcanary-android-test` and `leakcanary-android-uiautomator`; Alpha 6 added warmup for heap-growth detection (3.0 headline feature is heap growth / `HeapDiff`). — [Changelog](https://square.github.io/leakcanary/changelog/) (paraphrased)
- Repo activity: commits 2026-10-15 to 2026-10-21 (Shark GC-root listing, "referrers-tool" PR #2993). — [GitHub commits API](https://api.github.com/repos/square/leakcanary/commits?per_page=5)
- Setup: `debugImplementation 'com.squareup.leakcanary:leakcanary-android:2.14'` with comment "debugImplementation because LeakCanary should only run in debug builds."; no code changes needed. — [Getting started](https://square.github.io/leakcanary/getting_started/)
- Watched by default: "destroyed `Activity` instances", "destroyed `Fragment` instances", "destroyed fragment `View` instances", "cleared `ViewModel` instances", "destroyed `Service` instance". — [Getting started](https://square.github.io/leakcanary/getting_started/)
- Not recommended in release builds ("could hurt customer experience"); crashes on init if APK is not debuggable unless `leak_canary_allow_in_non_debuggable_build` is true. For release counting use `leakcanary-object-watcher-android`. — [Recipes](https://square.github.io/leakcanary/recipes/) (paraphrased)
- Config: `AppWatcher.config = AppWatcher.config.copy(watchFragmentViews = false)`, `LeakCanary.config = LeakCanary.config.copy(retainedVisibleThreshold = 3)`, `dumpHeap = false` disables heap dumps; resource `leak_canary_test_class_name` sets the class used for test-environment detection. — [Recipes](https://square.github.io/leakcanary/recipes/) (paraphrased)
- UI tests: deps `androidTestImplementation 'com.squareup.leakcanary:leakcanary-android-instrumentation:2.14'` plus the app's `debugImplementation`. Rule: `@get:Rule val rule = DetectLeaksAfterTestSuccess()`; it calls `LeakAssertions.assertNoLeaks()` at test end (throws `NoLeakAssertionFailedError`); `@SkipLeakDetection("reason")` opts out. Rule order matters: outside `ActivityScenarioRule` catches activity leaks but misses fragment leaks; use `RuleChain.detectLeaksAfterTestSuccessWrapping()` for both. LeakCanary turns itself off when JUnit is on the runtime classpath (no continuous watching in tests). — [UI tests](https://square.github.io/leakcanary/ui-tests/) (paraphrased)
- Android Studio integration: "Android Studio Quail 2 includes a LeakCanary integration directly in the Android Studio Profiler as a dedicated task." It moves analysis "from your device to your development machine". — [Quail 2 notes](https://developer.android.com/studio/releases/past-releases/as-quail-2-release-notes)
- KMP: the only mention is a 2.9.1 preface idea, "Multiplatform heap analysis? Analyze a JVM heap dump in your browser?!", presented as future possibility, not a feature. — [Changelog](https://square.github.io/leakcanary/changelog/) (paraphrased)
- Android 15 fix noted ("Enforce `LeakActivity` to fit system windows... on Android 15+"); changelog fetch showed no Android 16/17 or targetSdk 37 entries. — [Changelog](https://square.github.io/leakcanary/changelog/) (paraphrased)

### Inferences
- Pin `2.14` for a release-quality gate; treat 3.0-alpha-9 as opt-in only. 2.14 is built with an older Kotlin; as a debug-only dependency this is low risk, but check it compiles/starts on API 36/37 devices (no official statement found).
- Because LeakCanary self-disables when JUnit is on the classpath, enabling `DetectLeaksAfterTestSuccess` in `androidDeviceTest`/`androidTest` is the way to fail CI on leaks; the interactive notification only runs in manual debug sessions.
- Benchmarks: no source says LeakCanary interferes with Macrobenchmark; a home-assistant community doc shows a `-PnoLeakCanary` flag pattern and that debug builds are unrepresentative for performance. Rule: never run benchmarks on a variant containing LeakCanary (inference). Source: [HA guide](https://developers.home-assistant.io/docs/android/tips/leak_canary) (community), [Macrobenchmark](https://developer.android.com/macrobenchmark) (benchmark build type "initialized from release").
- Project fit: with `com.android.kotlin.multiplatform.library` there is no debug build type in `:shared` (single variant), so LeakCanary belongs only in `:androidApp` `debugImplementation`; never in `:shared` (inference from [plugin doc](https://developer.android.com/kotlin/multiplatform/plugin)).
- Compose-specific leak patterns (see Android Studio section for Google's list): leaked host Activity retains the whole composition; `DisposableEffect` without cleanup; lambdas capturing `Context`.

### Gaps
- Startup cost: no published number for LeakCanary's init cost; not found. Measure locally.
- Android 16/17 / targetSdk 37 compatibility: no explicit statement found; unverified.
- 3.0 stable release date: none announced in sources read; the changelog fetch covered only the first 100,000 of ~159,000 characters, so later sections were not read.

## Android Studio memory tooling

### Takeaway
Stable channel in Nov 2026 is Android Studio Rabbit 2 (2026.2.2, patch builds; Patch 3 shown on the release page). Google's own leak guidance is Heap Dump + "Show activity/fragment leaks" filter plus the LeakCanary Profiler task (since Quail 2), with Compose-specific leak causes listed.

### Cited Findings
- "This page lists new features and improvements in the latest version in the stable channel, Android Studio Rabbit 2." Download heading: "Android Studio Rabbit 2 | 2026.2.2 Patch 3". — [Studio releases](https://developer.android.com/studio/releases) ; search results also show Rabbit 3 RC exists and a third-party blog says Rabbit 2 reached stable 2026-10-28 (community, unconfirmed) — [aicybr.com via search](https://aicybr.com/blog/android-studio-rabbit-2-byoa-acp-agents-setup-security)
- Compatibility: Rabbit 2 supports AGP 7.1-9.5; policy: "Each Android Studio version will support AGP versions released within the previous 3 years." — [Studio releases](https://developer.android.com/studio/releases)
- Heap dump task: "select the Analyze Memory Usage (Heap Dump) task (use Profiler: run 'app' as debuggable (complete data))"; class filter "Show activity/fragment leaks"; "Show project classes". — [Memory profiler](https://developer.android.com/studio/profile/memory-profiler)
- Compose note: "In Compose apps that use a single-activity architecture, you might not have Fragment leaks to filter. However, detecting Activity leaks is critical, because leaking the host Activity will retain the entire Compose hierarchy and all active state trees in memory." — [Memory profiler](https://developer.android.com/studio/profile/memory-profiler)
- Compose leak causes listed by Google: "Long-lived references to Activity or Context that can leak the hosted Compose composition graph", "Leaking Jetpack Compose State objects (MutableState), state holders, or lambdas that capture Context", "Forgetting to clean up listeners or observers in the onDispose block of a DisposableEffect", "Non-static inner classes, such as a Runnable, that can hold an Activity instance", "Caches that hold objects longer than necessary." — [Memory profiler](https://developer.android.com/studio/profile/memory-profiler)
- "Beginning with Android Studio Quail 2, the Android Studio Profiler offers integration with LeakCanary as a dedicated task." Jump to Source and copy analysis for Gemini. — [Memory profiler](https://developer.android.com/studio/profile/memory-profiler); [Quail 2 notes](https://developer.android.com/studio/releases/past-releases/as-quail-2-release-notes)
- Duplicate-bitmap detection since Narwhal 4 (yellow warning triangle / "Duplicate Bitmaps" filter). `dumpHprofData()` for precise dumps. `hprof-conv` converts to Java SE hprof. Provoke leaks by rotating and switching apps. — [Memory profiler](https://developer.android.com/studio/profile/memory-profiler)
- Google's Android profiler agent skill (local, last-updated 2026-11-10) covers Java/native heap profiles, leaks, OOM, LMK via Perfetto: "debugging memory pressure, Low Memory Kills (LMK), OOMs, leaks, and allocation churn"; hints say to trace retainer paths "back to a GC root by querying `heap_graph_reference`". Example config `java_heap_dump.pftxt` is bundled. — android-skills 1.0.24, `profilers/android-profiler/SKILL.md` and `.../analysis/workflows/perfetto-trace-analysis/references/hints/hints_memory.md`

### Inferences
- Recommended leak workflow (Google's wording, composed): LeakCanary during dev, Studio LeakCanary task for analysis, Heap Dump with activity-leak filter for confirmation, Perfetto for LMK/OOM trends.
- Rabbit 2 release notes mention a "LeakCanary update" per search snippet (Android Developers blog) but I could not read its text.

### Gaps
- Exact stable release date of Rabbit 2 / Patch 3 from a Google page: not found (release page showed only an April 2026 license date).
- Compose-specific inspection tools (Layout Inspector recomposition counts, Compose compiler reports) were not researched in this pass; "App Inspection" tool-window details not fetched.
- The Studio release page text after character 100000 (where Rabbit 2 feature notes live) was not readable via the fetch tool.

## StrictMode

### Takeaway
Google's doc says StrictMode is for catching accidental main-thread disk/network. It is best-effort (JNI escapes it). Use `detectAll()` on thread policy, a listener penalty to fail tests or log without exposing data, and VM policy detect* methods listed below. No new API 37 detect methods appear in the VmPolicy builder as fetched; newest is API 36.

### Cited Findings
- "StrictMode is most commonly used to catch accidental disk or network access on the application's main thread" and "StrictMode is not a security mechanism and is not guaranteed to find all disk or network accesses... disk or network access from JNI calls won't necessarily trigger it." — [StrictMode](https://developer.android.com/reference/android/os/StrictMode)
- "Use StrictMode to find things you did by accident. Network requests on the UI thread are almost always a problem, though." — [StrictMode](https://developer.android.com/reference/android/os/StrictMode)
- ThreadPolicy.Builder: `detectAll` ("As of the Gingerbread release this includes network and disk operations but will likely expand"), `detectDiskReads/Writes`, `detectNetwork`, `detectCustomSlowCalls`, `detectResourceMismatches` (API 23), `detectUnbufferedIo` (API 26), `detectExplicitGc` (API 34); penalties `penaltyLog`, `penaltyDeath` ("applies to disk reads, disk writes, and network usage"), `penaltyDeathOnNetwork` ("In the Honeycomb or later SDKs, this is on by default"), `penaltyListener(Executor, OnThreadViolationListener)` (API 28), `penaltyDialog`, `penaltyFlashScreen`, `penaltyDropBox`. Note: "if no penalties are enabled before calling build, penaltyLog() is implicitly set." — [ThreadPolicy.Builder](https://developer.android.com/reference/android/os/StrictMode.ThreadPolicy.Builder)
- VmPolicy.Builder methods with API level (from fetched page): `detectActivityLeaks` (11), `detectLeakedClosableObjects` (11), `detectLeakedRegistrationObjects` (16), `detectLeakedSqlLiteObjects` (9), `detectFileUriExposure` (18), `detectCleartextNetwork` (23), `detectContentUriWithoutPermission` (26), `detectUntaggedSockets` (26), `detectNonSdkApiUsage` (28), `detectImplicitDirectBoot` (29), `detectCredentialProtectedWhileLocked` (29), `detectIncorrectContextUse` (31), `detectUnsafeIntentLaunch` (31), `detectBlockedBackgroundActivityLaunch` (36). Penalties include `penaltyLog`, `penaltyDeath`, `penaltyDeathOnCleartextNetwork`, `penaltyDeathOnFileUriExposure`, `penaltyDropBox`, and a listener penalty. — [VmPolicy.Builder](https://developer.android.com/reference/android/os/StrictMode.VmPolicy.Builder) (extracted from saved page with regex; `penaltyListener` row not shown by my regex but it exists for VM policy since API 28 - not verified here)
- `StrictMode.enableDefaults()`: "Enables the recommended StrictMode defaults, with violations just being logged. This catches disk and network access on the main thread, as well as leaked SQLite cursors and unclosed resources." — [StrictMode](https://developer.android.com/reference/android/os/StrictMode)

### Inferences (composed policy, not copied from docs)
```kotlin
// Application.onCreate(), debug source set only (androidApp/src/debug), minSdk 29 so all calls below exist except API 31+/36 guards
StrictMode.setThreadPolicy(
  StrictMode.ThreadPolicy.Builder()
    .detectAll()                         // disk read/write, network, custom slow, resource mismatch, unbuffered IO, explicit GC (API 34 guard not needed for detectAll)
    .penaltyListener(Executors.newSingleThreadExecutor()) { v -> throw v }  // or penaltyDeath()
    .build())
StrictMode.setVmPolicy(
  StrictMode.VmPolicy.Builder()
    .detectAll()
    .penaltyDeath()                      // or listener
    .build())
```
- `detectAll()` on VM policy auto-enables newer detectors on newer OS levels (doc: "will likely expand"), so API-guarded explicit calls are optional.
- "No disk or network on main thread" rule: thread policy `detectDiskReads/Writes/Network` + `penaltyDeath`, only in debug. Allowed escape: `StrictMode.allowThreadDiskReads()` around a documented startup read, restored after.
- Privacy: violation stack traces can contain URLs if network is hit; do not forward them to any logger in release; `penaltyLog` writes to logcat.

### Gaps
- No Android 17-specific new StrictMode checks found; I did not read the Android 17 behavior-change pages.
- Whether `penaltyListener` exists on VmPolicy.Builder was not captured in extraction; confirm from the page.

## Static analysis: Lint, Compose lint, detekt, ktlint/ktfmt, compiler flags, Konsist

### Takeaway
Android Lint (AGP 9.5.x, lint 32.5.x stable) is the baseline gate. detekt 2.x is alpha only but the first line with Kotlin 2.4 and AGP 9 support (`dev.detekt` coordinates); 1.23.8 stops at Kotlin 2.0.21. ktlint moved to `io.github.ktlint` coordinates and is unmaintained by Pinterest. Konsist resumed development and supports Kotlin 2.4. Banning `println`/`Log` is best done with detekt `ForbiddenMethodCall` (needs type resolution) plus a custom Lint rule.

### Cited Findings
- Lint versions (Google Maven): lint-gradle/lint-api stable 32.5.3, alpha 32.6.0-alpha07; AGP stable 9.5.3, alpha 9.6.0-alpha07. — [lint-gradle metadata](https://dl.google.com/dl/android/maven2/com/android/tools/lint/lint-gradle/maven-metadata.xml), [AGP metadata](https://dl.google.com/dl/android/maven2/com/android/tools/build/gradle/maven-metadata.xml)
- "Lint isn't automatically run as part of your build. We strongly recommend that you explicitly run lint as part of a continuous integration build." Variant tasks: `./gradlew lintRelease`. — [Lint doc](https://developer.android.com/studio/write/lint)
- Lint DSL options: `disable`, `enable`, `checkOnly`, `abortOnError` ("If set to true (default), stops the build if errors are found"), `ignoreWarnings`, `checkDependencies`; baseline: `baseline = file("lint-baseline.xml")`; severities `enable, disable/ignore, informational, warning, error, fatal`; `lint.xml` example sets `<issue id="HardcodedText" severity="error" />`. The doc snippet shows `android { lint { ... } }` (application/library plugin). — [Lint doc](https://developer.android.com/studio/write/lint)
- `warningsAsErrors` is not on the fetched page excerpt; `Lint` DSL docs not fetched. (Known DSL property from AGP API; confirm at [Lint DSL ref](https://developer.android.com/reference/tools/gradle-api/9.5/com/android/build/api/dsl/Lint).)
- Compose lint ships with Compose; "Compose 1.9 requires Android Gradle Plugin (AGP) / Lint version 8.8.2 or higher." — [Compose lint](https://developer.android.com/develop/ui/compose/tooling/lint)
- Community Compose rules: `com.slack.lint.compose:compose-lint-checks` latest 1.6.1 (Maven Central metadata) and `io.nlopez.compose.rules:detekt` 0.6.8 — [Slack metadata](https://repo1.maven.org/maven2/com/slack/lint/compose/compose-lint-checks/maven-metadata.xml), [nlopez metadata](https://repo1.maven.org/maven2/io/nlopez/compose/rules/detekt/maven-metadata.xml) (versions only; maintenance not researched; community)
- detekt compatibility table: `2.0.0-alpha.6` = Gradle 9.6.1, Kotlin 2.4.10, AGP 9.3.1, JDK 25; `2.0.0-alpha.5` = Gradle 9.5.1, Kotlin 2.4.0, AGP 9.2.1; `2.0.0-alpha.3` = Kotlin 2.3.21, AGP 9.1.1; `1.23.8` = Kotlin 2.0.21, AGP 8.8.1. "detekt supports only the latest stable and related RC versions" (paraphrased). — [detekt compatibility](https://detekt.dev/docs/introduction/compatibility/)
- detekt 2.0.0-alpha.6 published 2026-08-04, prerelease; alpha.3 notes "AGP 9.x workaround of disabling the new DSL and built-in Kotlin is no longer required" and "Add support for AGP 9 built-in Kotlin". alpha.4 added Kotlin 2.4.0 support. — [GitHub releases](https://api.github.com/repos/detekt/detekt/releases?per_page=5)
- detekt 2 Gradle plugin id `dev.detekt`: `id("dev.detekt") version "2.0.0-alpha.6"`; `detekt { config.setFrom(...); buildUponDefaultConfig = false; baseline = file(...) }`; type-resolution tasks `detektMain`, `detektTest`; page has no KMP guidance. — [detekt Gradle](https://detekt.dev/docs/gettingstarted/gradle/)
- detekt `ForbiddenMethodCall`: not active by default, needs type resolution, default `methods` list includes `kotlin.io.print`, `kotlin.io.println`; `ForbiddenImport` takes glob patterns with `reason`; `ForbiddenSuppress` forbids `@Suppress` of listed rules. — [detekt style rules](https://detekt.dev/docs/rules/style/) (paraphrased)
- ktlint: `ktlint-cli` 1.8.0 under `com.pinterest.ktlint` is the last on that group; releases page shows 2.0.0-ALPHA-5 (2026-11-23, built with Kotlin 2.5.0-RC2) with "Changed Maven coordinates from com.pinterest.ktlint to io.github.ktlint.core, since Pinterest no longer maintains the project" (paraphrased); 2.0.0-ALPHA-4 (2026-08-21) updated to Kotlin 2.4.0. I got a 404 for `io/github/ktlint/ktlint-cli` on Central, so the new coordinates are unverified. — [ktlint releases](https://api.github.com/repos/pinterest/ktlint/releases?per_page=2)
- Spotless Gradle plugin 8.12.0 stable on Maven Central. ktfmt 0.64 on Central (`com.facebook:ktfmt`); GitHub release v0.65.1 on 2026-11-25. — [Spotless](https://repo1.maven.org/maven2/com/diffplug/spotless/spotless-plugin-gradle/maven-metadata.xml), [ktfmt releases](https://api.github.com/repos/facebook/ktfmt/releases?per_page=2) (Central lags GitHub; Kotlin support not stated)
- Kotlin compiler options: `allWarningsAsErrors` ("Report an error if there are any warnings", default false), `extraWarnings` (default false; "Enables additional declaration, expression, and type compiler checks that emit warnings"), `progressiveMode`. Extension-level `kotlin { compilerOptions { } }` applies to all targets. — [Kotlin Gradle compiler options](https://kotlinlang.org/docs/gradle-compiler-options.html) (the `.set(true)` form was inferred by the fetch tool)
- Konsist: v0.18.0 (2026-10-09) "returns Konsist to active maintenance after a long pause and mainly adds support for Kotlin 2.4"; built with Kotlin 2.4.21, minimum Kotlin 2.0, Java 17+. v1.0.0-beta.1 published 2026-11-04 on GitHub; Maven Central metadata lists it as latest too. — [Konsist releases](https://api.github.com/repos/LemonAppDev/konsist/releases?per_page=3) (paraphrased)

### Inferences
- Maintenance as of Nov 2026: Lint (Google, yes), Konsist (yes, resumed Oct 2026), detekt (yes, alpha train every 1-3 months, no stable 2.0), ktfmt (yes), ktlint (new owner organization, alpha 2.0; old coordinates frozen at 1.8.0), Slack/nlopez compose rules (releases present; not verified further).
- Safe baseline for Kotlin 2.4.21: Lint + Konsist + compiler flags are stable; detekt 2.0.0-alpha.6 is the only line matching Kotlin 2.4 (alpha.6 table says Kotlin 2.4.10, AGP 9.3.1; project is 2.4.21 and AGP 9.1.1, so expect it to run but this combination is not listed). If the project wants zero alpha tooling, rely on Lint custom rules + Konsist + compiler flags and skip detekt.
- Banning `android.util.Log` and `println`: (1) detekt `ForbiddenMethodCall` with `android.util.Log.*` and `kotlin.io.println`/`print`; (2) Konsist test asserting no import of `android.util.Log` in `commonMain`/`androidMain`; (3) a custom Lint `Detector` (Google lint API 32.5.x). All of (1)-(3) are my suggestion; the docs only confirm the detekt rule. Note `println` default is already in detekt's default forbidden list.
- Kotlin flags worth enabling (inference): `allWarningsAsErrors.set(true)`, `extraWarnings.set(true)`, `progressiveMode.set(true)`; explicit API mode only for library modules (`explicitApi()`), likely not needed for an app's `:shared` unless it is published.
- Lint inside KMP: with `com.android.kotlin.multiplatform.library`, no `android { lint { } }` extension exists at top level (doc: "There's no top-level Android extension"); lint config for `:shared` is not documented in what I read.

### Gaps
- `warningsAsErrors` property verbatim doc and whether lint runs on `:shared` (KMP library plugin) under AGP 9.1/9.5: not confirmed.
- Slack/nlopez compose-rules maintenance status and Kotlin 2.4 compatibility: not verified.
- Kotlin 2.4 warning-level compiler option (`-Xwarning-level`): not on the page I fetched; unverified.
- Custom lint rule authoring doc (Lint API guide) not fetched.
- Spotless/ktfmt Kotlin 2.4 support not verified.

## Testing stack (KMP, Robolectric, Compose UI, screenshot, GMD, fixtures)

### Takeaway
Shared logic: `kotlin.test` + `kotlinx-coroutines-test` 1.11.0 + Turbine 1.2.1 in `commonTest`. Compose Multiplatform UI tests use `runComposeUiTest` in `commonTest` but cannot run as "Android (local)" tests; run via device tests (`androidDeviceTest`) or JVM/iOS. Google's recommended screenshot path on AGP 9.5.0-alpha03+ is the AGP test-suites approach (experimental) and the legacy standalone plugin is deprecated; neither is confirmed to work with `com.android.kotlin.multiplatform.library`. Robolectric 4.18.1 stable and 4.19-beta-1 reference SDK 37.

### Cited Findings
- Versions: kotlinx-coroutines-test stable 1.11.0; Turbine 1.2.1; MockK 1.14.12; kotlin-test 2.4.21 stable (2.5.0-RC2 pre-release); `org.jetbrains.compose.ui:ui-test` stable 1.12.2 (1.13.0-rc01 pre-release); `androidx.compose.ui:ui-test-junit4` stable 1.13.0 (1.14.0-alpha01); androidx.test ext junit 1.3.0, runner 1.7.0; benchmark-macro-junit4 1.5.0. — Maven metadata URLs: [coroutines-test](https://repo1.maven.org/maven2/org/jetbrains/kotlinx/kotlinx-coroutines-test/maven-metadata.xml), [turbine](https://repo1.maven.org/maven2/app/cash/turbine/turbine/maven-metadata.xml), [CMP ui-test](https://repo1.maven.org/maven2/org/jetbrains/compose/ui/ui-test/maven-metadata.xml), [ui-test-junit4](https://dl.google.com/dl/android/maven2/androidx/compose/ui/ui-test-junit4/maven-metadata.xml)
- CMP UI tests: "Compose Multiplatform common test API does not rely on JUnit's TestRule class. Instead, you call the runComposeUiTest function"; the API is Experimental ("@OptIn(ExperimentalTestApi::class)"); "Currently, you cannot run common Compose Multiplatform tests using android (local) test configurations". Dependency `implementation("org.jetbrains.compose.ui:ui-test:1.12.2")` in `commonTest`. For Android instrumented: `withDeviceTestBuilder { sourceSetTreeName = "test" }` in the KMP android block, `testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"` in the app, `androidTestImplementation("androidx.compose.ui:ui-test-junit4-android:1.12.1")`, `debugImplementation("androidx.compose.ui:ui-test-manifest:1.12.1")`, plus `shared/src/androidDeviceTest/AndroidManifest.xml` declaring `androidx.compose.ui... ComponentActivity`. Run: `./gradlew :shared:connectedAndroidTest`, `:shared:jvmTest`, `:shared:iosSimulatorArm64Test`. (The page's snippet still says `androidLibrary {}`; AGP 8.12+ uses `android {}`.) — [CMP testing](https://kotlinlang.org/docs/multiplatform/compose-test.html)
- KMP library plugin: "Tests disabled by default"; enable with `withHostTest { isIncludeAndroidResources = true }` and `withDeviceTest { instrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"; execution = "HOST" }`; source sets `androidHostTest`, `androidDeviceTest`; "single variant", "no top-level Android extension", `BuildConfig` unsupported. Dev-only dependency pattern: `dependencies { "androidRuntimeClasspath"(libs.androidx.compose.ui.tooling) }` ("only available in AGP 9.0.0-beta01 and higher"). Prereqs AGP 8.10.0, KGP 2.0.0. Legacy `com.android.library` KMP APIs "expected to be removed in Android Gradle plugin 10.0 (second half of 2026)". — [Android-KMP plugin](https://developer.android.com/kotlin/multiplatform/plugin)
- Google's testing-setup skill (last-updated 2026-11-20): default stack = JUnit4, JaCoCo, Compose Testing APIs, Robolectric to run UI tests, Compose Preview Screenshot Testing for screenshots, Dropshots for device screenshots, MockK only if clearly necessary; for AGP 9.5.0-alpha03+ "configure an AGP test suite using `testOptions { screenshotTests.create(...) }`", for lower AGP "use the legacy standalone plugin ... and tell the user it's deprecated"; "Don't combine both setups in the same module"; screenshot sizes 400/610/900 dp widths x 400/500/1000 dp heights; font scale 1.5. KMP DI suggestion: Koin or kotlin-inject. — android-skills 1.0.24, `testing/testing-setup/SKILL.md`
- Test-suites screenshot doc: "Experimental: Compose Preview Screenshot Testing with AGP test suites is in active development." Requires AGP 9.5.0-alpha03+, engine `0.0.1-alpha16`, JDK 17+; gradle.properties flags `android.experimental.enableScreenshotTest=true` and `android.experimental.testSuiteSupport=true`; DSL `android { testOptions { screenshotTests.create("screenshotTest") { engineVersion = "0.0.1-alpha16"; targetVariants.add("demoDebug"); dependencies { implementation(libs.androidx.compose.ui.tooling); implementation("com.android.tools.screenshot:screenshot-validation-api:0.0.1-alpha16") } } } }`; tasks `update{Suite}{Target}{Variant}TestSuite`, `test{...}TestSuite`; annotate with `@PreviewTest`. — android-skills 1.0.24, `testing/testing-setup/references/android/studio/preview/compose-screenshot-testing-with-testsuites.md`
- Screenshot plugin Maven: `com.android.compose.screenshot` plugin latest `0.0.1-alpha16`, no stable. — [Google Maven](https://dl.google.com/dl/android/maven2/com/android/compose/screenshot/com.android.compose.screenshot.gradle.plugin/maven-metadata.xml)
- AGP 9.5 compatibility: "maximum API level that Android Gradle plugin 9.5 supports is API level 37"; Gradle minimum 9.6.0; JDK 17. — [AGP release notes](https://developer.android.com/build/releases/gradle-plugin)
- Robolectric: stable 4.18.1 (2026-11-18); 4.18 (2026-11-13) release notes include "Native resources (ResourcesMode.NATIVE) now work on SDK 36 and above", "Fix jank log spam on SDK 37+", "ci: run instrumentation tests on API 37 instead of 36"; 4.19-beta-1 (2026-11-29, prerelease) includes "Handle grantInputChannel in ShadowWindowManagerGlobal on API >= 37". Fetch tool saw no explicit "SDK 37 supported" sentence. — [Robolectric releases](https://api.github.com/repos/robolectric/robolectric/releases?per_page=4)
- Roborazzi 1.79.0 (2026-11-12); README: "Roborazzi now supports Robolectric Native Graphics (RNG)"; "Roborazzi supports Compose Desktop" and Compose Multiplatform iOS (both experimental); requires Robolectric 4.10 alpha 1+ and `@GraphicsMode(GraphicsMode.Mode.NATIVE)`. AGP 9 / KMP library plugin support not stated on the README text read. — [Roborazzi](https://github.com/takahirom/roborazzi), [releases](https://github.com/takahirom/roborazzi/releases)
- Paparazzi: stable 1.3.5; only 2.0.0-alpha05 beyond it (Maven). Dropshots 0.6.0 (device screenshots; Google skill recommends it). — [Paparazzi metadata](https://repo1.maven.org/maven2/app/cash/paparazzi/paparazzi/maven-metadata.xml), [Dropshots metadata](https://repo1.maven.org/maven2/com/dropbox/dropshots/dropshots/maven-metadata.xml)

### Inferences
- With `:shared` on `com.android.kotlin.multiplatform.library` (single variant, tests opt-in) the AGP screenshot test suite and the legacy plugin target app/library variants (`targetVariants`); I found no doc saying they support the KMP library plugin. Safest: put `@Preview`-based screenshot tests in `:androidApp` (needs AGP 9.5.0-alpha03+, i.e. an AGP upgrade from 9.1.1, which then also needs Gradle >= 9.6.0, project has 9.5.1) or use Roborazzi against `androidHostTest`/Compose Desktop. Flag as unverified.
- Pure-logic tests go in `commonTest` (kotlin.test, coroutines-test, Turbine) and run on host via `androidHostTest` with `sourceSetTreeName = "test"` sharing; Compose UI tests via `runComposeUiTest` run on device/JVM, not in Android local config.
- AGP 9.1.1 + Gradle 9.5.1 match the project; AGP 9.5.x raises Gradle minimum to 9.6.0 (official). 
- Gradle Managed Devices and KMP test fixtures: not researched (see Gaps).

### Gaps
- Gradle Managed Devices current state (API 36/37 images, ATD) and test-fixtures-in-KMP: not fetched.
- Roborazzi explicit support for AGP 9 / KMP library plugin: not confirmed; my issue search returned nothing relevant.
- Robolectric explicit "SDK 37 supported" statement: not found.
- Robolectric README/compat doc with Kotlin 2.4 not read.

## Supply-chain hygiene (verification, locking, update bots, dependency guard, deny tasks, manifest checks)

### Takeaway
Gradle dependency verification is first-class and strict by default. Dropbox `dependency-guard` 0.5.0 exists for baselining resolved dependencies. A deny-list task and merged-manifest permission check are not documented as ready-made features; both are buildable (design below, my inference).

### Cited Findings
- Bootstrap: `./gradlew --write-verification-metadata sha256` or `sha256,pgp`; `./gradlew --write-verification-metadata sha256 help --dry-run` writes `verification-metadata.dryrun.xml`. "Gradle supports MD5, SHA1, SHA-256, and SHA-512, but only SHA-256 and SHA-512 are considered secure." (paraphrased) — [Gradle dependency verification](https://docs.gradle.org/9.5.1/userguide/dependency_verification.html)
- Modes: `strict` (default) fails early; `lenient` shows errors; `off`; set via `--dependency-verification lenient` or `org.gradle.dependency.verification=lenient`. — same
- Warnings: "Checksums alone verify integrity but not authenticity." "Trusted means Gradle will not perform any verification whatsoever." — same (as extracted; quote precision from fetch tool)
- `--export-keys` exports PGP keys to a keyring; `<trusted-keys>` and `<trusted-artifacts>` elements; schema `dependency-verification-1.3.xsd`. — same
- dependency-guard Gradle plugin 0.5.0 on Central (`com.dropbox.dependency-guard`). Plugin behavior not read. — [metadata](https://repo1.maven.org/maven2/com/dropbox/dependency-guard/com.dropbox.dependency-guard.gradle.plugin/maven-metadata.xml) (version only; community/Dropbox)
- Google's guidance for dev-only dependencies in a KMP Android library: put them on `androidRuntimeClasspath` so they are "not part of the compile classpath or the published API". — [Android-KMP plugin](https://developer.android.com/kotlin/multiplatform/plugin)
- `apkanalyzer manifest permissions apk-file` prints permissions; `manifest debuggable apk-file` prints whether debuggable; `dex packages`, `files list`, `apk compare` exist; tool lives at `android_sdk/cmdline-tools/version/bin/apkanalyzer`. — [apkanalyzer](https://developer.android.com/tools/apkanalyzer)

### Inferences (my designs)
- Deny-list task sketch: register a task that resolves `releaseRuntimeClasspath` of `:androidApp` (`configurations.getByName("releaseRuntimeClasspath").incoming.resolutionResult.allComponents`), fails if any `moduleVersion.group` matches a denied prefix (e.g. `com.squareup.leakcanary`, `com.google.firebase`, `com.google.android.gms`, analytics groups). Wire it into `check`. Not from docs; test it with a deliberately denied group.
- Merged manifest check: after `processReleaseMainManifest` use AGP's `SingleArtifact.MERGED_MANIFEST` via `androidComponents.onVariants`, parse `<uses-permission>` and compare with an allowlist (INTERNET only if intended). Alternative: `apkanalyzer manifest permissions app-release.apk` in CI diffed against a committed file. `manifest debuggable` must print false for release.
- Lockfiles: use Gradle dependency locking (`dependencyLocking { lockAllConfigurations() }`, `--write-locks`) alongside verification-metadata; version catalog `libs.versions.toml` as single version source. Renovate/Dependabot not researched.

### Gaps
- Renovate vs Dependabot recommendations and Gradle 9 support: not researched.
- Dependency locking doc and dependency-guard README not fetched.
- Nothing verified about checking merged manifest through an official sample.

## Binary inspection and update tools

### Takeaway
`apkanalyzer` is official and current. Diffuse's last release is 0.3.0 (Feb 2024), possibly stale. The Exodus standalone repo exists (AGPL-3.0, x86_64 Linux, Docker image) but activity could not be established.

### Cited Findings
- apkanalyzer commands: see supply-chain section. — [apkanalyzer](https://developer.android.com/tools/apkanalyzer)
- Diffuse: releases 0.3.0 (2024-02-21, adds `.dex` input), 0.2.0 (2024-02-13, `.aab` base modules diff, CLI zip distribution). — [Diffuse releases](https://api.github.com/repos/JakeWharton/diffuse/releases?per_page=3) (paraphrased; older than 2025, possibly outdated; no newer release seen)
- Exodus standalone: "CLI client for local APK static analysis"; run via `docker run -v $(pwd):/app --rm -i exodusprivacy/exodus-standalone /app/<apk>` or `./exodus_analyze.py -j -o report.json my_apk.apk`; needs `dexdump`; "only GNU/Linux x86_64"; no Releases; 62 commits, 13 open issues; AGPL-3.0. — [exodus-standalone](https://github.com/Exodus-Privacy/exodus-standalone) (paraphrased)
- bundletool: Maven coordinates not found at the two Central paths I tried (404); version not determined.

### Inferences
- Exodus standalone is a useful CI check for "zero trackers" but its last-commit date is unknown; treat as unverified maintenance and verify the repo and image tag before depending on it. It needs network to get tracker signatures? Not stated in source.

### Gaps
- bundletool latest version and status; Exodus tracker data source and last commit date; diffuse maintenance after Feb 2024 (repository commit log not checked).
