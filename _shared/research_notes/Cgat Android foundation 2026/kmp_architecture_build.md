# KMP + Compose Multiplatform Android-first foundation: architecture, modules, libraries, UI platform requirements (as of 2026-11-29)

Method note: versions below were read directly from Maven metadata (repo1.maven.org and dl.google.com/dl/android/maven2) on 2026-11-29. "Stable" means the last version without alpha/beta/rc/eap in its name. Doc quotes were read from official pages on the same day. Items marked INFERENCE are mine. Items marked UNCONFIRMED come from my background knowledge and were not verified against a fetched source this session. I used about 22 tool calls, over the suggested 15, so several secondary topics are thin; see each Gaps list.

Maven metadata used (cite as [Maven Central](https://repo1.maven.org/maven2/) / [Google Maven](https://dl.google.com/dl/android/maven2/)): `<group path>/<artifact>/maven-metadata.xml`.

## Version table (verified 2026-11-29)

| Artifact | Latest stable | Latest pre-release | Source |
|---|---|---|---|
| Kotlin (kotlin-stdlib) | 2.4.21 | 2.5.0-RC2 | [Maven](https://repo1.maven.org/maven2/org/jetbrains/kotlin/kotlin-stdlib/maven-metadata.xml) |
| AGP | 9.5.3 | 9.6.0-alpha07 | [Google Maven](https://dl.google.com/dl/android/maven2/com/android/tools/build/gradle/maven-metadata.xml) |
| Compose Multiplatform Gradle plugin | 1.12.2 | 1.13.0-rc01 | [Maven](https://repo1.maven.org/maven2/org/jetbrains/compose/compose-gradle-plugin/maven-metadata.xml) |
| JetBrains Material3 (org.jetbrains.compose.material3) | no plain stable above 1.9.0 in the filter; 1.12.0-alpha03 is what CMP 1.12.0 lists | 1.13.0-rc01 | [Maven](https://repo1.maven.org/maven2/org/jetbrains/compose/material3/material3/maven-metadata.xml); [CMP 1.12.0 release](https://github.com/JetBrains/compose-multiplatform/releases/tag/v1.12.0) says "Material3 is listed at 1.12.0-alpha03" (via fetch summary) |
| androidx Material3 (Android only) | 1.5.0 | 1.6.0-alpha01 | [Google Maven](https://dl.google.com/dl/android/maven2/androidx/compose/material3/material3/maven-metadata.xml) |
| androidx Compose BOM | 2026.11.01 | n/a | [Google Maven](https://dl.google.com/dl/android/maven2/androidx/compose/compose-bom/maven-metadata.xml) |
| Navigation 3 (androidx, `navigation3-runtime/ui`) | 1.2.2 | 1.3.0-alpha05 | [Google Maven](https://dl.google.com/dl/android/maven2/androidx/navigation3/navigation3-ui-android/maven-metadata.xml); [KMP page](https://developer.android.com/kotlin/multiplatform) lists "1.2.2 - 1.3.0-alpha05" dated Nov 18, 2026 |
| Navigation 3 (JetBrains `org.jetbrains.androidx.navigation3:navigation3-ui`) | 1.2.0 | none newer | [Maven](https://repo1.maven.org/maven2/org/jetbrains/androidx/navigation3/navigation3-ui/maven-metadata.xml) |
| Navigation Compose 2.x (androidx / JetBrains) | 2.10.2 / 2.10.0 | none | [Google Maven](https://dl.google.com/dl/android/maven2/androidx/navigation/navigation-compose/maven-metadata.xml), [Maven](https://repo1.maven.org/maven2/org/jetbrains/androidx/navigation/navigation-compose/maven-metadata.xml) |
| lifecycle-viewmodel-navigation3 (androidx / JetBrains) | 2.11.1 / 2.11.0 | 2.12.0-alpha06 (androidx) | [Google Maven](https://dl.google.com/dl/android/maven2/androidx/lifecycle/lifecycle-viewmodel-navigation3-android/maven-metadata.xml), [Maven](https://repo1.maven.org/maven2/org/jetbrains/androidx/lifecycle/lifecycle-viewmodel-navigation3/maven-metadata.xml) |
| JetBrains lifecycle-viewmodel-compose | 2.11.0 | none | [Maven](https://repo1.maven.org/maven2/org/jetbrains/androidx/lifecycle/lifecycle-viewmodel-compose/maven-metadata.xml) |
| Material3 Adaptive (androidx / JetBrains) | 1.3.0 / 1.3.0 | 1.4.0-alpha03 / 1.4.0-alpha01 | [Google Maven](https://dl.google.com/dl/android/maven2/androidx/compose/material3/adaptive/adaptive/maven-metadata.xml), [Maven](https://repo1.maven.org/maven2/org/jetbrains/compose/material3/adaptive/adaptive/maven-metadata.xml) |
| androidx.datastore (preferences, preferences-core) | 1.3.0 | none | [Google Maven](https://dl.google.com/dl/android/maven2/androidx/datastore/datastore-preferences/maven-metadata.xml) |
| androidx.sqlite / sqlite-bundled | 2.7.1 | 2.8.0-alpha04 | [Google Maven](https://dl.google.com/dl/android/maven2/androidx/sqlite/sqlite-bundled/maven-metadata.xml) |
| Room (`androidx.room`) | 2.8.5 | none | [Google Maven](https://dl.google.com/dl/android/maven2/androidx/room/room-runtime/maven-metadata.xml) |
| Room 3 (`androidx.room3`) | 3.0.3 | 3.1.0-alpha04 | [Google Maven](https://dl.google.com/dl/android/maven2/androidx/room3/room3-runtime/maven-metadata.xml) |
| SQLDelight runtime | 2.4.1 | none | [Maven](https://repo1.maven.org/maven2/app/cash/sqldelight/runtime/maven-metadata.xml) |
| Koin core / annotations | 4.2.2 | 4.3.0-Beta1 | [Maven](https://repo1.maven.org/maven2/io/insert-koin/koin-core/maven-metadata.xml) |
| Metro runtime (`dev.zacsweers.metro`) | 1.6.0 | none | [Maven](https://repo1.maven.org/maven2/dev/zacsweers/metro/runtime/maven-metadata.xml) |
| kotlin-inject runtime | 0.9.0 | none | [Maven](https://repo1.maven.org/maven2/me/tatarka/inject/kotlin-inject-runtime/maven-metadata.xml) |
| Hilt (`com.google.dagger:hilt-android`) | metadata not returned by my query (path probably differs); not verified | n/a | gap |
| multiplatform-settings (russhwolf) | 1.3.0 | none | [Maven](https://repo1.maven.org/maven2/com/russhwolf/multiplatform-settings/maven-metadata.xml) |
| Ktor client core / OkHttp engine | 3.6.2 | none | [Maven](https://repo1.maven.org/maven2/io/ktor/ktor-client-core/maven-metadata.xml) |
| OkHttp | 5.5.1 | none | [Maven](https://repo1.maven.org/maven2/com/squareup/okhttp3/okhttp/maven-metadata.xml) |
| Cronet embedded | 500.1.0 | none | [Google Maven](https://dl.google.com/dl/android/maven2/org/chromium/net/cronet-embedded/maven-metadata.xml) |
| kotlinx-coroutines | 1.11.0 | none | [Maven](https://repo1.maven.org/maven2/org/jetbrains/kotlinx/kotlinx-coroutines-core/maven-metadata.xml) |
| kotlinx-serialization-json | 1.13.0 | none | [Maven](https://repo1.maven.org/maven2/org/jetbrains/kotlinx/kotlinx-serialization-json/maven-metadata.xml) |
| KSP | 2.3.14 | none | [Maven](https://repo1.maven.org/maven2/com/google/devtools/ksp/symbol-processing-api/maven-metadata.xml) |
| WorkManager | 2.12.0 | none | [Google Maven](https://dl.google.com/dl/android/maven2/androidx/work/work-runtime/maven-metadata.xml) |
| activity-compose | 1.13.0 | 1.14.0-alpha03 | [Google Maven](https://dl.google.com/dl/android/maven2/androidx/activity/activity-compose/maven-metadata.xml) |
| androidx.window | 1.5.1 | 1.6.0-alpha05 | [Google Maven](https://dl.google.com/dl/android/maven2/androidx/window/window/maven-metadata.xml) |
| core-splashscreen | 1.2.0 | none | [Google Maven](https://dl.google.com/dl/android/maven2/androidx/core/core-splashscreen/maven-metadata.xml) |
| profileinstaller / Baseline Profile Gradle plugin | 1.4.1 / 1.5.0 | 1.6.0-alpha02 (plugin) | [Google Maven](https://dl.google.com/dl/android/maven2/androidx/profileinstaller/profileinstaller/maven-metadata.xml) |
| Compose Hot Reload Gradle plugin | 1.3.0 | none | [Maven](https://repo1.maven.org/maven2/org/jetbrains/compose/hot-reload/org.jetbrains.compose.hot-reload.gradle.plugin/maven-metadata.xml) |

Discrepancies to flag for the writer:
- The user's project uses Compose Multiplatform 1.12.2 while Maven already has 1.13.0-rc01 (pre-release; not a recommendation to upgrade).
- JetBrains' Navigation 3 doc page documents `navigation3-ui` 1.1.1 and `lifecycle-viewmodel-navigation3` 2.10.0, but Maven has 1.2.0 and 2.11.0. The doc page is stale on versions; trust Maven. [Source](https://kotlinlang.org/docs/multiplatform/compose-navigation-3.html)
- Google's KMP table lists lifecycle 2.11.1 (androidx) while the user's JetBrains-published lifecycle is 2.11.0; JetBrains artifacts lag androidx by about one patch.

## 1. Project structure (AGP 9, androidApp + shared KMP library)

### Takeaway
JetBrains requires the split the project already has: with AGP 9, KMP can no longer share a module with `com.android.application`/`com.android.library`, so a thin `androidApp` plus a `com.android.kotlin.multiplatform.library` shared module is the supported layout. For about ten screens, one shared module (not core/feature modules) is enough; keep layering by package.

### Cited Findings
- AGP 9 breaks KMP plus legacy Android plugins in one module. "With AGP 9.0, these plugins are no longer compatible with KMP, so you need to migrate to the new Android-KMP library plugin built specifically for KMP." — [JetBrains AGP 9 migration](https://kotlinlang.org/docs/multiplatform/multiplatform-project-agp-9-migration.html) (via fetch summary; the quote is as the summarizer reported it)
- Module roles: `androidApp` holds the entry point (`MainActivity`), applies `com.android.application` and depends on the shared module. The shared module holds shared code and `expect`/`actual` declarations and uses `com.android.kotlin.multiplatform.library`. — [JetBrains AGP 9 migration](https://kotlinlang.org/docs/multiplatform/multiplatform-project-agp-9-migration.html)
- Shared module DSL: `androidLibrary { namespace = ...; compileSdk = ...; compilerOptions { jvmTarget.set(JvmTarget.JVM_11) }; androidResources { enable = true } }`. Namespaces of app and library must differ. Gradle 9.1.0+ and AGP 9.0.0+ required. — [same](https://kotlinlang.org/docs/multiplatform/multiplatform-project-agp-9-migration.html)
- No build variants in the new plugin: `debugImplementation(libs.compose.uiTooling)` becomes `androidRuntimeClasspath(libs.compose.uiTooling)`. — [same](https://kotlinlang.org/docs/multiplatform/multiplatform-project-agp-9-migration.html)
- Legacy variant API removal: "The legacy APIs will be removed in AGP 10, expected in the second half of 2026" (summarizer's wording; AGP 10 not seen on Maven, latest is 9.6.0-alpha07, so this date has slipped or is wrong). — [same](https://kotlinlang.org/docs/multiplatform/multiplatform-project-agp-9-migration.html); Maven shows no AGP 10 artifact.
- Source-set renames for the KMP Android library: `src/main` to `src/androidMain`, `src/test` to `src/androidHostTest`, `src/androidTest` to `src/androidDeviceTest`; host and device tests must be enabled with `withHostTest {}` and `withDeviceTest {}`. — JetBrains kotlin-agent-skills agp9-migration SKILL.md (kotlin-agent-skills 1.1.0, `skills/kotlin-tooling-agp9-migration/SKILL.md`) (local skill file, author JetBrains)
- Known gotchas in the new plugin: BuildConfig is unavailable in library modules; single variant only; NDK/JNI unsupported (a Rust core via generated bindings that ships `.so` files needs a separate `com.android.library` module or must live in `androidApp`); Compose resources crash without `androidResources { enable = true }`; consumer ProGuard rules are dropped unless set via `consumerProguardFiles.add(...)`; KSP needs 2.3.1+. — same SKILL.md (kotlin-agent-skills 1.1.0, `skills/kotlin-tooling-agp9-migration/SKILL.md`)
- AGP 9 enables built-in Kotlin: remove `org.jetbrains.kotlin.android` from app modules; `kapt` plugin is incompatible (use KSP or `com.android.legacy-kapt`); JDK 17+ required; Java default moved from 8 to 11. — same SKILL.md (kotlin-agent-skills 1.1.0, `skills/kotlin-tooling-agp9-migration/SKILL.md`)
- AGP 9 changed property defaults, e.g. `android.r8.strictFullModeForKeepRules` now true, `android.defaults.buildfeatures.resvalues` now false, `android.sdk.defaultTargetSdkToCompileSdkIfUnset` now true. — same SKILL.md (kotlin-agent-skills 1.1.0, `skills/kotlin-tooling-agp9-migration/SKILL.md`)
- Google says for small apps, data and UI layers can be packages rather than modules: "In small apps, you can choose to place data layer types in a `data` package or module." and the same wording for `ui`. — [Android architecture recommendations](https://developer.android.com/topic/architecture/recommendations)
- Where Compose UI lives: Google's KMP page says "With JetBrains' Compose Multiplatform (CMP), developers can also share UI across platforms" and that previews work from commonMain: "Previews for Jetpack Compose are also available for JetBrains' Compose Multiplatform from the `commonMain` source set." — [Android KMP](https://developer.android.com/kotlin/multiplatform)
- Variant if native UI is wanted on iOS: split `shared` into `sharedLogic` and `sharedUI`. — agp9-migration SKILL.md (kotlin-agent-skills 1.1.0, `skills/kotlin-tooling-agp9-migration/SKILL.md`)

### Inferences
- INFERENCE: put Compose UI, ViewModels, repositories and the Rust-binding wrapper in `:shared/commonMain`; keep in `:androidApp` only `Application`, `MainActivity`, manifest, launcher resources, WorkManager/Keystore/default-browser glue that cannot be in a library (default-browser role and intent filters must be in the app manifest anyway). Android-only pieces that are pure code can live in `:shared/androidMain` behind interfaces.
- INFERENCE: no core/feature split for about ten screens; split only if build time hurts or a second app consumes a module. Package-by-layer (`ui/`, `data/`, `domain/` optional) matches Google's small-app note.
- INFERENCE: the Rust `.so` files and UniFFI-style bindings: because the KMP library plugin does not support NDK/JNI, packaging the native libs in `:androidApp` (jniLibs) or a plain `com.android.library` is the safe route. Not confirmed for a specific binding tool.
- INFERENCE: prefer plain interfaces in commonMain with platform implementations injected from androidApp over `expect/actual` for classes; use `expect/actual` for tiny functions only (JetBrains' own DataStore sample uses `expect/actual` or a platform factory for creation, see section 5).

### Gaps
- JetBrains' "recommended project structure" page was not fetched; guidance on `expect/actual` vs interfaces and `jvmToolchain` choice (17 vs 21) not confirmed from an official page this session. JDK 17+ is confirmed required by AGP 9 (skill file above); JetBrains' sample uses `JvmTarget.JVM_11` for the library target.
- "Do not create core/feature modules for small apps" is not stated by Google or JetBrains as such; only the package note above.

## 2. Google's architecture guidance and KMP-ready Jetpack libraries

### Takeaway
Google recommends a UI layer (Compose, ViewModel exposing `StateFlow` `uiState`, UDF, `collectAsStateWithLifecycle`), a data layer with repositories (even for one source), and an optional domain layer ("recommended in big apps"). Manual DI is explicitly acceptable for simple apps. Several Jetpack libraries are KMP-ready for Android and iOS.

### Cited Findings
- Data layer: "Create repositories even if they contain only a single data source." — [recommendations](https://developer.android.com/topic/architecture/recommendations)
- UI components must not touch data sources directly: "Make sure components in the UI layer such as composables or ViewModels don't interact directly with a data source. Examples of data sources include: Databases, DataStore, SharedPreferences..." — [recommendations](https://developer.android.com/topic/architecture/recommendations)
- Domain layer: "Recommended in big apps"; use it "if you need to reuse business logic ... across multiple ViewModels, or you want to simplify the business logic complexity of a particular ViewModel". — [recommendations](https://developer.android.com/topic/architecture/recommendations)
- UDF: "ViewModels expose UI state using the observer pattern and receive actions from the UI through method calls." — [recommendations](https://developer.android.com/topic/architecture/recommendations)
- Lifecycle-aware collection: "Collect UI state from the UI using ... `collectAsStateWithLifecycle`." — [recommendations](https://developer.android.com/topic/architecture/recommendations)
- Do not send events from ViewModel to UI: "Process the event immediately in the ViewModel and cause a state update with the result of handling the event." — [recommendations](https://developer.android.com/topic/architecture/recommendations)
- ViewModel rules: independent of Android lifecycle ("Don't pass `Activity`, `Context`, or `Resources` as a dependency"); screen-level only; no `AndroidViewModel`; a single `uiState` as `StateFlow`, built with `stateIn(... WhileSubscribed(5_000) ...)` for streams, or `MutableStateFlow` exposed read-only for simple cases. — [recommendations](https://developer.android.com/topic/architecture/recommendations)
- Navigation: "Use a single-activity application ... Use Navigation 3 to navigate between screens". — [recommendations](https://developer.android.com/topic/architecture/recommendations)
- DI: "Use dependency injection ... mainly constructor injection when possible." Hilt row: "Use Hilt or manual dependency injection in simple apps. Use Hilt if your project is complex enough---for example ... Multiple screens with ViewModels; Uses WorkManager; Has ViewModels scoped to the navigation back stack." — [recommendations](https://developer.android.com/topic/architecture/recommendations)
- Scope containers sparingly: "Scope to a dependency container when the type contains mutable data that needs to be shared or the type is expensive to initialize and is widely used in the app." — [recommendations](https://developer.android.com/topic/architecture/recommendations)
- Performance: R8 full mode "Strongly recommended"; Baseline Profiles and Startup Profiles "Strongly recommended" ("significantly reduces startup latency"); Macrobenchmark "Strongly recommended". — [recommendations](https://developer.android.com/topic/architecture/recommendations)
- Testing: prefer fakes to mocks; assert on `StateFlow.value`. — [recommendations](https://developer.android.com/topic/architecture/recommendations)
- Official KMP position: "Kotlin Multiplatform (KMP) is officially supported by Google for sharing business logic between Android and iOS. Kotlin Multiplatform is stable and production-ready." — [Android KMP](https://developer.android.com/kotlin/multiplatform)
- Jetpack libraries with KMP support (table dated Nov 2026): annotation 1.11.0, collection 1.7.0, compose runtime 1.13.0, datastore 1.3.0, lifecycle/viewModel/viewModel-compose 2.11.1, navigation 2.10.2, navigation3 1.2.2, navigationevent 1.2.0, paging 3.5.3, room 2.8.5 (Android, iOS, JVM; no Web), savedstate 1.5.0, sqlite 2.7.1. Compose, viewModel-compose, navigation, navigation3, navigationevent have iOS built by JetBrains; the others have iOS built by Android. — [Android KMP](https://developer.android.com/kotlin/multiplatform)
- Tiering: "Tier 1: Android, JVM, iOS ... fully tested in CI". — [Android KMP](https://developer.android.com/kotlin/multiplatform)
- Not in the table: WorkManager (Android-only; fine since background work is Android-only here), Hilt (Android-only).

### Inferences
- INFERENCE: because the table lists no KMP DI and Google's text allows manual DI for simple apps, a hand-written `AppContainer` (constructor injection, lazily created singletons) is within Google's guidance for this app. Google's counter-trigger for Hilt (WorkManager, back-stack-scoped ViewModels) applies on paper, but Hilt cannot run in `commonMain`, so it only fits androidApp-only wiring.
- INFERENCE: the Google ViewModel recommendation holds in commonMain using JetBrains' `lifecycle-viewmodel-compose` 2.11.0 and `collectAsStateWithLifecycle` (androidx.lifecycle.compose, KMP).

### Gaps
- Google's "Guide to app architecture" main page (topic/architecture) was not fetched; only the recommendations page. `SavedStateHandle` guidance not fetched. Coroutines best-practices page not fetched (see section 7).

## 3. Navigation

### Takeaway
Navigation 3 is stable (1.2.2 on Google Maven) and Google now tells new multi-screen apps to use it. Compose Multiplatform supports it on Android, iOS, desktop and web via `org.jetbrains.androidx.navigation3:navigation3-ui` 1.2.0. For about ten screens a user-owned back stack is small and fits; Navigation Compose 2.10.x multiplatform remains the lower-risk, older alternative.

### Cited Findings
- Google: "Use Navigation 3 to navigate between screens and deep link to your app if your app has more than one screen." — [recommendations](https://developer.android.com/topic/architecture/recommendations)
- Navigation 3 in CMP: support starts with CMP 1.10; "supports adopting Navigation 3 in multiplatform projects for all supported platforms"; supported platforms are Android, iOS, desktop and web. Only `navigation3-ui` has a CMP implementation; `navigation3-common` arrives transitively. — [JetBrains Nav3 doc](https://kotlinlang.org/docs/multiplatform/compose-navigation-3.html) (via fetch summary)
- Design: "User-owned back stack. Instead of operating a single library back stack, you create and manage a `SnapshotStateList` of states, which the UI observes directly." and "it's easier to see Navigation 3 as a new library than a new version of the existing library, so it's less of a migration and more of a rewrite." — [JetBrains Nav3 doc](https://kotlinlang.org/docs/multiplatform/compose-navigation-3.html)
- Non-JVM serialization caveat (relevant to the later iOS app): Navigation 3 "relies on reflection-based serialization, which is not available when you target non-JVM platforms like iOS"; destination keys must be registered via polymorphic serialization (`SavedStateConfiguration` with `polymorphic(NavKey::class) { subclass(...) }`). This implies kotlinx-serialization plugin and `NavKey` routes `@Serializable`. — [JetBrains Nav3 doc](https://kotlinlang.org/docs/multiplatform/compose-navigation-3.html)
- ViewModel + adaptive artifacts for Nav3: `org.jetbrains.androidx.lifecycle:lifecycle-viewmodel-navigation3` and `org.jetbrains.compose.material3.adaptive:adaptive-navigation3`. — [JetBrains Nav3 doc](https://kotlinlang.org/docs/multiplatform/compose-navigation-3.html) (versions on that page are stale; Maven shows lifecycle-viewmodel-navigation3 2.11.0)
- Google's Nav3 skill (updated 2026-11-19) covers: basic, saveable back stack, entryProvider DSL, multiple back stacks, dialog and bottom-sheet scenes, list-detail scenes, deep links, conditional navigation, results, modular Hilt/Koin recipes. — navigation-3 SKILL.md (android-skills 1.0.24, `navigation/navigation-3/SKILL.md`)
- Predictive back: Android 16 enables system back animations by default for apps targeting 36: "predictive back system animations (back-to-home, cross-task, and cross-activity) are enabled by default. Additionally, `onBackPressed` is not called and `KeyEvent.KEYCODE_BACK` is not dispatched anymore." Opt-out is `android:enableOnBackInvokedCallback="false"`. — [Android 16 behavior changes (targeting 36)](https://developer.android.com/about/versions/16/behavior-changes-16)
- NavigationEvent (back/predictive back dispatch) is itself KMP: navigationevent 1.2.0 listed with JetBrains iOS builds. — [Android KMP](https://developer.android.com/kotlin/multiplatform); local guide: navigation-event SKILL.md (android-skills 1.0.24, `navigation/navigation-event/SKILL.md`) (not read in detail)
- The JetBrains Nav3 page does not mention predictive back (only browser history, CMP-8924). — [JetBrains Nav3 doc](https://kotlinlang.org/docs/multiplatform/compose-navigation-3.html)

### Inferences
- INFERENCE: with Nav3, per-screen ViewModel scoping comes from the `lifecycle-viewmodel-navigation3` entry decorators; process-death restore needs the saveable back stack (`rememberNavBackStack`) with `@Serializable` keys. Use `NavigationSuiteScaffold` only if top-level tabs exist.
- INFERENCE: Nav3 on Android uses androidx artifacts when the project depends on the JetBrains artifacts (JetBrains' packaging wraps Android artifacts); see [packaging note](https://kotlinlang.org/docs/multiplatform/compose-multiplatform-jetpack-libraries.html), referenced but not fetched.
- INFERENCE: 1.3.0-alpha05 is a pre-release; stay on 1.2.x.

### Gaps
- Predictive back inside Nav3 on CMP Android: whether it works with no extra code in CMP 1.12 was not confirmed. iOS back-swipe behaviour of Nav3 not confirmed.
- The earlier "org.jetbrains.androidx.navigation3:navigation3-runtime" path returned no Maven metadata; only `-ui` exists as a JetBrains artifact (consistent with the doc).

## 4. Dependency injection

### Takeaway
Google allows manual constructor injection for simple apps. If a framework is wanted: Metro (compile-time compiler plugin, KMP) or kotlin-inject (KSP, compile-time) avoid runtime reflection/DSL cost; Koin 4.x is runtime and KMP-friendly but I could not verify its startup claims; Hilt is Android-only.

### Cited Findings
- Google: "Use Hilt or manual dependency injection in simple apps." — [recommendations](https://developer.android.com/topic/architecture/recommendations)
- Metro: "draws heavy inspiration from Dagger, Anvil, and Kotlin-Inject" and is "implemented as a compiler plugin"; "The compiler plugin itself supports all multiplatform project types"; warns "Kotlin compiler plugins are not a stable API"; the page states no runtime-size or startup numbers. — [Metro docs](https://zacsweers.github.io/metro/latest/) (community project, by Zac Sweers; via fetch summary)
- Metro latest on Maven is 1.6.0 (1.5.0 to 1.6.0 recent). — [Maven](https://repo1.maven.org/maven2/dev/zacsweers/metro/runtime/maven-metadata.xml)
- Koin: latest stable 4.2.2; 4.3.0-Beta1 pre-release; modules `koin-core`, `koin-compose-viewmodel` exist. — [Maven](https://repo1.maven.org/maven2/io/insert-koin/koin-core/maven-metadata.xml), [Maven](https://repo1.maven.org/maven2/io/insert-koin/koin-compose-viewmodel/maven-metadata.xml)
- kotlin-inject: latest 0.9.0 (still 0.x). — [Maven](https://repo1.maven.org/maven2/me/tatarka/inject/kotlin-inject-runtime/maven-metadata.xml)
- Google's Nav3 skill ships a Koin modular recipe and a Hilt recipe. — navigation-3 SKILL.md (android-skills 1.0.24, `navigation/navigation-3/SKILL.md`)

### Inferences
- INFERENCE (trade-offs, not measured):
  - Manual container: zero library size, zero init cost beyond what you write; best fit for about ten screens. Cost: ViewModel factories are hand-written (`viewModelFactory { initializer { ... } }` from lifecycle-viewmodel is KMP).
  - Metro: generated code at compile time, no reflection; adds a compiler plugin that must track Kotlin versions (the Kotlin 2.4.21 here vs Metro 1.6.0 compatibility was not checked). Small runtime.
  - Koin: runtime resolution through a DSL; UNCONFIRMED claims about startup overhead. Koin 4.3.0 is only Beta.
  - kotlin-inject: KSP, compile-time, 0.x maturity; adds KSP to the build.
  - Hilt: Android-only, kapt-era history (Hilt 2.5x supports KSP); cannot be used from commonMain, so it conflicts with the later iOS app.

### Gaps
- Koin's docs page returned empty in my fetch; its startup and KMP claims are unverified. No official or measured startup numbers for any DI library were found. Metro/Kotlin-2.4.21 compatibility not verified. Hilt version not retrieved.

## 5. Settings storage

### Takeaway
DataStore Preferences 1.3.0 is the Google-recommended, KMP-ready option (only Preferences DataStore is supported in KMP). For a few booleans/strings, SharedPreferences remains simplest and lightest on Android; multiplatform-settings is a thin wrapper over it.

### Cited Findings
- "Only DataStore Preferences is supported in KMP projects." and "DataStore supports KMP in versions 1.1.0 and higher (`PreferencesFileSerializer` requires 1.2.0 or higher)." — [Android DataStore KMP](https://developer.android.com/kotlin/multiplatform/datastore)
- Dependencies for common code: `androidx.datastore:datastore-core:1.3.0` and `datastore-preferences-core:1.3.0`. — [same](https://developer.android.com/kotlin/multiplatform/datastore)
- The platform piece is the only per-platform part: "This is the only part of the API that is required to be in the specific platform source sets due to the differences in file system APIs." Android: `FileStorage(PreferencesFileSerializer) { context.filesDir.resolve("dice.preferences_pb") }`. — [same](https://developer.android.com/kotlin/multiplatform/datastore)
- Singleton requirement is implied by the factory comment: "Gets the singleton DataStore instance, creating it if necessary." — [same](https://developer.android.com/kotlin/multiplatform/datastore)
- Google lists SharedPreferences among data sources to hide behind repositories, i.e. still acceptable. — [recommendations](https://developer.android.com/topic/architecture/recommendations)
- multiplatform-settings (community, russhwolf) latest 1.3.0. — [Maven](https://repo1.maven.org/maven2/com/russhwolf/multiplatform-settings/maven-metadata.xml)

### Inferences
- INFERENCE: DataStore needs coroutines and protobuf-free Preferences serializer (datastore-preferences-core); first read is asynchronous and does file I/O, so reading a boolean needed at cold start (e.g. onboarding done) needs to be kept off the first frame or preloaded. No official startup numbers found.
- INFERENCE: for iOS later, DataStore is the only one of the three that is Google-supported on iOS. SharedPreferences is Android-only.

### Gaps
- UNCONFIRMED: size cost of datastore-preferences-core (kotlin-protobuf-free, but adds okio and datastore-core to the APK); not measured. Startup/IO cost not documented in the pages read. Google's "SharedPreferences vs DataStore" recommendation page (topic/libraries/architecture/datastore) was not fetched.

## 6. SQLite (single WITHOUT ROWID table, 10,000 rows)

### Takeaway
Google recommends `BundledSQLiteDriver`, but on Android you can use the framework driver (`AndroidSQLiteDriver`, no extra native library). For one table the lightest correct option is raw `androidx.sqlite` with the driver API and no Room; Room (2.8.5, or the new Room 3.0.3) adds KSP and size.

### Cited Findings
- KMP status: "`androidx.sqlite` supports KMP in version 2.5.0 and higher." Latest 2.7.1. — [Android SQLite KMP](https://developer.android.com/kotlin/multiplatform/sqlite)
- Drivers table: `AndroidSQLiteDriver` (artifact `androidx.sqlite:sqlite-framework`, Android); `NativeSQLiteDriver` (sqlite-framework, iOS/Mac/Linux); `BundledSQLiteDriver` (`androidx.sqlite:sqlite-bundled`, Android, iOS, Mac, Linux, JVM). — [same](https://developer.android.com/kotlin/multiplatform/sqlite)
- Recommendation: "The recommended implementation to use is `BundledSQLiteDriver` available in `androidx.sqlite:sqlite-bundled`. It includes the SQLite library compiled from source, offering the most up-to-date version and consistency across all the supported KMP platforms." — [same](https://developer.android.com/kotlin/multiplatform/sqlite)
- Low-level API: `SQLiteDriver` / `SQLiteConnection` / `SQLiteStatement`; "you must close all prepared statements when you no longer need them." Example uses `prepare(...).use { stmt -> stmt.bindText ... stmt.step() }`. — [same](https://developer.android.com/kotlin/multiplatform/sqlite)
- Room 3: the same page links `androidx.room3.RoomDatabase` APIs (`setDriver`, `useReaderConnection`, `useWriterConnection`), and Maven shows `androidx.room3:room3-runtime` 3.0.3 stable (3.1.0-alpha04 pre-release), while the KMP library table still lists Room 2.8.5. — [Android SQLite KMP](https://developer.android.com/kotlin/multiplatform/sqlite), [Google Maven](https://dl.google.com/dl/android/maven2/androidx/room3/room3-runtime/maven-metadata.xml)
- Room KMP table row: Android, iOS, JVM only (no Web). — [Android KMP](https://developer.android.com/kotlin/multiplatform)
- KSP latest 2.3.14; AGP 9 needs KSP 2.3.1+. — [Maven](https://repo1.maven.org/maven2/com/google/devtools/ksp/symbol-processing-api/maven-metadata.xml); agp9 SKILL.md (kotlin-agent-skills 1.1.0, `skills/kotlin-tooling-agp9-migration/SKILL.md`)
- SQLDelight 2.4.1 is on Maven (community/Cash App); the sqldelight docs were not fetched. — [Maven](https://repo1.maven.org/maven2/app/cash/sqldelight/runtime/maven-metadata.xml)

### Inferences
- INFERENCE: minSdk 29 devices ship SQLite 3.28+ in the framework (UNCONFIRMED exact versions), and `WITHOUT ROWID` needs SQLite 3.8.2 or later (UNCONFIRMED version, long supported), so the framework driver supports the table. The bundled driver's benefit (newest SQLite, identical behavior on iOS) comes at the cost of shipping native SQLite per ABI.
- INFERENCE: bundled SQLite size: I did not find a published figure; commonly cited as roughly 1 MB or more per ABI before compression (UNCONFIRMED). Measure with APK Analyzer.
- INFERENCE: to keep the later iOS app, define a repository interface in commonMain and construct it with a driver argument: Android passes `AndroidSQLiteDriver`, iOS passes `NativeSQLiteDriver` or Bundled; no `expect/actual` needed.
- INFERENCE: for one 16-byte-key table, hand-written SQL via the driver API (about 60 lines) beats Room or SQLDelight in size and init cost; Room's benefits (compile-time SQL checks, Flow invalidation) matter less. If Room is chosen, Room 3 vs 2.8.5 needs a decision; the new package `androidx.room3` is not documented in what I fetched.

### Gaps
- Size of `sqlite-bundled` AAR/ABIs, Room 3 migration guidance and its KSP/Compiler requirements, SQLDelight KMP status and driver choice not verified.

## 7. HTTP client

### Takeaway
For HTTP/2 on Android, Ktor's OkHttp or Darwin engines support it; CIO does not. OkHttp 5.5.1 directly in androidMain is smaller than Ktor+OkHttp but is Android-only. Platform `HttpEngine` (API 34+) is not usable with minSdk 29 without a fallback.

### Cited Findings
- Ktor engine table: OkHttp (JVM, Android): HTTP/2 Yes; CIO (JVM, Android, Native, JS, Wasm): HTTP/2 No ("currently supports HTTP/1.x only"); Darwin (iOS etc., uses `NSURLSession`): HTTP/2 Yes; Android engine: HTTP/2 No; Java engine: Yes (Java 11+). — [Ktor client engines](https://ktor.io/docs/client-engines.html) (via fetch summary)
- Ktor 3.6.2 (OkHttp engine also 3.6.2); OkHttp 5.5.1; Cronet embedded 500.1.0; kotlinx-serialization-json 1.13.0. — [Maven](https://repo1.maven.org/maven2/io/ktor/ktor-client-core/maven-metadata.xml), [Maven](https://repo1.maven.org/maven2/com/squareup/okhttp3/okhttp/maven-metadata.xml)
- Android 16 local-network gating applies to "all networking APIs ... networking libraries like Cronet and OkHttp" (only relevant if requests hit LAN addresses). — [Android 16 behavior changes](https://developer.android.com/about/versions/16/behavior-changes-16)
- Android 17: "In a future release, we plan to deprecate the `usesCleartextTraffic` element ... migrate to using a network security configuration file." — [Android 17 behavior changes](https://developer.android.com/about/versions/17/behavior-changes-all)

### Inferences
- INFERENCE (size/startup, unmeasured): Ktor with OkHttp engine = Ktor core + OkHttp + Okio; direct OkHttp = OkHttp + Okio only (Ktor's overhead is extra classes and plugin machinery). OkHttp 5.x is itself KMP-capable only for its core with Okio (UNCONFIRMED), so for iOS later you would put an `interface` over it, with a Darwin/NSURLSession implementation, or adopt Ktor then.
- INFERENCE: to avoid cookies and cache, use `OkHttpClient` with no `CookieJar` (default none) and no `Cache`; Ktor has no cookie or cache plugin installed by default.
- INFERENCE: kotlinx-serialization adds a compiler plugin and runtime; for a handful of plain requests with tiny payloads (hash downloads), parsing bytes or lines by hand costs nothing. Needed anyway if Navigation 3 routes are `@Serializable` (see section 3).
- INFERENCE: platform `HttpEngine` is API 34+, above minSdk 29; it would need an OkHttp fallback, so it does not remove the dependency. Not verified against an official page.

### Gaps
- Platform `HttpEngine` and Cronet docs not fetched; per-engine size numbers not found; OkHttp 5 KMP/Android-specific artifact notes not fetched; square.github.io/okhttp pages not read.

## 8. Coroutines and Flow practices

### Takeaway
Google's recommendations call for coroutines and Flow between layers and `viewModelScope`+suspend functions in ViewModels. kotlinx-coroutines is at 1.11.0.

### Cited Findings
- "Use coroutines and flows ... to communicate between layers." and ViewModel: "Kotlin flows for receiving application data; `suspend` functions for performing actions using `viewModelScope`." — [recommendations](https://developer.android.com/topic/architecture/recommendations)
- StateFlow exposure with `WhileSubscribed(5_000)`. — [recommendations](https://developer.android.com/topic/architecture/recommendations)
- kotlinx-coroutines latest 1.11.0 (1.10.2 before it). — [Maven](https://repo1.maven.org/maven2/org/jetbrains/kotlinx/kotlinx-coroutines-core/maven-metadata.xml)

### Inferences
- INFERENCE / UNCONFIRMED from the dedicated page: inject dispatchers, make suspend functions main-safe, do not expose mutable types, and do not use `GlobalScope` come from Google's "Best practices for coroutines in Android" page, which I did not fetch.

### Gaps
- The coroutines-best-practices page was not read this session, so quotes for dispatcher injection and structured concurrency are missing.

## 9. Compose Multiplatform 1.12 on Android

### Takeaway
CMP 1.12.x is stable for Android; resources live in `composeResources` with `values-<locale>` folders and fonts via `Font(Res.font...)`. In-app language switching and per-app locale (`localeConfig`) are not documented on the pages I could fetch. Material 3 stays on alpha in CMP.

### Cited Findings
- Resource layout: `composeResources/drawable|values|font|files`; "Store all string resources in XML files in `composeResources/values` directories." — [CMP resources usage](https://kotlinlang.org/docs/multiplatform/compose-multiplatform-resources-usage.html)
- Fonts: "Compose Multiplatform supports TTF, OTF, TTC, and variable font formats on all platforms." Load with `Font(Res.font.Name, FontWeight.Normal)`; `Font` is a composable, "make sure its dependent components, such as `TextStyle` and `Typography`, are also composable." — [CMP resources usage](https://kotlinlang.org/docs/multiplatform/compose-multiplatform-resources-usage.html)
- Localization: "Place the default texts in the `values` directory, and create corresponding directories for each language." and `stringResource(...)` "retrieves the correct text based on the user's current locale". — [CMP localize strings](https://kotlinlang.org/docs/multiplatform/compose-localize-strings.html)
- CMP 1.12.0 release: resource folders now accept BCP 47 script and numeric region qualifiers "including multi-segment locales"; Hot Reload bundled at 1.2.0 (release notes); "Material3 is listed at `1.12.0-alpha03`". — [CMP v1.12.0 release](https://github.com/JetBrains/compose-multiplatform/releases/tag/v1.12.0) (via fetch summary, Android-specific highlights absent from that page)
- iOS stability items fixed in 1.12.0 (accessibility crash, swipe-back vs pager, ViewModel `onCleared`, iOS 14 crash), indicating continued fixes rather than a "stable" label. — [CMP v1.12.0 release](https://github.com/JetBrains/compose-multiplatform/releases/tag/v1.12.0)
- AGP 9 requires `androidResources { enable = true }` in the shared module or Compose resources crash. — agp9 SKILL.md (kotlin-agent-skills 1.1.0, `skills/kotlin-tooling-agp9-migration/SKILL.md`)
- Previews in commonMain: "Previews for Jetpack Compose are also available for JetBrains' Compose Multiplatform from the `commonMain` source set." — [Android KMP](https://developer.android.com/kotlin/multiplatform)
- Live Edit works for CMP "editing any code within the project, not just in `androidMain`." — [Android KMP](https://developer.android.com/kotlin/multiplatform)
- Compose Hot Reload Gradle plugin 1.3.0 on Maven; CMP 1.12.0 notes mention an MCP server for Hot Reload on desktop. — [Maven](https://repo1.maven.org/maven2/org/jetbrains/compose/hot-reload/org.jetbrains.compose.hot-reload.gradle.plugin/maven-metadata.xml), [CMP v1.12.0 release](https://github.com/JetBrains/compose-multiplatform/releases/tag/v1.12.0)
- Compose compiler options: `StrongSkipping`, `IntrinsicRemember` flags are at ERROR level and "will be removed in Kotlin 2.5.0"; `OptimizeNonSkippingGroups`, `PausableComposition` deprecated. — [Kotlin 2.4 what's new](https://kotlinlang.org/docs/whatsnew24.html)

### Inferences
- INFERENCE: font weight in Plus Jakarta Sans: ship only the weights used (or one variable TTF; variable fonts are supported on all platforms) to limit APK weight; fonts are resolved at composition time, so build a `Typography` inside a `@Composable` factory.
- INFERENCE: Indonesian-first: use `values/` as Indonesian default and `values-en/` for English, so a locale not in the list falls back to Indonesian; confirm fallback behavior in a test, since the locale-resolution order is not documented on the pages I read.
- INFERENCE: the Android per-app language setting (Settings > Apps > Language, via `res/xml/locales_config.xml` and `android:localeConfig`) is a platform feature; Android's `resourceConfigurations`/`androidResources.localeFilters` can also strip other languages. Because Compose resources are not Android resources, the app likely needs a small bridge so Compose resources follow `AppCompatDelegate.setApplicationLocales`/system per-app locale. Not confirmed by a source.
- INFERENCE: Material 3 Expressive APIs ship in androidx Material3 1.5.0 / 1.6.0-alpha01 for Android; CMP's Material3 is at 1.12.0-alpha03 (1.13.0-rc01 available); whether Expressive components are in the CMP port was not verified.

### Gaps
- `LocalAppLocale` / resource-environment in-app language override: the page "Manage local resource environment" (`compose-resource-environment.html`) was not fetched; I could not confirm any API name. Per-app language docs on developer.android.com not fetched. Material 3 Expressive availability in CMP not confirmed. Hot Reload for Android (versus desktop) not confirmed. iOS "stable" status statement not found in what I read (Google's KMP page says KMP is stable; CMP iOS stability label not fetched).

## 10. UI platform requirements (targetSdk 37)

### Takeaway
With targetSdk 37 the app must be edge-to-edge (no opt-out), uses predictive back by default, and cannot rely on orientation or resizability locks on screens at least sw600dp. Practical work: `enableEdgeToEdge()`, window insets, adaptive layouts, 48dp targets and font scaling.

### Cited Findings
- Edge-to-edge: "For apps targeting Android 16 (API level 36), `R.attr#windowOptOutEdgeToEdgeEnforcement` is deprecated and disabled, and your app can't opt-out of going edge-to-edge." — [Android 16 behavior changes](https://developer.android.com/about/versions/16/behavior-changes-16)
- Google's edge-to-edge skill (updated 2026-08-24): call `enableEdgeToEdge` before `setContent`; set `windowSoftInputMode="adjustResize"`; prefer `Scaffold` with `innerPadding` (pass to `contentPadding`); for IME prefer `Modifier.fitInside(WindowInsetsRulers.Ime.current)` over `imePadding()`; set `window.isNavigationBarContrastEnforced = false` for screens with a bottom bar; full-screen dialogs need `decorFitsSystemWindows = false`. — edge-to-edge SKILL.md (android-skills 1.0.24, `system/edge-to-edge/SKILL.md`)
- Adaptive scaffolds do not propagate padding: "the adaptive scaffolds (e.g. `NavigationSuiteScaffold`, `ListDetailPaneScaffold`) don't propagate PaddingValues to their inner contents." — edge-to-edge SKILL.md (android-skills 1.0.24, `system/edge-to-edge/SKILL.md`)
- Large screens: "For apps targeting Android 16 (API level 36), orientation, resizability, and aspect ratio restrictions no longer apply on displays with smallest width >= 600dp." Ignored attributes: `screenOrientation`, `resizableActivity`, `minAspectRatio`, `maxAspectRatio`, `setRequestedOrientation()`. Exceptions: games, user opt-in, screens under sw600dp. — [Android 16 behavior changes](https://developer.android.com/about/versions/16/behavior-changes-16)
- Opt-out is temporary: "The opt-out is temporary and won't apply when targeting API level 37 in a future Android release. That is, for apps targeting API level 37, orientation, resizability, and aspect ratio restrictions are ignored on displays that are at least `sw600dp`." — [Android 16 behavior changes](https://developer.android.com/about/versions/16/behavior-changes-16). The Android 17 all-apps page I fetched did not restate this; it lists memory limits, SMS OTP, per-app Keystore limit (50,000 keys when targeting 37), cleartext deprecation plan, and IME visibility after rotation. — [Android 17 behavior changes](https://developer.android.com/about/versions/17/behavior-changes-all)
- Rotation consequence: "Allowing device rotation results in more activity re-creation, which can result in losing user state if not properly preserved." — [Android 16 behavior changes](https://developer.android.com/about/versions/16/behavior-changes-16)
- Android 17 new for all apps: memory limits tied to total device RAM; "an exit reason ... REASON_OTHER and the description will contain the string `MemoryLimiter:AnonSwap`". — [Android 17 behavior changes](https://developer.android.com/about/versions/17/behavior-changes-all)
- Android 17 also: IME visibility not restored after unhandled configuration change; request via `windowSoftInputMode="stateAlwaysVisible"`. — [Android 17 behavior changes](https://developer.android.com/about/versions/17/behavior-changes-all)
- Adaptive guidance (local Google skill, updated 2026-11-19): prefer Navigation 3 Scenes for multi-pane; new `MediaQuery` API, `Grid` and `FlexBox` layouts exist; screenshot-test previews for phone, foldable, tablet, desktop. Requires Compose and Navigation 3. — adaptive SKILL.md (android-skills 1.0.24, `jetpack-compose/adaptive/SKILL.md`)
- Window size classes: Material3 window-size-class exists as a JetBrains artifact (same version line as Material3, latest 1.13.0-rc01). — [Maven](https://repo1.maven.org/maven2/org/jetbrains/compose/material3/material3-window-size-class/maven-metadata.xml)
- Android 17 behavior: "Beginning with Android 17, the audio framework enforces restrictions on background audio" (not relevant to this app). — [Android 17 behavior changes](https://developer.android.com/about/versions/17/behavior-changes-all)

### Inferences
- INFERENCE: with targetSdk 37, assume no portrait lock at sw600dp+. Design for width classes (Compact/Medium/Expanded) and make the ten screens max-width constrained; test at 600dp, 840dp and in split screen.
- INFERENCE: font scale to 200% and 48dp touch targets are standard Android accessibility guidance; I did not fetch the pages. Compose Material3 components follow minimum touch target by default (UNCONFIRMED here).
- INFERENCE: default-browser role (`RoleManager.ROLE_BROWSER`) and Keystore work are platform APIs unaffected by KMP; Keystore limit at targetSdk 37 (50,000 keys) is far above need.

### Gaps
- Accessibility pages (developer.android.com/develop/ui/compose/accessibility, non-linear font scaling, contrast) and the Android 17 targeting-37 page (`behavior-changes-17`) not fetched. Whether Android 17 (API 37) removes the large-screen opt-out for targeting 37 on shipping builds is stated only as "in a future Android release" by the Android 16 page.

## 11. Gradle build best practices (2026)

### Takeaway
Gradle 9.1+, AGP 9.x, JDK 17+, KSP 2.3.1+ are the hard requirements. A two-module project does not need convention plugins. I could not verify configuration-cache/isolated-projects status from an official page this session.

### Cited Findings
- Gradle 9.1.0+ and AGP 9.0.0+ for AGP 9 KMP; JDK 17+; build tools 36.0.0. — agp9 SKILL.md (kotlin-agent-skills 1.1.0, `skills/kotlin-tooling-agp9-migration/SKILL.md`)
- Kotlin 2.4.0 "fully compatible with Gradle 7.6.3 through 9.5.0. Minimum Android Gradle plugin is now 8.5.2." (project uses Gradle 9.5.1, one patch above the documented max). — [Kotlin 2.4 what's new](https://kotlinlang.org/docs/whatsnew24.html)
- Convention plugins that use old `android {}` helpers need rewriting; `BaseExtension` removed; variant APIs replaced by `androidComponents`. — agp9 SKILL.md (kotlin-agent-skills 1.1.0, `skills/kotlin-tooling-agp9-migration/SKILL.md`)
- Kotlin 2.4: module names default to `{group}:{project_name}`. — [Kotlin 2.4 what's new](https://kotlinlang.org/docs/whatsnew24.html)
- Kotlin 2.4: `-language-version=1.9` unsupported ("K1 compiler is gone"); `-Xpartial-linkage` deprecated. — [Kotlin 2.4 what's new](https://kotlinlang.org/docs/whatsnew24.html)
- R8: AGP 9 default `android.r8.strictFullModeForKeepRules=true`. — agp9 SKILL.md (kotlin-agent-skills 1.1.0, `skills/kotlin-tooling-agp9-migration/SKILL.md`)
- Baseline/Startup Profiles and Macrobenchmark "Strongly recommended"; Baseline Profile Gradle plugin 1.5.0 stable, ProfileInstaller 1.4.1. — [recommendations](https://developer.android.com/topic/architecture/recommendations), [Google Maven](https://dl.google.com/dl/android/maven2/androidx/baselineprofile/androidx.baselineprofile.gradle.plugin/maven-metadata.xml)

### Inferences
- INFERENCE (UNCONFIRMED from fetched sources): version catalog (`libs.versions.toml`) is the norm; `org.gradle.configuration-cache=true` and `org.gradle.caching=true` are safe defaults on Gradle 9; `gradle/gradle-daemon-jvm.properties` pins the daemon JDK. `-Xexplicit-api=strict` is meant for library authors (it adds noise to an app module); `allWarningsAsErrors` is reasonable with a baseline of zero warnings. Isolated projects: status not checked.
- INFERENCE: simple build files for a 2-module project; convention plugins only if a third module appears.

### Gaps
- Gradle 9 release notes, configuration-cache/isolated-projects status, `jvmToolchain` guidance and daemon JVM criteria were not fetched.

## 12. Kotlin 2.4 features

### Takeaway
Kotlin 2.4 stabilizes context parameters, explicit backing fields, `@all` meta-target and new use-site annotation defaults; Swift export is Alpha. 2.5.0-RC2 already exists, so the project is on the 2.4 line for about one more release.

### Cited Findings
- Stable in 2.4: "Context parameters, except context arguments and callable references"; "`@all` meta-target for properties"; new defaulting rules for use-site annotation targets; explicit backing fields. Explicit context arguments remain Experimental (`-Xexplicit-context-arguments`). — [Kotlin 2.4 what's new](https://kotlinlang.org/docs/whatsnew24.html)
- "Swift export is officially in Alpha!"; `suspend` maps to Swift `async`; `Flow` exports to `AsyncSequence`, enabled by default. — [Kotlin 2.4 what's new](https://kotlinlang.org/docs/whatsnew24.html)
- Apple minimums raised: iOS 14.0 to 15.0; concurrent mark-and-sweep GC default; Xcode 26.4 supported; Swift package import via `swiftPMDependencies`. — [Kotlin 2.4 what's new](https://kotlinlang.org/docs/whatsnew24.html)
- Compose compiler: `StrongSkipping` and `IntrinsicRemember` flags removed in 2.5.0. — [Kotlin 2.4 what's new](https://kotlinlang.org/docs/whatsnew24.html)
- Kotlin 2.5.0-RC2 on Maven. — [Maven](https://repo1.maven.org/maven2/org/jetbrains/kotlin/kotlin-stdlib/maven-metadata.xml)

### Inferences
- INFERENCE: adopt explicit backing fields for ViewModel state (`val uiState: StateFlow<T> field = MutableStateFlow(...)`) once confirmed in the Kotlin reference; avoid context parameters in public APIs of the shared module until the team needs them (stable, but DI via constructors does not need them).
- INFERENCE: Swift export Alpha means the later iOS app should either use the Compose UI inside a Swift host (CMP iOS entry point) or accept Alpha for any native-SwiftUI bridges; Metro/other DI libs' export to Swift is unverified.

### Gaps
- The Kotlin reference for explicit backing fields was not fetched, so the syntax above is from memory (UNCONFIRMED).

## Open items worth a follow-up pass
1. Koin official claims (startup, KMP) and Koin/Metro compatibility with Kotlin 2.4.21.
2. Measured size of `sqlite-bundled`, DataStore, Ktor+OkHttp, kotlinx-serialization and Navigation 3 in a release APK (use APK Analyzer/R8 output).
3. CMP in-app language override API and its interplay with Android per-app language (`localeConfig`).
4. Dispatcher injection and main-safety quotes from Google's coroutines best practices page.
5. Accessibility pages and the Android 17 targeting-37 page.
6. Gradle 9 notes: configuration cache, isolated projects, `gradle-daemon-jvm.properties`, `jvmToolchain`.
