# 04 · Memory and leaks
> Status: draft for review · Researched 2026-11-29 · Applies to: `:androidApp` (debug tooling, router, the verdict activity), `:shared` (Compose UI), `:engine` (native memory)

Cgat finds leaks with LeakCanary in debug builds and in device tests, confirms them with Android Studio's profiler, and uses StrictMode to catch main-thread disk and network work. Leak tooling never reaches a release build. The plan's no-copy rule also removes one cause of leaks, because nothing that outlives the verdict screen ever holds a link (PRIV-1 in [05](05-privacy.md)).

Tags: `[Google]` `[Square]` `[Plan]` sourced or required by the build plan · `[Our call]` our decision or inference · `[Verify]` not trusted until a device test or prototype build confirms it.

## Rules

### LEAK-1 · Use LeakCanary 2.14, with 3.0-alpha-9 as the fallback `[Square]` `[Our call]` `[Verify]`
Start on the stable 2.14 (released 2024-04-17). If it fails to start, fails to analyse, or prints unreadable Compose leak traces on an API 37 device, move to 3.0-alpha-9 (2026-06-25, minSdk 26, includes a Compose inspector fix for the new Compose state field structure; wording paraphrased by the fetch tool). **Why:** 2.14 is the last stable release, but no source confirms it on Android 16/17 or targetSdk 37, and the only newer line is alpha. Because it is a debug-only dependency, either choice carries little risk. **Source:** [LeakCanary changelog](https://square.github.io/leakcanary/changelog/), [Maven metadata](https://repo1.maven.org/maven2/com/squareup/leakcanary/leakcanary-android/maven-metadata.xml)

### LEAK-2 · Wire LeakCanary as `debugImplementation` in `:androidApp` only `[Square]` `[Our call]`
No code is needed beyond the dependency. It never goes into `:shared`, `:engine` or `:benchmark`. **Why:** Square says "LeakCanary should only run in debug builds", and it crashes on init in a non-debuggable APK. `:shared` uses the KMP library plugin, which has a single variant and no debug build type (inference from the plugin page). **Source:** [LeakCanary getting started](https://square.github.io/leakcanary/getting_started/), [recipes](https://square.github.io/leakcanary/recipes/) for the crash, [Android KMP plugin](https://developer.android.com/kotlin/multiplatform/plugin)

### LEAK-3 · Never benchmark a build that contains LeakCanary `[Our call]`
`:benchmark` measures the release-like variant, where LeakCanary is absent by LEAK-2. **Why:** no source says LeakCanary distorts Macrobenchmark, but debug builds are unrepresentative and the benchmark build type is "initialized from release". **Source:** [Macrobenchmark](https://developer.android.com/macrobenchmark)

### LEAK-4 · Treat every heap dump as a file full of links `[Plan]` `[Our call]`
Debug builds are never used for real browsing: test with scripted links only. `.hprof` files stay on the developer machine, are deleted after analysis and are never attached to an issue or sent to a chat. The repo's `.gitignore` already excludes `*.hprof`, `*.trace` and `*.perfetto-trace`. **Why:** a heap dump holds whatever link strings are in memory when it is taken, which is the one thing the plan says must never be written down.

### LEAK-5 · Fail device tests on leaks `[Square]`
Add `leakcanary-android-instrumentation` to the device tests and apply `DetectLeaksAfterTestSuccess`. Wrap it around the activity rule with `RuleChain.detectLeaksAfterTestSuccessWrapping()` so activity leaks are caught. **Why:** LeakCanary turns its continuous watching off when JUnit is on the classpath, so the rule is the only way CI fails on a leak. **Source:** [LeakCanary UI tests](https://square.github.io/leakcanary/ui-tests/)

### LEAK-6 · Where a link may live is PRIV-1's rule `[Plan]`
[PRIV-1 in doc 05](05-privacy.md) owns it: the router's locals, one intent extra to `VerdictActivity`, and that activity's ViewModel until the activity finishes. For this doc the consequence is that a link held anywhere else (an Activity field, the `Application`, an `object`, a companion, a cache, an exception message) is a privacy bug and also one of the leak causes in LEAK-8.

### LEAK-7 · Do not save a link into saved state, and close after process death `[Our call]` `[Verify]`
The verdict screen does not put the link into `rememberSaveable`, `SavedStateHandle` or `onSaveInstanceState`. The link sits in the verdict ViewModel (PRIV-1), which survives rotation. In `VerdictActivity.onCreate`, a non-null `savedInstanceState` with no surviving ViewModel means the process died behind the screen, so the activity finishes at once and draws nothing. The check is needed because the system keeps the launch intent and its extra for as long as the task lives and hands them back after process death. **Why:** saved state outlives the activity and leaves our control. This is our reading of the plan's no-record rule, not a documented Google recommendation, and the finish-on-restore check is untested. Built on 2026-12-03 as `savedInstanceState != null && lastNonConfigurationInstance == null`, with the ViewModel store created in `onCreate` so a rotation before the first frame still retains something. A language change recreated the activity and the warning stayed; the process-death path has not been run.

### LEAK-8 · Avoid the leak causes Google lists for Compose `[Google]` `[Our call]`
Google names five: long-lived references to an Activity or Context; leaked `MutableState`, state holders or lambdas that capture a Context; listeners not removed in `onDispose` of a `DisposableEffect`; non-static inner classes such as a `Runnable` that hold an Activity; caches that hold objects too long. How Cgat avoids each is our design:
- Router activity: no Compose, no inner-class callbacks, no posted `Runnable` that holds the activity. It finishes in `onCreate` (SEC-9 in doc 06 owns its lifecycle), and the work it starts after hand-off gets only the application context (`AfterHandOff`, ARCH-1 in doc 02).
- The verdict activity: the 2-second "Open anyway" delay is a `LaunchedEffect` delay, not a `Handler` message. Window flags set in `DisposableEffect` are cleared in `onDispose`.
- ViewModels and state holders take no Activity or View; the verdict ViewModel holds the link and is cleared when the activity finishes. Anything app-scoped (the engine handle, the settings store, the HTTP client) is built from `applicationContext`.
- No caches of checked links exist at all (PRIV-1).

**Why:** "leaking the host Activity will retain the entire Compose hierarchy and all active state trees in memory." **Source:** [Memory Profiler](https://developer.android.com/studio/profile/memory-profiler)

### LEAK-9 · Run StrictMode in debug builds with a named set of detectors `[Google]` `[Our call]` `[Verify]`
The debug source set of `:androidApp` installs both policies, and the release `Application.onCreate` stays empty (PERF-3 in doc 03). This rule owns the detector list; SEC-13 in doc 06 cites it.
- Thread policy: disk reads, disk writes and network.
- VM policy: activity leaks, leaked closable objects, leaked registration objects, unsafe intent launch, implicit URI permission grants (where the API level has the detector) and cleartext network.
- Off: untagged sockets and non-SDK API usage, so no `detectAll()`. With a death penalty they would kill the debug app on the first OkHttp or Firebase socket and on reflection inside libraries. That is a reviewer's judgement, not a measured result.

`penaltyDeath()` stays only if the prototype shows a debug session survives a tap, a lookup and the home screen; a debug build that dies on every run gets its StrictMode switched off. A deliberate main-thread read on the router path is wrapped in `StrictMode.allowThreadDiskReads()` and must cite the benchmark that justifies it (doc 03). **Why:** Google says StrictMode exists "to catch accidental disk or network access on the application's main thread". The policy below is our composition, not a snippet from the docs. **Source:** [StrictMode](https://developer.android.com/reference/android/os/StrictMode), [ThreadPolicy.Builder](https://developer.android.com/reference/android/os/StrictMode.ThreadPolicy.Builder), [VmPolicy.Builder](https://developer.android.com/reference/android/os/StrictMode.VmPolicy.Builder)

### LEAK-10 · Do not rely on StrictMode for the Rust engine `[Google]`
StrictMode "is not a security mechanism" and "disk or network access from JNI calls won't necessarily trigger it". File access inside the engine is reviewed and benchmarked, not caught by StrictMode. **Source:** [StrictMode](https://developer.android.com/reference/android/os/StrictMode)

### LEAK-11 · Confirm leaks in Android Studio `[Google]`
The stable Studio is Rabbit 2 (2026.2.2), which supports AGP 7.1 to 9.5. Use the LeakCanary Profiler task (in the Profiler since Quail 2) to analyse on the development machine, then the Heap Dump task with the "Show activity/fragment leaks" filter. Provoke leaks by rotating and switching apps. **Why:** it is Google's documented workflow and it moves analysis "from your device to your development machine". **Source:** [Memory Profiler](https://developer.android.com/studio/profile/memory-profiler), [Quail 2 release notes](https://developer.android.com/studio/releases/past-releases/as-quail-2-release-notes), [Studio releases](https://developer.android.com/studio/releases)

### LEAK-12 · Watch native memory separately `[Our call]` `[Verify]`
LeakCanary watches destroyed activities, fragments, fragment views, cleared ViewModels and destroyed services. It does not see memory the Rust engine allocates or the memory-mapped blocklist. Profile native memory with a Perfetto heap profile before each release that changes the engine. **Why:** the watched-object list is Square's; that native allocations fall outside it is our inference. **Source:** [LeakCanary getting started](https://square.github.io/leakcanary/getting_started/)

### LEAK-13 · Stay under Android 17's memory limits `[Google]` `[Verify]`
Android 17 applies app memory limits tied to the device's total RAM. A killed app shows `REASON_OTHER` in `ApplicationExitInfo` with a description containing `MemoryLimiter:AnonSwap`. Android vitals also adds memory usage and bitmap memory usage as core vitals, with a possible store-visibility effect from February 2027. Cgat's exposure is the mapped blocklist (up to 36 MB at 5 million entries) plus the Compose UI. **Why:** the limit is new for all apps on Android 17, and no measurement of Cgat exists yet. **Source:** [Android 17 behavior changes, all apps](https://developer.android.com/about/versions/17/behavior-changes-all), [Android vitals](https://developer.android.com/topic/performance/vitals)

## Setup

Version catalog additions (`gradle/libs.versions.toml`):

```toml
[versions]
leakcanary = "2.14"            # fallback: 3.0-alpha-9, see LEAK-1

[libraries]
leakcanary-android = { module = "com.squareup.leakcanary:leakcanary-android", version.ref = "leakcanary" }
leakcanary-instrumentation = { module = "com.squareup.leakcanary:leakcanary-android-instrumentation", version.ref = "leakcanary" }
```

`androidApp/build.gradle.kts`:

```kotlin
dependencies {
    debugImplementation(libs.leakcanary.android)                  // LEAK-2: debug only
    androidTestImplementation(libs.leakcanary.instrumentation)    // LEAK-5
}
```

Device test rule (`androidApp/src/androidTest/...`):

```kotlin
@get:Rule
val rules: RuleChain = RuleChain
    .detectLeaksAfterTestSuccessWrapping("verdict") {             // verify: exact signature in 2.14
        around(ActivityScenarioRule(VerdictActivity::class.java))   // the one verdict activity
    }
```

Finish-on-restore check in `VerdictActivity.onCreate` (LEAK-7):

```kotlin
// verify: our construction. Rotation keeps the ViewModel; process death hands back savedInstanceState with a new one.
if (state != null && !viewModel.hasLink) { finish(); return }
```

StrictMode, debug source set only (`androidApp/src/debug/kotlin/id/sndirian/cgat/DebugSetup.kt`). A debug-only `Application` subclass in the same source set calls it, and `src/debug/AndroidManifest.xml` names that subclass, so the release `Application.onCreate` stays empty (PERF-3). Verify: the manifest override with `tools:replace="android:name"`.

```kotlin
internal fun installDebugChecks() {                 // verify: our composition from the reference pages (LEAK-9)
    StrictMode.setThreadPolicy(
        StrictMode.ThreadPolicy.Builder()
            .detectDiskReads().detectDiskWrites().detectNetwork()
            .penaltyDeath()       // kept only if a debug session survives a tap, a lookup and the home screen
            .build()
    )
    StrictMode.setVmPolicy(
        StrictMode.VmPolicy.Builder()   // no detectAll(): untagged sockets and non-SDK API usage stay off
            .detectActivityLeaks().detectLeakedClosableObjects().detectLeakedRegistrationObjects()
            .detectCleartextNetwork()
            .apply {
                if (Build.VERSION.SDK_INT >= 31) detectUnsafeIntentLaunch()   // verify: API level
                // verify: which API level adds detectImplicitUriPermissionGrant(); guard it the same way
            }
            .penaltyDeath()
            .build()
    )
}
```

LeakCanary's optional knobs, if the defaults get noisy: `LeakCanary.config = LeakCanary.config.copy(retainedVisibleThreshold = 3)` and `dumpHeap = false` to pause dumps during a session.

## How we check it

| Rule | Check | When |
|---|---|---|
| LEAK-1 | Seeded-leak smoke test: a debug-only test activity leaks itself; LeakCanary must report it on an API 37 device | Once per LeakCanary or Compose upgrade, manual |
| LEAK-2, LEAK-3 | Dependency denylist includes `com.squareup.leakcanary` on the release runtime classpath (QA-4 in doc 10) | Every CI build |
| LEAK-4 | `.gitignore` entries; none yet for sharing discipline (team rule) | Review |
| LEAK-5 | `DetectLeaksAfterTestSuccess` in `:androidApp` device tests for the router, `VerdictActivity`, the three entry activities and the main activity (QA-13 in doc 10 points here) | Every release, and nightly once CI has a device |
| LEAK-6 | PRIV-1's checks in doc 05 | Every release |
| LEAK-7 | Two device tests: rotating a warning keeps it and its address; `am kill` behind a warning, then returning to the task, closes it with no frame drawn | Every release |
| LEAK-8 | LEAK-5's rule plus the activity-leak detector from LEAK-9 | Every debug run |
| LEAK-9 | Debug builds crash on a main-thread disk or network violation and on a listed VM-policy violation; one scripted debug session (a tap, a lookup, the home screen) must finish without a StrictMode death | Every debug run; once in the prototype |
| LEAK-10 | None yet beyond review; the engine's file access is covered by the list-speed device benchmark in `:engine` (budget in doc 03) | Every release |
| LEAK-11 | Manual | When LEAK-5 fails |
| LEAK-12 | Perfetto native heap profile over a scripted 200-tap session; compare with the previous release | Releases that change `:engine` |
| LEAK-13 | Read `ApplicationExitInfo` on test devices after the scripted session; watch memory vitals in Play Console after launch | Every release, then monthly |

## Open questions

Decided by the owner on 2026-12-03: a warning closes when the process died behind it, and does not come back (LEAK-7).

Changes to the plan
- LEAK-4: debug builds see scripted links only, and heap dumps never leave the developer's machine. The plan has no rule for debug builds.
- FIRE-13 (doc 07): Crashlytics 21.1.0 uploads heap dumps on API 37 and up, and the plan says no memory dumps are collected. Doc 07 owns it.

Open decisions
- LeakCanary line: stable 2.14 from 2024 (recommended start) or 3.0-alpha-9 from June 2026. The alpha has the newer Compose inspector; the stable has no alpha label. The build with Kotlin 2.4 sits in the changelog's unreleased section, so neither line has it yet. Both are debug-only.
- Whether a warning screen should restore after process death. LEAK-7 says no, which means someone who switches apps for a long time does not find the warning again: the screen closes as soon as they return to it.
- Crashlytics heap dumps: decided in doc 07 (FIRE-13), which recommends pinning BoM 35.1.0 (Crashlytics 21.0.1) until a release with the fix in pull request #8862 ships.

Verify in the first prototype build
- LeakCanary 2.14 starts and reports a seeded leak on an API 37 device with Kotlin 2.4.21 and Compose Multiplatform 1.12.2. No source confirms Android 16/17 support.
- LEAK-7's check: after `am kill`, `VerdictActivity` gets a non-null `savedInstanceState` and a new ViewModel, and finishing in `onCreate` shows no frame.
- LEAK-9: a debug session survives a tap, a lookup and the home screen with `penaltyDeath()` on both policies. If not, pick the softer penalty: `penaltyListener` (API 28; the notes could not confirm it on `VmPolicy.Builder`) or `penaltyLog`, which writes to Logcat.
- The API levels of `detectUnsafeIntentLaunch()` and `detectImplicitUriPermissionGrant()`.
- LeakCanary's init cost in a debug build. No published number exists; it matters only if debug cold start becomes too slow to work with.
- Native memory of the engine with a 1-million and a 5-million entry list on a low-RAM phone, and whether the Android 17 memory limiter ever fires (LEAK-13).
- Heap dumps on disk: the Crashlytics SDK source (pull request #8661) reads them from `profiling/` in the app's files directory, so LEAK-4 covers them and the disk test in doc 05 must look there, whatever FIRE-13 decides.

## Sources

- LeakCanary: [getting started](https://square.github.io/leakcanary/getting_started/), [UI tests](https://square.github.io/leakcanary/ui-tests/), [recipes](https://square.github.io/leakcanary/recipes/), [changelog](https://square.github.io/leakcanary/changelog/), [Maven metadata](https://repo1.maven.org/maven2/com/squareup/leakcanary/leakcanary-android/maven-metadata.xml)
- Android Studio: [Memory Profiler](https://developer.android.com/studio/profile/memory-profiler), [Studio releases](https://developer.android.com/studio/releases), [Quail 2 release notes](https://developer.android.com/studio/releases/past-releases/as-quail-2-release-notes)
- StrictMode: [StrictMode](https://developer.android.com/reference/android/os/StrictMode), [ThreadPolicy.Builder](https://developer.android.com/reference/android/os/StrictMode.ThreadPolicy.Builder), [VmPolicy.Builder](https://developer.android.com/reference/android/os/StrictMode.VmPolicy.Builder)
- Platform: [Android 17 behavior changes, all apps](https://developer.android.com/about/versions/17/behavior-changes-all), [Android vitals](https://developer.android.com/topic/performance/vitals), [Android KMP plugin](https://developer.android.com/kotlin/multiplatform/plugin), [Macrobenchmark](https://developer.android.com/macrobenchmark)
- Quotes and the full evidence trail: `research_notes/Cgat Android foundation 2026/memory_leaks_tooling.md`. Several LeakCanary quotes there were paraphrased by the fetch tool; check the page before quoting them elsewhere.
