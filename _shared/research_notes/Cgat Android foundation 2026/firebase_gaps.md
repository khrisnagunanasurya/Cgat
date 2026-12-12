# Firebase Crashlytics and Performance Monitoring on Android, opt-in: gap-closing pass (state as of 2026-11-29)

Method note: WebFetch returns a small-model summary, so quotes marked "(as returned)" are the fetcher's quoted strings, not a byte-checked copy. Source-code facts were read from raw GitHub `main` (not a pinned tag), so they may differ slightly from the 21.1.0 / 23.0.1 releases. AAR manifests were read from the real artifacts on Google Maven. About 17 tool calls were used.

## Deferred initialization: removing FirebaseInitProvider and calling FirebaseApp.initializeApp later

### Takeaway
Removing the provider with `tools:node="remove"` and calling `FirebaseApp.initializeApp(context)` yourself is a documented Firebase pattern (2017 blog), and the provider itself does nothing except call that same method. No source says whether Crashlytics captures crashes only after late init, or states any startup cost figure; both need an on-device test.

### Cited Findings
- The provider's whole job is one call. Source: `onCreate()` sets a flag, calls `FirebaseApp.initializeApp(getContext())`, logs success or failure, and returns false. Javadoc: "Called before {@link Application#onCreate()}." The class also holds a `startupTime` (`StartupTime.now()`), which `onCreate` does not use. — [FirebaseInitProvider.java](https://raw.githubusercontent.com/firebase/firebase-android-sdk/main/firebase-common/src/main/java/com/google/firebase/provider/FirebaseInitProvider.java)
- Official Firebase blog (Doug Stevenson, 2017-03-18, possibly outdated): use a node marker on the provider entry, "use a node marker to set its `tools:node` attribute to the value `"remove"`", which "tells the Android build tools not to include this component in your app." The post then calls `FirebaseApp.initializeApp(Context, FirebaseOptions)` yourself. (As returned; snippet not reproduced by fetcher.) — [Take Control of Your Firebase Init on Android](https://firebase.blog/posts/2017/03/take-control-of-your-firebase-init-on)
- Reference page: "FirebaseInitProvider ... Initializes Firebase APIs at app startup time." — [reference](https://firebase.google.com/docs/reference/android/com/google/firebase/provider/FirebaseInitProvider)
- Firebase Performance's cold-start hook is `AppStateMonitor.AppColdStartCallback`. If no FirebaseApp exists, it logs: "FirebaseApp is not initialized. Firebase Performance will not be collecting any performance metrics until initialized." So Perf tolerates a missing FirebaseApp and starts collecting after init. — [FirebasePerformanceInitializer.java](https://raw.githubusercontent.com/firebase/firebase-android-sdk/main/firebase-perf/src/main/java/com/google/firebase/perf/FirebasePerformanceInitializer.java)
- Sessions SDK registers activity lifecycle callbacks in its `init`, so it also works from the moment FirebaseApp is created, not from process start. — [FirebaseSessions.kt](https://raw.githubusercontent.com/firebase/firebase-android-sdk/main/firebase-sessions/src/main/kotlin/com/google/firebase/sessions/FirebaseSessions.kt)

### Inferences
- With the provider removed, no Firebase component loads, no component discovery runs and no uncaught-exception handler is installed until you call `initializeApp`. Crashes before that call are not recorded. That is exactly "nothing observable before consent" and costs a non-consenting user zero.
- After consent, `initializeApp` must run in `Application.onCreate` (or earliest possible) on every later start, gated on stored consent, or Crashlytics will not install its handler in that process. Source for this is only the code reading above; it is not stated in docs.
- A late-init app-start trace in Perf will be wrong or missing for the first launch after consent (inference from the cold-start callback design).

### Gaps
- No source says Crashlytics records crashes after a late init, or needs init on every process start. On-device test: remove provider, call `initializeApp` on a button, force a crash, relaunch with consent stored, confirm the report arrives; also test crash before init (expect none).
- No firebase.blog or `firebase-common` release note was found with a measured FirebaseInitProvider or component-discovery cost. On-device test: Macrobenchmark `StartupTimingMetric` of the trampoline with and without the provider, or `adb shell am start -W`.
- Whether `FirebaseApp.initializeApp(context)` with the default (google-services-generated) resources works fine after provider removal is implied by the provider source (same call) but has no explicit doc.

## Before consent: network requests, installation IDs, sessions, Remote Config, firebase_data_collection_default_enabled

### Takeaway
Source shows the Sessions SDK does not fetch settings or listen to lifecycle events when no subscriber has data collection enabled. `firebase_data_collection_default_enabled` is the Firebase-wide default switch read by FirebaseApp. Whether Installations creates an FID, or Perf fetches Remote Config, while collection flags are false is not documented; removing the init provider is the only way proven by construction to avoid it.

### Cited Findings
- Sessions: "if (subscribers.values.none { it.isDataCollectionEnabled }) { Log.d(TAG, "No Sessions subscribers. Not listening to lifecycle events.") } else { settings.updateSettings() ..." So settings fetch (`updateSettings`) only runs when at least one subscriber (Crashlytics or Perf) reports data collection enabled. — [FirebaseSessions.kt](https://raw.githubusercontent.com/firebase/firebase-android-sdk/main/firebase-sessions/src/main/kotlin/com/google/firebase/sessions/FirebaseSessions.kt)
- Sessions settings endpoint: `FIREBASE_SESSIONS_BASE_URL_STRING = "firebase-settings.crashlytics.com"`. — [RemoteSettingsFetcher.kt](https://raw.githubusercontent.com/firebase/firebase-android-sdk/main/firebase-sessions/src/main/kotlin/com/google/firebase/sessions/settings/RemoteSettingsFetcher.kt)
- Sessions manifest flags: `firebase_sessions_enabled`, `firebase_sessions_sessions_restart_timeout`, `firebase_sessions_sampling_rate` (read from application meta-data; local override). Also `if (!sessionSettings.sessionsEnabled)` blocks publishing. — [LocalOverrideSettings.kt](https://raw.githubusercontent.com/firebase/firebase-android-sdk/main/firebase-sessions/src/main/kotlin/com/google/firebase/sessions/settings/LocalOverrideSettings.kt), [SessionFirelogPublisher.kt](https://raw.githubusercontent.com/firebase/firebase-android-sdk/main/firebase-sessions/src/main/kotlin/com/google/firebase/sessions/SessionFirelogPublisher.kt)
- Sessions README says only: "The Firebase Sessions SDK is used by Crashlytics and Performance internally to measure sessions." (as returned; no flag or privacy detail) — [README](https://raw.githubusercontent.com/firebase/firebase-android-sdk/main/firebase-sessions/README.md)
- `firebase_data_collection_default_enabled`: constant `DATA_COLLECTION_DEFAULT_ENABLED = "firebase_data_collection_default_enabled"`. Resolution order in `DataCollectionConfigStorage`: a SharedPreferences value set by `FirebaseApp.setDataCollectionDefaultEnabled(...)` (lines 72-77, 102-103) wins, else the manifest meta-data (line 91-92), else default true. `FirebaseApp.isDataCollectionDefaultEnabled()` exposes it. Each product falls back to it when its own flag is unset (Perf reference: "respects the Firebase Performance specific values first, and if these aren't set, uses the Firebase wide data collection switch"). — [DataCollectionConfigStorage.java](https://raw.githubusercontent.com/firebase/firebase-android-sdk/main/firebase-common/src/main/java/com/google/firebase/internal/DataCollectionConfigStorage.java), [FirebasePerformance reference](https://firebase.google.com/docs/reference/android/com/google/firebase/perf/FirebasePerformance)
- Crashlytics reads `firebase_crashlytics_collection_enabled` via `DataCollectionArbiter`. — [DataCollectionArbiter.java](https://raw.githubusercontent.com/firebase/firebase-android-sdk/main/firebase-crashlytics/src/main/java/com/google/firebase/crashlytics/internal/common/DataCollectionArbiter.java)
- Perf docs (Apple page, same product): Remote Config can disable Perf with `perf_disable`, and the page mentions "RemoteConfig fetch and activation in your app, shortly after startup" (as returned). Android disable-sdk page content was not retrievable. — [disable-sdk](https://firebase.google.com/docs/perf-mon/disable-sdk.md.txt)
- Installation IDs, from the first-pass finding: services that use IDs generate one on init unless auto-init is disabled; the page recommends opt-in with auto-init disabled. — [Manage installation IDs](https://firebase.google.com/support/privacy/manage-iids)

### Inferences
- Setting `firebase_data_collection_default_enabled=false` once in the manifest is a cheap belt-and-braces default that makes every product that has no own flag stay off. Pair it with the two product flags and `firebase_sessions_enabled=false` if you keep the provider.
- Because Sessions skips its fetch only when subscribers report collection disabled, the keep-provider route likely sends no Sessions request pre-consent. This needs a packet test; the Crashlytics subscriber's `isDataCollectionEnabled` value was not read.

### Gaps
- No source found on whether Firebase Installations creates an FID at init when flags are false, or whether Perf's `RemoteConfigManager` fetches while collection is disabled. On-device test: keep the provider, flags false, fresh install, run under proxy or `adb shell dumpsys netstats`, filter for firebaseinstallations.googleapis.com, firebaseremoteconfig.googleapis.com, firebase-settings.crashlytics.com, and check `files/` for `PersistedInstallation*` files.
- The `firebase_data_collection_default_enabled` page in current docs was not found by search (searches returned only Analytics keys).

## Disabling Perf network monitoring and the Gradle plugin; screen traces

### Takeaway
Official docs do not document the Android Gradle disable snippets: the Android disable-sdk page was not retrievable (only the Apple version came back, twice). Not applying the plugin is the simplest way to have no automatic HTTP/S monitoring. Screen traces have no documented manifest key.

### Cited Findings
- Getting-started page: "To enable Firebase to monitor network requests, you must also add the Performance Monitoring Gradle plugin" (as returned) and, for slow builds, "Disable the Performance Monitoring plugin for your debug builds at compile time." Nothing on `firebasePerformanceInstrumentationEnabled`, screen traces, permissions or Play services. — [Perf get started Android](https://firebase.google.com/docs/perf-mon/get-started-android)
- Gradle property name `firebasePerformanceInstrumentationEnabled=false` in `gradle.properties` (override with `-PfirebasePerformanceInstrumentationEnabled=true`) is reported by a third-party write-up search snippet; added in plugin 1.2.0 per a Japanese post. The proandroiddev page itself returned 403, so not read. Third-party, not official. — [proandroiddev: Hidden costs of Firebase Performance](https://proandroiddev.com/hidden-costs-of-firebase-performance-and-how-to-avoid-them-a54f96bafcb1) (snippet only)
- Kotlin Slack thread: calling `setInstrumentationEnabled` on the `FirebasePerformance` Gradle extension fails when the plugin is not applied, because the extension is not registered. Third party. — [Kotlin Slack](https://slack-chats.kotlinlang.org/t/487714/hello-i-m-trying-to-disable-firebase-performance-monitoring-) (snippet only)
- Android reference states the runtime toggle is "separate from enabling/disabling instrumentation in Gradle properties" (first pass). Runtime manifest keys: `firebase_performance_collection_enabled`, `firebase_performance_collection_deactivated` (confirmed in source `ConfigurationConstants.java`). — [ConfigurationConstants.java](https://raw.githubusercontent.com/firebase/firebase-android-sdk/main/firebase-perf/src/main/java/com/google/firebase/perf/config/ConfigurationConstants.java)
- Apple disable-sdk page (same product) documents the two manifest-style keys and Remote Config params `perf_disable`, `perf_disable_auto`, `perf_disable_manual` (as returned). — [disable-sdk](https://firebase.google.com/docs/perf-mon/disable-sdk.md.txt)

### Inferences
- Skip the Perf Gradle plugin entirely. The `FirebasePerformance { setInstrumentationEnabled(false) }` DSL is only reachable if the plugin is applied, and then the property route is the lower-risk disable.
- No official or sourced way to disable only screen-rendering traces on Android was found; either accept them with consent or drop Perf.

### Gaps
- No official Android snippet quoted for `setInstrumentationEnabled` or `firebasePerformanceInstrumentationEnabled`. Test: apply plugin 2.0.2 on a scratch module and read the extension from `unzip -l perf-plugin-2.0.2.jar`.
- No documented key for screen traces (`firebase_performance_screen_trace_enabled` or similar): no source found.

## AGP 9 / Gradle 9 compatibility, configuration cache, mappingFileUploadEnabled

### Takeaway
Crashlytics docs now list plugin 3.0.8 with minimums Gradle 8.0 and AGP 8.1.0, which includes AGP 9 only by being a floor, not a statement. No source says anything about configuration cache. `mappingFileUploadEnabled` DSL is documented.

### Cited Findings
- Crashlytics get-started (current): plugin `id("com.google.firebase.crashlytics") version "3.0.8" apply false`; minimums "Gradle 8.0", "Android Gradle plugin 8.1.0", "Google services Gradle plugin 4.4.1"; BoM 35.2.0 and `firebase-crashlytics` 21.1.0 in examples (as returned). — [Crashlytics get started](https://firebase.google.com/docs/crashlytics/android/get-started)
- Kotlin DSL (inside `configure<CrashlyticsExtension> { }` in the build type): `mappingFileUploadEnabled = false`. Groovy (inside `firebaseCrashlytics { }`): `mappingFileUploadEnabled false`. The docs example sets it per build type (debug off). (as returned) — [Get deobfuscated reports](https://firebase.google.com/docs/crashlytics/android/get-deobfuscated-reports)
- No change in the first pass for AGP 9 in release notes; issue #7652 shows a classpath-caused failure on AGP 9, closed, and that Crashlytics requires `com.android.application`. — [firebase-android-sdk #7652](https://github.com/firebase/firebase-android-sdk/issues/7652)

### Inferences
- Treat compatibility as untested until `./gradlew :androidApp:assembleRelease --configuration-cache` passes on AGP 9.1.1 / Gradle 9.5.1.

### Gaps
- No source on configuration-cache compatibility for any of the three plugins; no AGP 9 statement for google-services 4.6.0 or perf-plugin 2.0.2 (not fetched: plugin repo issues at github.com/google/play-services-plugins). Test: a release build with `org.gradle.configuration-cache=true` and `--warning-mode all`.

## Permissions and Google Play services

### Takeaway
Read from the actual AARs: Crashlytics and Perf add INTERNET/ACCESS_NETWORK_STATE only; no WAKE_LOCK, RECEIVE_BOOT_COMPLETED, FOREGROUND_SERVICE or AD_ID in any of them. The first-pass memory guess about WAKE_LOCK and boot receiver was wrong for these versions.

### Cited Findings
- `<uses-permission>` entries in AndroidManifest.xml of each AAR (grep of the downloaded AARs from dl.google.com/dl/android/maven2/com/google/...):
  - firebase-crashlytics 21.1.0: INTERNET, ACCESS_NETWORK_STATE
  - firebase-perf 23.0.1: INTERNET (plus a commented-out `firebase_performance_collection_enabled` meta-data example)
  - firebase-installations 20.0.0: ACCESS_NETWORK_STATE, INTERNET
  - firebase-config 24.0.0: ACCESS_NETWORK_STATE, INTERNET
  - transport-backend-cct 5.0.0: ACCESS_NETWORK_STATE, INTERNET
  - transport-runtime 5.0.0: ACCESS_NETWORK_STATE
  - firebase-sessions 4.0.2 and firebase-common 23.0.0: no permissions
  - Source: [firebase-crashlytics-21.1.0.aar](https://dl.google.com/dl/android/maven2/com/google/firebase/firebase-crashlytics/21.1.0/firebase-crashlytics-21.1.0.aar), [firebase-perf-23.0.1.aar](https://dl.google.com/dl/android/maven2/com/google/firebase/firebase-perf/23.0.1/firebase-perf-23.0.1.aar), [transport-runtime-5.0.0.aar](https://dl.google.com/dl/android/maven2/com/google/android/datatransport/transport-runtime/5.0.0/transport-runtime-5.0.0.aar)
- Components in the merged manifest: `FirebaseInitProvider` (firebase-common), `JobInfoSchedulerService` and `AlarmManagerSchedulerBroadcastReceiver` (transport-runtime), plus `ComponentDiscoveryService`-style services in each artifact. Same AAR sources as above.
- Crashlytics docs mention no Play services requirement (get-started page: nothing on permissions or Play services). — [Crashlytics get started](https://firebase.google.com/docs/crashlytics/android/get-started)

### Inferences
- No `tools:node="remove"` permission clean-up is needed. Keep INTERNET and ACCESS_NETWORK_STATE or uploads fail.
- The SDKs use only the bundled play-services-tasks library; no AAR manifest declares a dependency on the Play services app. A GMS-less device test is still advisable.

### Gaps
- Not checked: the full merged manifest of the real app (other transitive libs). Run `./gradlew :androidApp:processReleaseMainManifest` and read the merged file.
- Perf docs on Play services requirement: not found.

## Privacy: identifiers, retention, IP handling, Play Data safety

### Takeaway
Google's disclosure page lists what each SDK collects, and the privacy page gives retention: Crashlytics 90 days; Perf 30 days for IP-associated events and 60 days for installation-associated data. Both use the Firebase installation ID (FID), so Play Data safety should cover crash logs, diagnostics and device or other IDs.

### Cited Findings
- Play data disclosure, Crashlytics: "Collects stack traces when an application crashes." "Collects point-in-time metadata about the device when an application crashes." "Generates and stores the Crashlytics installation UUID to measure the number of users impacted by a crash." Optional: "Collects any custom keys, logs, and free-text user IDs that a developer attaches to crash reports." (as returned) — [Play data disclosure](https://firebase.google.com/docs/android/play-data-disclosure)
- Same page, Perf: "Collects app performance metrics during the lifecycle and end-user usage of the app." "Collects CPU/memory usage of the application..." "Collects relevant device metadata..." "Collects the IP address to map performance events to the countries they originate from." (as returned)
- Same page: "Firebase encrypts the data in transit using HTTPS." Installations SDK "Generates and collects a per-installation identifier (FID) that does not uniquely identify a user or physical device." Crashlytics "doesn't use any of the data collected by the Firebase installations SDK" except to rotate its UUID with the FID. Perf depends on Installations transitively, so account for it in your disclosure. (as returned)
- Privacy page, Crashlytics: "keeps crash stack traces, extracted minidump data, and associated identifiers" "for 90 days before starting the process of removing it from live and backup systems." Lists Crashlytics Installation UUID and FID. (as returned) — [Firebase privacy and security](https://firebase.google.com/support/privacy)
- Privacy page, Perf: "keeps IP-associated events for 30 days," and "keeps installation-associated and de-identified performance data for 60 days." Uses "IP addresses to map performance events to the countries they originate from." Collects "Network URLs (not including URL parameters or payload content)". (as returned) — same page
- The disclosure page gives no SDK-specific Data safety category mapping; it only lists the data. Google's per-type form mapping is not on that page (as returned).

### Inferences
- Declare: crash logs, diagnostics, device or other IDs (FID), approximate location (country from IP, Perf), all as collected with optional user consent, if the app collects only after opt-in. Final category choice is yours, not stated by Google.

### Gaps
- Official retention for the 90-day Crashlytics claim is for the data above; Perf's retention for non-IP custom traces beyond 60 days is not stated in what I read.
- Whether "optional" can be ticked for opt-in-only collection: no Google quote found.

## google-services.json, debug builds, and Firebase Kotlin Multiplatform

### Takeaway
Firebase says its API keys are not secret and checked-in config is fine, with restrictions recommended. No first-party Firebase KMP SDK was found; community GitLive is the main option. No official debug-build suppression page was found, though documented per-build-type switches exist (mapping upload; Perf plugin off for debug).

### Cited Findings
- "API keys for Firebase services are OK to include in code or checked-in config files." Keys restricted to Firebase services "do not need to be treated as secrets, and it's safe to include them in your code or configuration files." The page also warns: "Don't rely only on restricting and/or obscuring your API keys." and calls API restrictions "critical". (as returned) — [Using API keys with Firebase](https://firebase.google.com/docs/projects/api-keys)
- Debug build handling in docs: Perf getting-started suggests disabling the plugin for debug at compile time; Crashlytics shows `mappingFileUploadEnabled` per build type (above). Manifest per-build-type flags are not documented in a page I read. — [Perf get started](https://firebase.google.com/docs/perf-mon/get-started-android), [Get deobfuscated reports](https://firebase.google.com/docs/crashlytics/android/get-deobfuscated-reports)
- KMP: no official first-party KMP SDK appeared in 2026 search results. Results show Google stopped shipping KTX modules (BoM 34.0.0, July 2025). Third party: GitLive Firebase Kotlin SDK (community), and wrappers `io.github.mobilebytelabs:cmp-firebase` (3.5.41, 2026-11-22, builds on GitLive) and `kfirebase-crashlytics` 3.0.0 (2026-04-19). — [Maven Central listing](https://central.sonatype.com/artifact/io.github.mobilebytelabs/cmp-firebase/3.5.32), [klibs.io](https://klibs.io/package/io.github.mobilebytelabs/cmp-firebase)

### Inferences
- Commit `google-services.json`; restrict the API key by package name and SHA-1 in Google Cloud. A debug source set manifest with `firebase_crashlytics_collection_enabled=false`, `firebase_performance_collection_deactivated=true` (and `firebase_sessions_enabled=false`) is the straightforward way to keep debug builds quiet (all keys source-confirmed above).

### Gaps
- Absence of an official KMP SDK is a negative from search results only; no firebase.google.com statement was fetched either way.
- Firebase's own recommended debug-build switch: no source found.
