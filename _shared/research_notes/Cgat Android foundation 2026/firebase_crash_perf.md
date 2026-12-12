# Firebase Crashlytics and Performance Monitoring on Android: strictly opt-in, privacy-preserving, startup-cheap (state as of 2026-11-29)

Coverage note: about 15 tool calls were used. Items marked UNCONFIRMED come from my background knowledge (pre-mid-2026) and were not verified against a 2026 source. The Firebase developer-knowledge corpus only returned the Apple version of the Performance "disable-sdk" page, so the Android Gradle disable snippets are unconfirmed.

## Versions: BoM, SDKs, Gradle plugins, and AGP 9 / Gradle 9 compatibility

### Takeaway
Latest stable (Maven metadata, 2026-11): BoM 35.2.0, firebase-crashlytics 21.1.0, firebase-perf 23.0.1, firebase-crashlytics-gradle 3.0.8, perf-plugin 2.0.2, google-services 4.6.0. Firebase's own Perf doc still says "update your Android Gradle plugin dependency to at least v3.4.0" and shows no AGP 9 statement, so AGP 9 / Gradle 9 compatibility of the three plugins is NOT confirmed by any official source I found. Test it in the project.

### Cited Findings
- BoM versions on Google Maven: ... 35.0.0, 35.0.1, 35.0.2, 35.1.0, 35.2.0; latest/release 35.2.0, lastUpdated 20261111160345 — [firebase-bom maven-metadata](https://dl.google.com/dl/android/maven2/com/google/firebase/firebase-bom/maven-metadata.xml)
- firebase-crashlytics 21.1.0 (updated 2026-11-11); firebase-perf 23.0.1 (2026-10-14); firebase-crashlytics-gradle 3.0.8 (2026-08-19); perf-plugin 2.0.2 (2025-10-30, over a year old); google-services 4.6.0 (2026-11-11) — Google Maven metadata at `https://dl.google.com/dl/android/maven2/com/google/firebase/<artifact>/maven-metadata.xml` and `.../com/google/gms/google-services/maven-metadata.xml` (fetched by curl)
- Release notes table: Nov 11, 2026 BoM 35.2.0 / Crashlytics 21.1.0 / Perf 23.0.1 unchanged / google-services 4.6.0. Quote: "Enabled heap dump uploads for OOM and Memory Limiter issues on API levels 37+." (Crashlytics 21.1.0). Quote (google-services 4.6.0): "Removed support for processing reCAPTCHA site keys in Firebase config files." Perf 23.0.1: "Fixed an issue where `NoSuchFieldException` was thrown at runtime in apps compiled with R8 or ProGuard optimizations enabled." — [Firebase Android release notes](https://firebase.google.com/support/release-notes/android) (read first 100k of ~1M chars only; the notes for the 5 latest releases do not mention AGP 9, Gradle 9, KMP or init changes)
- Perf getting-started doc (current, shows BoM 35.2.0, perf 23.0.1, plugin 2.0.2, google-services 4.6.0) still pairs the plugin with: "update your Android Gradle plugin dependency to at least v3.4.0" and says the plugin "uses the Transform API and the ASM bytecode instrumentation framework" — [Perf get started Android](https://firebase.google.com/docs/perf-mon/get-started-android). The page links the legacy `com.android.build.api.transform.Transform` API, which AGP 9 removed (inference; see below).
- perf-plugin 2.0.2 POM depends on asm 9.0 and asm-commons 9.0 — [perf-plugin POM](https://dl.google.com/dl/android/maven2/com/google/firebase/perf-plugin/2.0.2/perf-plugin-2.0.2.pom)
- firebase-crashlytics-gradle 3.0.8 depends on firebase-crashlytics-buildtools 3.0.8 and kotlin-stdlib 2.1.21 — [POM](https://dl.google.com/dl/android/maven2/com/google/firebase/firebase-crashlytics-gradle/3.0.8/firebase-crashlytics-gradle-3.0.8.pom)
- GitHub issue "Crashlytics Gradle Plugin crash with AGP 9" (plugin 3.0.6, Jan 2026): error "Could not generate a decorated class for type CrashlyticsPlugin" / missing `ApplicationAndroidComponentsExtension`; closed not planned, reporter: "it was a classpath issue on my side." A follow-up reports "Crashlytics requires the `com.android.application` plugin to be applied." when applied in a KMP `composeApp`, unanswered — [firebase-android-sdk #7652](https://github.com/firebase/firebase-android-sdk/issues/7652). No maintainer statement on AGP 9, built-in Kotlin or `com.android.kotlin.multiplatform.library`.
- Community blog (Flutter-focused, member-only, treat as low confidence) claims Perf injects a Gradle transform, the transform API changed in AGP 9, and google-services 4.4.2+ works with AGP 9 — [DevGenius post](https://blog.devgenius.io/flutters-docs-say-don-t-upgrade-to-agp-9-here-s-what-actually-breaks-2ffdc5f99c4b) (found via search snippet only, not fetched)

### Inferences
- Because the project's `:androidApp` is a plain `com.android.application` module, the Crashlytics and google-services plugins belong only there; apply neither to `:shared` (`com.android.kotlin.multiplatform.library`). Issue #7652 shows the plugin requires `com.android.application`.
- Perf plugin 2.0.2 is the oldest of the three (Oct 2025, before AGP 9.0.1 in Jan 2026) and uses ASM visitor instrumentation, so it is the most likely to break on AGP 9.1. Since the project wants HTTP instrumentation off anyway, skip the plugin (next section).
- Gradle 9.5.1 / AGP 9.1.1 / Kotlin 2.4.21 are newer than anything the Firebase docs mention; a clean `./gradlew :androidApp:assembleRelease` with the plugins applied is the only real test.

### Gaps
- No official statement that google-services 4.6.0, crashlytics-gradle 3.0.8 or perf-plugin 2.0.2 support AGP 9.x/Gradle 9.x. No official statement on AGP 9 "built-in Kotlin" interaction.
- Mapping-file upload task behaviour on AGP 9 was not verified (see Crashlytics specifics).

## Is the Performance Gradle plugin needed, and how is instrumentation disabled?

### Takeaway
No. The SDK alone collects screen rendering and app lifecycle (app start) traces and supports manual custom traces; the plugin only adds automatic HTTP/S network traces and `@AddTrace`. Leaving the plugin out removes the network instrumentation entirely, which meets the requirement and avoids the AGP 9 risk.

### Cited Findings
- Quote: "After you've added the Performance Monitoring SDK, Firebase automatically starts collecting data for your app's screen rendering and data related to your app's lifecycle (like app start time). To enable Firebase to monitor network requests, you must also add the Performance Monitoring Gradle plugin (next step)." — [Perf get started Android](https://firebase.google.com/docs/perf-mon/get-started-android)
- Quote: "After you've added the Performance Monitoring Gradle plugin, Firebase automatically starts collecting data for HTTP/S network requests. The plugin also enables you to instrument custom code traces using @AddTrace annotation." — same page
- API reference: `isPerformanceCollectionEnabled` "This does not reflect whether instrumentation is enabled/disabled in Gradle properties." and `setPerformanceCollectionEnabled`: "This is separate from enabling/disabling instrumentation in Gradle properties." — [FirebasePerformance reference](https://firebase.google.com/docs/reference/android/com/google/firebase/perf/FirebasePerformance) (confirms a Gradle-property instrumentation switch exists, but the property name is not given there)
- Perf SDK docs state: "Performance Monitoring only supports the main process in multi-process Android apps." — [Perf get started Android, Known issues](https://firebase.google.com/docs/perf-mon/get-started-android)
- The "Disable Performance Monitoring" page in the official corpus only contains Apple instructions; Android section not retrievable — [disable-sdk](https://firebase.google.com/docs/perf-mon/disable-sdk)

### Inferences
- If the plugin is skipped, manual HTTP metrics are also not needed; never call `newHttpMetric`. Do not add OkHttp-related Perf hooks.
- If the plugin is applied anyway (UNCONFIRMED from memory): `firebasePerformanceInstrumentationEnabled=false` in `gradle.properties`, or `FirebasePerformance { setInstrumentationEnabled(false) }` in the module build script (per-variant: `android.buildTypes.debug { FirebasePerformance { setInstrumentationEnabled(false) } }`). The reference page above confirms the property exists conceptually; verify exact names against the plugin jar (`unzip -l perf-plugin-2.0.2.jar`, REA analysis) before writing a rule.
- Perf SDK's `firebase-perf` POM pulls `okhttp 4.12.0` as runtime dependency (see transitive section); this is for its own transport, not instrumentation of the app's network.

### Gaps
- Android-specific disable doc (`disable-sdk?platform=android`, `#disable-during-build`) was not retrievable; property/DSL names unconfirmed.
- Whether the SDK without the plugin still hooks `URLConnection`/OkHttp: per the doc quote above, no (network monitoring needs the plugin). Not verified at bytecode level.

## Opt-in collection flags, persistence, and what happens while disabled

### Takeaway
Crashlytics: manifest `firebase_crashlytics_collection_enabled=false` plus runtime `setCrashlyticsCollectionEnabled(true)`, which persists across launches. While disabled, Crashlytics STILL writes crash reports to disk locally; they are only sent after enabling, or removed with `deleteUnsentReports()`. Perf: `firebase_performance_collection_enabled=false` plus `setPerformanceCollectionEnabled(true)` (persisted). Disabling takes effect at next app run.

### Cited Findings
- Quote: "In the application block of your AndroidManifest.xml file, add a meta-data tag to turn off automatic collection: `<meta-data android:name="firebase_crashlytics_collection_enabled" android:value="false" />`" — [Crashlytics customize crash reports (Android)](https://firebase.google.com/docs/crashlytics/android/customize-crash-reports)
- Quote: "The override value persists across all subsequent launches of your app so Crashlytics can automatically collect reports for that user." and "If the user later opts-out of data collection, you can pass false as the override value, which will apply the next time the user launches the app and will persist across all subsequent launches for that user." — same page
- Quote: "When data collection is disabled for a user, Crashlytics will store crash information locally on the device. If data collection is subsequently enabled, any crash information stored on the device will be sent to Crashlytics for processing." — same page
- Quote: "If you enable opt-in reporting by disabling automatic reporting, you will reduce the accuracy of your app's event count and crash-free metrics" — same page
- `setCrashlyticsCollectionEnabled(boolean)`: "When set to false, the new value does not apply until the next run of the app." Overrides manifest and Firebase-wide settings. `Boolean?` overload: null clears the override. "If automatic data collection is disabled for Crashlytics, crash reports are stored on the device. To check for reports, use the checkForUnsentReports method. Use sendUnsentReports to upload existing reports even when automatic data collection is disabled. Use deleteUnsentReports to delete any reports stored on the device without sending them to Crashlytics." — [FirebaseCrashlytics reference](https://firebase.google.com/docs/reference/android/com/google/firebase/crashlytics/FirebaseCrashlytics)
- `sendUnsentReports()`: "If automatic data collection is disabled, this method queues up all the reports on a device to send to Crashlytics. Otherwise, this method is a no-op." — same reference. (The Swift reference says the same of `deleteUnsentReports`: "This method only applies if automatic data collection is disabled." — [Swift ref](https://firebase.google.com/docs/reference/swift/firebasecrashlytics/api/reference/Classes/Crashlytics); Android equivalent wording not retrieved.)
- `setPerformanceCollectionEnabled`: "This setting is persisted and applied on future invocations of your application. By default, performance monitoring is enabled. If you need to change the default (for example, because you want to prompt the user before collecting performance stats), add: `<meta-data android:name=firebase_performance_collection_enabled android:value=false />` ... Changing the value during runtime will override the manifest value. If you want to permanently disable sending performance metrics, add `<meta-data android:name="firebase_performance_collection_deactivated" android:value="true" />` ... Changing the value during runtime will not override the manifest value." — [FirebasePerformance reference](https://firebase.google.com/docs/reference/android/com/google/firebase/perf/FirebasePerformance)
- `isPerformanceCollectionEnabled()`: "This respects the Firebase Performance specific values first, and if these aren't set, uses the Firebase wide data collection switch." — same reference
- Firebase-wide switch: Crashlytics (Swift doc) lists priority "setCrashlyticsCollectionEnabled ... Info.plist key ... Otherwise, use the default isDataCollectionDefaultEnabled in FirebaseApp"; the Android reference says the runtime call "overrides any automatic data collection settings configured in the AndroidManifest.xml as well as any Firebase-wide settings." The Android manifest key for the Firebase-wide switch is `firebase_data_collection_default_enabled` (UNCONFIRMED here, from memory).
- Firebase Instance IDs/Installations: Remote Config "isn't automatically initialized on app start. To delay ID generation in Remote Config, don't use the service until you're ready to generate an ID." Crash Reporting opt-in is listed as the way to disable ID generation — [Manage installation IDs](https://firebase.google.com/support/privacy/manage-iids)

### Inferences
- Pre-opt-in disk residue for Crashlytics: crash reports from a crash before consent stay on disk. Consent-first flow: on the consent screen, if the user declines, call `deleteUnsentReports()` (requires Crashlytics to be initialised in that process, so this is a reason not to remove FirebaseInitProvider entirely; see init section). Settings "off" switch: `setCrashlyticsCollectionEnabled(false)` + `deleteUnsentReports()`; note the false applies "next run", so the current session still reports until restart. To be safe also pass through a gate that avoids recording non-fatals/logs after opt-out.
- Perf `setPerformanceCollectionEnabled(false)` is a persisted state, but whether in-flight traces buffered on disk are purged on opt-out is not documented. Treat as a gap.
- Whether the Perf SDK or Crashlytics creates a Firebase Installation ID (FID) before opt-in: not documented in what I found. Firebase says Remote Config does not create IIDs until used; Perf pulls `firebase-config` and `firebase-installations` (POM), and Perf normally fetches Remote Config settings when enabled. When Perf collection is disabled, I expect no fetch, but this is UNCONFIRMED.
- Crashlytics 21.x depends on `firebase-sessions`, which has its own collection controls (see dependencies); the sessions SDK must also be shown to honour the crash-collection flag. UNCONFIRMED.

### Gaps
- No official doc states what network calls happen while Perf/Crashlytics are disabled. Best verification: run the debug build under a proxy or `adb shell dumpsys netstats` / REA network capture with flags off and check for firebaseinstallations.googleapis.com, firebaseremoteconfig.googleapis.com, firebaselogging, crashlyticsreports-pa.googleapis.com, app-measurement.com.
- `checkForUnsentReports` Android semantics (returns Task<Boolean>, only when auto collection disabled) taken from the reference excerpt; full signature not read.

## Firebase initialization cost and control (FirebaseInitProvider, lazy init)

### Takeaway
Firebase initializes through a ContentProvider at process start; I found no official Firebase doc supporting removal of the provider plus later manual `FirebaseApp.initializeApp()` as a Crashlytics-safe pattern, and no official measured startup figure. Treat manual/lazy init as unproven for Crashlytics crash capture.

### Cited Findings
- Reference: "FirebaseInitProvider ... Initializes Firebase APIs at app startup time." — [FirebaseInitProvider reference](https://firebase.google.com/docs/reference/android/com/google/firebase/provider/FirebaseInitProvider)
- AndroidX App Startup shows the general manifest-merger idiom: `<provider android:name="androidx.startup.InitializationProvider" ... tools:node="remove" />` to disable auto-init, and says lazy init "can help minimize startup costs" — [App Startup](https://developer.android.com/topic/libraries/app-startup). (Android doc, not Firebase; same `tools:node="remove"` mechanism applies to any provider by inference.)
- Perf docs: the SDK's app-start and screen traces are collected automatically once the SDK is present — [Perf get started Android](https://firebase.google.com/docs/perf-mon/get-started-android)

### Inferences
- Removing `com.google.firebase.provider.FirebaseInitProvider` (`tools:node="remove"`) means the default FirebaseApp is not created at startup. Crashlytics installs its uncaught-exception handler when its component initialises with the FirebaseApp, so crashes before manual init would not be caught or cached; after init (on opt-in) it would catch crashes from then on in that process. Perf's app-start trace relies on lifecycle observation from process start, so a late init produces wrong/absent app-start data. All of this is inference, UNCONFIRMED.
- Because Crashlytics persists the collection override, the next launch after consent would need `FirebaseApp.initializeApp(context)` called early (Application.onCreate) whenever the stored consent is true, and never otherwise. That makes the cost opt-in only: users who declined pay zero Firebase init cost, consented users pay the normal cost. This matches the project goal. Alternative that keeps standard behaviour: keep the provider, set both manifest flags false; init cost is paid by everyone (unmeasured).
- `deleteUnsentReports()` after a declined first launch needs an initialised Crashlytics; with the provider removed, either initialise Firebase once on decline just to delete (cheap, one time) or delete the crash directory yourself (private, undocumented path: do not rely on it).
- Multi-process: Perf "only supports the main process" (quoted above). The trampoline activity process model (same process vs `:process`) should be single-process. Crashlytics multi-process behaviour not found.

### Gaps
- No Firebase doc, blog or issue found stating a measured Firebase init cost (ms) or an official "lazy init" recommendation. No evidence found on `firebase_data_collection_default_enabled` in current docs (corpus search returned only FIAM and App Startup results).
- No source confirming Crashlytics works after manual `initializeApp` with the provider removed. A short device test is required.

## Transitive dependencies and permissions

### Takeaway
Crashlytics 21.1.0 depends on firebase-sessions 4.0.2, firebase-installations 20.0.0, firebase-measurement-connector 20.0.1 (the connector interface, not the Analytics SDK) and datatransport (transport-*) at runtime. Perf 23.0.1 depends on firebase-config 24.0.0 (Remote Config), firebase-installations 20.0.0, firebase-sessions 4.0.0, datatransport, protobuf-javalite, okhttp 4.12.0, dagger. No `play-services-measurement` (Analytics) artifact is declared by either.

### Cited Findings
- Crashlytics 21.1.0 POM compile deps: firebase-sessions 4.0.2, play-services-tasks 18.4.0, firebase-annotations 18.0.0, firebase-common 23.0.0, firebase-components 20.0.0, firebase-config-interop 17.0.0, firebase-encoders 18.0.0, firebase-encoders-json 19.0.0, firebase-installations 20.0.0, firebase-installations-interop 18.0.0, firebase-measurement-connector 20.0.1, kotlin-stdlib 2.1.21; runtime: transport-api/backend-cct/runtime 5.0.0, annotation 1.8.1 — [firebase-crashlytics 21.1.0 POM](https://dl.google.com/dl/android/maven2/com/google/firebase/firebase-crashlytics/21.1.0/firebase-crashlytics-21.1.0.pom)
- Perf 23.0.1 POM compile deps: firebase-annotations, firebase-installations-interop 18.0.0, firebase-common 23.0.0, firebase-components 20.0.0, firebase-config 24.0.0, firebase-installations 20.0.0, firebase-sessions 4.0.0; runtime: firebase-datatransport 21.0.0, annotation 1.8.1, lifecycle-process 2.6.2, play-services-tasks 18.4.0, protobuf-javalite 4.36.1, kotlin-stdlib 2.1.21, appcompat 1.7.1, transport-api 5.0.0, dagger 2.57.2, okhttp 4.12.0 — [firebase-perf 23.0.1 POM](https://dl.google.com/dl/android/maven2/com/google/firebase/firebase-perf/23.0.1/firebase-perf-23.0.1.pom) (POM parsing by grep; some nested entries could be exclusions and not real deps; verify with `./gradlew :androidApp:dependencies`)
- Quote: "When you add the Performance Monitoring SDK to your app, the Remote Config SDK is included as a dependency." — [Perf get started Android](https://firebase.google.com/docs/perf-mon/get-started-android)
- Crashlytics breadcrumb logs require Google Analytics and its SDK ("Breadcrumb logs are powered by Google Analytics") — so without Analytics there are no breadcrumbs, which fits the project — [Crashlytics customize crash reports](https://firebase.google.com/docs/crashlytics/android/customize-crash-reports)

### Inferences
- Perf's Remote Config dependency exists because Perf fetches its sampling/enable settings (the `perf_disable*` style parameters and sampling rates) from Firebase Remote Config on the backend. That fetch is network traffic to the Firebase Remote Config service (UNCONFIRMED against a 2026 doc). So Perf makes a network request and uses an installation ID once enabled, and probably at init even if collection is "disabled", unless the provider is not initialised. Verify with the proxy test above.
- Permissions: not retrieved from the merged-manifest pages. From memory (UNCONFIRMED): both add `INTERNET`, `ACCESS_NETWORK_STATE`; sessions/datatransport add `WAKE_LOCK` and `RECEIVE_BOOT_COMPLETED` (via JobScheduler/alarm service in transport-runtime); `AD_ID` is added only by the Analytics/measurement SDK (not declared here). Strip anything unwanted with `<uses-permission android:name="..." tools:node="remove"/>`, but keep INTERNET and ACCESS_NETWORK_STATE or uploads fail. Check with `aapt dump permissions` / `./gradlew :androidApp:processReleaseMainManifest` and read `build/intermediates/merged_manifest`.
- Play services: Crashlytics and Perf use Google Play services only for `play-services-tasks` (a library, bundled), not a runtime dependency on the Play services app (UNCONFIRMED); both should work on devices without GMS network-side, but Perf/Installations call Google endpoints directly.

### Gaps
- Merged-manifest permission list not verified. Exact behaviour of firebase-sessions when Analytics absent not verified.

## Data collected, retention, IP handling, Play Data safety

### Takeaway
Not retrieved: I did not reach the Firebase privacy and security / data-collection disclosure pages or the Play Data safety guidance for Firebase. What I have is the documented Crashlytics/Perf data model and the IID doc, which says that disabling auto-initialization of Installations-using services is the route to avoid ID generation.

### Cited Findings
- Quote: "Services that use Instance IDs automatically generate a new ID when they're initialized in an app that doesn't currently have one... A common approach is to give users an option to opt-in to data collection: disable auto-initialization for the services that use Instance IDs, implement a dialog that prompts users for their consent to data collection, and re-enable the services manually once you have consent." — [Manage installation IDs](https://firebase.google.com/support/privacy/manage-iids)
- Crashlytics "Crash Insights" shares anonymized stack traces with other Firebase apps; opt out in the console: "Disabling data sharing also removes insights on your issues." — [Crashlytics customize crash reports, Flutter variant](https://firebase.google.com/docs/crashlytics/flutter/customize-crash-reports)
- Perf docs: "Performance Monitoring reports the total payload size for HTTP network requests based on the value set in the HTTP content-length header." and events are "batched locally then sent ... every 30 seconds." — [Perf get started Android](https://firebase.google.com/docs/perf-mon/get-started-android)
- Crashlytics custom keys limits: "Accepts a maximum of 64 key/value pairs... Keys or values that exceed 1024 characters are truncated." — [FirebaseCrashlytics reference](https://firebase.google.com/docs/reference/android/com/google/firebase/crashlytics/FirebaseCrashlytics)

### Inferences
- Because the app ships no Analytics and the Firebase project has Analytics off, a Crashlytics report is stack trace, device model/OS/orientation/memory state, app version, Firebase installation ID, custom keys/logs, and optional user ID (from general knowledge, UNCONFIRMED vs a 2026 disclosure page). Play Data safety must declare crash logs and diagnostics, and device or other IDs (the FID) as collected, with "optional" per the opt-in. Verify on support.google.com/googleplay/android-developer (Data safety, Firebase SDK table) before the form is filled.
- Do not call `setUserId`; keep custom keys to coarse non-personal values.

### Gaps
- Retention periods (Crashlytics 90 days, Perf 90 days: from memory only), IP handling (Crashlytics and Perf docs say IPs are used for geolocation then discarded: from memory only) and the Play Data safety Firebase table: none fetched. Marked UNCONFIRMED.

## Crashlytics specifics (R8 mapping, ANR, KMP, Android vitals alternative)

### Takeaway
Only partly researched. Confirmed: Crashlytics adds custom keys, logs, non-fatal recording; breadcrumbs need Analytics; reports are cached while disabled. Not confirmed: mapping upload task on AGP 9 and `mappingFileUploadEnabled`, KMP stack-trace behaviour, and whether ANR reporting is on by default.

### Cited Findings
- `setCustomKey` limits (64 pairs, 1024 chars) and "associated with subsequent fatal, non-fatal, and ANR reports" — [FirebaseCrashlytics reference](https://firebase.google.com/docs/reference/android/com/google/firebase/crashlytics/FirebaseCrashlytics) (the page confirms ANR reports are part of the model)
- Crashlytics plugin 3.0.8 depends on `firebase-crashlytics-buildtools 3.0.8` (mapping upload tooling) — [POM](https://dl.google.com/dl/android/maven2/com/google/firebase/firebase-crashlytics-gradle/3.0.8/firebase-crashlytics-gradle-3.0.8.pom)
- Issue about `strictFullModeForKeepRules` (AGP 9 alpha default) affecting Crashlytics 3.0.6 release builds appeared in search results but was not opened — [referenced via search snippet, firebase-android-sdk #7367](https://github.com/firebase/firebase-android-sdk/issues/7367) (unverified content)

### Inferences
- Plugin DSL (UNCONFIRMED, from memory): `android.buildTypes.release { configure<CrashlyticsExtension> { mappingFileUploadEnabled = true } }` and `false` for debug. With AGP 9 and R8 full mode keep rules, check #7367 before shipping.
- KMP: shared Kotlin compiles to JVM bytecode in `:shared`, so Android stack traces include `shared` frames; R8 mapping covers them. Exception messages are free text, so wrap `recordException` and avoid `e.message` containing user content (inference).
- Android vitals (Play Console) gives crash and ANR rates without any SDK for users who share diagnostics with Google, which is a no-SDK, zero-startup alternative but with no stack-trace control by the app, no custom keys and no opt-in screen of its own (from general knowledge, not sourced here).

### Gaps
- Official statements on: mapping upload with AGP 9, `mappingFileUploadEnabled`, ANR defaults, KMP, NDK exclusion (NDK is a separate `firebase-crashlytics-ndk` artifact: not applying it keeps it out; UNCONFIRMED), Android vitals comparison.

## Performance Monitoring specifics (auto traces, custom traces, sampling, screen traces off)

### Takeaway
Automatic: app start, foreground/background, and screen rendering (slow and frozen frames) come from the SDK; custom traces via `FirebasePerformance.getInstance().newTrace()`. Trace-name rules are documented. How to turn off only screen traces and the SDK's cold-start overhead were not found.

### Cited Findings
- `newTrace(traceName)`: "requires no leading or trailing whitespace, no leading underscore '_' character, max length is MAX_TRACE_NAME_LENGTH characters." — [FirebasePerformance reference](https://firebase.google.com/docs/reference/android/com/google/firebase/perf/FirebasePerformance)
- Perf doc: `adb logcat -s FirebasePerformance` with `firebase_performance_logcat_enabled` manifest key shows what is logged ("Logging trace metric:", "Logging network request trace:") — useful to prove nothing is sent before consent — [Perf get started Android](https://firebase.google.com/docs/perf-mon/get-started-android)
- Perf automatic data: app start, screen rendering, network (plugin) — [Perf get started Android](https://firebase.google.com/docs/perf-mon/get-started-android)

### Inferences
- With a no-UI trampoline activity, the app-start/screen traces (activity lifecycle observers) add work in every launch for consented users; if cold start matters, consider Perf only through manual init after first frame, or drop Perf.
- Attributes: never put user content into trace attributes (limits and API in `custom-code-traces`, not fetched).

### Gaps
- Not found: sampling controls, how to disable automatic screen traces on Android (UNCONFIRMED memory: `firebase_performance_collection_enabled` governs all; there is no official per-feature manifest key), measured cold-start overhead.

## Official Firebase KMP SDK, google-services.json, debug builds

### Takeaway
Not researched beyond the above (call budget). Cited facts available: the Crashlytics plugin rejects non-`com.android.application` modules (issue #7652), which supports putting Firebase in `:androidApp`. No source retrieved on an official Firebase KMP SDK in 2026, on committing google-services.json, or on suppressing debug reports.

### Cited Findings
- Issue #7652 follow-up from a KMP `composeApp` user: "Crashlytics requires the `com.android.application` plugin to be applied." — [firebase-android-sdk #7652](https://github.com/firebase/firebase-android-sdk/issues/7652)

### Inferences
- From memory (UNCONFIRMED): google-services.json holds public client identifiers (project number, app ID, API key restricted by package and SHA-1); Firebase and Google guidance is that committing it is acceptable but restrict the API key in Google Cloud console. There is no official KMP Firebase SDK from Google as of my knowledge (community Kotlin wrappers exist); the Android SDK in `:androidApp` is the path. For debug builds: manifest placeholder / debug source set manifest with `firebase_crashlytics_collection_enabled=false` and `firebase_performance_collection_deactivated=true`, and `mappingFileUploadEnabled=false` for debug.

### Gaps
- Entire question unresearched against sources: official KMP SDK status in 2026, google-services.json safety statement, debug-build suppression doc, Play Data safety Firebase table, retention, IP handling, permission list. A second research pass should fetch: firebase.google.com/docs/android/setup, firebase.google.com/support/privacy, firebase.google.com/docs/crashlytics/android/get-started, firebase.google.com/docs/perf-mon/disable-sdk?platform=android (via browser, since the corpus lacks it), and support.google.com/googleplay/android-developer/answer/10787469.

## Places Firebase may still do work, store an ID or touch the network before opt-in (checklist)

### Takeaway
Confirmed by docs: Crashlytics caches crash reports on disk while disabled. Everything else below is inference or unconfirmed, and needs a proxy/logcat verification run.

### Cited Findings
- Crashlytics stores crash data locally while collection is disabled — [Crashlytics customize crash reports](https://firebase.google.com/docs/crashlytics/android/customize-crash-reports)
- Collection disabling via runtime call applies only on the next run — [FirebaseCrashlytics reference](https://firebase.google.com/docs/reference/android/com/google/firebase/crashlytics/FirebaseCrashlytics)
- Remote Config does not generate an installation ID until used; services that use IDs generate them on init unless auto-init is disabled — [Manage installation IDs](https://firebase.google.com/support/privacy/manage-iids)

### Inferences
- FirebaseInitProvider and component discovery run at every process start unless removed (cost, plus Installations and Sessions components registered).
- Perf depends on Remote Config and Installations; it may fetch config and create an FID even while "disabled" (unverified).
- firebase-sessions is a dependency of both SDKs; verify that its session-start events respect the disabled flags.
- Datatransport (transport-runtime) can register a JobService/alarm receiver in the merged manifest even when unused.

### Gaps
- None of these is confirmed by an official source. Verification plan: build release with both flags false, no consent, run under an HTTP proxy or `adb shell tcpdump`-equivalent plus `adb logcat -s FirebasePerformance FirebaseCrashlytics`; check `files/` and `no_backup/` directories for `com.google.firebase.crashlytics*` and `.firebase.installations` files.
