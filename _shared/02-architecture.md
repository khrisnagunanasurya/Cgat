# 02 · Architecture
> Status: draft for review · Researched 2026-11-29 · Applies to: `:androidApp`, `:shared`, `:engine`

Cgat has two entry paths with different budgets. The router path (tap, check, forward or hand over to the verdict activity) is a plain Activity that loads the engine and almost nothing else. The app UI path is a normal Compose app built the way Google's architecture guide describes: a UI layer of stateless screens and ViewModels, a data layer of repositories, and a thin domain package of types and interfaces. Everything the later iOS app can reuse sits in `:shared` behind interfaces; everything that only Android can do stays in `:androidApp`.

## Rules

### ARCH-1 · Keep the router path separate from the UI path `[Plan]` `[Our call]` `[Verify]`
This rule owns what the router may reference; PERF-5 in [03 · Performance](03-performance.md) keeps the measurement, PERF-6 the thread model, and SEC-9 and SEC-20 in [06 · Security](06-security.md) the lifecycle, the one router skeleton and the failure path.
- **Before hand-off.** `RouterActivity` in `:androidApp` receives the link, calls `:engine`, reads one settings snapshot, and forwards when the verdict is safe and the domain is in the well-known filter. In every other case, a failure included, it starts `VerdictActivity`; SEC-20 covers the failure path and the VIEW intent that carries no link. Until `startActivity` returns it references no class from Compose, Navigation, ViewModel, a DI framework, an HTTP client, the Keystore, the trusted-list database, WorkManager or the reports code.
- **After hand-off.** The router calls `AfterHandOff.run(appContext)`, the only class on the router path allowed to reference the reports code and WorkManager. It posts its two jobs (start reports when the switch is on, enqueue the tap-triggered list update) to a background executor and returns.
- **The verdict activity.** One `VerdictActivity` hosts the checking, warning, block and "new or flagged" screens, and its own navigation hosts help and contacts when they open from a warning (our call). It does the trusted-list lookup off the main thread, forwards without drawing a frame when the lookup hits, and calls `setContent` only when a screen is needed.

**Why:** most taps end with no screen, so the code a safe tap loads is the app's most important performance number (budgets are in doc 03). Rests on the plan's "most taps show nothing at all". On API 30 and up Android freezes a cached process within seconds (the cross-doc reviewer's reading, not in the notes), so the prototype measures whether `AfterHandOff`'s jobs complete on that tap. If they do not, both move to the next time a screen opens.

### ARCH-2 · Layer by package: `ui`, `domain`, `data` `[Google]`
UI code never touches a data source; it talks to repositories through ViewModels. The `domain` package holds types and interfaces (`Verdict`, `Reason`, `LinkChecker`), with use-case classes added only when two ViewModels share logic. **Why:** Google keeps the domain layer optional ("recommended in big apps") and allows packages instead of modules in small apps. **Source:** [Architecture recommendations](https://developer.android.com/topic/architecture/recommendations)

### ARCH-3 · Dependencies point one way between modules `[Our call]`
`:androidApp` depends on `:shared` and `:engine`. `:shared` and `:engine` depend on nothing of ours and never on each other. `:androidApp` adapts the engine to the `LinkChecker` interface that `:shared` declares. **Why:** the UI can be tested with a fake checker, and the engine can be benchmarked and fuzzed without Compose on the classpath. Rests on [01 · Stack and build](01-stack-and-build.md) BUILD-6.

### ARCH-4 · Interfaces in common code, `expect`/`actual` only for small factories `[Our call]`
Anything the iOS app would have to implement again is an interface in `commonMain`, with the implementation passed in through a constructor. Use `expect`/`actual` only for a platform factory or a tiny function, such as the DataStore file location. When a common screen needs an Android-only piece, the common composable takes it as a parameter (a composable slot for the manual-check field, a `copyLink` lambda), and `shared/androidMain` or `:androidApp` supplies it; PRIV-8, PRIV-9 and UI-1 follow this pattern. **Why:** an interface can be faked in `commonTest`; an `expect class` cannot. The notes found no JetBrains page that settles this, so it is our convention.

### ARCH-5 · Put each Android implementation in the lowest module that can hold it `[Our call]`
An implementation that needs only the Android SDK or an approved Android library (Keystore hashing, the DataStore file, the SQLite driver, OkHttp) goes in `shared/androidMain`. One that needs `:engine`, an Activity, an intent, WorkManager or Firebase goes in `:androidApp`. **Why:** `:androidApp` stays thin, and `:shared` never learns about native code or reporting.

### ARCH-6 · `domain` and `data` never import Compose `[Our call]`
Only `ui` may import `androidx.compose.*` or Navigation. **Why:** the router reads settings from `:shared`, and classes load lazily on Android, so the router stays Compose-free only while those packages do.

### ARCH-7 · One `uiState` per screen, events go up as method calls `[Google]`
Each ViewModel exposes a single read-only `StateFlow<…UiState>` and plain methods for user actions. The ViewModel handles an event at once and reflects the result in state; it does not send one-off events to the UI. Use `MutableStateFlow` kept private for simple screens, and `stateIn(scope, SharingStarted.WhileSubscribed(5_000), initial)` when state comes from flows. **Why:** "ViewModels expose UI state using the observer pattern and receive actions from the UI through method calls." **Source:** [Architecture recommendations](https://developer.android.com/topic/architecture/recommendations)

### ARCH-8 · ViewModels know nothing about Android `[Google]` `[Our call]`
No `Activity`, `Context` or `Resources` as a dependency, no `AndroidViewModel`, one ViewModel per screen. Build them with `viewModelFactory { initializer { … } }` from the app graph (the factory form is our call; the notes hold it as an inference). **Why:** they live in `commonMain` and outlive the Activity. **Source:** [Architecture recommendations](https://developer.android.com/topic/architecture/recommendations)

### ARCH-9 · Screens are stateless composables fed by a route `[Google]`
Each screen has a `…Screen(state, onAction)` composable with no ViewModel in its signature, and a small `…Route` that owns the ViewModel and collects state with `collectAsStateWithLifecycle()`. Dependencies arrive as parameters, never through `LocalContext` deep in the tree. **Why:** stateless screens preview and test without a ViewModel, and Google warns that `launch`/`launchIn` collection keeps running while the UI is hidden. **Source:** [Architecture recommendations](https://developer.android.com/topic/architecture/recommendations), [StateFlow and SharedFlow](https://developer.android.com/kotlin/flow/stateflow-and-sharedflow), [Manual DI](https://developer.android.com/training/dependency-injection/manual)

### ARCH-10 · Navigation 3 with a back stack we own, and no serialization `[Google]` `[Our call]` `[Verify]`
In-app screens use `org.jetbrains.androidx.navigation3:navigation3-ui`. The back stack is a `SnapshotStateList` of plain route objects, saved across process death with a small hand-written `Saver` of route names. Routes carry no arguments that need encoding, and never a link. **Why:** Google directs multi-screen apps to Navigation 3, and a list we own is all ten screens need. The saveable `rememberNavBackStack` appears to need `@Serializable` keys (an inference in the notes), which is why we do not use it yet. **Source:** [Architecture recommendations](https://developer.android.com/topic/architecture/recommendations), [Navigation 3 in Compose Multiplatform](https://kotlinlang.org/docs/multiplatform/compose-navigation-3.html)

### ARCH-11 · Manual dependency injection through one app graph `[Google]` `[Our call]`
`AppGraph` in `:androidApp` is a plain class of `lazy` properties, created lazily by the `Application` object on first use and doing no work in its constructor. Classes take their dependencies as constructor parameters. A property goes in the graph only when the object is shared or expensive. **Why:** Google accepts "Hilt or manual dependency injection in simple apps", Hilt cannot run in common code, and a lazy graph costs the router only what it touches. **Source:** [Architecture recommendations](https://developer.android.com/topic/architecture/recommendations), [Manual DI](https://developer.android.com/training/dependency-injection/manual)

### ARCH-12 · Settings sit behind `SettingsRepository`, backed by DataStore Preferences `[Google]` `[Verify]`
One `DataStore<Preferences>` instance for the process, created through a platform factory, exposed as a `Flow<Settings>` plus suspend setters. The router reads one snapshot per tap (PERF-8 lists the fields, the report switch among them); a failed read falls back to defaults and never aborts the tap (SEC-20). If the router benchmark in doc 03 shows the first DataStore read is too slow, the fallback is `SharedPreferences` behind the same interface in `shared/androidMain`. That file lives in `shared_prefs/`, outside `noBackupFilesDir`, so it rests on PRIV-5's backup exclusion and is the exception PRIV-4 names. Doc 03 owns the choice. **Why:** Google says "Only DataStore Preferences is supported in KMP projects", but its first read is asynchronous file I/O (an inference in the notes) and nobody publishes its cost. **Source:** [DataStore for KMP](https://developer.android.com/kotlin/multiplatform/datastore)

### ARCH-13 · The trusted list is one `WITHOUT ROWID` table on the framework SQLite driver `[Plan]` `[Our call]`
`TrustedSitesRepository` takes an `SQLiteDriver` in its constructor and runs hand-written SQL through `androidx.sqlite`; Android passes `AndroidSQLiteDriver`. The primary key is the 16-byte keyed hash. Every prepared statement is closed with `use {}`. Lookups and writes run off the main thread, from `VerdictActivity` and the app UI and never from the router (PERF-6, SEC-16). The table holds at most 10,000 rows, pending the owner's answer: the plan says 10,000 under "Remembering domains" and 2,000 in its security table. At the cap the row with the smallest `expires_day` goes first, and rows the person trusted (NULL expiry) are never evicted. PRIV-15 points here for the cap. **Why:** the plan asks for an indexed table that is its own index; the framework driver adds no native library. Evicting by `expires_day` gives the plan's "oldest dropped first" an order without a new column. Google recommends `BundledSQLiteDriver` for consistency across platforms, and we decline it for size. **Source:** [SQLite for KMP](https://developer.android.com/kotlin/multiplatform/sqlite)

### ARCH-14 · All network calls go through one `Fetcher` interface `[Plan]` `[Our call]`
`commonMain` declares `Fetcher` (a request with a host, a method and a size cap in; status, selected headers and capped bytes out). `shared/androidMain` implements it as `OkHttpFetcher`, created lazily with the signed host list passed to its constructor. PRIV-10 in [05 · Privacy](05-privacy.md) owns the client's configuration and the host allowlist, which the client enforces itself; SEC-18 owns the reply caps. Replies go to the engine as bytes. **Why:** the plan allows requests to listed hosts only, and one choke point is where the network test in doc 10 can assert that. OkHttp is the client because Quad9 requires HTTP/2. **Source:** [Ktor client engines](https://ktor.io/docs/client-engines.html) (engine HTTP/2 table)

### ARCH-15 · Follow Google's coroutine rules `[Google]`
Inject dispatchers; never hardcode `Dispatchers.IO` in a repository. Suspend functions are main-safe. ViewModels launch coroutines in `viewModelScope` rather than exposing suspend functions. No `GlobalScope`: work that outlives a screen runs in an application scope held by the app graph. Catch specific exceptions such as `IOException`, and never swallow `CancellationException`. Data-layer classes expose suspend functions for one-shot calls and `Flow` for changes. **Why:** these are the rules on Google's best-practices page, and injected dispatchers make every repository testable with a `TestDispatcher`. **Source:** [Coroutines best practices](https://developer.android.com/kotlin/coroutines/coroutines-best-practices)

### ARCH-16 · Errors are codes; PRIV-1 says where a link may live `[Plan]`
Failures cross layers as sealed results or enum codes, never as exception messages. Where a link, a host or typed text may live is PRIV-1 in [05 · Privacy](05-privacy.md), which also covers the hand-off to `VerdictActivity`: one explicit intent extra, held by the system for as long as that task lives. This doc keeps no list of its own. **Why:** the plan's rule is "never copy the link anywhere", and crash reports must carry codes only.

### ARCH-17 · Every data source gets a repository, and tests use fakes `[Google]`
Wrap the engine, settings, trusted list, lookups and list updates in repositories or interfaces even where there is one source. Tests use hand-written fakes and assert on `uiState.value`. **Why:** "Create repositories even if they contain only a single data source", and Google prefers fakes to mocks. **Source:** [Architecture recommendations](https://developer.android.com/topic/architecture/recommendations)

## Setup

### Module and package tree

```
Cgat/
├── androidApp/  (id.sndirian.cgat)
│   ├── CgatApp.kt        Application: holds AppGraph in a lazy property, does nothing at start in release (PERF-3; debug may install StrictMode, LEAK-9)
│   ├── AppGraph.kt       hand-written graph of lazy properties
│   ├── router/           RouterActivity (no layout), verdict decision, LinkForwarder, browser list, AfterHandOff
│   ├── verdict/          VerdictActivity: the one Compose host for checking, warning, block, "new or flagged" and "this file is an app"; trusted-list lookup
│   ├── main/             MainActivity: Compose host for home, first launch, settings
│   ├── entry/            share target, "check selected text" and .apk opener activities; they hand results to VerdictActivity (the APK opener passes the app name and permission list, never the file)
│   ├── platform/         EngineLinkChecker and other adapters from :engine to :shared interfaces
│   ├── update/           list-update worker and its WorkManager setup
│   ├── role/             browser-role request, the role-check worker and the watchdog notice
│   └── reports/          opt-in Firebase start and stop behind an interface (doc 07, BUILD-17)
├── shared/  (id.sndirian.cgat.shared)
│   ├── commonMain/
│   │   ├── domain/       Verdict, Reason, CheckResult, LinkChecker, error codes
│   │   ├── data/
│   │   │   ├── settings/     Settings, SettingsRepository
│   │   │   ├── trusted/      TrustedSitesRepository, SiteHasher interface, SQL
│   │   │   ├── lookup/       Fetcher, reputation, domain-age and short-link lookups
│   │   │   ├── list/         blocklist update steps and state (manifest, epoch, expiry)
│   │   │   └── directory/    official contacts and help content from the signed file
│   │   ├── ui/
│   │   │   ├── theme/        colours, type, shapes (set by the redesign)
│   │   │   ├── components/   shared composables
│   │   │   ├── navigation/   routes, back stack, NavDisplay
│   │   │   ├── checking/     checking sheet
│   │   │   ├── warning/      suspicious verdict and "site is new or flagged"
│   │   │   ├── blocked/      dangerous verdict
│   │   │   ├── onboarding/   first launch and browser choice
│   │   │   ├── home/         home and manual check
│   │   │   ├── apk/          "this file is an app"
│   │   │   ├── contacts/     official contacts
│   │   │   ├── help/         "Sudah terlanjur klik?" and "Cara kerja Cgat"
│   │   │   └── settings/     browser, privacy and lookup switches
│   │   └── composeResources/ strings (values = Indonesian, values-en), fonts, drawables
│   ├── androidMain/      DataStore file factory, AndroidSQLiteDriver, KeystoreSiteHasher, OkHttpFetcher
│   ├── commonTest/       ViewModel and repository tests with fakes
│   ├── androidHostTest/  JVM tests that need Android classes
│   └── androidDeviceTest/ Compose UI tests on a device
├── engine/  (id.sndirian.cgat.engine)
│   ├── Engine.kt         private external functions and the validated public wrapper
│   └── (build output)    Rust .so per ABI, written to the build directory by the cargo task and added as jniLibs (doc 08)
├── benchmark/            Macrobenchmarks and the Baseline Profile generator
├── rust/                 cargo workspace: cgat-core, cgat-ffi, fuzz targets (doc 08)
└── _shared/              these docs
```

### What each path may load

| | Router path | App UI path |
|---|---|---|
| Entry | `RouterActivity` (VIEW http/https) | `MainActivity`, `VerdictActivity`, the `entry/` activities |
| Loads | `:engine`, one settings snapshot, the forwarding intent; `AfterHandOff` once `startActivity` has returned | Everything in `:shared` |
| Never loads | Compose, Navigation, ViewModels, OkHttp, the Keystore, the trusted-list database; Firebase and WorkManager before hand-off | Nothing barred; network only through `Fetcher` |
| Network | None. The trusted-list lookup and the outside lookups run in `VerdictActivity`, off the main thread | Lookups, list update |
| Ends with | Exactly one of forward or start `VerdictActivity` (SEC-20), then `finish()` | Normal back navigation; `VerdictActivity` forwards without a frame when the trusted list hits |

### Sketches

```kotlin
// androidApp: the whole DI "framework"
class AppGraph(private val app: Application) {
    val appScope by lazy { CoroutineScope(SupervisorJob() + Dispatchers.Default) } // lazy, so a safe tap never builds it
    // the adapter opens the list file and hands the engine a file descriptor (PRIV-4, RUST-15); verify: file name
    val checker: LinkChecker by lazy { EngineLinkChecker(File(app.noBackupFilesDir, "blocklist.bin")) }
    val settings: SettingsRepository by lazy { SettingsRepository(createSettingsStore(app)) }
    val trusted: TrustedSitesRepository by lazy { TrustedSitesRepository(AndroidSQLiteDriver(), KeystoreSiteHasher()) } // verify: driver and file path API
    val fetcher: Fetcher by lazy { OkHttpFetcher(signedHosts) } // PRIV-10 enforces the list inside the client; verify: where signedHosts is loaded
}

// shared/commonMain: a screen's ViewModel
class HomeViewModel(private val settings: SettingsRepository) : ViewModel() {
    val uiState: StateFlow<HomeUiState> = settings.flow
        .map(::toUiState)
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), HomeUiState.Loading)
    fun onManualCheck(text: String) { /* launch in viewModelScope; result becomes state */ }
}
```

```sql
CREATE TABLE IF NOT EXISTS trusted (
  hash        BLOB NOT NULL PRIMARY KEY CHECK (length(hash) = 16), -- keyed HMAC-SHA-256, truncated
  expires_day INTEGER  -- days since epoch; NULL = until the person removes it
) WITHOUT ROWID;
```

The plan fixes the key and the table shape; the `expires_day` column is our call, and ARCH-13's eviction order uses it. Its privacy cost is in Open questions.

### What the iOS app reuses

| Shared now (`commonMain`) | Android-only, rewritten for iOS |
|---|---|
| All screens, theme, strings, fonts | Router activity, intents, browser role, share and text-selection entry points |
| ViewModels, routes, back stack | Overlay protection, Recents and clipboard flags |
| Domain types, repositories, lookup logic, list-update steps | WorkManager scheduling, Keystore hashing, OkHttp (`NSURLSession` there) |
| `LinkChecker`, `Fetcher`, `SiteHasher` interfaces | JNI wrapper in `:engine` (a C header through cinterop there), Firebase |

Navigation 3 route keys must be registered for polymorphic serialization on non-JVM targets, so kotlinx-serialization arrives with the iOS target, not before.

## How we check it

| Rule | Check | When |
|---|---|---|
| ARCH-1 | Router cold-start benchmark (PERF-5, doc 03). Candidate: a device test that sends a safe link and asserts no class from ARCH-1's barred list is loaded before hand-off. Prototype measurement on API 30 and up: `AfterHandOff`'s two jobs finish before the process is frozen. SEC-20's device tests cover the failure path | None yet for class loading; the freeze measurement once, in the prototype |
| ARCH-3, ARCH-5 | `:shared` and `:engine` build with no project dependencies | Every build |
| ARCH-4 | `commonMain` compiles with no Android import (the compiler enforces it); review that platform pieces arrive as parameters | Every build; every pull request |
| ARCH-6 | Source scan for `androidx.compose` imports under `domain/` and `data/` | None yet; add to the banned-call scan in doc 10 |
| ARCH-7 to ARCH-9 | Code review; ViewModel tests assert on `uiState.value` in `commonTest` | Every pull request |
| ARCH-10 | Device test: kill the process on a second-level screen, relaunch, back stack is restored | None yet |
| ARCH-12 | Router benchmark with settings read included (PERF-8); SEC-20's corrupt-settings device test | Before release |
| ARCH-13 | Repository test on a device: insert, look up, expire, clear; at the cap the smallest `expires_day` goes and a NULL-expiry row stays; file holds no readable name (plan's memory tests) | Every release |
| ARCH-14 | PRIV-10's checks (client configuration, a host outside the list is refused) and the network test through a proxy (doc 10) | Every release |
| ARCH-15 | Review; tests inject a `TestDispatcher` | Every pull request |
| ARCH-16 | PRIV-1's checks in doc 05; forced-crash test (doc 07) | Every release |

## Open questions

### Changes to the plan
- ARCH-1 with PERF-6: the router no longer looks up the trusted list. `VerdictActivity` does it off the main thread, and the plan's 300 ms sheet rule, 2 s engine limit and 3 s lookup budget are enforced there. The owner approved it on 2026-12-03 (doc 03).
- ARCH-1: `AfterHandOff` runs two jobs after the router has handed off (start reports, enqueue the list update). If Android freezes the process first, both move to the next time a screen opens.
- ARCH-13: an `expires_day` column on disk. The plan says the time of a visit is never remembered, and the day of the check can be worked out from this column.
- ARCH-13: the cap is written as 10,000 (the plan also says 2,000), the row with the smallest `expires_day` is evicted in place of the plan's "oldest dropped first", and rows the person trusted are never evicted.
- ARCH-16: the link travels in one intent extra and lives in the verdict ViewModel, a reading of the plan's "never copy the link anywhere". PRIV-1 in doc 05 owns it.

### Open decisions
- Is this module and package tree the structure you want built? In particular: one `VerdictActivity` for checking, warning, block and "new or flagged", which also hosts help and contacts when they open from a warning (our call).
- Manual DI: Google's manual-DI page says to prefer Hilt "when possible" and its recommendations page lists WorkManager and several ViewModels as reasons for Hilt. We decline because Hilt cannot serve `:shared`; no source in the notes measures its startup cost. Accept?
- Framework SQLite driver against Google's `BundledSQLiteDriver` recommendation: accept the device's SQLite version for one table in exchange for no extra native library?
- Back stack saved by a hand-written `Saver`, or accept kotlinx-serialization now and use `rememberNavBackStack`?
- Trusted-list cap: 10,000 or 2,000? The plan says both. ARCH-13 uses 10,000 until you answer, and the plan is then fixed to match. Also confirm that a list full of person-trusted rows stops remembering new sites, which follows from never evicting them.
- `expires_day` stores a day, not a timestamp, but the day of the check can still be worked out from it (30 or 3 days earlier), and the plan says the time of a visit is never remembered. Is day precision acceptable?
- Where the lookups run and what the router may wait for: doc 03 owns the router's thread model (PERF-6).

### Verify in the first prototype build
- On API 30 and up, whether `AfterHandOff`'s two jobs complete before the cached process is frozen (ARCH-1).
- How the link reaches `VerdictActivity`: decided in PRIV-1 (doc 05), with its tests there and in LEAK-7 (doc 04).
- DataStore against `SharedPreferences`: doc 03 owns the measurement and the choice (decides ARCH-12).
- Navigation 3 on Compose Multiplatform 1.12.2: process-death restore with a plain back stack, predictive back with no extra code, and `lifecycle-viewmodel-navigation3` scoping.
- `androidx.sqlite` 2.7.1 with `AndroidSQLiteDriver`: `WITHOUT ROWID` and a `BLOB` primary key on an API 29 device (the notes could not confirm the SQLite version shipped on API 29).
- OkHttp 5.5.1 negotiates HTTP/2 with both DNS services and adds no cookie or cache by default (PRIV-10 owns the configuration).
- A class in `shared` `data/` loaded by the router pulls in no Compose class.

## Sources
- [Android architecture recommendations](https://developer.android.com/topic/architecture/recommendations)
- [Android Kotlin Multiplatform overview and library table](https://developer.android.com/kotlin/multiplatform)
- [Manual dependency injection](https://developer.android.com/training/dependency-injection/manual)
- [Coroutines best practices](https://developer.android.com/kotlin/coroutines/coroutines-best-practices), [StateFlow and SharedFlow](https://developer.android.com/kotlin/flow/stateflow-and-sharedflow)
- [Navigation 3 in Compose Multiplatform](https://kotlinlang.org/docs/multiplatform/compose-navigation-3.html)
- [DataStore for KMP](https://developer.android.com/kotlin/multiplatform/datastore), [SQLite for KMP](https://developer.android.com/kotlin/multiplatform/sqlite)
- [Ktor client engines](https://ktor.io/docs/client-engines.html)
- [AGP 9 migration for KMP](https://kotlinlang.org/docs/multiplatform/multiplatform-project-agp-9-migration.html)
- The build plan, both tabs (not in this repository)
- Quotes: `research_notes/Cgat Android foundation 2026/kmp_architecture_build.md` (sections 1 to 8) and `compose_ui_build_gaps.md` (sections 5 and 6).
