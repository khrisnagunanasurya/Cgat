# 07 · Firebase crash and performance reports
> Status: draft for review · Researched 2026-11-29 · Applies to: `:androidApp` only

Cgat ships Firebase Crashlytics and Performance Monitoring from its own Firebase project, and neither runs until the person says yes. Firebase's startup provider is removed from the manifest, so before consent no Firebase code should run (FIRE-4, still to be confirmed on a device). After consent, Firebase starts on a background thread once the link has been handed off, so it never sits in front of a check. The Performance Gradle plugin is left out, so automatic network monitoring is never switched on.

Tags: `[Firebase]` `[Google]` `[Plan]` sourced or required by the build plan · `[Our call]` our decision or inference · `[Verify]` not trusted until a device test or prototype build confirms it.

## Rules

### FIRE-1 · Use Cgat's own Firebase project, created with Google Analytics off `[Plan]`
The project holds Crashlytics and Performance Monitoring and nothing else. It shares no config, key or project with the developer's other apps. **Why:** the plan says the free app must never become a path into another product, and Crashlytics breadcrumb logs "are powered by Google Analytics", so with Analytics off there are none. **Source:** [Customize crash reports](https://firebase.google.com/docs/crashlytics/android/customize-crash-reports)

### FIRE-2 · Firebase lives in `:androidApp` and nowhere else `[Firebase]` `[Our call]`
Only `firebase-crashlytics` and `firebase-perf` are declared, through the Firebase BoM. The latest is 35.2.0 (Crashlytics 21.1.0, Performance 23.0.1); FIRE-13 recommends holding at 35.1.0 for now. `:shared` and `:engine` never import a Firebase class; they report errors as codes through an interface that `:androidApp` implements. No F-Droid or Firebase-free flavor ships in v1; doc 01 holds that decision. **Why:** a report in issue #7652 quotes the Crashlytics Gradle plugin's error, "Crashlytics requires the `com.android.application` plugin to be applied", and no first-party Firebase Kotlin Multiplatform SDK was found (a negative from search only). **Source:** [firebase-android-sdk #7652](https://github.com/firebase/firebase-android-sdk/issues/7652), [BoM metadata](https://dl.google.com/dl/android/maven2/com/google/firebase/firebase-bom/maven-metadata.xml)

### FIRE-3 · Apply google-services 4.6.0 and the Crashlytics plugin 3.0.8; never the Performance plugin `[Firebase]` `[Our call]`
Without its plugin the Performance SDK still collects app lifecycle and screen rendering data and supports custom traces. The plugin only adds HTTP/S monitoring and `@AddTrace`. The plan keeps Firebase's automatic app-start and screen-rendering traces; they stay for as long as Performance Monitoring stays at all (Open questions), and FIRE-7 says what a late start does to the app-start trace. QA-3's scan fails the build if the plugin's ID appears in a build file. **Why:** "To enable Firebase to monitor network requests, you must also add the Performance Monitoring Gradle plugin". Without it, Performance has no automatic way to record the addresses Cgat requests, short links included; the notes did not check this at bytecode level, so the proxy test stays the proof. This differs from the plan, which applies the plugin with `instrumentationEnabled false`: the notes could not confirm that property's name, and leaving the plugin out reaches the same end. It also avoids the plugin we judge most likely to break on AGP 9 (2.0.2 dates from October 2025 and uses bytecode instrumentation). **Source:** [Performance Monitoring: get started on Android](https://firebase.google.com/docs/perf-mon/get-started-android)

### FIRE-4 · Remove `FirebaseInitProvider` from the merged manifest `[Firebase]` `[Verify]`
With the provider gone, no Firebase component should load, no installation ID should be created and no request should be made until Cgat calls `FirebaseApp.initializeApp()`. That is our reading of the provider's source, not a documented guarantee. **Why:** the provider's only job is that same call, and a Firebase blog post documents removing it with `tools:node="remove"`. The post is from 2017 and no current page restates it, so a device test must confirm it. The manifest gate (QA-5) fails the build if the provider comes back. **Source:** [FirebaseInitProvider source](https://raw.githubusercontent.com/firebase/firebase-android-sdk/main/firebase-common/src/main/java/com/google/firebase/provider/FirebaseInitProvider.java), [Take control of your Firebase init on Android](https://firebase.blog/posts/2017/03/take-control-of-your-firebase-init-on)

### FIRE-5 · Keep every collection flag false in the manifest as a second lock `[Firebase]`
Set `firebase_crashlytics_collection_enabled`, `firebase_performance_collection_enabled` and `firebase_data_collection_default_enabled` to `false`. QA-5 checks all three. **Why:** if a future change puts the provider back, collection still stays off. Each product falls back to the Firebase-wide switch when its own flag is unset. **Source:** [Customize crash reports](https://firebase.google.com/docs/crashlytics/android/customize-crash-reports), [FirebasePerformance reference](https://firebase.google.com/docs/reference/android/com/google/firebase/perf/FirebasePerformance), [DataCollectionConfigStorage source](https://raw.githubusercontent.com/firebase/firebase-android-sdk/main/firebase-common/src/main/java/com/google/firebase/internal/DataCollectionConfigStorage.java)

### FIRE-6 · One stored switch decides whether Firebase may start `[Plan]` `[Our call]`
The setting "Kirim laporan error dan performa" is off by default. Firebase initialises only when it is on, and then Cgat calls `setCrashlyticsCollectionEnabled(true)` and `setPerformanceCollectionEnabled(true)`. Both overrides persist across launches. **Why:** the plan's opt-in rule. **Source:** [FirebaseCrashlytics reference](https://firebase.google.com/docs/reference/android/com/google/firebase/crashlytics/FirebaseCrashlytics), [FirebasePerformance reference](https://firebase.google.com/docs/reference/android/com/google/firebase/perf/FirebasePerformance)

### FIRE-7 · Start Firebase after the hand-off, never before the check `[Our call]` `[Verify]`
For someone who opted in, Firebase initialises on a background thread after hand-off. Once `startActivity` has returned, the router calls `AfterHandOff.run(appContext)` in `:androidApp`, the only class on the router path that may reference `Reports` (ARCH-1 owns that rule). It posts `Reports.start` to a background executor, with the report switch taken from the router's settings snapshot (PERF-8). The app's own screens call `Reports.start` when they open. The router has finished by then, and Android may freeze a cached process within seconds (the cross-doc reviewer's judgement, unmeasured), so the prototype measures on API 30 and up whether the start completes; if it does not, it moves to the next time a screen opens (ARCH-1). A late start costs Crashlytics any crash that happens during the check in a cold process. Android vitals still records it for people who share diagnostics with Google. A late start also makes Performance's automatic app-start trace wrong or absent (inference), so check timings are measured with a monotonic clock and written as values on a fixed-name custom trace afterwards. **Why:** the check is the product, and no Firebase source gives a startup cost. The alternative is listed under Open questions.

### FIRE-8 · Opting out stops collection, deletes unsent reports and stops future starts `[Plan]` `[Firebase]` `[Verify]`
Switching off calls `setCrashlyticsCollectionEnabled(false)`, `setPerformanceCollectionEnabled(false)` and `deleteUnsentReports()`, then clears the stored switch. Because `false` "does not apply until the next run of the app", Cgat's own gate stops recording at once. On the next process start Firebase is not initialised at all. Two points wait for the device test: the Swift reference says `deleteUnsentReports` "only applies if automatic data collection is disabled" and the Android wording was not retrieved, so the call may do nothing while collection is still on in that session; and a crash after opt-out in the same session can still be written to disk. **Source:** [FirebaseCrashlytics reference](https://firebase.google.com/docs/reference/android/com/google/firebase/crashlytics/FirebaseCrashlytics)

### FIRE-9 · Only one file talks to Firebase, and it accepts codes only `[Plan]` `[Our call]`
A single `Reports` object in `:androidApp` is the only place that imports `com.google.firebase`. The rest of `:androidApp` (`AfterHandOff`, the settings screen, the engine adapter) calls it through an interface declared in `:androidApp`, so a `foss` flavor could swap in a no-op later (doc 01). Its functions take enums and numbers: engine step, error code, list version, duration. It never calls `setUserId`, never logs free text and never passes an exception whose message could hold a link. Trace names are fixed strings. **Why:** custom keys, logs and user IDs are the "optional" data a developer attaches, so our own calls are the main way a link could reach Firebase. The others are the message of an uncaught exception (a library error can name a host, so network and parsing code catches everything and maps it to a code, as PRIV-1 requires) and the heap dumps in FIRE-13. One file makes our calls reviewable and lets QA-3's source scan forbid the import elsewhere. **Source:** [Firebase and Google Play's data disclosure](https://firebase.google.com/docs/android/play-data-disclosure)

### FIRE-10 · Keep the NDK add-on out `[Plan]`
`firebase-crashlytics-ndk` is on the dependency denylist (QA-4). Rust panics are caught at the FFI boundary and become error codes (doc 08). **Why:** a native memory dump could hold the link being checked.

### FIRE-11 · Know what the two SDKs pull in `[Firebase]` `[Verify]`
The lists below were read for the latest versions; under FIRE-13's pin (BoM 35.1.0) the Gradle dependency report is the only source. Crashlytics 21.1.0 brings firebase-sessions 4.0.2, firebase-installations 20.0.0, firebase-measurement-connector 20.0.1 and datatransport. Performance 23.0.1 brings firebase-config 24.0.0 (Remote Config), firebase-sessions, firebase-installations, datatransport, protobuf-javalite, dagger, appcompat 1.7.1 and OkHttp 4.12.0. Neither declares a Google Analytics artifact. These lists were read from the POM files and some entries may be exclusions, so confirm them with the Gradle dependency report. The BoM can also raise a version: the release notes' table for BoM 35.2.0 maps firebase-config to 24.0.1. Cgat uses OkHttp 5.x, so Gradle should resolve the single OkHttp to 5.x and Performance would run against it; neither is verified (Open questions). **Why:** the plan allows "the libraries they pull in", but Remote Config arriving through Performance should be a known fact, not a surprise. **Source:** [Crashlytics 21.1.0 POM](https://dl.google.com/dl/android/maven2/com/google/firebase/firebase-crashlytics/21.1.0/firebase-crashlytics-21.1.0.pom), [Performance 23.0.1 POM](https://dl.google.com/dl/android/maven2/com/google/firebase/firebase-perf/23.0.1/firebase-perf-23.0.1.pom)

### FIRE-12 · Expect two permissions from Firebase and no more `[Firebase]`
Read from the AARs of Crashlytics 21.1.0 and Performance 23.0.1: Crashlytics adds `INTERNET` and `ACCESS_NETWORK_STATE`, Performance adds `INTERNET`, and the transitive AARs that were read (installations, config, sessions, common and the two transports) add nothing else. The merged manifest of the real app was not checked. Firebase adds no `WAKE_LOCK`, `RECEIVE_BOOT_COMPLETED`, `FOREGROUND_SERVICE` or `AD_ID`. The app's manifest is still expected to carry the first three, because WorkManager declares them (PRIV-16). The datatransport runtime does declare a job service and an alarm receiver. **Why:** these feed the permission list of the manifest gate (QA-5), which owns the check. **Source:** [Crashlytics AAR](https://dl.google.com/dl/android/maven2/com/google/firebase/firebase-crashlytics/21.1.0/firebase-crashlytics-21.1.0.aar), [Performance AAR](https://dl.google.com/dl/android/maven2/com/google/firebase/firebase-perf/23.0.1/firebase-perf-23.0.1.aar), [transport-runtime AAR](https://dl.google.com/dl/android/maven2/com/google/android/datatransport/transport-runtime/5.0.0/transport-runtime-5.0.0.aar)

### FIRE-13 · Hold Crashlytics below 21.1.0 until heap dump uploads obey the switch `[Firebase]` `[Our call]` `[Verify]`
Crashlytics 21.1.0's release note reads: "Enabled heap dump uploads for OOM and Memory Limiter issues on API levels 37+." A heap dump can hold a link. Our recommendation: pin BoM 35.1.0, which maps to Crashlytics 21.0.1 and predates the upload, until a release that contains the fix in pull request #8862 ships, then re-verify on a device and move up. The other options are to ship without Crashlytics or to find a switch that controls the upload. The owner decides.

Review checks on 2026-11-29 and 2026-11-30 re-read the release notes and the Crashlytics changelog and pull requests in `firebase/firebase-android-sdk` (none of this is in the research notes). The sentence stands, under the 2026-11-11 update with BoM 35.2.0 (GitHub #8661). The changelog words it "Enable heap dump uploads for OOM and Memory Limiter issues on API levels 37+" under 21.1.0, and the same release adds "Prevented heap dump uploads on metered networks." Neither page documents a manifest key, an API or a console switch. In the SDK's `main` branch, collection depends on a setting fetched from Firebase's server, `profiling.heap_dump_collection_enabled`, which defaults to `false` in the SDK, and the uploader reads dumps from `profiling/` in the app's files directory. Pull request #8862, merged 2026-11-25 and listed under "Unreleased", says that before it, "if data collection were disabled, the settings would never fetch and heap dumps would never be uploaded", but once a person "had ever enabled data collection and fetched settings, then disabling data collection would not have prevented uploading heap dumps". So in 21.1.0 a person who never opted in gets no upload, and for a person who opted in once, switching Crashlytics' collection off does not stop one. Cgat's opt-out then rests on never initialising Firebase again (FIRE-8). Version 21.0.1, which BoM 35.1.0 maps to, predates the upload, but 20.1.0 already "Added OOM and Anomaly trigger collection for the ProfilingManager API" and 21.0.0 marks reports with "whether a heap dump was generated", so whether an older SDK still leaves a dump on disk needs a device test.

**Why:** it conflicts directly with the plan's "never contain a link" rule, and the notes found no documentation beyond that one line. **Source:** [Firebase Android release notes](https://firebase.google.com/support/release-notes/android)

### FIRE-14 · Upload R8 mapping files for release builds only `[Firebase]`
Set `mappingFileUploadEnabled` per build type: on for release, off for debug. **Source:** [Get deobfuscated crash reports](https://firebase.google.com/docs/crashlytics/android/get-deobfuscated-reports)

### FIRE-15 · Debug builds never report `[Our call]`
`Reports.start` returns early in a debuggable build, and the debug manifest sets `firebase_performance_collection_deactivated` to `true`, which a runtime call cannot override. **Why:** no official debug-suppression page was found; these keys are confirmed in the SDK source. **Source:** [ConfigurationConstants source](https://raw.githubusercontent.com/firebase/firebase-android-sdk/main/firebase-perf/src/main/java/com/google/firebase/perf/config/ConfigurationConstants.java)

### FIRE-16 · Keep the app single-process `[Firebase]`
"Performance Monitoring only supports the main process in multi-process Android apps." The router, `VerdictActivity` and the main UI share one process, and QA-5 fails the build on an `android:process` attribute. **Source:** [Performance Monitoring: get started on Android](https://firebase.google.com/docs/perf-mon/get-started-android)

### FIRE-17 · Tell people what Firebase keeps `[Firebase]` `[Plan]`
Crashlytics keeps stack traces and identifiers (a Crashlytics installation UUID and the Firebase installation ID) for 90 days. Performance keeps IP-associated events for 30 days and installation-associated data for 60 days, and uses the IP address "to map performance events to the countries they originate from". The privacy policy and the first-launch screen say this in plain words, and Crash Insights data sharing is switched off in the Firebase console. **Source:** [Privacy and security in Firebase](https://firebase.google.com/support/privacy), [Firebase and Google Play's data disclosure](https://firebase.google.com/docs/android/play-data-disclosure), [Customize crash reports, Flutter page](https://firebase.google.com/docs/crashlytics/flutter/customize-crash-reports) for Crash Insights

## Setup

`gradle/libs.versions.toml`:

```toml
[versions]
firebase-bom = "35.1.0"   # FIRE-13 pin, pending the owner's decision; the latest is 35.2.0
google-services = "4.6.0"
firebase-crashlytics-gradle = "3.0.8"

[libraries]
firebase-bom = { module = "com.google.firebase:firebase-bom", version.ref = "firebase-bom" }
firebase-crashlytics = { module = "com.google.firebase:firebase-crashlytics" }
firebase-perf = { module = "com.google.firebase:firebase-perf" }

[plugins]
googleServices = { id = "com.google.gms.google-services", version.ref = "google-services" }
firebaseCrashlytics = { id = "com.google.firebase.crashlytics", version.ref = "firebase-crashlytics-gradle" }
# no Performance Gradle plugin entry (FIRE-3); QA-3's scan fails the build if its ID appears, even in a comment
```

`androidApp/build.gradle.kts` (the root file gets both plugins with `apply false`):

```kotlin
plugins {
    alias(libs.plugins.googleServices)        // verify: the plugin id, and a build on AGP 9.1.1 / Gradle 9.5.1 with configuration cache
    alias(libs.plugins.firebaseCrashlytics)
}

dependencies {
    implementation(platform(libs.firebase.bom))
    implementation(libs.firebase.crashlytics)
    implementation(libs.firebase.perf)
}

android {
    buildTypes {
        // verify: DSL came through a summarising fetch tool and is untested on AGP 9
        release { configure<CrashlyticsExtension> { mappingFileUploadEnabled = true } }
        debug { configure<CrashlyticsExtension> { mappingFileUploadEnabled = false } }
    }
}
```

`androidApp/src/main/AndroidManifest.xml`:

```xml
<application>
    <!-- FIRE-4. verify: the authority string against the merged manifest -->
    <provider
        android:name="com.google.firebase.provider.FirebaseInitProvider"
        android:authorities="${applicationId}.firebaseinitprovider"
        tools:node="remove" />

    <!-- FIRE-5 -->
    <meta-data android:name="firebase_crashlytics_collection_enabled" android:value="false" />
    <meta-data android:name="firebase_performance_collection_enabled" android:value="false" />
    <meta-data android:name="firebase_data_collection_default_enabled" android:value="false" />
</application>
```

`androidApp/src/debug/AndroidManifest.xml` adds `firebase_performance_collection_deactivated` = `true` (FIRE-15).

The one Firebase file (`androidApp/src/main/kotlin/id/sndirian/cgat/reports/Reports.kt`), in outline:

```kotlin
// Implements the reports interface in :androidApp (FIRE-9); the override markers are left out of this outline.
internal object Reports {
    @Volatile private var started = false

    /** FIRE-7: called by AfterHandOff after hand-off, or by a screen when it opens; always on a background thread. */
    fun start(app: Context, consented: Boolean) {
        val debuggable = app.applicationInfo.flags and ApplicationInfo.FLAG_DEBUGGABLE != 0
        if (!consented || debuggable || started) return
        started = true
        FirebaseApp.initializeApp(app) ?: return               // verify: safe off the main thread
        FirebaseCrashlytics.getInstance().setCrashlyticsCollectionEnabled(true)
        FirebasePerformance.getInstance().isPerformanceCollectionEnabled = true
    }

    /** FIRE-8: runs from the settings screen, where Firebase is already started. */
    fun optOut() {
        if (!started) return                                   // verify: unsent reports must also go when start() has not run in this process
        FirebaseCrashlytics.getInstance().run {
            setCrashlyticsCollectionEnabled(false)
            deleteUnsentReports()
        }
        FirebasePerformance.getInstance().isPerformanceCollectionEnabled = false
        started = false
    }

    /** FIRE-9: codes only. */
    fun engineError(step: EngineStep, code: Int, listVersion: Int) { /* setCustomKey + recordException; verify: recordException's name */ }
    fun checkTiming(kind: CheckKind, millis: Long) { /* fixed-name trace, putMetric */ }   // verify: putMetric
}
```

## How we check it

| Rule | Check | When |
|---|---|---|
| FIRE-1, FIRE-2 | Dependency denylist: only `firebase-crashlytics`, `firebase-perf` and a reviewed list of what they pull in may appear (QA-4) | Every CI build |
| FIRE-3 | `checkBannedCalls` fails on the Performance plugin's ID in any build file or the version catalog (QA-3) | See QA-3 |
| FIRE-4, FIRE-5, FIRE-12, FIRE-16 | Manifest gate: no `FirebaseInitProvider`, all three flags false, permissions on the list, no `android:process` | See QA-5 |
| FIRE-4, FIRE-6 | Network test: fresh install, no consent, scripted session through the proxy; no request to any Firebase or Google host, and no `PersistedInstallation*` or Crashlytics files in the app's data folder | Every release |
| FIRE-7 | Macrobenchmark of the router with and without Firebase start (doc 03); device test: crash after late init arrives in the console; prototype run on API 30 and up showing whether `AfterHandOff` finishes `Reports.start` before the process is frozen (ARCH-1) | Before first release, then per Firebase upgrade |
| FIRE-8 | Device test: opt in, force a non-fatal, opt out, restart under the proxy; nothing is sent and the Crashlytics folder is empty | Every release |
| FIRE-9 | Source gate forbids `com.google.firebase` imports outside `Reports.kt`; the plan's forced-crash test reads the report for a link | Every CI build; every release |
| FIRE-10 | Dependency denylist | Every CI build |
| FIRE-11 | `./gradlew :androidApp:dependencies --configuration releaseRuntimeClasspath` diffed against the reviewed list, with QA-16's vetting | Every Firebase upgrade |
| FIRE-13 | Review: the catalog's BoM stays at 35.1.0. None automated yet. Proposed device test: force an out-of-memory kill on an API 37 device, then read `profiling/` in the data folder and the proxy log | Before first release, and before any move past 35.1.0 |
| FIRE-14 | CI release job fails if the mapping upload task fails | Every release |
| FIRE-15 | Debug build under the proxy with consent switched on: no Firebase request | Every release |
| FIRE-17 | Privacy policy and Data safety form review against this doc | Every release |

## Open questions

Changes to the plan
- FIRE-3: the Performance Gradle plugin is left out. The plan applies it with `instrumentationEnabled false`.
- FIRE-4, FIRE-5: `FirebaseInitProvider` is removed and a third flag, `firebase_data_collection_default_enabled`, is set to false. The plan names two flags and no provider removal.
- FIRE-7: Firebase starts after hand-off. Crashlytics misses a crash during a check in a cold process, and the automatic app-start trace the plan keeps may be wrong or absent; a fixed-name custom trace carries the check timings.
- FIRE-11: Performance Monitoring brings Remote Config onto the classpath. The plan lists Remote Config under "never included" and also allows what the two SDKs pull in.
- FIRE-13: the Firebase BoM is held at 35.1.0. On Crashlytics 21.1.0 the plan's "no native memory dumps are collected" does not hold on API 37 and up.
- FIRE-15: debug builds never report. The plan has no such rule.
- FIRE-17: Crash Insights data sharing is switched off in the Firebase console. The plan does not mention it.

Open decisions
- When Firebase starts for people who opted in. Recommended: after hand-off (FIRE-7), which costs Crashlytics the crashes that happen during a check in a cold process. Alternative: initialise in `Application.onCreate` for opted-in people, which gives up PERF-3's empty `Application`. The benchmark that settles it: router cold start on the low-end reference phone with and without `FirebaseApp.initializeApp` in `onCreate`. If the difference is a few milliseconds, the alternative catches more crashes.
- Crashlytics heap dump uploads on API 37 and later (FIRE-13). Recommended: pin BoM 35.1.0 (Crashlytics 21.0.1) until a release with pull request #8862 ships, then re-verify. Alternatives: drop Crashlytics, or find an off switch. No app-side switch is documented, and in 21.1.0 Crashlytics' collection switch does not stop the upload for someone who has opted in once. The fix is merged but unreleased.
- Keep Performance Monitoring at all? It brings Remote Config, dagger, protobuf, appcompat and OkHttp 4.12.0 onto the classpath, and the plan lists Remote Config under "never included" while allowing what the two SDKs pull in. Its use of IP addresses for country mapping may also need an "approximate location" entry in the Data safety form (doc 11). Dropping it drops the automatic app-start and screen traces too. Measure its APK size with APK Analyzer before deciding. Android vitals already gives startup and rendering numbers with no SDK.
- Whether an F-Droid or Firebase-free build ships is doc 01's question (its call: not in v1).
- `google-services.json`: commit it or keep it out? The repo's `.gitignore` excludes it. Firebase says "API keys for Firebase services are OK to include in code or checked-in config files" and still calls API restrictions "critical". Keeping it out means CI needs it as a secret and local builds need a way to compile without it.
- `firebase_sessions_enabled`: set it to `false` and send no session events at all, or leave it unset? It is a manifest-only switch, and its effect on Crashlytics' crash-free statistics is not documented in what was read.

Verify in the first prototype build
- A release build with google-services 4.6.0 and the Crashlytics plugin 3.0.8 on AGP 9.1.1, Gradle 9.5.1 and the configuration cache. The docs give only minimums (Gradle 8.0, AGP 8.1.0); nothing states AGP 9 support.
- Crashlytics records a crash that happens after a late `initializeApp`, and needs that call on every later process start. Test: remove the provider, initialise from a button, force a crash, relaunch with consent stored, confirm the report arrives. Also crash before init and expect nothing.
- `FirebaseApp.initializeApp` is safe to call off the main thread, and `AfterHandOff` finishes it before Android freezes the cached process (API 30 and up; ARCH-1 owns the measurement).
- Under BoM 35.1.0: which Performance version resolves, the dependency and permission lists (FIRE-11, FIRE-12), and whether Crashlytics 21.0.1 leaves a heap dump under `profiling/`.
- With the provider removed and no consent, a proxy capture shows no request to `firebaseinstallations.googleapis.com`, `firebaseremoteconfig.googleapis.com` or `firebase-settings.crashlytics.com`. The exact host list Firebase uses after consent comes from the same capture and goes onto the "Layanan yang dipakai Cgat" page.
- What stays on disk after opt-out (installation ID files, buffered Performance events), and whether the installation ID should be deleted too. Start from the [Manage installation IDs](https://firebase.google.com/support/privacy/manage-iids) page.
- The resolved Performance version works when OkHttp resolves to 5.x (doc 01 points here).
- Mapping upload under AGP 9's `strictFullModeForKeepRules`; issue #7367 appeared in search but was not read.
- What the automatic screen traces are named. The cross-doc reviewer's reading is that they carry activity class names only, which are fixed; confirm it in the Firebase console. No documented key switches off these traces alone.
- The Data safety answers for Performance's IP-to-country mapping. Google's disclosure page lists the data but gives no form mapping (doc 11).

## Sources

- Crashlytics: [get started](https://firebase.google.com/docs/crashlytics/android/get-started), [customize crash reports](https://firebase.google.com/docs/crashlytics/android/customize-crash-reports), [deobfuscated reports](https://firebase.google.com/docs/crashlytics/android/get-deobfuscated-reports), [API reference](https://firebase.google.com/docs/reference/android/com/google/firebase/crashlytics/FirebaseCrashlytics)
- Performance Monitoring: [get started on Android](https://firebase.google.com/docs/perf-mon/get-started-android), [API reference](https://firebase.google.com/docs/reference/android/com/google/firebase/perf/FirebasePerformance), [initializer source](https://raw.githubusercontent.com/firebase/firebase-android-sdk/main/firebase-perf/src/main/java/com/google/firebase/perf/FirebasePerformanceInitializer.java)
- Init and data collection: [FirebaseInitProvider source](https://raw.githubusercontent.com/firebase/firebase-android-sdk/main/firebase-common/src/main/java/com/google/firebase/provider/FirebaseInitProvider.java), [2017 init blog post](https://firebase.blog/posts/2017/03/take-control-of-your-firebase-init-on), [FirebaseSessions source](https://raw.githubusercontent.com/firebase/firebase-android-sdk/main/firebase-sessions/src/main/kotlin/com/google/firebase/sessions/FirebaseSessions.kt), [Manage installation IDs](https://firebase.google.com/support/privacy/manage-iids)
- Privacy: [Privacy and security in Firebase](https://firebase.google.com/support/privacy), [Play data disclosure](https://firebase.google.com/docs/android/play-data-disclosure), [Using API keys with Firebase](https://firebase.google.com/docs/projects/api-keys)
- Versions and release notes: [Firebase Android release notes](https://firebase.google.com/support/release-notes/android), [firebase-android-sdk #7652](https://github.com/firebase/firebase-android-sdk/issues/7652)
- Quotes and the full evidence trail: `research_notes/Cgat Android foundation 2026/firebase_crash_perf.md` and `firebase_gaps.md`. Source-code facts were read from the SDK's `main` branch, not the pinned release tags, and several doc quotes came through a summarising fetch tool.
