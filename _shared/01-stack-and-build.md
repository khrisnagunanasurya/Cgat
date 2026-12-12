# 01 · Stack and build
> Status: draft for review · Researched 2026-11-29 · Applies to: all modules

Cgat stays on the toolchain the project already has, because every vendor documents this combination as compatible (AGP 9.3.x would also fit; see Open questions). The build grows from two modules to four, keeps plain build files, and admits a dependency only when its size and startup cost are measured and worth it. Supply-chain checks (vetting, dependency verification, the denylist, the manifest gate) live in [10 · Quality gates](10-quality-gates.md).

## Rules

### BUILD-1 · Pin the toolchain to the documented-compatible set `[JetBrains]` `[Google]`
Use AGP 9.1.1, Gradle 9.5.1, Kotlin 2.4.21 and Compose Multiplatform 1.12.2 (which maps to Jetpack Compose 1.12.1). Kotlin 2.4.20-2.4.21 is documented against Gradle 7.6.3-9.7.0 and AGP 8.5.2-9.3.1, and AGP 9.1 needs Gradle 9.3.1 or newer. **Why:** AGP 9.4 and 9.5 need Gradle 9.6.0 and sit outside the range Kotlin 2.4.21 documents, so "latest stable AGP" (9.5.3) is an untested pairing today. **Source:** [KMP compatibility guide](https://kotlinlang.org/docs/multiplatform/multiplatform-compatibility-guide.html), [About AGP](https://developer.android.com/build/releases/about-agp)

### BUILD-2 · Upgrade one tool at a time, and only inside the tables `[Our call]`
Move AGP only to a version the Kotlin compatibility guide lists for our Kotlin version, and move Gradle only to satisfy AGP's minimum. One toolchain bump per pull request, never a pre-release (Kotlin 2.5.0-RC2, CMP 1.13.0-rc01 and AGP 9.6 alphas exist and stay out). **Why:** a failed build after a combined bump does not say which tool broke it. Rests on the two compatibility tables in BUILD-1.

### BUILD-3 · Four modules, layered by package inside them `[Google]` `[Our call]`
`:androidApp`, `:shared`, `:engine`, `:benchmark`; the roles are in the table under Setup and the package tree is in [02 · Architecture](02-architecture.md). No core or feature modules. **Why:** Google says a small app can keep its data and UI layers as packages, and ten screens do not justify more Gradle projects. **Source:** [Architecture recommendations](https://developer.android.com/topic/architecture/recommendations)

### BUILD-4 · Keep KMP and the Android application plugin in separate modules `[JetBrains]`
`:shared` uses `com.android.kotlin.multiplatform.library`; `:androidApp` uses `com.android.application` and no Kotlin Android plugin (AGP 9 has Kotlin built in). **Why:** from AGP 9 the old Android plugins no longer work together with the Kotlin Multiplatform plugin in one module. **Source:** [AGP 9 migration for KMP](https://kotlinlang.org/docs/multiplatform/multiplatform-project-agp-9-migration.html)

### BUILD-5 · Respect the KMP library plugin's limits `[JetBrains]` `[Google]`
In `:shared`: keep `androidResources { enable = true }` (Compose resources crash without it), use `androidRuntimeClasspath(...)` instead of `debugImplementation` (there are no build variants), do not rely on `BuildConfig`, add consumer keep rules with `consumerProguardFiles.add(...)`, and enable tests explicitly with `withHostTest {}` and `withDeviceTest {}`. **Why:** the plugin has one variant and tests are off by default. **Source:** [Android KMP plugin](https://developer.android.com/kotlin/multiplatform/plugin), JetBrains `kotlin-tooling-agp9-migration` skill (local file, quoted in the notes)

### BUILD-6 · Native code lives in `:engine`, a plain Android library `[JetBrains]` `[Our call]`
The Rust `.so` files and the thin Kotlin wrapper sit in a `com.android.library` module that depends on neither `:shared` nor Compose. **Why:** the KMP library plugin does not support NDK or JNI builds. Details and the Google quote are in [08 · Rust engine](08-rust-engine.md). **Source:** JetBrains `kotlin-tooling-agp9-migration` skill (local file)

### BUILD-7 · Every version lives in `gradle/libs.versions.toml` `[Our call]`
No version strings in build files, no dynamic versions (`+`, `latest.release`), no version ranges. This rule owns the version catalog; QA-9 in doc 10 adds only dependency locking. **Why:** dependency verification in doc 10 only works when versions are fixed and reviewable in one file.

### BUILD-8 · Keep the configuration cache and build cache on `[Gradle]` `[Our call]`
`org.gradle.configuration-cache=true` and `org.gradle.caching=true` stay in `gradle.properties`, and a task that breaks the configuration cache is a build failure to fix, not a reason to switch it off. Isolated Projects stays off while it is incubating. **Why:** Gradle calls the configuration cache "the preferred mode of execution" since 9.0.0 and will enable it by default in Gradle 10. Keeping the build cache on and treating a cache break as a failure are our call; the notes hold no Gradle quote for either. **Source:** [Configuration cache](https://docs.gradle.org/current/userguide/configuration_cache.html), [Isolated projects](https://docs.gradle.org/current/userguide/isolated_projects.html)

### BUILD-9 · Commit the daemon JVM file `[Gradle]`
`gradle/gradle-daemon-jvm.properties` (currently Azul, version 21) stays in git and changes only through `./gradlew updateDaemonJvm`. **Why:** without it the daemon runs on whatever JVM started the build, so two machines build with different JDKs. **Source:** [Gradle daemon](https://docs.gradle.org/current/userguide/gradle_daemon.html)

### BUILD-10 · Compile every module to JVM 11 `[Google]`
Keep `jvmTarget = JVM_11` and Java 11 source and target compatibility in all modules; the daemon JDK (21) is separate from the bytecode target. **Why:** Google's plugin page recommends JVM 11 for Android libraries, and AGP 9 needs JDK 17 or newer only to run the build. **Source:** [Android KMP plugin](https://developer.android.com/kotlin/multiplatform/plugin)

### BUILD-11 · Warnings fail the build `[JetBrains]` `[Our call]`
Set `allWarningsAsErrors = true` and `extraWarnings = true` in every module's Kotlin `compilerOptions`, from the first commit. Only `:engine` uses `explicitApi()`, because its public surface is the trust boundary to native code; `:shared` is mostly composables and has no second consumer until the iOS app starts. This rule owns the compiler settings, and QA-2 in doc 10 points here. **Why:** a new project can hold zero warnings from the first commit; an old one cannot get back there. **Source:** [Kotlin Gradle compiler options](https://kotlinlang.org/docs/gradle-compiler-options.html)

### BUILD-12 · No Compose compiler feature flags `[JetBrains]`
Do not set `StrongSkipping`, `IntrinsicRemember`, `OptimizeNonSkippingGroups` or `PausableComposition`. **Why:** in Kotlin 2.4 the first two are errors scheduled for removal in 2.5.0 and the other two are deprecated; the defaults already are what we want. **Source:** [What's new in Kotlin 2.4](https://kotlinlang.org/docs/whatsnew24.html)

### BUILD-13 · A new dependency needs a measured case `[Our call]`
Before a library is added, the pull request states: what it replaces (and that it is more than a few lines of our own code), its release-APK size delta from APK Analyzer, what it runs at process start (content providers, initializers, static init), the permissions and transitive dependencies it adds, and the vetting result from QA-16 in doc 10. A library that fails any of these on the router path is rejected outright. **Why:** privacy, speed and low weight are the product, and each is lost one dependency at a time. The plan asks only for the dependency denylist, the permission allowlist and dependency verification (doc 10); the measured case is ours.

### BUILD-14 · Pre-release artifacts only where no stable exists `[JetBrains]` `[Our call]`
The one exception today is JetBrains Material 3 `1.12.0-alpha03`, the version Compose Multiplatform 1.12 lists; pin it exactly and do not move to `1.13.0-rc01` ahead of Compose Multiplatform 1.13. **Why:** Material 3 for Compose Multiplatform has no stable release on the 1.12 line. **Source:** [Compose Multiplatform 1.12.0 release](https://github.com/JetBrains/compose-multiplatform/releases/tag/v1.12.0)

### BUILD-15 · No annotation processors, no convention plugins `[Our call]`
No kapt (incompatible with AGP 9's built-in Kotlin) and no KSP until a library we approve needs it. No `buildSrc` or convention plugins while there are four modules. **Why:** each adds configuration time and a second place to look for build logic; nothing in the approved list needs one. Rests on the JetBrains skill's AGP 9 notes and BUILD-13.

### BUILD-16 · Release builds are minified from the first release build `[Google]`
PERF-11 in [03 · Performance](03-performance.md) owns R8 and resource shrinking: the rule, the settings and the source. This doc adds one step: the template ships `isMinifyEnabled = false`, so flip it before any size or startup number is recorded, because unminified numbers measure a different app.

### BUILD-17 · No F-Droid or Firebase-free flavor in v1 `[Our call]`
`:androidApp` has no product flavors in v1. Callers reach the reports code only through an interface in `:androidApp`, and the one file that imports Firebase (FIRE-9 in doc 07) implements it. A later `foss` flavor then needs a no-op implementation and a build file that leaves out the Firebase dependencies and plugins. **Why:** the plan says an F-Droid build without the Firebase libraries "would let anyone verify the rest"; a second flavor doubles every release check before the first build exists. This departs from the plan and needs the owner's yes. Where the engine's source lives is doc 08's question.

## Setup

### Modules

| Module | Plugin | Holds | May depend on |
|---|---|---|---|
| `:androidApp` | `com.android.application` + `org.jetbrains.kotlin.plugin.compose` (the template applies it; `setContent` needs it) | Router activity, Compose host activities, Android-only glue, WorkManager, Firebase, the app graph | `:shared`, `:engine` |
| `:shared` | `kotlin.multiplatform` + `com.android.kotlin.multiplatform.library` + Compose | Compose UI, ViewModels, domain types, data interfaces and their Android-SDK-only implementations | nothing of ours |
| `:engine` | `com.android.library` | Kotlin wrapper over the Rust library, packaged `.so` files | nothing of ours |
| `:benchmark` | `com.android.test` + `androidx.baselineprofile` | Macrobenchmarks, Baseline Profile generator | targets `:androidApp` |

The Rust crates (`cgat-core`, `cgat-ffi`) sit in a top-level cargo workspace (`rust/`, see doc 08), outside Gradle's source sets. `engine/` holds only the Kotlin wrapper module.

### Approved libraries

| Library | Version | Module | Why it earns its place |
|---|---|---|---|
| Compose Multiplatform runtime, foundation, ui, resources | 1.12.2 | `:shared` | The UI toolkit; shared with the later iOS app |
| JetBrains Material 3 | 1.12.0-alpha03 | `:shared` | Accessible components with 48dp targets built in (BUILD-14) |
| JetBrains lifecycle viewmodel-compose, runtime-compose | 2.11.0 | `:shared` | `ViewModel` and `collectAsStateWithLifecycle` in common code |
| JetBrains Navigation 3 (`navigation3-ui`) | 1.2.0 | `:shared` | Google's recommended navigation for multi-screen apps |
| JetBrains `lifecycle-viewmodel-navigation3` | 2.11.0 | `:shared` | Scopes a ViewModel to a back-stack entry |
| kotlinx-coroutines | 1.11.0 | `:shared` | Already transitive through Compose and lifecycle |
| AndroidX DataStore Preferences (`datastore-preferences-core`) | 1.3.0 | `:shared` | The settings store in Google's KMP library table, for Android and iOS; subject to the router benchmark |
| AndroidX SQLite (`sqlite-framework`) | 2.7.1 | `:shared` | Thin driver API over the SQLite already on the phone; no native library added |
| OkHttp | 5.5.1 | `:shared` (androidMain) | HTTP/2, which Quad9's DNS-over-HTTPS requires |
| AndroidX Activity Compose | 1.13.0 | `:androidApp` | `setContent` and `enableEdgeToEdge` |
| AndroidX WorkManager | 2.12.0 | `:androidApp` | The six-hourly list update and the browser-role check (PERF-22) |

Firebase, LeakCanary, ProfileInstaller and the test libraries are approved in docs 07, 04, 03 and 10. Maven shows JetBrains artifacts about one patch behind their AndroidX counterparts (Navigation 3 is 1.2.2 on Google Maven); use the JetBrains coordinates and versions above.

### Rejected

| Library | Why not |
|---|---|
| Koin 4.2.2, Metro 1.6.0, kotlin-inject 0.9.0, Hilt | Manual injection covers a graph this small. Koin resolves at runtime, Metro is a compiler plugin on an unstable API, kotlin-inject is 0.x and adds KSP, Hilt cannot run in common code |
| Ktor 3.6.2 | A second layer over OkHttp on Android; its CIO engine has no HTTP/2 |
| Room 2.8.5, Room 3.0.3, SQLDelight 2.4.1 | One table of hashes does not need generated DAOs, KSP or a compiler plugin |
| `sqlite-bundled` | Ships a native SQLite per ABI; Google recommends it, we decline it for weight (see ARCH-13) |
| kotlinx-serialization | A compiler plugin and runtime with no current use (see ARCH-10) |
| multiplatform-settings, AppCompat | A wrapper over SharedPreferences; AppCompat is only needed for per-app language below Android 13 (see doc 09) |
| Navigation Compose 2.10 | Google now directs new apps to Navigation 3 |
| Cronet embedded, platform `HttpEngine` | Size, and `HttpEngine` is API 34+ against our minSdk 29 (not confirmed from an official page) |
| Material 3 Adaptive, window-size-class | No layout needs them yet; add when the redesign asks for a two-pane screen |
| Compose Hot Reload | Not confirmed to work for Android targets |

### Version catalog additions

```toml
[versions]
navigation3 = "1.2.0"
lifecycle-navigation3 = "2.11.0"
coroutines = "1.11.0"
datastore = "1.3.0"
sqlite = "2.7.1"
okhttp = "5.5.1"
work = "2.12.0"

[libraries]
navigation3-ui = { module = "org.jetbrains.androidx.navigation3:navigation3-ui", version.ref = "navigation3" }
lifecycle-viewmodel-navigation3 = { module = "org.jetbrains.androidx.lifecycle:lifecycle-viewmodel-navigation3", version.ref = "lifecycle-navigation3" }
datastore-preferences-core = { module = "androidx.datastore:datastore-preferences-core", version.ref = "datastore" }
sqlite-framework = { module = "androidx.sqlite:sqlite-framework", version.ref = "sqlite" }
okhttp = { module = "com.squareup.okhttp3:okhttp", version.ref = "okhttp" }
work-runtime = { module = "androidx.work:work-runtime", version.ref = "work" }

[plugins]
androidLibrary = { id = "com.android.library", version.ref = "agp" }
androidTest = { id = "com.android.test", version.ref = "agp" }
```

### Build files

```kotlin
// settings.gradle.kts
include(":androidApp", ":shared", ":engine", ":benchmark")

// every module: kotlin { compilerOptions { ... } } (AGP 9 built-in Kotlin) or kotlin { android { compilerOptions { ... } } } in :shared
compilerOptions {
    jvmTarget = JvmTarget.JVM_11
    allWarningsAsErrors = true
    extraWarnings = true
}

// engine/build.gradle.kts only
kotlin { explicitApi() } // verify: DSL placement under AGP 9 built-in Kotlin
```

`gradle.properties` needs no change: the configuration cache, build cache, non-transitive R classes and AndroidX are already on.

## How we check it

| Rule | Check | When |
|---|---|---|
| BUILD-1, BUILD-2 | Review of any diff to `libs.versions.toml` or the Gradle wrapper against the two compatibility tables | Each toolchain pull request |
| BUILD-3, BUILD-6 | `:engine` and `:shared` have no `project(...)` dependencies; read from `./gradlew :engine:dependencies` | None automated yet |
| BUILD-7 | Search build files for quoted version strings | None automated yet |
| BUILD-8 | CI runs the build twice and expects the second run to reuse the configuration cache entry (verify the exact log line) | Every CI build |
| BUILD-9 | The file is tracked by git | Review |
| BUILD-11 | The compiler fails the build | Every build |
| BUILD-13 | Pull-request template section with the five answers, plus the vetting record from QA-16 (doc 10) | Each dependency pull request |
| BUILD-16 | PERF-11's check in doc 03; size and startup numbers are recorded from minified builds only | Before each release |
| BUILD-17 | Review: `:androidApp` declares no product flavors, and FIRE-9's source gate keeps Firebase imports in one file | Every pull request that touches the build files or `reports/` |

## Open questions

### Changes to the plan
- BUILD-17: no F-Droid or Firebase-free flavor in v1. The plan describes an F-Droid build without the Firebase libraries. Still open.
- BUILD-6: the engine reaches Kotlin through a hand-written wrapper module, where the plan names UniFFI bindings. RUST-1 in doc 08 owns that change.
- BUILD-13: adds a measured case for every new dependency (size, start-up work, permissions) to the plan's denylist, permission allowlist and dependency verification.
- BUILD-11: compiler warnings fail the build, a gate the plan does not list.

### Open decisions
- No `foss` flavor in v1 (BUILD-17, our call), or build the `play` and `foss` flavors now? Two flavors mean Firebase code and plugins in `play` only, a no-op reports class in `foss`, and doc 10's dependency checks run once per flavor.
- Stay on AGP 9.1.1, or move to AGP 9.3.x now? 9.3.1 is the highest AGP that Kotlin 2.4.21 documents and its Gradle minimum (9.5.0) is already met. It adds the new R8 `optimization {}` DSL and the R8 Configuration Analyzer (doc 03). Our call is to stay until the first prototype builds, then bump alone.
- Compiler gates (BUILD-11): warnings as errors from the first commit and `explicitApi()` on `:engine` only are our call. The alternatives are warnings as errors in CI only, so local experiments are not blocked, and `explicitApi()` on `:shared` too.
- Material 3 on an alpha artifact (`1.12.0-alpha03`): acceptable for a v1 release, or should the release wait for Compose Multiplatform 1.13 stable?
- 32-bit ARM in release builds: doc 08 owns the ABI question.

### Verify in the first prototype build
- The release build passes with the configuration cache on once the cargo task and the Firebase plugins are wired.
- Release-APK size delta of DataStore (it brings datastore-core; Okio is unconfirmed), `sqlite-framework`, OkHttp and Navigation 3, each measured with APK Analyzer after R8. Whether DataStore stays the settings store is doc 03's question.
- `datastore-preferences-core` 1.3.0 resolves for the Android target from `commonMain` without `datastore-preferences`.
- Gradle 9.5.1 with Kotlin 2.4.21 prints no deprecation warnings that `allWarningsAsErrors` or `--warning-mode fail` would turn into failures.
- Whether a `lint {}` block and a `:shared:lint` task exist under the KMP library plugin (community reports say they may not; doc 10 owns the answer).
- If Performance Monitoring is kept (doc 07 owns that question): it pulls OkHttp 4.12.0 transitively, so confirm Gradle resolves to 5.5.1 and that Performance still works.

## Sources
- [KMP compatibility guide](https://kotlinlang.org/docs/multiplatform/multiplatform-compatibility-guide.html)
- [About AGP: Gradle and Studio compatibility](https://developer.android.com/build/releases/about-agp)
- [AGP 9 migration for KMP](https://kotlinlang.org/docs/multiplatform/multiplatform-project-agp-9-migration.html)
- [Android KMP library plugin](https://developer.android.com/kotlin/multiplatform/plugin)
- [Android architecture recommendations](https://developer.android.com/topic/architecture/recommendations)
- [Gradle configuration cache](https://docs.gradle.org/current/userguide/configuration_cache.html), [isolated projects](https://docs.gradle.org/current/userguide/isolated_projects.html), [daemon JVM](https://docs.gradle.org/current/userguide/gradle_daemon.html)
- [Kotlin Gradle compiler options](https://kotlinlang.org/docs/gradle-compiler-options.html), [What's new in Kotlin 2.4](https://kotlinlang.org/docs/whatsnew24.html)
- [Compose Multiplatform 1.12.0 release](https://github.com/JetBrains/compose-multiplatform/releases/tag/v1.12.0), [compatibility and versioning](https://kotlinlang.org/docs/multiplatform/compose-compatibility-and-versioning.html)
- Versions read from [Maven Central](https://repo1.maven.org/maven2/) and [Google Maven](https://dl.google.com/dl/android/maven2/) metadata on 2026-11-29.
- Quotes and the full version table: `research_notes/Cgat Android foundation 2026/kmp_architecture_build.md` (sections 1, 11, 12) and `compose_ui_build_gaps.md` (section 7).
