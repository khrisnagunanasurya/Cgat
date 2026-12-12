# Android startup measurement, R8 keep rules, app size and Rust-via-FFI: remaining gaps (as of 2026-11-29)

Method: pages fetched 2026-11-29. The fetch tool returns page text (mostly raw, sometimes summarized); quotes below are copied from returned text. Where a quote came from the fetch tool's own paraphrase of a page, it is marked "(tool-quoted)". Nothing here repeats startup_performance_r8.md or rust_engine_android.md, except where a gap there is closed. Budget exceeded the usual 15 calls (about 30) because of the question count.

## Android vitals startup thresholds, TTID and TTFD, and what they mean for a no-draw activity

### Takeaway
Play flags cold start at 5 s or more, warm at 2 s or more and hot at 1.5 s or more, all measured as TTID (time to first frame). No Google page says what the metric does for an activity that finishes without drawing; the closest text says the logcat `total` time can include an earlier activity that "doesn't display anything".

### Cited Findings
- Thresholds, verbatim: "Cold startup takes 5 seconds or longer. Warm startup takes 2 seconds or longer. Hot startup takes 1.5 seconds or longer." and "Android vitals uses the time to initial display (TTID) metric." — [App startup time in Android vitals](https://developer.android.com/google/play/vitals/launch-time.md.txt). Page has no date; no sign it changed.
- TTID: "TTID is the time it takes to display the first frame of the app's UI, including process initialization during a cold start, activity creation during a cold or warm start, and displaying the first frame." — same Android vitals page. Also: "Time to initial display (TTID) is the time it takes to display the first frame of the app's UI... TTID is reported automatically for every app by the Android Framework." — [Launch time](https://developer.android.com/topic/performance/issues/launch-time)
- TTFD: "Time to full display (TTFD) is the time it takes for an app to become interactive for the user." "The TTFD is the time elapsed from when the system receives the app launch intent to when `reportFullyDrawn` is called. If you don't call `reportFullyDrawn`, no TTFD value is reported." — [Launch time](https://developer.android.com/topic/performance/issues/launch-time)
- Trampoline-adjacent text: "The `total` time measurement begins at the app process start and can include another activity that is started first but doesn't display anything to the screen." — [Launch time](https://developer.android.com/topic/performance/issues/launch-time)
- Cold start sequence, verbatim list: system tasks "Load and launch the app. Display a blank starting window for the app immediately after launch. Create the app process."; app tasks "Create the app object. Launch the main thread. Create the main activity. Initialize the UI. Draw the UI on the screen." Also: "When the app process completes the first draw, the system process swaps out the displayed background window." — [Launch time](https://developer.android.com/topic/performance/issues/launch-time)
- Baseline-profile page: "If `reportFullyDrawn` is never called, the TTID is reported instead." — [Create Baseline Profiles](https://developer.android.com/topic/performance/baselineprofiles/create-baselineprofile.md.txt)

### Inferences
- Play's startup vital is defined on first-frame display, so a router that never draws probably produces no TTID sample for itself. The `total` note suggests the sample may attach to the activity that does draw (the other app's, not yours, since it is another package). I found no source that confirms either outcome. Treat the startup vital as not covering the trampoline.
- Closes the earlier gap: older recollection of 5 s / 2 s / 1.5 s is now confirmed by a current page.

### Gaps
- No Google source says whether Play vitals records a startup event for an activity that finishes before drawing. Measurement that would answer it: ship a build, then compare Play Console "App startup time" sample counts with launch counts from your own counter, or run `adb shell am start -W` on the exported activity and check whether `ThisTime`/`TotalTime` and a `Displayed` logcat line appear.

## Macrobenchmark for a no-draw activity

### Takeaway
`StartupTimingMetric` is defined on rendering the destination's first frame, so it cannot time a no-draw activity; use `TraceSectionMetric` on an `androidx.tracing` `trace("name") {}` section instead. `startActivityAndWait(intent)` is Google's documented way to launch with a custom intent. Google strongly discourages emulators for benchmarks, and Macrobenchmark errors out on an emulator.

### Cited Findings
- `StartupTimingMetric` fields, verbatim: "`timeToInitialDisplayMs`: The amount of time from when the system receives a launch intent to when it renders the first frame of the destination screen." and "`timeToFullDisplayMs`: ... to when the app reports fully drawn..." — [Capture Macrobenchmark metrics](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-metrics). The page never states what happens with no first frame (gap).
- `TraceSectionMetric`: "captures the number of times a specific trace section occurs and the absolute amount of time it takes to execute. For time tracking, it outputs the minimum, median, and maximum times in milliseconds. The target trace section is defined either by the function call `trace(sectionName)` or the lower-level block boundaries between `Trace.beginSection(sectionName)` and `Trace.endSection()` or their async variants." Marked "Experimental". — [Capture Macrobenchmark metrics](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-metrics)
- "By default, the metric only outputs trace sections compiled directly from your own application package binaries. To include processes originating from outside your app's package boundary, set the property `targetPackageOnly = false`." Modes: example uses `TraceSectionMetric("EntryRowCustomTrace", TraceSectionMetric.Mode.Sum)`; "Mode.Sum measures combined duration and also how many times it occurred in the trace." — same page
- "At least one type of metric is required for the benchmark to run." — same page
- Custom trace usage, verbatim: "defined inside the composable item layers using the standard Kotlin `trace(sectionName) { ... }` block wrapper. To provide data for `TraceSectionMetric`, you must wrap the target UI components inside your application's production codebase with the standard Jetpack runtime `trace` block wrapper". Custom events: [Define custom events](https://developer.android.com/topic/performance/tracing/custom-events) (linked, not fetched).
- `StartupMode` and `CompilationMode`: "Macrobenchmarks can specify a `CompilationMode`... By default, Macrobenchmarks are run with `CompilationMode.DEFAULT`, which installs a Baseline Profile---if available---on Android 7 (API level 24) and later." Options listed: `CompilationMode.Full`, `.Partial`, `.None`, `.Ignore`. "Each benchmark clears profile data before it starts". `StartupMode` values `COLD`, `WARM`, `HOT`; "If `StartupMode.COLD` is used, the app process is killed between the execution of `setupBlock` and `measureBlock`". — [Write a Macrobenchmark](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview)
- Custom-intent launch: the page's Compose example calls `startActivityAndWait()` inside the measure block; the overview does not show an intent-arg example. The metrics page shows setup using `startIntent(Intent("$packageName.COMPOSE_ACTIVITY"))` inside `uiAutomator {}`. A page-level quote for `startActivityAndWait(intent)` was not found (earlier first-pass note guessed it; still unverified). — [Write a Macrobenchmark](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview), [metrics](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-metrics)
- Target app must be profileable and non-debuggable: "the app must be `profileable`"; "Configure the benchmarked app as close to the release version or production as possible. Set it up as non-debuggable and preferably with minification on". Also needs "`ProfilerInstaller` 1.3 or later". Use Android 14+ to persist compile state: "Use Android 14 (API level 34) or later to persist state when benchmarking." — [Write a Macrobenchmark](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview)
- Emulator and CI, verbatim: "We discourage running the benchmarks on an emulator, as they don't produce performance numbers representative of the end-user experience." and "Macrobenchmark also returns errors when attempting to measure an emulator or on a low-battery device, which might compromise core availability and clock speed." — [Write a Macrobenchmark](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview). CI page: "Run benchmarks on physical Android devices. While they can run on emulators, it's strongly discouraged because it doesn't represent a realistic user experience and instead provides numbers tied to the host OS and hardware capabilities. Consider using real devices or a service that lets you run tests on real devices, such as Firebase Test Lab." and "Although benchmarks are instrumented tests, results aren't just a pass or fail." — [Benchmark in Continuous Integration](https://developer.android.com/topic/performance/benchmarking/benchmarking-in-ci.md.txt)
- The CI page does not mention Gradle Managed Devices for benchmarks. GMD appears only in Baseline Profile generation: "set `aosp` as the `systemImageSource`, because you need root access for the Baseline Profile generator", and "you can generate the Baseline Profile on devices running Android 13 (API 33) and higher without root access" (Macrobenchmark 1.2.0-alpha06+). — [Create Baseline Profiles](https://developer.android.com/topic/performance/baselineprofiles/create-baselineprofile.md.txt)
- `androidx.tracing:tracing` Maven metadata: latest and release tag both `2.1.0-alpha01`; preceding versions `2.0.1` to `2.0.5`. Latest stable is therefore 2.0.5 (inference from the version list order). `tracing-perfetto` stable 1.0.1 per earlier note. — [Maven metadata](https://dl.google.com/dl/android/maven2/androidx/tracing/tracing/maven-metadata.xml)

### Inferences
- Plan: wrap the router body (intent parse, Rust call, `startActivity`) in `trace("router") {}`, use `TraceSectionMetric("router", Mode.Sum)` plus `startupMode = COLD` and `CompilationMode.Partial()` vs `.None()`. `targetPackageOnly` defaults to your package, which matches. The no-draw case is still unproven; run it once and confirm the metric returns data.
- The time to the forwarded app's first frame is not reachable with `StartupTimingMetric` of your package, since that is another process. Use Perfetto with `am start -W`-style wall time, or custom traces.
- Because emulators are rejected by the library, use a physical mid-range device for numbers; the CI page offers Firebase Test Lab as the Google-named option. GMD with a managed emulator is fine only for Baseline Profile generation, not for timing.

### Gaps
- No source on `StartupTimingMetric` output when no first frame is drawn. Measurement: one `measureRepeated` run against the exported activity and inspect the JSON for missing `timeToInitialDisplayMs`.
- No page quote for `startActivityAndWait(intent)` with a custom intent in the fetched pages (API exists in the reference; not fetched).

## Baseline Profile generation for a non-launcher entry point, and KMP shared code

### Takeaway
Google's pages show `BaselineProfileRule.collect(packageName) { startActivityAndWait() }`; no page covers custom intents or non-launcher activities, nor KMP shared modules. Profile rules are generated from what runs in the app process and are written per app module.

### Cited Findings
- Generator shape: `baselineProfileRule.collect(packageName = "com.example.app", profileBlock = { startActivityAndWait() })` and a UI Automator form `uiAutomator { startApp(PACKAGE_NAME) }`. "The generator can contain interactions with your app beyond app startup." — [Create Baseline Profiles](https://developer.android.com/topic/performance/baselineprofiles/create-baselineprofile.md.txt)
- Startup rule: "Make sure that any tests related to app startup are in a `rule` block with `includeInStartupProfile` set to `true`; conversely, for optimal performance make sure that any tests not related to app startup are not included in a Startup Profile." — same page
- Output location: "it copies the generated Baseline Profile to the `src/variant/generated/baselineProfiles/baseline-prof.txt` file in the module that is being profiled." — same page. Plugin is applied to the `com.android.application` module and the `:baseline-profile` `com.android.test` module has `targetProjectPath = ":app"`.
- Tip from the same page: code that runs after the fully-drawn signal "isn't included in the Baseline Profile" unless `FullyDrawnReporter` delays it. For a no-draw activity there is no fully-drawn signal; this matters only for what `collect` waits for (it runs `profileBlock` and then collects), not shown for non-UI flows.
- Baseline-profile limit: AGP 9.1 row of the overview table (earlier note) says full source-set directory support for library modules; no statement about KMP shared modules.

### Inferences
- A custom intent should work through `startActivityAndWait(intent)` in `profileBlock` because `MacrobenchmarkScope` exposes it (reference page not fetched), so confirm by checking that rules for router classes appear in `baseline-prof.txt`. Unverified.
- Profile rules name classes and methods by their dex identity, not by module, so shared-module code compiled into the same app dex is covered when R8 maps the rules; Google states the AGP 8.2+ behavior "R8 rewrites profile rules" (earlier note). I found no Google sentence that says KMP shared modules are covered, so the claim is inference. Check by reading the generated `baseline-prof.txt` for shared-module package names after one run.

### Gaps
- No source on custom-intent profile generation, no-draw entry points or KMP shared modules. Measurement: generate once, grep the profile for the Rust-bridge class, router activity and one shared-module class.

## Startup internals, ContentProviders, App Startup, WorkManager on-demand init

### Takeaway
Google says content providers are expensive and recommends one shared `InitializationProvider`; initializers can be removed with `tools:node="remove"` and run lazily; WorkManager can be taken off the startup path by removing its initializer and implementing `Configuration.Provider`.

### Cited Findings
- "content providers are expensive to instantiate and can slow down the startup sequence unnecessarily. Additionally, Android initializes content providers in an undetermined order." and "Instead of defining separate content providers for each component you need to initialize, App Startup allows you to define component initializers that share a single content provider. This can significantly improve app startup time." — [App Startup](https://developer.android.com/topic/libraries/app-startup) (1.2.0 shown)
- Remove one initializer: "adding the following to the manifest file disables automatic initialization for `ExampleLogger`: `<meta-data android:name="com.example.ExampleLoggerInitializer" tools:node="remove" />`" and "You use `tools:node="remove"` in the entry instead of simply removing the entry in order to make sure that the merger tool also removes the entry from all other merged manifest files." Note: "Disabling automatic initialization for a component also disables automatic initialization for that component's dependencies." — same page
- Remove all: "To disable all automatic initialization, remove the entire entry for `InitializationProvider` from the manifest" (`<provider android:name="androidx.startup.InitializationProvider" android:authorities="${applicationId}.androidx-startup" tools:node="remove" />`). Lazy path: `AppInitializer.getInstance(context).initializeComponent(ExampleLoggerInitializer::class.java)`; "This is called *lazy initialization*, and it can help minimize startup costs." — same page
- Merging: the page says initializers are discovered through `<meta-data>` entries under one `InitializationProvider`, and the `tools:node="merge"` attribute "ensures that the manifest merger tool properly resolves any conflicting entries". It gives no separate "merge your initializers" advice beyond sharing a single provider.
- App-level lazy init: "the solution is lazy initialization. In other words, only initialize objects that are immediately needed." and "If your app uses content providers to initialize app components at startup, consider using the App Startup library instead." — [Launch time](https://developer.android.com/topic/performance/issues/launch-time)
- WorkManager on-demand: "On-demand initialization lets you create WorkManager only when that component is needed, instead of every time the app starts up. Doing so moves WorkManager off your critical startup path, improving app startup performance." Remove only its node: `<meta-data android:name="androidx.work.WorkManagerInitializer" android:value="androidx.startup" tools:node="remove" />` inside the `InitializationProvider` provider with `tools:node="merge"`. "Have your `Application` class implement the `Configuration.Provider` interface... When you need to use WorkManager, make sure to call the method `WorkManager.getInstance(Context)`. WorkManager calls your app's custom `getWorkManagerConfiguration` method to discover its `Configuration`. You don't need to call `WorkManager.initialize` yourself." Also: "Since WorkManager 2.6, App Startup is used internally within WorkManager." and "You must remove the default initializer for a custom `getWorkManagerConfiguration()` implementation to take effect." — [Custom configuration](https://developer.android.com/develop/background-work/background-tasks/persistent/configuration/custom-configuration)
- This confirms the earlier note's unverified inference about removing `WorkManagerInitializer`.

### Inferences
- Trampoline cold start: remove WorkManager's meta-data node, make `Application` implement `Configuration.Provider`, and call `WorkManager.getInstance(context)` only from the UI path or a deferred job-scheduling call. If no other library uses `androidx.startup`, remove the whole provider.
- A caveat of on-demand init: the page says Application is used for the configuration, so the `Application` class is still instantiated in the router process; keep its constructor and `onCreate` empty.

### Gaps
- No Google source gives a millisecond cost for a ContentProvider at startup. Measurement: Perfetto trace of a cold start; slices `ActivityThread.handleBindApplication` and `installProvider`.

## R8 keep-rule best practices

### Takeaway
Google's pages say narrow keep rules enable optimization, avoid package-wide and `**` rules, never use global options in library consumer rules, and prefer `keepclassmembers` (use `keep` only with modifiers). JNI-called code needs keep rules, ideally generated from Jetpack Keep annotations. The pages show `-printconfiguration`, `-whyareyoukeeping` and the R8 Configuration Analyzer for checking.

### Cited Findings
- "**Narrow keep rules enable maximum optimization**... **Broad keep rules prevent optimization:** Declaring package-wide rules or wide wildcards prevents R8 from optimizing entire classes and all of their members. R8 can't remove, inline, merge, or obfuscate that code." and "Overly broad keep rules directly lead to bloated DEX binaries, increased app memory footprint, slower startup times (TTID and TTFD), and higher ANR rates." — [Keep rules overview](https://developer.android.com/topic/performance/app-optimization/keep-rules-overview)
- JNI: "Code called from Java Native Interface (JNI): When native (C or C++) code calls a Java or Kotlin method, or Java or Kotlin code calls C++ code with JNI, the call is based on a dynamic string lookup of the method's name. R8 can't see the dynamic string-based method call, and so its optimizations might break your code." and "you can annotate that code with Jetpack Keep annotations instead of writing keep rules manually. Its Gradle plugin generates the keep rules from the annotations at build time." Also "you should limit the use of reflection and avoid calls from native code into your Java or Kotlin code where possible". — [Keep rules overview](https://developer.android.com/topic/performance/app-optimization/keep-rules-overview)
- Keep-option advice: "Avoid using `keep` without keep option modifiers because this limits optimizations, and the options that end with 'names', such as `keepnames`... We recommend mostly using `keepclassmembers`, since it enables the most optimizations." and "It is recommended that you always specify some members." and "If you don't specify members, R8 implicitly changes the rule to keep the default constructor". Package-wide: "Package-wide keep rules should only be used temporarily when enabling R8." — [Add keep rules](https://developer.android.com/topic/performance/app-optimization/add-keep-rules.md.txt)
- The page does not contain a native-method-specific rule such as `-keepclasseswithmembernames class * { native <methods>; }`. It does contain the example form `-keepclassmembers,allowoptimization class com.example.MyClass { void someSpecificMethod(); }`.
- Library consumer rules: "No broad or package-wide keep rules"; "Don't include package-wide keep rules (such as `-keep class com.mylibrary.** {*; }`)"; "**No inappropriate global rules:** Never use global options like `-dontobfuscate` or `-allowaccessmodification`."; "If your library crashes under R8, the solution is to identify the specific reflection or JNI entry point and add a targeted rule, not to keep the entire package."; "By default, starting with AGP 9.0, publishing a library fails if its consumer keep rules contain global options." Consumer rules are set with `consumerProguardFiles("consumer-proguard-rules.pro")` for AARs and `META-INF/proguard/` for JARs. "Consumer keep rules must specify rules that keep whatever the library reflects on. If a library uses reflection or JNI to call into its code..." — [Optimization for library authors](https://developer.android.com/topic/performance/app-optimization/library-optimization.md.txt)
- `-keep` semantics: "The `-keep` rule prevents R8 from running any of its optimization passes." — same page
- `-dontoptimize` / `-dontobfuscate`: the troubleshooting page recommends them only temporarily: "Temporarily turn off obfuscation... Add the `-dontobfuscate` and `-dontoptimize` flags to the keep rules file to help you pinpoint problematic code." — [Test and troubleshoot](https://developer.android.com/topic/performance/app-optimization/test-and-troubleshoot-the-optimization.md.txt). The AGP 9.0 note about dependencies' `-dontoptimize` is in the earlier note.
- Checking rules: "To output a full report of all the rules that R8 applies... `-printconfiguration <output-dir>/<report-name>.txt`"; default `<module-name>/build/outputs/mapping/<build-type>/configuration.txt`. "use the configuration option `-whyareyoukeeping`... R8 outputs a path from the kept code to one of your app's entry points." — same troubleshooting page. Broad rules: "To find broad or unnecessary keep rules, including those from third-party libraries, use the R8 Configuration Analyzer. It reports shrinking, optimization, and obfuscation scores" — [Keep rules overview](https://developer.android.com/topic/performance/app-optimization/keep-rules-overview)
- Legacy file warning: "The `proguard-android.txt` file has legacy configurations that prevent most optimizations." — same overview.
- Negated member patterns need AGP 9.2.0+ (page text), relevant if upgrading from 9.1.1.
- Also: the page tells KMP-adjacent library authors the same, but a link to "Keep rules best practices" (`keep-rules-best-practices`) exists and was not fetched.

### Inferences
- For the Rust bridge: if Kotlin declares `external fun` methods and Rust looks them up by JNI name (`Java_..._name`) or registers natives, R8 must not rename the declaring class or method. The documented, targeted way is Jetpack Keep annotations or a rule like `-keepclasseswithmembers,allowoptimization class <bridge> { native <methods>; }`. The second form is mine (modifier from the page), not a page example; test it by checking `UnsatisfiedLinkError` in a release build and the output of `-printconfiguration`.
- If the Rust code calls back into Kotlin (JNI `FindClass`/`GetMethodID`), add a narrow `keepclassmembers` for exactly those members; avoid doing this at all per the page note.

### Gaps
- No Google page has an explicit `native` methods rule. Measurement: build release, run the trampoline once on a device, grep `configuration.txt` for the rule and confirm no `UnsatisfiedLinkError`.

## Locale, density and language splits

### Takeaway
Google documents `generateLocaleConfig` in `androidResources {}` and the `bundle { language { enableSplit } }` switch; it says apps with an in-app language picker must disable language splits or use on-demand language download. I could not fetch a page that documents `androidResources { localeFilters }` or the Indonesian `in`/`id` handling.

### Cited Findings
- `generateLocaleConfig`: "use the `generateLocaleConfig` setting in the `androidResources {}` block of the module-level `build.gradle.kts` file... The feature is off by default." Snippet `android { androidResources { generateLocaleConfig = true } }`; default locale via `res/resources.properties` with `unqualifiedResLocale=en-US`. "AGP uses the resources in the `res` folders of your app modules and any library module dependencies to determine the locales to include in the `LocaleConfig` file." Works on Android 13+, needs `compileSdk` 33+. — [Per-app language preferences](https://developer.android.com/guide/topics/resources/app-languages)
- Indonesian code in Google's sample `locale_config.xml`: `<locale android:name="in"/> <!-- Indonesian -->` (and `iw` for Hebrew). That shows the legacy qualifier is used in Google's own sample. — [Per-app language preferences](https://developer.android.com/guide/topics/resources/app-languages)
- The same page still documents the older DSL: "specify the same languages using the `resourceConfigurations` property... `resourceConfigurations += ["en", "en-rGB", "fr", "ja", "b+zh+Hans+MO", "b+zh+Hant+MO"]`" and "When the `resourceConfigurations` property is present, the build system only includes language resources in the APK for these specified languages". It does not show `localeFilters`.
- Language splits, verbatim: "By default, when you build an app bundle, it supports generating configuration APKs for each set of language resources, screen density resources, and ABI libraries." `bundle { language { enableSplit = false } }`; "This property is set to true by default... These resources are instead packaged with each base and feature APK." — [Configure the base module](https://developer.android.com/guide/app-bundle/configure-base)
- In-app picker: "For apps that offer a language picker inside the application and dynamically change the app's language, independent of the system level language setting, you must make some changes to prevent crashes due to missing resources. Either set the `android.bundle.language.enableSplit` property to `false`, or consider implementing on-demand language downloads using the Play Core library" — same page. Also "Google Play determines which language resources to install with the app based on the language selection in the user's device settings."
- "The `splits` block is ignored" for bundles; use `android.bundle` — same page.
- A web search surfaced a Bitrise page that shows `defaultConfig { androidResources { localeFilters ... } }` (secondary, not fetched in full); no primary page found for `localeFilters`, and nothing on `in` vs `id` — [search results](https://developer.android.com/guide/topics/resources/app-languages)

### Inferences
- With an in-app picker (framework `setApplicationLocales`), keep language splits disabled so that both `en` and `in` strings ship in the base APK. With only two languages the size cost is small.
- Likely DSL (unverified, from memory of the AGP DSL and the Bitrise snippet): `android { defaultConfig { androidResources { localeFilters += listOf("en", "in") } } }`. Verify by building and listing `res` qualifiers in APK Analyzer or `aapt2 dump resources`. If `in` strings vanish, add `id`.

### Gaps
- No primary source for `localeFilters` exact DSL, the `in`/`id` alias behavior, or `generateLocaleConfig` interaction with `localeFilters`. Measurement: `aapt2 dump badging app.apk | grep locales` and `bundletool build-apks --connected-device` on a device set to Indonesian.

## Native libraries in AGP 9: ABIs, Play 64-bit, KMP library jniLibs

### Takeaway
`abiFilters` is documented as `ndk { abiFilters 'arm64-v8a', 'x86_64' }`; the NDK page calls AABs or splits "strongly recommended". The current Play 64-bit rule text and the armeabi-v7a device share are not available from a primary page I could fetch. The `com.android.kotlin.multiplatform.library` plugin explicitly omits Android native-build support and Google's workaround is a separate `com.android.library` module.

### Cited Findings
- "Gradle ... builds for all non-deprecated ABIs by default. To restrict the set of ABIs that your application supports, use `abiFilters`... `android { defaultConfig { ndk { abiFilters 'arm64-v8a', 'x86_64' } } }`" — [NDK ABIs](https://developer.android.com/ndk/guides/abis)
- "A fat APK is significantly larger than one containing only the binaries for a single ABI... It is strongly recommended that you take advantage of either App Bundles or APK Splits" — same page. Layout `/lib/<abi>/lib<name>.so`; "If none is found, and you have defined a secondary ABI, the service scans for shared libraries" — same page. ABI list: armeabi-v7a, arm64-v8a, x86, x86_64.
- Bundle ABI splits: `bundle { abi { enableSplit = true } }`, default true; density default true. — [Configure the base module](https://developer.android.com/guide/app-bundle/configure-base)
- KMP library plugin: "omitting support for Android-specific native builds, AIDL, and RenderScript". Native: "Native code integration in Kotlin Multiplatform is handled directly by KMP's own native targets (such as `androidNativeArm64` and `androidNativeX86`) and its C-interop capabilities." and "if you need native build support via `externalNativeBuild`, our recommendation is to create a separate standalone `com.android.library` module where you can integrate native code, and consume that standalone library from your Kotlin Multiplatform library project's `androidMain` source set." — [Android-KMP plugin](https://developer.android.com/kotlin/multiplatform/plugin)
- The page does not mention `jniLibs` or prebuilt `.so` files for that plugin. Plugin prerequisites: AGP 8.10.0, KGP 2.0.0. `androidLibrary {}` deprecated since AGP 9.1.0-alpha09; use `android {}` (AGP 8.12.0+). Android resources are opt-in (`androidResources { enable = true }`). Build types and flavors unsupported. — same page
- 64-bit text found only in the 2019 Android Developers Blog (secondary-age source): Google announced "apps using native code must provide a 64-bit version (in addition to the 32-bit version)", and "Google Play would stop serving apps without 64-bit versions on 64-bit capable devices starting August 1, 2021" (tool summary of the post, not a raw quote; possibly outdated, before 2025) — [Get your apps ready for 64-bit](https://android-developers.googleblog.com/2019/01/get-your-apps-ready-for-64-bit.html). The 16 KB page requirement (earlier note) is current.

### Inferences
- Because the plugin omits native builds and does not document `jniLibs`, put the `.so` into the `com.android.application` module (`src/main/jniLibs/<abi>/`), where it is plainly supported, or a small standalone `com.android.library` module as Google suggests. Whether `src/androidMain/jniLibs` is packaged by the KMP library plugin is not documented; test by inspecting the AAR (`unzip -l`).
- Shipping arm64-v8a only satisfies the 64-bit rule; omitting armeabi-v7a drops 32-bit-only devices (they will not see the app in Play, or crash on install via sideload). Share of armeabi-v7a devices in 2026: no primary source. Measurement: Play Console device catalog / "Statistics > Devices" by ABI.
- Earlier note said `useLegacyPackaging=false` is documented on the reduce-APK-size page; this session did not re-fetch the default under AGP 9 (gap remains).

### Gaps
- Current Play 64-bit requirement text (support.google.com) not retrievable; armeabi-v7a share on Play not found; AGP 9 default of `useLegacyPackaging` not verified here.

## UniFFI panics, Mozilla loading, Gobley status, UniFFI JNI backend

### Takeaway
UniFFI wraps each Rust call in `catch_unwind` and reports a caught panic to the foreign side as an internal-error status that bindings turn into an internal exception (Kotlin class `InternalException`); with `panic=abort` it cannot catch. Mozilla ships the JNA dependency as `@aar` for Android and builds one "megazord" `.so`. Gobley has no release after 0.3.7 (2025-10-08) and its AGP 9 work is in open PRs and issues.

### Cited Findings
- Panic handling: "UniFFI uses `std::panic::catch_unwind` to try to catch any panics in the Rust code." "The main reason is to prevent them from moving up the call stack into the foreign language's frames," and "UniFFI can't always catch panics, for example when the Rust panic handler is set to `abort`." (tool-quoted) — [UniFFI 0.32 Rust calls](https://mozilla.github.io/uniffi-rs/0.32/internals/rust_calls.html)
- Foreign side (tool-quoted): "The generated Rust code sets `code` to `RustCallStatusCode::InternalError`"; "The foreign bindings are responsible throwing some sort of UniFFI internal exception." and "If possible, this exception should contain the error message." The fetch tool also noted the enum is named `UnexpectedError` in the page's code (page inconsistency).
- Kotlin class name: Mozilla's generated docs list `InternalException` as a Kotlin class extending `Exception` with a message string — [application-services Kotlin docs](https://mozilla.github.io/application-services/kotlin/kotlin-components-docs/uniffi.context_id/-internal-exception/index.html) (listed in search results; page not fetched). Real-world traces: Mozilla Bugzilla 1989864 shows `InternalException: null RustBuffer had non-zero capacity` from `uniffiCheckCallStatus` — [Bug 1989864](https://bugzilla.mozilla.org/show_bug.cgi?id=1989864) (search summary).
- Source reference: `uniffi_core` `ffi/rustcalls.rs` holds the `catch_unwind` call and a second `catch_unwind` around converting the panic payload to a string — [rustcalls.rs 0.31.0](https://docs.rs/uniffi_core/0.31.0/src/uniffi_core/ffi/rustcalls.rs.html) (search summary).
- Mozilla packaging (search summary, not raw page text): each component AAR "depends on a separate shared 'megazord' AAR in which all the rust code has been compiled together into a single .so file"; the build pulls JNA as an AAR for UniFFI, using the AAR for `implementation` and the JAR for `testImplementation`; the exported API is in `libmegazord.so` — [megazords design](https://mozilla.github.io/application-services/book/design/megazords.html), [Android FAQs](https://mozilla.github.io/application-services/book/android-faqs.html), [UniFFI Gradle guide](https://mozilla.github.io/uniffi-rs/next/kotlin/gradle.html). The `@aar` classifier and JNA 5.12.0 minimum are in the earlier note.
- Gobley status (issue list search, fetched 2026-11-29): #288 "AGP 9" (opened 2026-06-29, state not shown); PR #282 "Update to support AGP 9.1.0" (opened 2026-03-08, updated 2026-05-27, 11 comments, state not shown); PR #281 "Add support for AGP verison 9" closed (draft) 2026-03-08; issue #153 "Add support for the `com.android.kotlin.multiplatform.library` plugin" opened 2025-07-26, milestone 0.4.0, 15 comments; issue #285 "Generated JNA ProGuard rules are not comprehensive" (2026-04-13). No issue found that mentions Kotlin 2.4. — [Gobley issues](https://github.com/gobley/gobley/issues?q=AGP+9)
- UniFFI JNI backend: nothing new this session beyond the earlier note (experimental block in the unreleased changelog; "2-4x" claim unverified).

### Inferences
- A project on AGP 9.1.1 + Kotlin 2.4.21 + the KMP library plugin would use Gobley 0.3.7 off a released artifact that predates every AGP 9 issue above; compatibility is unproven and likely needs the unmerged work. This is an inference from release dates (0.3.7 on 2025-10-08, AGP 9.0 around Q4 2025) and open items.
- The lowest-risk UniFFI approach is the Mozilla pattern: generate Kotlin with `uniffi-bindgen` in a Gradle task, JNA as `@aar`, and `.so` packaged in the app module. For a trampoline with a few functions, the earlier note's hand-written JNI route avoids JNA cost.
- `panic=abort` plus UniFFI means a Rust panic kills the process (SIGABRT, native crash) instead of a Kotlin exception; the exception path requires `panic=unwind`.

### Gaps
- UniFFI user guide page on Kotlin panic behavior (the manual page itself) was not located; evidence is the internals page and generated docs. Gobley PR/issue open-or-closed state not shown by the fetch. Release notes for Gobley after 0.3.7 not found (none appears to exist). Measurement: build a hello-world Gobley 0.3.7 project on AGP 9.1.1 and see whether Gradle sync succeeds.

## Rust binary size and `panic`

### Takeaway
`catch_unwind` only catches unwinding panics; with `panic = "abort"` it does nothing useful. min-sized-rust's size profile is `opt-level = "z"`, `lto = true`, `codegen-units = 1`, `panic = "abort"`, `strip = true`, so for FFI that must catch panics use `panic = "unwind"` and keep the rest. The `idna` docs I could fetch do not describe the data-size trade-off.

### Cited Findings
- std docs (tool-quoted): "This function **might not catch all Rust panics**. A Rust panic is not always implemented via unwinding, but can be implemented by aborting the process as well. This function _only_ catches unwinding panics, not those that abort the process." The page does not use the literal phrase "panic=abort". Also: "Rust functions that are expected to be called from foreign code that does not support unwinding... should be defined using `extern "C"`, which ensures that if the Rust code panics, it is automatically caught and the process is aborted. If this is the desired behavior, it is not necessary to use `catch_unwind` explicitly." — [std::panic::catch_unwind](https://doc.rust-lang.org/std/panic/fn.catch_unwind.html)
- Size profile (community, johnthagen/min-sized-rust): `opt-level = "z"`; `lto = true`; `codegen-units = 1` ("Set this to `1` in `Cargo.toml` to allow for maximum size reduction optimizations"); `panic = "abort"` ("This feature does have an impact on behavior."); `strip = true`. Caveat: "In some cases the `"s"` level may result in a smaller binary than `"z"`." — [min-sized-rust](https://github.com/johnthagen/min-sized-rust)
- `idna` 1.1.0 features: `default` enables `compiled_data` and `std`; `compiled_data` enables `idna_adapter/compiled_data`; `std` enables `alloc`. — [docs.rs idna features](https://docs.rs/crate/idna/latest/features)
- `idna_adapter`: "This crate abstracts over a Unicode back end for the `idna` crate." and it "allows the top level `Cargo.lock` to choose an alternative Unicode back end". The page does not list the back ends or sizes. — [docs.rs idna_adapter](https://docs.rs/idna_adapter/latest/idna_adapter/)

### Inferences
- The knob that trades data size for flexibility: `default-features = false` on `idna` (and so on `url`) drops `compiled_data`, which then needs a different data source; the choice of Unicode back end is made by a `[patch]`/lockfile choice of `idna_adapter`. I could not confirm the specific adapter versions (unicode-rs vs ICU4X) from a primary page; read the `idna_adapter` README before choosing.
- For panic: choose `panic = "unwind"` with `catch_unwind` at every FFI entry (or `extern "C"` abort-on-panic deliberately). Do not combine `panic = "abort"` with reliance on `catch_unwind`. Keeping the other size flags still helps.

### Gaps
- `idna_adapter` choices and measured sizes: not found. Measurement: `cargo bloat --release --crates` on the `.so` with and without the adapter change.

## Source index (primary, fetched this session)
- https://developer.android.com/google/play/vitals/launch-time.md.txt
- https://developer.android.com/topic/performance/issues/launch-time
- https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview
- https://developer.android.com/topic/performance/benchmarking/macrobenchmark-metrics
- https://developer.android.com/topic/performance/benchmarking/benchmarking-in-ci.md.txt
- https://developer.android.com/topic/performance/baselineprofiles/create-baselineprofile.md.txt
- https://developer.android.com/topic/libraries/app-startup
- https://developer.android.com/develop/background-work/background-tasks/persistent/configuration/custom-configuration
- https://developer.android.com/topic/performance/app-optimization/keep-rules-overview
- https://developer.android.com/topic/performance/app-optimization/add-keep-rules.md.txt
- https://developer.android.com/topic/performance/app-optimization/library-optimization.md.txt
- https://developer.android.com/topic/performance/app-optimization/test-and-troubleshoot-the-optimization.md.txt
- https://developer.android.com/guide/topics/resources/app-languages
- https://developer.android.com/guide/app-bundle/configure-base
- https://developer.android.com/ndk/guides/abis
- https://developer.android.com/kotlin/multiplatform/plugin
- https://mozilla.github.io/uniffi-rs/0.32/internals/rust_calls.html
- https://doc.rust-lang.org/std/panic/fn.catch_unwind.html
- https://github.com/johnthagen/min-sized-rust (community)
- https://docs.rs/crate/idna/latest/features, https://docs.rs/idna_adapter/latest/idna_adapter/
- https://github.com/gobley/gobley/issues?q=AGP+9
- https://dl.google.com/dl/android/maven2/androidx/tracing/tracing/maven-metadata.xml
- Not fetched (404 or not attempted): developer.android.com/topic/performance/baselineprofiles/write-baseline-profile (404), mozilla.github.io/uniffi-rs/latest/foreign-language-bindings/kotlin.html (404), local android-skills folders (r8-analyzer, android-profiler: not read this session).
