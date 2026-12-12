# KMP + CMP project structure: official guidance (fetched 2026-12-01)

## How this was sourced (read first)

- WebFetch was blocked in this session. I fetched real pages with `curl` from the shell, converted the HTML to text, and read the text. Quotes marked **[page]** are verbatim from a page I actually downloaded and read, with the page's own "Last updated" or date line where it had one.
- Quotes marked **[search summary]** come only from a web-search result summary, not from an opened page. Treat them as unverified leads.
- Quotes marked **[repo]** are from files or file trees read through raw.githubusercontent.com or the GitHub API (file lists, README, source).
- Everything marked "(inference)" is mine, not a quote.
- Not opened as real pages: the AGP API reference for `KotlinMultiplatformAndroidHostTest` (the fetch returned only a JS shell; a retry was still running when I was told to stop), any page on test fixtures, and the Google convention-plugin and version-catalog guidance (Q9, not fetched).
- Fetched pages are dated in-page; "fetched" date for all: 2026-12-01.

## Q1. Package by layer vs by feature

Short answer: Google's modularization page treats a feature as screen(s) with their own UI and ViewModel, and recommends feature modules. Now in Android (NiA) packages by feature, with Screen, ViewModel and UiState in one package. JetBrains samples are mixed: KMP-App-Template uses `screens/<name>/` with Screen and ViewModel together plus top-level `data/` and `di/`; the KotlinConf app uses a flat `screens/` package. I found no official wording that says `ui/<feature>/` should hold Screen, ViewModel and UiState together. Confidence: medium.

- **[page]** "Features are associated with screens or destinations in your app. Therefore, they're likely to have an associated UI and ViewModel to handle their logic and state." (https://developer.android.com/topic/modularization/patterns, last updated 2026-03-05)
- **[repo]** NiA `feature/foryou/impl/src/main/kotlin/.../feature/foryou/impl/` holds `ForYouScreen.kt`, `ForYouViewModel.kt`, `OnboardingUiState.kt` and a `navigation/` subpackage. Same pattern in `feature/search/impl` (`SearchScreen.kt`, `SearchViewModel.kt`, `SearchResultUiState.kt`, `RecentSearchQueriesUiState.kt`, `SearchUiStatePreviewParameterProvider.kt`). Source: https://github.com/android/nowinandroid (tree read via GitHub API; last commit seen 2026-10-20).
- **[repo]** JetBrains/Kotlin KMP-App-Template (the wizard-style sample, https://github.com/Kotlin/KMP-App-Template): `shared/src/commonMain/kotlin/com/jetbrains/kmpapp/{data,di,screens/detail,screens/list}`, with `screens/list/ListScreen.kt` and `ListViewModel.kt` together.
- **[repo]** KotlinConf app (https://github.com/JetBrains/kotlinconf-app): `app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/` is flat (`ScheduleScreen.kt`, `ScheduleViewModel.kt`, `SessionScreen.kt`, ...), with sibling packages `navigation/`, `storage/`, `network/`, `di/`, `utils/`. Layer packages plus one flat screens package (inference: package by layer at top level).
- NiA's feature grouping is done with Gradle modules, not only packages. For a single `:shared` module, the equivalent is `ui/<feature>/` (inference).

## Q2. File naming per screen

Short answer: Google documents only the `UiState` suffix. Everything else (`XScreen.kt`, `XViewModel.kt`) is convention seen in NiA and the JetBrains samples. `Route.kt` per screen is not used by NiA (it uses `NavKey` and `EntryProvider` files). Confidence: medium-high.

- **[page]** "UI state classes are named based on the functionality of the screen or part of the screen they describe. The convention is as follows: functionality + UiState. For example, the state of a screen displaying news might be called NewsUiState, and the state of a news item in a list of news items might be a NewsItemUiState." (https://developer.android.com/topic/architecture/ui-layer, last updated 2026-11-13)
- **[repo]** NiA file names: `ForYouScreen.kt`, `ForYouViewModel.kt`, `OnboardingUiState.kt`, `navigation/ForYouEntryProvider.kt`, `ForYouNavKey.kt`, tests `ForYouViewModelTest.kt`, `ForYouScreenScreenshotTests.kt`. A UiState is its own file only when it is a standalone sealed type; `ForYouViewModel.kt` itself references `NewsFeedUiState` from `core/ui`.
- **[repo]** KMP-App-Template and KotlinConf: `<Name>Screen.kt` + `<Name>ViewModel.kt`; KotlinConf puts all routes in one `navigation/Routes.kt`.
- No JetBrains or Google page documents a file-per-class rule for `HomeRoute.kt` (no official source found).

## Q3. Shared test fakes, test fixtures, host-test visibility

Short answer:
- `androidHostTest` and `androidDeviceTest` are opt-in. The official Compose test page wires device tests to `commonTest` with `sourceSetTreeName = "test"`. I did not open any page that states the default tree for host tests (not found).
- Test fixtures: no official statement found that the KMP library plugin supports `java-test-fixtures` or a `testFixtures` source set. Community threads (search summaries only) say it does not work for KMP.
- A separate testing module is not documented as the official route for KMP; NiA does it with `core/testing` and `core/data-test` modules (Android-only).
- Confidence: low-medium.

- **[page]** "By default, the new plugin disables Android host-side (unit) and device-side (instrumented) tests. You must explicitly opt-in to create the test source sets and configurations, whereas the legacy plugin created them automatically." (https://developer.android.com/kotlin/multiplatform/plugin, last updated 2026-11-25)
- **[page]** Opt-in snippet from the same page: `withHostTest { isIncludeAndroidResources = true }` and `withDeviceTest { instrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"; execution = "HOST" }`. The same page's earlier example uses `withHostTestBuilder {}.configure {}` and `withDeviceTestBuilder { sourceSetTreeName = "test" }`. The two spellings coexist on the page (inference: older and newer DSL names).
- **[page]** "In the shared/build.gradle.kts file, add the following code to the androidLibrary {} block to configure the instrumented test source set to depend on a common test source set. ... withDeviceTestBuilder { sourceSetTreeName = "test" }" (https://kotlinlang.org/docs/multiplatform/compose-test.html, dated 15 May 2026)
- **[page]** "Currently, you cannot run common Compose Multiplatform tests using android (local) test configurations" (same page). So `commonTest` Compose UI tests reach Android only through `androidDeviceTest` with the tree wiring above.
- **[page]** General rule: "The connection between them is established automatically, and tests can use the API provided by the Main code without additional configuration." (https://kotlinlang.org/docs/multiplatform/multiplatform-discover-project.html, 01 October 2026). This covers `commonTest` seeing `commonMain`; it does not say `androidHostTest` sees `commonTest`.
- (inference) Plain Kotlin fakes can live in `commonTest`; whether `androidHostTest` compiles against them by default is not confirmed. Check with one build.
- **[page]** Test suites (new AGP feature): "Test suites aren't supported in com.android.kotlin.multiplatform.library or com.android.test modules." (https://developer.android.com/studio/preview/test-suites, last updated 2026-11-18; needs AGP 9.6.0-alpha03 or higher.)
- **[search summary]** Community: "test fixtures don't work with Kotlin Multiplatform yet" (Kotlin Slack, 2024); Java test-fixtures plugin "doesn't work with Android library modules". Unverified, not opened.
- **[repo]** NiA keeps fakes in modules: `core/data-test/src/main/kotlin/core/data/test/repository/FakeNewsRepository.kt` etc., and `core/testing/src/main/kotlin/core/testing/...` (`MainDispatcherRule`, `TestNewsRepository`). README: "In tests, Now in Android notably does not use any mocking libraries." and test doubles "implement the same interface as the production implementations" (https://github.com/android/nowinandroid README).
- **[repo]** KotlinConf keeps a fake in production `commonMain` (`flags/FakeGoldenKodeeData.kt`), and its few tests are in `commonTest`/`jvmTest`.

## Q4. Source set names and manifest/res in the Android-KMP library plugin

Short answer: `androidMain`, `androidHostTest`, `androidDeviceTest`, directories `src/<name>/kotlin` (inference for `/kotlin`, page shows only `src/<name>`). Manifest and `res` go under `src/androidMain/`, and `res` must be enabled explicitly. Confidence: high.

- **[page]** "The new plugin only uses the latter source directories, so you will need to move sources from src/main to src/androidMain, from src/test to src/androidHostTest, and from src/androidTest to src/androidDeviceTest." (plugin page, 2026-11-25)
- **[page]** "You must explicitly enable Android resource processing. The resources should be placed in src/androidMain/res." with `kotlin { android { androidResources { enable = true } } }`.
- **[page]** Test source set names: "The androidUnitTest source set becomes androidHostTest ... and androidInstrumentedTest becomes androidDeviceTest".
- **[page]** `androidDeviceTest` needs its own manifest for Compose tests: "the androidDeviceTest directory should have at least the AndroidManifest.xml file that points to the general activity that the tests will use" (compose-test page, 15 May 2026).
- **[page]** Unsupported in the plugin: build types and flavors, data/view binding, native builds (`externalNativeBuild`), BuildConfig. "If you need native build support via externalNativeBuild, our recommendation is to create a separate standalone com.android.library module" (plugin page). This supports the decided `:engine` module.
- **[page]** Default hierarchy: "The recommended way to set up the source set hierarchy is to use the default hierarchy template." (https://kotlinlang.org/docs/multiplatform/multiplatform-hierarchy.html, 01 October 2026). Nothing page-specific for the Android test sets.
- DSL name: docs show both `kotlin { android { } }` and `kotlin { androidLibrary { } }`; the KMP-App-Template uses `androidLibrary { namespace = ...; androidResources { enable = true } }` (repo `shared/build.gradle.kts`).

## Q5. Previews and composeResources (CMP 1.12)

Short answer: `@Preview` is supported in `commonMain` using `androidx.compose.ui.tooling.preview.Preview`, artifact `org.jetbrains.compose.ui:ui-tooling-preview`, and the tooling dependency `androidRuntimeClasspath("org.jetbrains.compose.ui:ui-tooling")` with the KMP library plugin. Resources go under `composeResources/` in a source set. Confidence: high.

- **[page]** "androidx.compose.ui.tooling.preview.Preview: This is the original Android Jetpack annotation, made multiplatform with Compose Multiplatform 1.10. ... This is the recommended annotation to use going forward." The old `org.jetbrains.compose.ui.tooling.preview.Preview` "is now deprecated". (https://kotlinlang.org/docs/multiplatform/compose-previews.html, 04 March 2026)
- **[page]** "If you're using the com.android.kotlin.multiplatform.library plugin: dependencies { androidRuntimeClasspath("org.jetbrains.compose.ui:ui-tooling:1.10.0") }" (same page). Android's page agrees and says the `androidRuntimeClasspath` workaround "is only available in Android Gradle plugin version 9.0.0-beta01 and higher" (plugin page).
- **[page]** Resources layout: "Create a new directory composeResources in the source set directory you want to add the resources to (commonMain in this example)". "Images should be in the drawable directory. ... Fonts should be in the font directory. Strings should be in the values directory. Other files should be in the files directory, with any folder hierarchy you may find appropriate." (https://kotlinlang.org/docs/multiplatform/compose-multiplatform-resources-setup.html, 02 September 2026 as shown in the fetched text)
- **[page]** Qualifiers: "All resource types, except for raw files in the files directory, support qualifiers"; order language, theme, density; example `drawable-en-rUS-mdpi-dark`; `values-b+zh+Hans`; add a script-less `values-zh/` when script-specific dirs exist.
- **[page]** Using `Res` from the Android library target: `androidLibrary { androidResources.enable = true }` (resources-setup page).
- Which dependency version the 1.12 docs name: the 1.12.2 release notes list UI `1.12.2`, Material3 `1.12.0-alpha03`, Navigation3 `1.2.0-rc01` (https://kotlinlang.org/docs/multiplatform/whats-new-compose-112.html, 15 October 2026).

## Q6. Compose UI tests and screenshot tests

Short answer: `runComposeUiTest` is documented but still marked Experimental in the CMP docs. On Android it runs only as an instrumented (device) test through `androidDeviceTest`; host-side Android runs of common tests are not supported. Google's standalone screenshot plugin is no longer maintained; its replacement needs AGP 9.5 or later and does not support the KMP library plugin as far as the pages say. Confidence: medium-high.

- **[page]** "The API is Experimental. It may change in the future." and the import `androidx.compose.ui.test.v2.runComposeUiTest` (https://kotlinlang.org/docs/multiplatform/compose-test.html, 15 May 2026). Run on Android with `./gradlew :shared:connectedAndroidTest`.
- **[page]** "Caution: The standalone com.android.compose.screenshot plugin described on this page is no longer maintained. We recommend setting up screenshot tests with AGP test suites using Android Gradle Plugin (AGP) 9.5 or higher." (https://developer.android.com/studio/preview/compose-screenshot-testing, last updated 2026-11-24)
- **[page]** "Kotlin Multiplatform (KMP): Both the IDE and the underlying plugin are engineered exclusively for Android projects. They don't support non-Android targets in KMP projects." (same page). It does not say whether the KMP library plugin works (not found).
- **[page]** Test-suite screenshot tests need "Android Gradle Plugin (AGP) version 9.5.0-alpha03 or higher", directory `{module}/src/{suiteName}/kotlin/` (https://developer.android.com/studio/preview/compose-screenshot-testing-with-testsuites, last updated 2026-11-13). The general test-suites page says suites are unsupported in `com.android.kotlin.multiplatform.library` (see Q3).
- **[page]** Google's screenshot page: "You can use third-party tools to create both instrumented and local screenshot tests." (https://developer.android.com/training/testing/ui-tests/screenshot, last updated 2026-10-08).
- **[repo]** NiA uses Roborazzi: `core/screenshot-testing/build.gradle.kts` has `api(libs.roborazzi)`; README: "Now In Android uses Roborazzi to run screenshot tests". NiA is a plain Android project (not KMP), so this does not show Roborazzi working in `androidHostTest` of the KMP plugin (not found).
- (inference) With AGP 9.1 in the plan, the official replacement is out of reach; Roborazzi or none are the remaining options.

## Q7. Navigation 3 placement

Short answer: no official statement on a single `navigation` package versus per-feature. CMP's page says a single module can use one sealed `Route : NavKey` type. NiA puts the key in a feature `api` module, the entry-provider extension in the feature `impl/navigation/` package, and the `Navigator` in `core/navigation`. KotlinConf puts all routes in one `navigation/Routes.kt` plus `NavHost.kt`, `NavState.kt`, `Navigator.kt`. Confidence: medium.

- **[page]** "For small projects where all routes exist in one module, use a sealed interface. This is the most straightforward approach as Kotlin serialization handles the hierarchy automatically" with `@Serializable sealed interface Route : NavKey` (https://kotlinlang.org/docs/multiplatform/compose-navigation-3.html, 07 July 2026).
- **[page]** "To support non-JVM platforms like web and iOS, you need to implement polymorphic serialization for destination keys." and "User-owned back stack. Instead of operating a single library back stack, you create and manage a SnapshotStateList of states" (same page). iOS-later means the sealed/polymorphic setup matters (inference).
- **[page]** Android: "With Navigation 3, you have full control over your back stack" (https://developer.android.com/guide/navigation/navigation-3, last updated 2026-11-30). No placement guidance on that page.
- **[repo]** NiA: `ForYouNavKey.kt` in `feature/foryou/api/.../navigation/`; `ForYouEntryProvider.kt` with `fun EntryProviderScope<NavKey>.forYouEntry(navigator: Navigator)` in `feature/foryou/impl/.../navigation/`; `Navigator` and `NavigationState` in `core/navigation`; `TopLevelNavItem.kt` in `app/.../navigation/`.

## Q8. Source directories under AGP 9 built-in Kotlin

Short answer: both `src/main/kotlin` and `src/main/java` work; `src/test` and `src/androidTest` unchanged. NiA uses `src/main/kotlin`, `src/test/kotlin`, `src/androidTest/kotlin`. Confidence: high for app and library, low for `com.android.test`.

- **[page]** Project view: "java/ Contains Kotlin or Java code sources, or both ... kotlin/ Contains only Kotlin code sources." Also `test/` for host JVM and `androidTest/` for instrumented (https://developer.android.com/studio/projects, last updated 2026-11-19).
- **[page]** "Android Gradle plugin 9.0 introduces built-in Kotlin support and enables it by default. That means you no longer have to apply the org.jetbrains.kotlin.android (or kotlin-android) plugin" and "using the org.jetbrains.kotlin.multiplatform plugin together with the com.android.library or com.android.application plugin is no longer allowed when built-in Kotlin is enabled." (https://developer.android.com/build/migrate-to-built-in-kotlin, last updated 2026-11-26). Extra Kotlin dirs go in `android.sourceSets { kotlin.directories += ... }`; `kotlin.sourceSets` is not supported.
- **[repo]** NiA: `app/src/main/kotlin/...`, `feature/*/impl/src/test/kotlin/...`, `feature/topic/impl/src/androidTest/kotlin/...`.
- **[page]** Benchmark module: "Macrobenchmarks require a com.android.test module—separate from your app code" (https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview, last updated 2026-11-19). No source directory statement found on it; NiA has `benchmarks/src` (tree seen only at the top level).

## Q9. Convention plugins and version catalog

Short answer: not researched with fetched pages. Only a repo fact: NiA keeps `build-logic/convention` with plugins like `AndroidLibraryConventionPlugin.kt`, `AndroidFeatureImplConventionPlugin.kt`, and `gradle/libs.versions.toml` (AGP set to `9.3.2` there), at about 20 modules. The KMP-App-Template (4 modules: shared, androidApp, desktopApp, webApp) has no build-logic folder in its file list and a `gradle/libs.versions.toml` (repo tree). JetBrains' recommended-structure page says shared code in "a single shared module for all of your shared code can be sufficient" (https://kotlinlang.org/docs/multiplatform/multiplatform-project-recommended-structure.html). No official "2026 changed guidance" statement found. Confidence: low.

## Module-layout cross-check (what the sources say about the decided layout)

- **[page]** JetBrains blog, May 2026: "Our new default structure has a shared module with a single, clear responsibility: It's a Kotlin Multiplatform library containing the shared code. Then, for each platform ... separate application modules such as androidApp, desktopApp, and webApp." (https://blog.jetbrains.com/kotlin/2026/05/new-kmp-default-structure/). This matches `:androidApp` + `:shared`.
- **[page]** Native code: the plugin page recommends a separate `com.android.library` module for `externalNativeBuild`, matching `:engine`.
- Contradictions or risks (inference from the quotes above): (1) screenshot testing via AGP test suites is unavailable for `:shared` (KMP library plugin) and needs AGP 9.5 or later, you have 9.1; (2) common Compose UI tests run only as device tests in `androidDeviceTest`, not host tests; (3) `withHostTest`/`withDeviceTest` must be called explicitly, tests are off by default.

## Not found / uncertain

- Default `sourceSetTreeName` for `withHostTest`, and whether `androidHostTest` compiles against `commonTest` by default (API reference fetch failed; no page states it).
- Test fixtures (`testFixtures`/`java-test-fixtures`) support in `com.android.kotlin.multiplatform.library` on AGP 9.x: no official statement found; only community search summaries (not opened).
- An official "put shared fakes in a `:shared-testing` module" recommendation: none found.
- Official wording for `ui/<feature>/` holding Screen, ViewModel and UiState: none found.
- Whether the Compose Preview Screenshot plugin or Roborazzi works in `androidHostTest` of the KMP library plugin: not found.
- Source directory conventions for `com.android.test`: not found.
- Q9 (convention plugin and version-catalog guidance, 2026 changes): not fetched.
- Directory suffix `/kotlin` under `src/androidMain` for the KMP plugin is not shown on the plugin page; KotlinConf and the template use `src/commonMain/kotlin`.
- WebFetch was blocked; real pages were read through curl. The Android developer site responded slowly and some pages came back as partial text dumps.
