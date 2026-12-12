# Review findings, 2026-11-29 to 2026-11-30

Three independent reviewers checked the foundation docs. The two traceability reviewers fixed most problems in place; the consistency reviewer only reported. Kept as evidence for the edits that followed.

## Traceability review: docs 01, 02, 03, 08, 09

Checked 94 rules against the notes and plan: 01 has 16, 02 has 17, 03 has 25, 08 has 19, 09 has 17. I found 40 problems, fixed 37 in place and left 3 for the owner. Rule IDs are unchanged and no files were created.

By severity: 2 wrong, 16 unsupported, 9 contradiction, 5 unclear, 8 minor.

**Left for the owner**
- **Plan link in doc 02:** the build plan's URL is not in the notes or the saved plan, so I could not check it. It points at the plan itself and docs 05, 06 and 11 share it, so I left it rather than remove it from one doc.
- **2-second timeout:** PERF-6 and RUST-7 run the check synchronously on the main thread, so the plan's timeout cannot fire in the router. Doc 03's Open questions now says so.
- **Router cost not measured:** the trusted-list lookup on a cold tap needs a Keystore operation and a SQLite open, and neither doc 02 nor 03 lists it for the prototype measurements.

**Fixed, but the owner should confirm**
- **Budgets table (03):** "Whole check 2 s" became "Engine run 2 s" and a short-link reveal row (5 hops, 5 s) was added. The plan is ambiguous about how 2 s, 3 s and 5 s fit together.
- **`expires_day` (02):** the text now admits the column reveals the day a site was checked, which the plan's "never the time of a visit" may forbid.
- **Random delay (03 PERF-22):** an initial delay alone may not meet the plan's "no fixed schedule"; flagged as unverified.
- **Engine return value (08 RUST-3):** now carries the normalised address the plan forwards to the browser.

**Cross-doc contradictions fixed**
- The Rust workspace is `rust/` everywhere (01 and 02 said `engine-rs/`; 08 owns it).
- AppGraph is held lazily, so doc 02 no longer conflicts with PERF-3's empty Application.

**Checks that came back clean**
- Every other Source URL appears in the notes.
- Versions, thresholds, dates and quotes matched, apart from the 11.46 µs figure and three wording slips.
- Project-state claims in doc 01 match the repo's Gradle files: AGP 9.1.1, Gradle 9.5.1, Kotlin 2.4.21, Azul 21 daemon, caches on, `isMinifyEnabled = false`.
- No banned words or em dashes in the five docs.

**Seen in the repo, outside these docs**
- `shared/build.gradle.kts` has `implementation(libs.compose.uiTooling)` in `androidMain`, which BUILD-5 and UI-16 forbid.
- The plan disagrees with itself on the trusted-list cap: 2,000 entries in the threat table, 10,000 in Logic and privacy.

Not checked: I did not open the cited web pages or the local skill files, so a notes quote that misreports its source would pass. Docs 04 to 07, 10 and 11 were read only where these five point at them.

### Findings

1. **01-stack-and-build.md · Intro paragraph** (contradiction, fixed)
   - Problem: The intro said the current toolchain is "the newest combination that every vendor documents as compatible". The doc's own Open questions say AGP 9.3.1 is the highest AGP Kotlin 2.4.21 documents and its Gradle minimum (9.5.0) is already met, so a newer documented combination exists.
   - Evidence: compose_ui_build_gaps.md section 7: KGP row "2.4.20-2.4.21 | Gradle 7.6.3-9.7.0 | AGP 8.5.2-9.3.1"; AGP table "9.3 | 9.5.0". The notes' inference only says the project "sits inside every documented range".
   - Fix applied: Reworded to "because every vendor documents this combination as compatible (AGP 9.3.x would also fit; see Open questions)".

2. **01-stack-and-build.md · BUILD-8** (unsupported, fixed)
   - Problem: Tagged [Gradle] only, but the build-cache half (org.gradle.caching=true) and "a cache break is a build failure" have no cited Gradle finding.
   - Evidence: kmp_architecture_build.md section 11: caching and configuration-cache defaults appear only under "INFERENCE (UNCONFIRMED from fetched sources)". compose_ui_build_gaps.md section 7 cites Gradle only for the configuration cache and Isolated Projects.
   - Fix applied: Added [Our call] and one sentence saying the build cache and the fail-on-break stance are our call.

3. **01-stack-and-build.md · BUILD-13** (unsupported, fixed)
   - Problem: Tagged [Plan], but the plan has no rule that a new dependency needs a measured case (size delta, startup work, PR statement).
   - Evidence: Plan (logic.md, Build checks) asks for a dependency denylist, permission allowlist, tracker scan and network test; tab1.md asks for Gradle dependency verification. Nothing about per-dependency measurement.
   - Fix applied: Removed [Plan]; added a sentence naming what the plan does ask for and that the measured case is ours.

4. **01-stack-and-build.md · BUILD-16** (minor, fixed)
   - Problem: Quoted Google as "strongly recommended"; the notes' quote is capitalised.
   - Evidence: kmp_architecture_build.md section 2: R8 full mode "Strongly recommended".
   - Fix applied: Quote now reads "Strongly recommended".

5. **01-stack-and-build.md · Setup, Modules** (contradiction, fixed)
   - Problem: Doc 01 (and doc 02) put the Rust workspace in `engine-rs/`; doc 08, which owns the engine, uses `rust/` with `cgat-core` and `cgat-ffi` in its header, RUST-2, every Setup snippet and an Open question.
   - Evidence: 08-rust-engine.md lines 2, 24, 79, 99, 189. No other foundation doc names the directory.
   - Fix applied: Changed 01 to `rust/` with a pointer to doc 08. Doc 02 fixed the same way.

6. **01-stack-and-build.md · Setup, Approved libraries (DataStore row)** (unsupported, fixed)
   - Problem: "The only settings store Google supports on Android and iOS" overstates the source, which says only which DataStore type works in KMP.
   - Evidence: kmp_architecture_build.md section 5: "Only DataStore Preferences is supported in KMP projects." The wider claim ("the only one of the three that is Google-supported on iOS") is labelled INFERENCE.
   - Fix applied: Row now says "The settings store in Google's KMP library table, for Android and iOS".

7. **01-stack-and-build.md · How we check it, BUILD-8** (unsupported, fixed)
   - Problem: The check quotes an exact Gradle log line ("Configuration cache entry reused") that appears nowhere in the notes.
   - Evidence: No match in any notes file.
   - Fix applied: Reworded to describe the outcome and added "verify the exact log line".

8. **01-stack-and-build.md · Open questions, Verify list** (unsupported, fixed)
   - Problem: Stated as fact that DataStore "brings datastore-core and Okio".
   - Evidence: kmp_architecture_build.md section 5 Gaps: "UNCONFIRMED: size cost of datastore-preferences-core (... adds okio and datastore-core to the APK)". Only datastore-core is a cited dependency.
   - Fix applied: Now "it brings datastore-core; Okio is unconfirmed".

9. **02-architecture.md · ARCH-8** (unsupported, fixed)
   - Problem: Tagged [Google] only, but `viewModelFactory { initializer { … } }` comes from an inference, not a Google finding.
   - Evidence: kmp_architecture_build.md section 4 Inferences: "ViewModel factories are hand-written (`viewModelFactory { initializer { ... } }` from lifecycle-viewmodel is KMP)".
   - Fix applied: Added [Our call] and a parenthesis marking the factory form as our call.

10. **02-architecture.md · ARCH-10** (minor, fixed)
   - Problem: Tags [Google] [Verify] did not cover the hand-written Saver and the no-serialization choice, which are ours.
   - Evidence: kmp_architecture_build.md section 3: Google and JetBrains quotes cover Navigation 3 and the user-owned back stack only; the saveable-stack detail is an INFERENCE.
   - Fix applied: Added [Our call].

11. **02-architecture.md · ARCH-11, Setup tree (CgatApp.kt), AppGraph sketch** (contradiction, fixed)
   - Problem: Doc 02 said the Application creates AppGraph at start and the sketch built a CoroutineScope eagerly in the constructor. Doc 03 PERF-3 says Application has an empty constructor and onCreate and exists only for Configuration.Provider, and the Application is created on every cold tap.
   - Evidence: 03-performance.md PERF-3; performance_native_gaps.md: "the Application class is still instantiated in the router process; keep its constructor and onCreate empty".
   - Fix applied: ARCH-11 now says the graph is created lazily on first use; the tree comment says the Application holds it in a lazy property; `appScope` is `by lazy`. PERF-3 in doc 03 gained a clause allowing the lazy holder.

12. **02-architecture.md · ARCH-12** (unsupported, fixed)
   - Problem: "Preferences DataStore is the only settings store Google supports in KMP" overstates the quote, and "its first read is asynchronous file I/O" is an inference stated as fact.
   - Evidence: kmp_architecture_build.md section 5: cited quote "Only DataStore Preferences is supported in KMP projects."; the first-read claim is under Inferences.
   - Fix applied: Why now quotes Google exactly and marks the first-read claim as an inference in the notes.

13. **02-architecture.md · ARCH-15** (unclear, fixed)
   - Problem: "Data classes expose suspend functions" reads as Kotlin `data class`; Google's rule is about classes in the data layer.
   - Evidence: compose_ui_build_gaps.md section 5: "Classes in those layers should expose suspend functions for one-shot calls and Flow to notify about data changes."
   - Fix applied: Changed to "Data-layer classes".

14. **02-architecture.md · Setup, module tree** (contradiction, fixed)
   - Problem: Tree named the Rust workspace `engine-rs/` and showed a checked-in `engine/jniLibs/`; doc 08 uses `rust/` and writes the .so files to a build directory that the cargo task adds as jniLibs.
   - Evidence: 08-rust-engine.md Setup: `layout.buildDirectory.dir("rustJniLibs")`, `workingDir = rootDir.resolve("rust")`.
   - Fix applied: Tree now shows `rust/` (cgat-core, cgat-ffi) and describes the .so files as build output.

15. **02-architecture.md · Setup, trusted-list SQL note (ARCH-13)** (contradiction, fixed)
   - Problem: The doc said the `expires_day` column was "chosen so no visit time is stored". An expiry day lets anyone with the file work out the day of the check (30 or 3 days earlier), and the plan says the time of a visit is never remembered.
   - Evidence: logic.md, Remembering domains that passed: "Never the link, the path, the time of a visit or a count of visits"; "30 days from the check ... remembered for 3 days only".
   - Fix applied: Sentence now states the day can be derived and asks for the owner's decision. The column itself is unchanged; this needs a decision, not a correction.

16. **02-architecture.md · Open questions, Manual DI** (unsupported, fixed)
   - Problem: "Hilt ... adds startup work" has no source.
   - Evidence: kmp_architecture_build.md section 4 Gaps: "No official or measured startup numbers for any DI library were found."
   - Fix applied: Now "Hilt cannot serve `:shared`; no source in the notes measures its startup cost".

17. **02-architecture.md · Sources (build plan link)** (unsupported, not fixed)
   - Problem: The build plan link is not in the notes or the saved plan text, so it cannot be checked from the evidence. It points at the plan itself, not at evidence for a rule, and docs 05, 06 and 11 carry the same link.
   - Evidence: URL scan of all ten notes files and both plan files: no match. Same URL in 05-privacy.md:225, 06-security.md:267, 11-play-compliance.md:152.
   - Proposed: Left in place. Owner should confirm it is the plan's address, or remove it from all four docs together.

18. **02-architecture.md · What each path may load (router column)** (unclear, not fixed)
   - Problem: The router path includes "one trusted-list lookup". Per the plan that needs a Keystore operation to unwrap the HMAC key plus opening SQLite on a cold tap. Neither doc 02 nor doc 03 lists that cost among the things to measure against the 50 ms router budget.
   - Evidence: logic.md: the key "is unwrapped into memory only when a lookup needs it, costs one Keystore operation per app start". 03-performance.md verify list covers DataStore and loadLibrary only.
   - Proposed: Not changed. Suggest adding Keystore unwrap and SQLite open time to doc 03's prototype measurements.

19. **03-performance.md · Budgets table** (contradiction, fixed)
   - Problem: Row "Whole check | 2 s" sat next to "Outside lookups | one shared 3 s budget", which cannot both hold. The plan's 2 seconds is for the engine. The table also left out the short-link reveal's own limit.
   - Evidence: logic.md: "If the engine fails or runs past 2 seconds, the tap ends as a warning"; "All outside checks share one 3-second budget"; "After 3 seconds the check moves on with what it has"; reveal rule "At most 5 hops and 5 seconds in total".
   - Fix applied: Row relabelled "Engine run" with the plan's wording; added a short-link reveal row (5 hops, 5 s) noting the plan does not say how it fits the 3 s budget. The plan itself is ambiguous here (tab1.md says "a check that runs past 2 seconds"), so the owner should confirm.

20. **03-performance.md · PERF-2** (minor, fixed)
   - Problem: "improves warm and hot starts" is stronger than Google's wording.
   - Evidence: startup_performance_r8.md: "Doing so can improve the performance of warm and hot starts as well."
   - Fix applied: Changed to "can improve".

21. **03-performance.md · PERF-7** (unsupported, fixed)
   - Problem: Tagged [Google] only and read as settled, but the notes say TraceSectionMetric is Experimental and that it returning data for a no-draw activity is unproven.
   - Evidence: performance_native_gaps.md: TraceSectionMetric 'Marked "Experimental"'; Inferences: "The no-draw case is still unproven; run it once and confirm the metric returns data."
   - Fix applied: Added [Verify] and one sentence on both points.

22. **03-performance.md · PERF-8** (wrong, fixed)
   - Problem: Said the router reads two settings (chosen browser, automatic lookups). The plan's settings that govern a tap also include open-in-app and the remember switch.
   - Evidence: logic.md, No footprints: "the settings (chosen browser, open-in-app, automatic-lookup, remember and report switches)"; tab1.md forwarding tries the owning app first; the remember switch decides whether the trusted list is consulted.
   - Fix applied: Now lists chosen browser, open-in-app, automatic lookups and remember sites, read in one snapshot.

23. **03-performance.md · PERF-19** (unsupported, fixed)
   - Problem: The Why said Google requires disabling language splits for "an app whose language can differ from the device language". Google's text covers apps with an in-app language picker only, and doc 09 UI-8 says v1 has no picker.
   - Evidence: performance_native_gaps.md: "For apps that offer a language picker inside the application and dynamically change the app's language ... Either set the android.bundle.language.enableSplit property to false, or consider implementing on-demand language downloads".
   - Fix applied: Why now matches the quote and says disabling splits without a picker is our call; added [Our call].

24. **03-performance.md · PERF-22** (unclear, fixed)
   - Problem: Tagged [Google] [Plan] only, though the flex window, battery constraint and backoff are ours. "A random initial delay" may also weaken the plan: an initial delay alone leaves each install on a fixed phase.
   - Evidence: logic.md: "runs about every six hours, plus a random delay so no fixed schedule ties requests to a person". startup_performance_r8.md: battery-not-low and backoff appear under Inferences.
   - Fix applied: Added [Our call] [Verify] and two sentences: which parts are ours, and that the initial delay plus flex is unverified against the plan's wording. The design is unchanged; the owner may want a per-run delay.

25. **03-performance.md · PERF-25** (minor, fixed)
   - Problem: "checks affect store visibility from February 2027" is firmer than the source.
   - Evidence: startup_performance_r8.md: "may see store visibility impact starting from February 2027".
   - Fix applied: Changed to "may affect".

26. **03-performance.md · Setup, androidApp/build.gradle.kts** (unsupported, fixed)
   - Problem: `baselineProfile(project(":benchmark"))` is not in the notes and had no verify comment.
   - Evidence: Notes show only `targetProjectPath = ":app"` on the test module (performance_native_gaps.md) and the plugin options (startup_performance_r8.md).
   - Fix applied: Added "// verify: configuration name is not in the notes".

27. **03-performance.md · PERF-6 and Open questions** (contradiction, fixed)
   - Problem: PERF-6 runs the check synchronously on the main thread. In that form nothing in the router can enforce the plan's 2-second timeout. The doc did not say so.
   - Evidence: tab1.md: "An engine error, or a check that runs past 2 seconds, ends as a warning with 'Open anyway'". 08-rust-engine.md RUST-7: "A JNI call cannot be cancelled".
   - Fix applied: Added to the PERF-6 open question that the timeout cannot fire in the synchronous form, rests on RUST-7 alone, and needs approval. The design choice itself is left for the owner.

28. **08-rust-engine.md · RUST-1 table** (wrong, fixed)
   - Problem: String-call figure given as 11.5 µs; the notes say 11.46.
   - Evidence: rust_engine_android.md: "strings 11.46 us vs 324 ns".
   - Fix applied: Corrected to 11.46 µs.

29. **08-rust-engine.md · RUST-1 table (Gobley)** (unsupported, fixed)
   - Problem: Said AGP 9 and KMP-library-plugin support are "still in open issues"; the notes could not see whether those issues and PRs are open.
   - Evidence: performance_native_gaps.md: issue #288 and PR #282 "state not shown"; Gaps: "Gobley PR/issue open-or-closed state not shown by the fetch."
   - Fix applied: Now says the work was raised in issues and pull requests newer than the last release, state unconfirmed.

30. **08-rust-engine.md · RUST-3** (contradiction, fixed)
   - Problem: The return value was "one fixed-layout ByteArray (verdict, reason codes, offsets)". The plan requires the browser to receive the engine's normalised address, which is variable length and was missing from the API shape.
   - Evidence: tab1.md: "the browser receives the engine's normalised address in a new intent"; logic.md: "A safe link is forwarded as the engine's normalised address".
   - Fix applied: Return value is now a fixed-layout header followed by the normalised address as UTF-8.

31. **08-rust-engine.md · RUST-10** (minor, fixed)
   - Problem: Tags lacked [Our call] although the text says shipping 32-bit ARM is our call.
   - Evidence: rust_engine_android.md Inferences: ABI set is "my inference".
   - Fix applied: Added [Our call].

32. **08-rust-engine.md · RUST-11** (unsupported, fixed)
   - Problem: "r30 needs no linker flag" was stated as fact under [Google]. Google's sentence is about the NDK toolchain; that a Rust library linked through cargo-ndk inherits it is an inference.
   - Evidence: startup_performance_r8.md App size, Inferences: "build with cargo-ndk using NDK r28+ ... The Rust flags are my inference, not from the fetched pages."
   - Fix applied: Added [Verify]; wording is now "should need no linker flag" with the inference named and the alignment check cited.

33. **08-rust-engine.md · RUST-15** (minor, fixed)
   - Problem: "most links touch three pages" is not the plan's figure.
   - Evidence: logic.md: "The filter answers 'not listed' for almost every link in three memory reads."
   - Fix applied: Changed to "three memory reads (the plan's figure)".

34. **08-rust-engine.md · RUST-16** (unsupported, fixed)
   - Problem: "never use GetStringCritical" was listed as part of Google's checklist; in the notes it is an inference.
   - Evidence: rust_engine_android.md JNI section, Inferences: "avoid GetStringCritical entirely (it blocks GC)". The cited skill rules do not include it.
   - Fix applied: Split into its own sentence marked as our call; added [Our call].

35. **08-rust-engine.md · RUST-17** (unclear, fixed)
   - Problem: Fuzz coverage read "the parser, every check and the C API". The plan relies on fuzzed readers for lookup replies (RDAP, DNS, short-link headers), which were not named, and the C API and `forbid(unsafe_code)` are ours, not the plan's.
   - Evidence: logic.md: "Replies are capped at 64 KB and read by the fuzzed Rust engine"; tab1.md test table: "Fuzzing with cargo-fuzz on the parser and every check".
   - Fix applied: Sentence now names the lookup-reply readers and says we add the C API; added [Our call].

36. **08-rust-engine.md · RUST-19** (minor, fixed)
   - Problem: Tagged [Plan] only, but cargo-audit and the refusal list are not in the plan.
   - Evidence: tab1.md: "cargo-deny and cargo-vet for the Rust crates ... and committed lockfiles".
   - Fix applied: Added [Our call] and a sentence saying which parts are ours.

37. **08-rust-engine.md · RUST-7 with doc 03 PERF-6** (contradiction, not fixed)
   - Problem: RUST-7 replaces the plan's 2-second timeout with "bounded by construction". On the main-thread router no timeout exists at all.
   - Evidence: tab1.md and logic.md 2-second rule; 03-performance.md PERF-6.
   - Proposed: RUST-7 left as written (it already names the limit). The gap is now stated in doc 03's Open questions; the owner decides.

38. **09-ui-and-accessibility.md · UI-1** (minor, fixed)
   - Problem: Tagged [JetBrains] but the only source is Google's KMP page.
   - Evidence: kmp_architecture_build.md section 1: "With JetBrains' Compose Multiplatform (CMP), developers can also share UI across platforms" from developer.android.com/kotlin/multiplatform.
   - Fix applied: Retagged [Google] [Our call].

39. **09-ui-and-accessibility.md · UI-14** (unsupported, fixed)
   - Problem: "Live-region support in Compose Multiplatform dates from 1.12.0" reads as if Android had none before; the release note sits among mostly iOS and web fixes.
   - Evidence: compose_ui_build_gaps.md section 3: 'CMP 1.12.0 notes: "Support LiveRegion semantics in Accessibility" (listed under accessibility fixes, mostly iOS/web items)'.
   - Fix applied: Sentence now reports what the release notes list and where.

40. **09-ui-and-accessibility.md · Setup, checking-sheet row snippet** (unsupported, fixed)
   - Problem: The snippet puts a live region inside a merged node with no verify comment; the notes hold both the common-code availability and the pattern as inferences.
   - Evidence: compose_ui_build_gaps.md section 3 Inferences: semantics APIs "compile in commonMain ... no source lists them"; "Polite live region on the container that changes text is the documented pattern".
   - Fix applied: Added "// verify: read once per change inside a merged node".

## Traceability review: docs 04, 05, 06, 07, 10, 11

**The Crashlytics heap dump claim holds.** Doc 07 and doc 04 stay as blockers; I only made them more exact.

- **Where the notes got it:** `firebase_crash_perf.md`, Versions section, from the Firebase Android release notes (they read only the first 100k characters).
- **Release notes, fetched 2026-11-30:** under "Update - November 11, 2026", BoM 35.2.0, "Crashlytics version 21.1.0": "Enabled heap dump uploads for OOM and Memory Limiter issues on API levels 37+. (GitHub #8661)". The same entry adds "Prevented heap dump uploads on metered networks. (GitHub #8712)".
- **SDK changelog on `main`:** under "# 21.1.0", "[feature] Enable heap dump uploads for OOM and Memory Limiter issues on API levels 37+ [#8661]".
- **Way to turn it off:** none documented on either page (no manifest key, API or console switch). Uploads depend on a server-fetched setting, `profiling.heap_dump_collection_enabled`, which defaults to false in the SDK.
- **Fix not yet released:** PR #8862 (merged 2026-11-25, listed under "Unreleased") makes uploads obey the collection switch. Its description says that before it, someone who never enabled collection got no upload, but someone who had opted in once could not stop uploads by opting out.
- **Pin option:** BoM 35.1.0 maps Crashlytics to 21.0.1, which predates the upload.
- **Where the dumps sit:** the uploader reads them from `profiling/` in the app's files directory. Docs 04 and 05 now say so.

**Counts.** I checked 92 rules: 04 has 13, 05 has 18, 06 has 19, 07 has 17, 10 has 15, 11 has 10. I found 34 problems, fixed 29 in place and left 5 for the owner. By severity: 1 wrong, 9 unsupported, 5 contradiction, 6 unclear, 13 minor. Rule IDs are unchanged, no files were created, git was not run, and no URL was added.

**Left for the owner**
- **Plan link (05, 06, 11):** the build plan's URL is not in the notes or saved plan. I left it, as the earlier review did for doc 02.
- **Manual check field (05 PRIV-8):** the rule reads as settled while Open questions asks for a decision.
- **Router sketch (06):** it finishes silently on an intent with no link, and the plan says a tap is never dropped silently.
- **Trusted-list date column (05 PRIV-15):** I flagged it in the text, but whether day precision breaks "never the time of a visit" is still the owner's call.

**Fixed, but the owner should confirm**
- **PLAY-6:** the doc declares lookups as collected, which is stricter than the plan's "processed ephemerally". The text now says so.
- **SEC-9:** Google's page says Android 14+ needs an "explicit opt-in" for activity starts on top of the quoted conditions. The notes do not say what that asks of the router, so it is now part of the device test.
- **SEC-12:** `filterTouchesWhenObscured` may already switch on `accessibilityDataSensitive`, which would settle Open question 3 without a decision.
- **Docs 05, 10 and 11** now say the plan's "crash traces never contain a link" is not met until FIRE-13 is resolved.

**Plan inconsistency, not in these docs:** the build plan's security table gives the trusted list a 2,000-entry cap; Logic and privacy says 10,000.

**Not checked:** I fetched only the Firebase release notes, the Crashlytics changelog and five pull requests. Every other quote was compared with the notes, not the live page. Nothing was built or run. Of the cross-doc IDs, I confirmed only PERF-6 and RUST-17 exist.

**Files changed:** _shared/04-memory-and-leaks.md, 05-privacy.md, 06-security.md, 07-firebase.md, 10-quality-gates.md and 11-play-compliance.md in the same folder.

### Findings

1. **07-firebase.md · FIRE-13 (fresh primary check)** (unclear, fixed)
   - Problem: The heap dump claim holds. The doc's conclusion from it was too broad: it said that in 21.1.0 Crashlytics' collection switch does not stop a heap dump upload, with no qualifier. The pull request it quotes says a person who never enabled collection gets no upload; only someone who opted in once and had settings fetched is affected.
   - Evidence: Notes source: firebase_crash_perf.md, Versions section, release-notes bullet (read first 100k chars only). Fetched 2026-11-30: firebase.google.com/support/release-notes/android, 'Update - November 11, 2026', BoM 35.2.0, 'Crashlytics version 21.1.0: Enabled heap dump uploads for OOM and Memory Limiter issues on API levels 37+. (GitHub #8661)' and 'Prevented heap dump uploads on metered networks. (GitHub #8712)'. firebase-crashlytics/CHANGELOG.md on main, '# 21.1.0': '[feature] Enable heap dump uploads for OOM and Memory Limiter issues on API levels 37+ [#8661]'. Under '# Unreleased': '[fixed] Aligned heap dump uploads on API levels 37+ with the Crashlytics automatic data collection setting, including when it is enabled during the app run [#8862]'. PR #8862 body (merged 2026-11-25): 'Before, if data collection were disabled, the settings would never fetch and heap dumps would never be uploaded. But if a user had ever enabled data collection and fetched settings, then disabling data collection would not have prevented uploading heap dumps.' PR #8549 diff: PROFILING_HEAP_DUMP_COLLECTION_ENABLED_DEFAULT = false, key profiling.heap_dump_collection_enabled. PR #8661 diff: dumps are read from 'profiling/' in the app's files directory. No off switch is documented on either page.
   - Fix applied: Kept the rule and the blocker. Added the changelog wording, the #8661 reference, the second check date, the profiling/ location, the full PR quote and the split between never-opted-in and opted-in-once. Noted that BoM 35.1.0 maps to 21.0.1. Tightened the matching Open questions bullet and said the fix is merged but unreleased.

2. **07-firebase.md · FIRE-4** (unsupported, fixed)
   - Problem: Tagged [Firebase] [Verify], but the first sentence stated as fact that with the provider removed no component loads, no installation ID is created and no request is made.
   - Evidence: firebase_gaps.md, Deferred initialization, Inferences: 'With the provider removed, no Firebase component loads, no component discovery runs...'. The cited findings cover only that the provider calls initializeApp and that a 2017 blog documents removing it.
   - Fix applied: Changed to 'should' and added that this is our reading of the provider's source, not a documented guarantee.

3. **07-firebase.md · FIRE-11** (minor, fixed)
   - Problem: Says Performance 23.0.1 brings firebase-config 24.0.0. That is the POM value; under BoM 35.2.0 the resolved version is 24.0.1, which matters for the reviewed allowlist in QA-4.
   - Evidence: Release notes table for BoM 35.2.0 fetched 2026-11-30: 'com.google.firebase:firebase-config 24.0.1 24.0.1'. Notes (firebase_crash_perf.md) list 24.0.0 from the POM and warn to verify with the Gradle dependency report.
   - Fix applied: Added one sentence that the BoM maps firebase-config to 24.0.1.

4. **07-firebase.md · Setup (build.gradle.kts, Reports.kt)** (minor, fixed)
   - Problem: configure<CrashlyticsExtension> { mappingFileUploadEnabled } and recordException had no verify comment.
   - Evidence: firebase_gaps.md marks the DSL '(as returned)' by a summarising fetch and nothing confirms it on AGP 9. recordException appears only in an inference in firebase_crash_perf.md.
   - Fix applied: Added a verify comment to each.

5. **07-firebase.md · Open questions, google-services.json** (unsupported, not fixed)
   - Problem: the sentence compared the repo's .gitignore with another repository's, with no evidence for the comparison. The first half is true (.gitignore line 37).
   - Fix applied: the comparison was dropped.

6. **04-memory-and-leaks.md · Intro paragraph** (minor, fixed)
   - Problem: Said the no-copy rule 'also keeps it leak-free'. The rule removes one leak cause; LEAK-8 lists four others.
   - Evidence: memory_leaks_tooling.md, Google's five Compose leak causes.
   - Fix applied: Reworded to 'also removes one cause of leaks'.

7. **04-memory-and-leaks.md · LEAK-2** (minor, fixed)
   - Problem: Tagged [Square] only, but 'in :androidApp only, never in :shared, :engine or :benchmark' rests on an inference the rule itself labels.
   - Evidence: memory_leaks_tooling.md, LeakCanary Inferences: 'LeakCanary belongs only in :androidApp debugImplementation; never in :shared (inference from plugin doc)'.
   - Fix applied: Added [Our call].

8. **04-memory-and-leaks.md · Setup, StrictMode snippet** (unsupported, fixed)
   - Problem: The comment on ThreadPolicy detectAll() listed slow calls, unbuffered I/O and explicit GC as covered, with no verify.
   - Evidence: memory_leaks_tooling.md: the reference says only 'As of the Gingerbread release this includes network and disk operations but will likely expand'. The wider list is in the notes' own composed snippet under Inferences.
   - Fix applied: Comment now quotes the reference and adds a verify line for the wider list.

9. **04-memory-and-leaks.md · Open questions, Crashlytics heap dumps** (minor, fixed)
   - Problem: Bullet was correct but did not say where the dumps sit on disk, so neither LEAK-4 nor the disk test knew to look.
   - Evidence: PR #8661 diff, ScottyUploader: 'Heapdumps are stored in the app's files directory under "profiling/"'.
   - Fix applied: Added the second check date and the profiling/ location with a pointer to LEAK-4 and doc 05's disk test.

10. **05-privacy.md · Coverage table, Crash traces row** (contradiction, fixed)
   - Problem: The plan's row says crash traces never contain a link and no memory dumps are collected. The doc marked it covered by PRIV-1 and PRIV-17 with no mention that Crashlytics 21.1.0 uploads heap dumps on API 37+.
   - Evidence: logic.md, No footprints: 'Errors carry codes, not links; no native memory dumps are collected'. Doc 07 FIRE-13 and the release note above.
   - Fix applied: Row now says the requirement is not met yet and points to FIRE-13. Open question 9 also lists the profiling/ heap dumps among Firebase's files.

11. **05-privacy.md · PRIV-7** (wrong, fixed)
   - Problem: 'The plan chose screenshots over a hidden screen before this Android 17 change existed.' The plan is dated 2026-11-29 and targets API 37, so the change already existed. The claim that Content Capture reads the verdict text was also stated as fact.
   - Evidence: logic.md header date 2026-11-29. privacy_security_play.md quotes only 'you must transition to using the FLAG_SECURE window layout parameter'.
   - Fix applied: Now says the plan does not mention the change, and that the reading of what the service sees is ours.

12. **05-privacy.md · PRIV-13** (unsupported, fixed)
   - Problem: Why said traffic to 'those ranges' (private, loopback, link-local, carrier-NAT) needs the local-network permission. Loopback is not in Google's list.
   - Evidence: privacy_security_play.md, Network: 'Traffic to/from RFC1918, CGNAT 100.64/10, link-local, multicast and broadcast addresses requires it.' Loopback appears only in a separate cross-profile item.
   - Fix applied: Listed the ranges from the notes and said refusing loopback comes from the plan.

13. **05-privacy.md · PRIV-17** (contradiction, fixed)
   - Problem: Stated 'Switching reports off deletes unsent ones' as fact for the privacy policy, while FIRE-8 says deleteUnsentReports may do nothing while collection is still on in that session.
   - Evidence: firebase_crash_perf.md: Swift reference 'This method only applies if automatic data collection is disabled'; Android wording not retrieved.
   - Fix applied: Added that the policy may say this only once FIRE-8's device test passes.

14. **05-privacy.md · PRIV-15** (contradiction, fixed)
   - Problem: Claims 'no visit times' while storing a check or expiry date per row. The day of the check can be worked out from it. Doc 02 already admits this; doc 05 did not.
   - Evidence: logic.md, Remembering domains: 'Never the link, the path, the time of a visit or a count of visits'. Doc 02 line 149.
   - Fix applied: Added one sentence flagging it as the owner's decision, pointing to doc 02. The decision itself is still open.

15. **05-privacy.md · PRIV-1** (minor, fixed)
   - Problem: 'Kotlin strings can't be wiped' drops the plan's qualifier.
   - Evidence: logic.md: 'Kotlin strings can't be reliably wiped'.
   - Fix applied: Restored 'reliably'.

16. **05-privacy.md · PRIV-8 and Open questions 2** (unclear, not fixed)
   - Problem: The rule states the platform EditText as settled, while Open questions lists EditText versus a pure Compose field as needing the owner's decision.
   - Evidence: intent_ui_security_gaps.md, Text input, Inferences: the AndroidView bridge is 'Not tested'.
   - Proposed: Left: the rule reads as the recommendation and the question as the decision. Reword one of them once the owner decides.

17. **05-privacy.md, 06-security.md, 11-play-compliance.md · Sources (build plan link)** (minor, not fixed)
   - Problem: The build plan link is not in the notes or the saved plan text. Every other URL in the six docs is.
   - Evidence: Script check of all doc URLs against the ten notes and both plan files. README and doc 02 use the same link for the plan.
   - Proposed: Left in place, as the earlier review did for doc 02: it is the plan's own address, and removing it from three docs would leave README and doc 02 inconsistent. Owner to confirm.

18. **06-security.md · SEC-9** (unsupported, fixed)
   - Problem: Quoted two background-start conditions as enough for the router's forward, and left out that the same page says Android 14+ also needs an explicit opt-in.
   - Evidence: intent_ui_security_gaps.md, Task hijacking section: 'Android 14+ also needs an "explicit opt-in" in addition to those conditions.'
   - Fix applied: Added the sentence and made it part of the Android 14 to 17 device test.

19. **06-security.md · SEC-2** (minor, fixed)
   - Problem: The size caps (8 KB, 100 KB) are ours but the tags had no [Our call]. The Google quote was presented as unconditional; the source says 'Used incorrectly, these methods may...'.
   - Evidence: intent_ui_security_gaps.md, Unsafe URI Loading quote. No size cap in the plan.
   - Fix applied: Added [Our call] and 'used incorrectly, may' before the quote.

20. **06-security.md · SEC-6** (unclear, fixed)
   - Problem: Left out the plan's refusal path for the browser-role request.
   - Evidence: tab1.md, Choosing which browser: 'If it's refused, open the system default-apps screen with a one-line explanation.'
   - Fix applied: Added the plan's step and noted the intent for that screen is not in the research.

21. **06-security.md · SEC-12 with SEC-10** (unclear, fixed)
   - Problem: SEC-12 is listed as an open decision, but the notes say accessibilityDataSensitive is implicitly enabled by filterTouchesWhenObscured in layout XML, which SEC-10 turns on in code. If the setter behaves the same, the decision is already made.
   - Evidence: privacy_security_play.md, Tapjacking: 'It is "implicitly" enabled by android:filterTouchesWhenObscured="true" in layout XML.'
   - Fix applied: Added the finding to SEC-12 as an untested point tied to decision 3.

22. **06-security.md · Setup, RouterActivity sketch** (unclear, not fixed)
   - Problem: route() returns silently when the action is not VIEW or dataString is null, and the activity then finishes with no screen. The plan says a tap is never dropped and never opened silently.
   - Evidence: logic.md: 'If the engine fails or runs past 2 seconds, the tap ends as a warning; it is never dropped and never opened silently.'
   - Proposed: Left: the snippet is an outline and what a link-less intent should show is a design choice. Decide before the router is written.

23. **10-quality-gates.md · QA-14** (unsupported, fixed)
   - Problem: Tagged [Plan] only. SHA pinning and the read-only token are in the plan; 'pull-request jobs run without signing keys or Firebase credentials' is not.
   - Evidence: tab1.md, Repository hardening: 'Pin every Action to a full commit SHA', 'Read-only default GITHUB_TOKEN'. Nothing on pull-request job secrets.
   - Fix applied: Added [Our call] and a sentence saying which part is the plan's.

24. **10-quality-gates.md · QA-1** (minor, fixed)
   - Problem: Tagged [Google] [Verify], but warnings-as-errors and no baseline are our choices; Google's quote covers only running lint in CI.
   - Evidence: memory_leaks_tooling.md: 'warningsAsErrors is not on the fetched page excerpt'; baseline is shown as an option, not advised against.
   - Fix applied: Added [Our call].

25. **10-quality-gates.md · QA-15** (minor, fixed)
   - Problem: The weekly red-team job left out the plan's LLM step.
   - Evidence: tab1.md, Weekly red-team job: 'Ask an LLM for new evasion ideas that mix tricks, and add each one as a test case.'
   - Fix applied: Added one sentence.

26. **10-quality-gates.md · Setup, R8 backstop** (unsupported, fixed)
   - Problem: The -assumenosideeffects rule is not in any note and had no verify comment.
   - Evidence: No match for 'assumenosideeffects' in the ten notes. The plan asks for the outcome, not the rule text.
   - Fix applied: Added a verify comment.

27. **10-quality-gates.md · QA-5 and Setup shell step** (unclear, fixed)
   - Problem: QA-5 promises a check for FirebaseInitProvider, android:process and the three collection flags, but the shell step shows only permissions, debuggable and the tracker scan.
   - Evidence: memory_leaks_tooling.md lists apkanalyzer 'manifest permissions' and 'manifest debuggable' only; the merged-manifest check is an inference there.
   - Fix applied: Added a line under the snippet saying that half is not shown and still has to be written.

28. **10-quality-gates.md · Release checklist table, Crash row** (contradiction, fixed)
   - Problem: Mapped 'no link in a report' to FIRE-4, FIRE-8 and FIRE-9 with no mention of the heap dump blocker.
   - Evidence: Doc 07 FIRE-13.
   - Fix applied: Row now says FIRE-13 blocks the line until resolved.

29. **11-play-compliance.md · PLAY-6** (contradiction, fixed)
   - Problem: Declares lookups as collected until Play answers. The plan declares them as processed ephemerally. The doc did not say it departs from the plan.
   - Evidence: logic.md: 'Declare the revealed link as web browsing history, optional and processed ephemerally, and confirm with Play support that the listing can keep saying no data collected.'
   - Fix applied: Added a sentence saying the rule is stricter than the plan and quoting the plan's position. Owner to confirm the stricter reading.

30. **11-play-compliance.md · PLAY-7** (unsupported, fixed)
   - Problem: Tagged [Play] and titled as if every listed permission needs a declaration form. The notes confirm a form only for REQUEST_INSTALL_PACKAGES. Quotes were also lower-cased and one was cut short.
   - Evidence: privacy_security_play.md: 'Sending or receiving app packages, AND Enabling user-initiated installation of app packages', 'requires a Permissions Declaration Form', 'When the required task can be done with a less intrusive method.' tab1.md: 'Never ask for SMS, accessibility, contacts or notification-reading access'.
   - Fix applied: Added [Plan], restored the quotes, and said which exclusions rest on the plan and on SEC-5.

31. **11-play-compliance.md · Platform changes table, 16 KB compatibility row** (unsupported, fixed)
   - Problem: '16 KB compatibility mode can be forced off, so misaligned libraries abort' reads as documented behaviour. The notes hold only the property name and value.
   - Evidence: privacy_security_play.md: 'Android 17 adds bionic.linker.16kb.app_compat.enabled fatal'.
   - Fix applied: Row now names the property and marks the abort as our reading.

32. **11-play-compliance.md · Setup, Data safety draft** (minor, fixed)
   - Problem: Two Firebase quotes were lower-cased, and the draft did not say it assumes heap dump uploads are resolved; a heap dump can carry links that no row declares.
   - Evidence: firebase_gaps.md: 'Collects stack traces when an application crashes.', 'Collects the IP address to map performance events to the countries they originate from.' Doc 07 FIRE-13.
   - Fix applied: Restored the quotes and added the assumption under the table.

33. **11-play-compliance.md · PLAY-1** (minor, fixed)
   - Problem: Tagged [Play] only; raising the target one release after the SDK is stable is our policy.
   - Evidence: privacy_security_play.md gives only the deadline and extension.
   - Fix applied: Added [Our call].

34. **11-play-compliance.md · PLAY-4** (minor, fixed)
   - Problem: Quote fragment changed the source's capital letter.
   - Evidence: intent_ui_security_gaps.md: 'When you create your first release, you can configure Play App Signing...'
   - Fix applied: Quoted the sentence opening as written.

## Cross-doc consistency review (report only)

I read all eleven docs in full and the seven plan sections, and edited nothing. The docs agree on most of what the brief listed: minSdk 29, targetSdk 37, the two release ABIs, the router's theme and launch attributes, Firebase starting after hand-off, and library versions. Where they disagree is the router and the verdict screen, where five docs each describe part of one mechanism and no doc owns it.

The four findings that would cost most if built as written:
- The router has no failure path. A Kotlin-side exception crashes the app that holds the browser role, so links stop opening.
- The synchronous main-thread router cannot also satisfy "Keystore off the main thread", the plan's 2 s limit and its 300 ms checking sheet.
- Starting VerdictActivity with FLAG_ACTIVITY_NEW_TASK alone can bring back an old warning for a new link.
- Nobody has decided how the link travels to the verdict screen, and three rules give the "never copy the link" rule three scopes.

The first and third rest on my own reading of Android's behaviour, not on the research notes; a device test should confirm both before the docs are changed.

Ten decisions the owner most needs to make, merged across docs:
1. **Router model** (03, 06, 08, 05). Keep the synchronous main-thread check, or not? Keeping it means approving that the 2 s limit and the 300 ms sheet cannot be enforced in the router. Also: where the trusted-list lookup and Keystore unwrap run, what happens when Kotlin code fails, and what "Open anyway" sends when the engine returned no address.
2. **Verdict screen** (02, 04, 05, 06). One VerdictActivity or router-hosted content; how the link is handed over; whether a warning closes after process death; FLAG_SECURE against screenshots now that Content Capture cannot be switched off and thumbnails can show below API 33; accessibilityDataSensitive; whether partly covered touches are dropped.
3. **List signature check at every start** (03, 08). The plan requires it; hashing 7 to 36 MB on each cold tap likely breaks the budget. Options are after hand-off, once per boot, or once per list version.
4. **Engine binding and home** (08, 11). Hand-written JNI in place of the plan's UniFFI; engine in this repo or a public one; whether an F-Droid build without Firebase ships, which changes the module layout.
5. **Firebase scope** (07, 04, 10, 11). Crashlytics uploads heap dumps on API 37 and up with no documented switch: find one, pin an older version, or drop it. Keep Performance Monitoring at all (it brings Remote Config, which the plan bans, and an "approximate location" entry)? Leave its plugin out against the plan? Start Firebase after hand-off or in Application?
6. **Device floor** (06, 01, 03, 08). minSdk 29 as the plan decided on 2026-11-29, or 30 for Google's only stated task-hijacking fix; "open in app" on Android 10; 32-bit ARM in release; which phone is the reference.
7. **Toolchain and gates** (01, 10). AGP 9.1.1 or 9.3.x (the R8 analyzer, detekt 2 and screenshot tests hang on it); an alpha Material 3 in v1; warnings-as-errors from commit one; explicitApi on `:shared`; a text scan in place of the plan's lint rule for the logging ban.
8. **Budgets and caps** (03, 06, 08). The 50 ms and 150 ms router budget and what it measures (today it starts at onCreate and misses process start); 1 s home screen; DataStore or SharedPreferences; one link cap in place of 8 KB, 64 KiB and 100 KB; short-link reveal's 5 s against the 3 s lookup budget.
9. **Trusted list** (02, 05, 06). A day-precision expiry column on disk; cap of 2,000 or 10,000 (the plan says both) and what gets evicted; wiping the list when the Keystore key fails.
10. **Play** (11). Declare lookups as collected, against the plan's "processed ephemerally", and ask Play support now; which developer account registers the package and which channels carry builds; Play's view of holding the browser role.

Smaller items needing a yes or no: Tanya keluarga's image share (it needs a temp file and a provider), "Ask every time", the in-app language picker, and light and dark themes.

Not checked: I did not re-verify rules against the research notes beyond a dozen targeted searches (the other reviewers cover that), ran no build, and did not read the plan's pipeline, short-link or domain-age sections. The Android framework behaviours in the findings marked "My judgement" come from memory.

### Findings

1. **06-security.md, 03-performance.md, 08-rust-engine.md · SEC-9, PERF-6, RUST-14 (both router skeletons)** (wrong, not fixed)
   - Problem: My judgement, plus a gap against the plan's "How checking works". Both router skeletons finish in a `finally` and catch nothing. Any throwable on the Kotlin side crashes the process after finish(): UnsatisfiedLinkError from System.loadLibrary on an odd device or ABI, a DataStore IOException or corrupt file, an SQLite or Keystore error, a SecurityException from startActivity. Cgat holds the browser role, so that link is lost and every later tap crashes the same way: the phone can no longer open links. RUST-5 turns Rust panics into codes, and no rule covers the Kotlin side.
   - Evidence: 06 Setup: `try { route(intent) } finally { finish() }`. 03 Setup: `try { /* read link, Engine.check, forward or start a screen */ } finally { Trace.endSection(); finish() }`. 08 Engine.kt: `init { System.loadLibrary("cgat_engine") }`. Plan: "An engine error, or a check that runs past 2 seconds, ends as a warning with "Open anyway". A link is never dropped and never opened silently."
   - Proposed: Add one rule to 06, which owns the router contract: every tap ends in exactly one of forward or verdict screen. `route()` wraps the check in `catch (t: Throwable)` and starts VerdictActivity with a fixed "can't check" code. A failed settings or trusted-list read falls back to defaults (chooser, treat as not remembered) and does not abort the tap. Add device tests with the .so missing and with a corrupt settings file. Keep one router skeleton, in 06, and have 03 link to it.

2. **03-performance.md, 06-security.md, 02-architecture.md, 08-rust-engine.md, 05-privacy.md · PERF-6, PERF-1 and the Budgets table, SEC-16, ARCH-12, RUST-7** (contradiction, not fixed)
   - Problem: The router does all its work synchronously on the main thread and must finish before onResume (Theme.NoDisplay). Three other rules cannot hold inside that model. (1) The router's job includes a trusted-list lookup, which needs the HMAC key, which needs a Keystore unwrap on the first lookup of each process, and SEC-16 says all Keystore calls run off the main thread. Waiting on a background thread with runBlocking blocks the main thread just the same. (2) The Budgets table lists the plan's 2 s engine limit and PERF-1 makes plan budgets release gates, while 03's own open question says nothing can enforce it. (3) The plan shows the checking sheet "when any check passes 300 ms", and a blocked main thread cannot show a sheet. My judgement on (1): Keystore calls are binder calls into keystore2 and the TEE, often tens of milliseconds on a low-end phone and a known ANR source, against a 50 ms median budget. The first DataStore read and the SQLite open sit in the same call.
   - Evidence: PERF-6: "The router runs the on-device check synchronously in `onCreate`". 02 table: "Loads | `:engine`, one settings snapshot, one trusted-list lookup". SEC-16: "All Keystore calls run off the main thread." Plan: "unwrapped into memory only when a lookup needs it, costs one Keystore operation per app start". 03 open question: "nothing can enforce the plan's 2-second timeout inside the router". Budgets: "Engine run ... | 2 s, then the tap ends as a warning | Plan". PERF-1: "A release that misses a Plan budget does not ship."
   - Proposed: One decision, owned by 03, and the other docs link to it. My pick: the router stays synchronous for the engine call and the settings snapshot only, and never touches the Keystore or the trusted-list database. When the engine says a domain is outside the well-known filter, the router starts VerdictActivity, which does the trusted lookup off the main thread and forwards without drawing if it hits; the plan's 300 ms rule gives it that window. The 2 s and 300 ms limits then apply inside VerdictActivity, and RUST-7's bounds stand in for the 2 s limit on the engine call, which the owner approves as a stated change to the plan. Measure the alternative first (unwrap on the main thread once per process), since it saves an activity start on remembered sites.

3. **06-security.md, 05-privacy.md · SEC-9 (Setup), PRIV-6** (wrong, not fixed)
   - Problem: My judgement. The router starts VerdictActivity with FLAG_ACTIVITY_NEW_TASK alone. Android's documented behaviour for that flag: when a task whose root is that activity already exists, the task comes to the front in the state it was last in and no new activity starts. Extras do not count when Android compares the two intents. A live VerdictActivity task exists whenever someone leaves a warning or checking sheet without closing it (Home, a notification, a bubble, the Tanya keluarga share). The next suspicious tap then shows the old warning with the old address, "Open anyway" opens the old link, and the new link is dropped. Android often trims an excluded task once another task is used, so it will fail on some phones and flows only, which makes it hard to find later.
   - Evidence: 06 Setup: "// engine check, then forward(...) or start VerdictActivity with FLAG_ACTIVITY_NEW_TASK". Manifest sketch: VerdictActivity has `android:excludeFromRecents="true"`, `android:taskAffinity=""` and the default launch mode. PRIV-6: "Checking, warning, block and APK screens start in their own task".
   - Proposed: State in SEC-9 that verdict screens start with FLAG_ACTIVITY_NEW_TASK or FLAG_ACTIVITY_CLEAR_TASK: one verdict screen at a time, always for the newest link. Add a device test on API 29 and a current phone: open a warning, press Home, send a second suspicious link, assert the screen shows the second address.

4. **02-architecture.md, 04-memory-and-leaks.md, 05-privacy.md, 09-ui-and-accessibility.md · ARCH-16, LEAK-6, LEAK-7, PRIV-1, UI-5** (contradiction, not fixed)
   - Problem: Three rules state the plan's "never copy the link" with three scopes, and no doc says how the link gets from the router to the verdict screen. The verdict screen has to hold the address to show it, copy it, share it and open it, and UI-5 tells every screen to keep state in a ViewModel across rotation, which LEAK-6 forbids for a link. 02 hands the hand-off question to docs 05 and 06, and neither answers it (06 only names the launch flag). My judgement on the mechanics: the system keeps an activity's intent extras for as long as its task lives and gives them back after process death, so LEAK-7's "the screen closes instead of restoring" needs code; and the link must never ride in the intent's data field, because the system log prints the host of an intent's data and, as far as I know, Android writes a task's root intent with its data to the recent-tasks files. Verify the second point.
   - Evidence: PRIV-1: "No field that outlives the check ... may hold a link". ARCH-16: "No exception message, state class that outlives its screen, route, `rememberSaveable`, `SavedStateHandle` value, log line or trace name holds a link". LEAK-6: "never assigned to a field of an Activity, the Application, an `object`, a companion, a ViewModel or a cache". UI-5: "keeps its state in a ViewModel so rotation loses nothing". 02 verify list: "an explicit intent extra to a non-exported activity is the simple route; docs 05 and 06 must confirm it leaves nothing in Recents or saved state".
   - Proposed: PRIV-1 owns the rule; ARCH-16 and LEAK-6 shrink to a link to it. Wording: the link may live in the router's locals, in one explicit intent extra to the non-exported VerdictActivity (never `setData`), and in that activity's ViewModel until the activity finishes, and nowhere else. LEAK-7 adds the mechanism: in onCreate, when savedInstanceState is non-null and no ViewModel survived, finish at once. Tests: rotation keeps the warning; `am kill` and return closes it.

5. **06-security.md, 08-rust-engine.md · SEC-3, SEC-2, RUST-4** (unclear, not fixed)
   - Problem: Gap against the plan's "How checking works". The plan gives an unreadable link, an engine error and a timeout a warning with "Open anyway". SEC-3 allows only the engine's normalised address in the outgoing intent, and in those cases there may be none. No doc says what "Open anyway" sends then.
   - Evidence: SEC-3: "The hand-off is a new `ACTION_VIEW` intent holding the engine's normalised `http` or `https` address". 06 Setup: "url is the engine's normalised address, never the incoming string". RUST-4: "anything over a fixed cap ... ends as the plan's "can't read" warning". Plan: "Suspicious | ... Also any link the engine can't read or finish checking | Warning with "Go back" as the main button, and a one-time "Open anyway"".
   - Proposed: Decide in SEC-3. My pick: when the engine produced a normalised address before failing, "Open anyway" forwards that; when it produced none, the warning offers "Copy link" and no "Open anyway". That keeps "forward exactly what was checked" and changes the plan's wording for unparseable links only, so it needs the owner's yes. Forwarding the raw string instead reopens the parser-difference hole the plan closes.

6. **06-security.md, 08-rust-engine.md · SEC-2, RUST-4** (contradiction, not fixed)
   - Problem: Duplicate rule with three thresholds for the same limit. A link between 8 KB and 64 KiB is refused by the router and accepted by the engine wrapper. A shared message between 64 KiB and 100 KB is accepted by the entry point and refused by the wrapper. Only 08 lists its number as an open question.
   - Evidence: SEC-2: "our starting values: 8 KB for a link, 100 KB for a shared message". RUST-4: "anything over a fixed cap (starting value 64 KiB, `[Our call]`)". 08 Engine.kt: `private const val MAX_LINK_BYTES = 64 * 1024`.
   - Proposed: SEC-2 owns the caps because it is the trust boundary: 8 KB per link at the router, the wrapper and in Rust; 100 KB for shared text, which Kotlin splits into links before the engine sees any of it. RUST-4 cites SEC-2 for the number. One open question, in 06.

7. **10-quality-gates.md, 08-rust-engine.md, 02-architecture.md, 01-stack-and-build.md · QA-3 (Setup and testing table), RUST-2, RUST-6** (contradiction, not fixed)
   - Problem: Doc 10 puts the Rust code in `engine/`; docs 01, 02 and 08 put it in a top-level `rust/` workspace and keep `engine/` for the Kotlin wrapper. The banned-calls scan therefore matches no .rs file and passes forever. Also, RUST-6 says Clippy enforces the ban on the `log` crate and the Android logger, but the three lints in Setup only catch print macros and dbg!. And the Kotlin pattern misses `Log.wtf(`, which the R8 rule lists.
   - Evidence: 10 Setup: `include("*/src/**/*.kt", "engine/**/*.rs")`. 10 testing table: "Rust engine | `engine/` crate". 08 RUST-2: "`rust/cgat-core` ... `rust/cgat-ffi`". 02 tree: "rust/ cargo workspace: cgat-core, cgat-ffi, fuzz targets". RUST-6: "No `log`, `println!`, `eprintln!`, `dbg!` or Android logger in either crate, enforced by Clippy lints." 10 regex: `\bLog\.[vdiwe]\(`.
   - Proposed: In 10, scan `rust/**/*.rs` (excluding `target/`) and name the location "`rust/` workspace". RUST-19 adds a cargo-deny `bans` list for logging crates (`log`, `android_logger`, `tracing`) and RUST-6 cites it. Change the pattern to `Log\.(v|d|i|w|e|wtf)\(`. QA-3's proof step ("seeding a println ... in the Rust crate") would have caught the path, so keep it.

8. **02-architecture.md, 03-performance.md, 07-firebase.md · ARCH-1, PERF-5, PERF-23, FIRE-7, PRIV-3** (contradiction, not fixed)
   - Problem: Two rules say the router never references Firebase or WorkManager code; two others make the router the thing that starts Firebase and enqueues the list update after hand-off. No doc names the code that does it or the thread it runs on, and PERF-8's list of settings the router reads leaves out the report switch it would need. My judgement: the router has already called finish(), so the process is cached with no visible component, and Android freezes cached processes within seconds, so a background thread started there may not finish Firebase init or the enqueue on that tap. Calling WorkManager.getInstance on the main thread before finish() would instead delay onCreate's return. A tap-triggered enqueue also writes a timestamped row to WorkManager's database, a time-of-tap record that PRIV-3 does not list.
   - Evidence: ARCH-1: "It loads no Compose, no Navigation, no ViewModel, no DI framework, no HTTP client and no Firebase." PERF-5: "references no class from Compose, a DI container, Firebase or navigation". FIRE-7: "Firebase initialises on a background thread after the router has forwarded or stopped the link". PERF-23: "the router enqueues a one-time update only after `startActivity` has returned". PERF-8: "(chosen browser, open-in-app, automatic lookups, remember sites)".
   - Proposed: ARCH-1 owns it: after `startActivity` returns, the router calls one `AfterHandOff.run(appContext)` in `:androidApp`, the only class on the router path allowed to reference `Reports` and WorkManager, and ARCH-1 and PERF-5 say "before hand-off". It posts to a background executor, and the prototype measures on API 30 and up whether the work completes before the process is frozen. If it does not, both jobs move to the next time a screen opens. PRIV-3 adds WorkManager's database and what it holds.

9. **04-memory-and-leaks.md, 02-architecture.md, 03-performance.md, 05-privacy.md, 06-security.md · LEAK-5 (Setup), LEAK-8, ARCH-1, PERF-5, PERF-6, PRIV-6, SEC-1** (contradiction, not fixed)
   - Problem: The verdict activity is one class in three docs and several in four others, and 04's test snippet names a class that exists nowhere else. No doc gives manifest attributes, theme or task rules for the three `entry/` activities (share target, selected text, APK opener), or says which activity hosts the help and contacts screens when they open from a warning.
   - Evidence: 02 tree: "verdict/ VerdictActivity: Compose host for checking, warning and block screens". UI-1: "`MainActivity` and `VerdictActivity`". 04 Setup: `around(ActivityScenarioRule(BlockedActivity::class.java))`. LEAK-5 check: "each verdict activity". ARCH-1 and PERF-5: "The checking, warning and block screens are separate Compose activities". PERF-6: "belongs to the checking activity". SEC-1: "including the verdict activities".
   - Proposed: One `VerdictActivity`, named by 02, hosting checking, warning, block and "new or flagged". 04's snippet uses it, and the plural wording in 03, 04, 05 and 06 becomes "the verdict activity". 06's manifest sketch adds the three entry activities with their exported, affinity and Recents attributes, and says they hand results to VerdictActivity.

10. **10-quality-gates.md, 03-performance.md, 05-privacy.md, 06-security.md, 07-firebase.md, 11-play-compliance.md · QA-5, PERF-4 (check), PRIV-16, SEC-1, SEC-19, FIRE-4, FIRE-5, FIRE-12, FIRE-16, PLAY-7** (contradiction, not fixed)
   - Problem: Six docs lean on one manifest gate and each describes a different one. QA-5 as written has no provider allowlist, so PERF-4 and the WorkManagerInitializer removal go unchecked. It has no exported-component list. It runs on a release tag only, while three docs say every build.
   - Evidence: QA-5: "`apkanalyzer manifest permissions` must match a committed allowlist ... fails if `FirebaseInitProvider` or an `android:process` attribute is present, or if a Firebase collection flag is not `false`", when: "Every release build". 03 check: "Gradle task that fails when the merged release manifest holds a `<provider>` outside the allowlist | Every CI build". 06 check: "Proposed: the merged-manifest task (doc 10) also compares exported components against a checked-in list". PRIV-16 check: "Every build". PLAY-7 check: "Every build". FIRE-12 check: "Every release build".
   - Proposed: QA-5 owns one check with one list: permissions, providers, exported components, FirebaseInitProvider and WorkManagerInitializer absent, three Firebase flags false, no android:process, not debuggable. It runs on every pull request against the release variant's merged manifest, which needs no full build, and again on the built APK at release. The other docs cite QA-5 and drop their own cadence.

11. **03-performance.md · PERF-7, Budgets table, PERF-2, PERF-3, PERF-4, PERF-24** (unsupported, not fixed)
   - Problem: My judgement. On a cold tap most of the wait comes before onCreate: process start, bindApplication, content providers (androidx.startup, ProfileInstaller) and the Application object. The `router` section starts after all of that. The gate therefore cannot see what PERF-3 and PERF-4 exist to save, and a release could add a slow provider and still pass. "Tap to hand-off" is the wrong label for it.
   - Evidence: Budgets: "Tap to hand-off, cold process, safe link, no lookup: the `router` trace section, from the start of `onCreate` to `startActivity` returning | Median 50 ms, p95 150 ms". PERF-2: "Design and measure every entry point as if the process does not exist yet."
   - Proposed: Keep `router` as the number for our own code and rename its row "router onCreate". Add the whole-tap number from the same Perfetto trace, from the process's `bindApplication` slice start (or the system's activity-start for RouterActivity) to the end of `router`, and put the user-facing budget on that one.

12. **02-architecture.md, 05-privacy.md, 06-security.md · ARCH-14, PRIV-10, SEC-18** (contradiction, not fixed)
   - Problem: Duplicate rule with different enforcement. 02 keeps Cgat to listed hosts by caller discipline; 05 enforces it inside the client with an interceptor. The two setting lists also differ (05 adds a fixed User-Agent, no Referer and a DNS filter; 02 adds HTTP/2 and timeouts), and 02's graph sketch builds the client without the signed lists.
   - Evidence: ARCH-14: "Callers pass only hosts taken from the signed lists". PRIV-10: "An interceptor refuses any host missing from the signed lists before a socket opens." 02 sketch: `val fetcher: Fetcher by lazy { OkHttpFetcher() }`.
   - Proposed: PRIV-10 owns the client's configuration and the host allowlist, enforced in the client. ARCH-14 keeps the `Fetcher` interface and where it lives, and links to PRIV-10. SEC-18 keeps the reply caps. The sketch passes the signed host list to `OkHttpFetcher`.

13. **02-architecture.md, 05-privacy.md, 08-rust-engine.md · ARCH-11 (sketch), ARCH-12, PRIV-4, RUST-15** (contradiction, not fixed)
   - Problem: The graph sketch hands the engine `filesDir`, where 05 puts every file under `noBackupFilesDir`, and it hands over a directory, where 08 requires a file descriptor. Separately, the SharedPreferences fallback in ARCH-12 always lives in `shared_prefs/`, so it cannot follow PRIV-4.
   - Evidence: 02 sketch: `val checker: LinkChecker by lazy { EngineLinkChecker(app.filesDir) }`. PRIV-4: "DataStore, the SQLite database, the list files and the wrapped key go in `context.noBackupFilesDir`." RUST-15: "Kotlin opens the list file in app-private storage and passes the descriptor". ARCH-12: "the fallback is `SharedPreferences` behind the same interface".
   - Proposed: Change the sketch to pass the list file under `noBackupFilesDir`, opened by the adapter and handed over as a descriptor. ARCH-12 notes that the fallback breaks PRIV-4's "every file" and rests on PRIV-5's `sharedpref` exclusion, and PRIV-4 names that exception.

14. **10-quality-gates.md, 05-privacy.md, 08-rust-engine.md · QA-3 and the release-checklist table, PRIV-2 (check), RUST-6 (check)** (unsupported, not fixed)
   - Problem: My judgement: the Logcat check cannot pass as written. The runtime and framework write lines under the app's PID that no app code controls: ART, the native loader when libcgat_engine.so loads, the graphics stack on the first Compose frame, compat-change reports. The R8 rule strips Log calls from library code in the dex (WorkManager, Firebase, ProfileInstaller) and leaves those.
   - Evidence: 10 table: "Logs: no Logcat line from Cgat's process | QA-3, plus a device step that reads Logcat for the app's PID after the scripted session". 05 check: "Logcat shows no line from Cgat's process during the scripted session".
   - Proposed: QA-3 defines the test in two parts: no Logcat line contains a scripted link, path or host beyond what the plan already concedes the system logs on hand-off; and lines under Cgat's PID carry only tags from a reviewed allowlist checked into the repo. Show the owner this as a reading of the plan's checklist line.

15. **03-performance.md, 04-memory-and-leaks.md, 06-security.md · PERF-3, LEAK-9, SEC-13** (contradiction, not fixed)
   - Problem: PERF-3 says Application.onCreate is empty; LEAK-9 installs StrictMode from it. Small, but the provider and startup checks key off "empty". My judgement on the policy itself: `VmPolicy.detectAll()` also turns on untagged-socket and non-SDK-API detection (the notes list both), and with `penaltyDeath()` the debug app dies on the first OkHttp or Firebase socket and on reflection inside libraries. The thread policy with `penaltyDeath()` kills on the router's planned main-thread reads, and probably on Compose resources reading strings and fonts on the main thread. A debug build that dies on every run gets its StrictMode switched off.
   - Evidence: PERF-3: "The `Application` class has an empty constructor and `onCreate`". 04 Setup: "called from `Application.onCreate` through a no-op twin in `src/release`". 04 snippet: `StrictMode.VmPolicy.Builder().detectAll() ... .penaltyDeath()`.
   - Proposed: PERF-3 says "empty in release; the debug source set may install StrictMode". LEAK-9 names its detectors: thread policy with disk reads, disk writes and network; VM policy with activity leaks, leaked closables and registrations, unsafe intent launch, implicit URI grants and cleartext. Untagged sockets and non-SDK usage stay off. The prototype confirms a debug session survives a tap, a lookup and the home screen before `penaltyDeath()` is kept.

16. **05-privacy.md, 06-security.md, 03-performance.md · none (PRIV-1, PRIV-3, SEC-1, PERF-4 are affected); mentioned only in PRIV-7's open question** (unclear, not fixed)
   - Problem: Gap against the plan's design decisions. No rule covers Tanya keluarga. Sharing an image through the share sheet needs a content URI: normally a file in cacheDir, a FileProvider and a read grant. The image shows the site's name, so it is a file holding a host (PRIV-1 and PRIV-3 forbid one), a new provider (PERF-4's allowlist, SEC-1) and a URI grant.
   - Evidence: Plan: "A "Tanya keluarga" button shares the warning as text and image through the share sheet, so someone can ask a trusted person before deciding. No contact is stored." PRIV-3: "The app writes only: settings, the signed blocklist ...". PRIV-1: "No field that outlives the check, log line, file ... may hold a link, a host or typed text."
   - Proposed: New rule in 05. My pick: write the image to cacheDir under a random name, share it through a non-exported FileProvider with a one-time read grant, delete it when VerdictActivity finishes and sweep leftovers the next time a screen opens; add it to PRIV-3's inventory, the disk test and QA-5's provider list. The cheaper option is text only in v1. The owner chooses.

17. **01-stack-and-build.md, 07-firebase.md, 08-rust-engine.md, 10-quality-gates.md, 11-play-compliance.md · BUILD-3, FIRE-2, FIRE-9, RUST-9, QA-4, PLAY-3** (unclear, not fixed)
   - Problem: Gap against the plan's "Cheap hardening" and "No analytics, enforced". The plan wants the engine and list format published with a SECURITY.md, and an F-Droid build with no Firebase. No rule sets up the build for either: Firebase code sits in `src/main` of `:androidApp` with its two Gradle plugins applied to the module, and 08 and 11 each ask about half of the question.
   - Evidence: Plan: "An F-Droid build without the Firebase libraries, built from source, would let anyone verify the rest." Plan: "Open-source the engine and list format, with a SECURITY.md and a hall of fame for reporters." 07 Setup: `androidApp/src/main/kotlin/id/sndirian/cgat/reports/Reports.kt`. 08 open question: "Where the engine lives." 11 open question: "does a build ship outside Play (F-Droid, direct APK)?"
   - Proposed: One decision for the owner. If an F-Droid build is wanted: two product flavors (`play`, `foss`), Firebase dependencies, plugins and Reports.kt in `play` only, a no-op Reports in `foss`, and QA-4 run per flavor. If not for v1: say so in 01 and keep callers on an interface so the split is cheap later. Decide the engine's home (this repo's `rust/`, or a public repo pulled in as a submodule) before RUST-9 is built.

18. **06-security.md, 02-architecture.md, 08-rust-engine.md · SEC-15** (unsupported, not fixed)
   - Problem: Cross-reference to a decision that does not exist: 06 says doc 02 or 08 picks the APK manifest parser, and neither mentions APK parsing. My judgement on the options: `PackageManager.getPackageArchiveInfo(path, GET_PERMISSIONS)` reads the name and permissions from a file path without installing, which is why the temp copy is needed. It parses a hostile file inside Cgat's process with the system parser, and reading the label opens the APK's resources. The other route is a manifest reader in the Rust engine, which is fuzzed and is more code.
   - Evidence: SEC-15: "Which parser reads the manifest is not researched (doc 02 or 08 decides)."
   - Proposed: Decide in 06: start with `getPackageArchiveInfo` on the size-capped cacheDir copy, with a catch-all that ends in "Cgat can't read this file". Move to an engine parser only if the abuse tests crash the platform one. Remove the pointer to 02 and 08.

19. **06-security.md, 03-performance.md · SEC-4, SEC-6, PERF-22** (unclear, not fixed)
   - Problem: Gaps against "Choosing which browser opens safe links". (1) No rule covers "Ask every time": `forward` always takes a browser package, and the chooser appears only when the browser was uninstalled. (2) No rule says what happens after the role is refused. (3) SEC-6 runs the watchdog check "in the periodic worker", and PERF-22 allows one unique periodic work that needs a connection and a battery that is not low, so the watchdog would not run offline or on low battery.
   - Evidence: Plan: "Settings show "Open safe links in" with each browser's icon and name, plus "Ask every time"." Plan: "If it's refused, open the system default-apps screen with a one-line explanation." 06 Setup: `fun Context.forward(url: String, browser: String, preferApps: Boolean)`. PERF-22: "One unique `PeriodicWorkRequest`: 6 hours with a flex window, `NetworkType.CONNECTED`, battery not low".
   - Proposed: SEC-4: the stored browser is nullable, and null means the system chooser with our component excluded. SEC-6: on refusal, open the default-apps settings screen with the one-line explanation; the role check gets its own unique periodic work with no constraints, and PERF-22 says there are two works.

20. **02-architecture.md, 05-privacy.md, 03-performance.md · ARCH-13, PRIV-15, PERF-22** (unclear, not fixed)
   - Problem: No rule states the trusted list's cap, and the plan gives two numbers. "Oldest dropped first" needs an order, and the table has only the hash and `expires_day`, which is NULL for sites the person trusted. The day-precision question is asked in 02's Setup prose and is missing from its Open questions. Also, the plan's Wi-Fi-only choice for list downloads is missing from PERF-22's constraints.
   - Evidence: Plan, Remembering domains: "10,000 entries at most, oldest dropped first." Plan, Security table: "Keyed hashes with a Keystore key, no backups, a 2,000-entry cap". 02 Setup: "Whether day precision is acceptable needs your decision." Plan: "fetch the full list on first run, on any network or on Wi-Fi only if the person prefers".
   - Proposed: ARCH-13 states the cap (the owner picks 2,000 or 10,000 and fixes the plan) and evicts the row with the smallest `expires_day`, so no new column is needed; rows the person trusted are never evicted. Move the `expires_day` question into 02's Open questions. PERF-22 adds: unmetered network when the Wi-Fi-only setting is on.

21. **01-stack-and-build.md, 10-quality-gates.md · BUILD-11, QA-2** (contradiction, not fixed)
   - Problem: Duplicate rule decided two ways. 01 puts `explicitApi()` on `:engine` only and asks the owner about `:shared`; 10 states it for both as settled. 01 also asks whether warnings-as-errors applies from the first commit or in CI only, while 10 states the first.
   - Evidence: BUILD-11: "`:engine` also uses `explicitApi()`". 01 open question: "`explicitApi()` on `:engine` only (our call), or also on `:shared`?" QA-2: "`:shared` and `:engine` also use `explicitApi()`".
   - Proposed: 01 owns compiler settings. QA-2 becomes one line, "compiler gates are BUILD-11". My pick is `:engine` only for now: `:shared` is mostly composables and has no second consumer until iOS starts. Keep the one open question in 01.

22. **01-stack-and-build.md, 08-rust-engine.md, 10-quality-gates.md · BUILD-13, RUST-19** (unsupported, not fixed)
   - Problem: A cross-reference chain that ends nowhere. 08 sends crate vetting to 01; 01's BUILD-13 covers Gradle libraries and asks for "the vetting result from doc 10"; doc 10 has a denylist and checksums and no vetting step.
   - Evidence: RUST-19: "Each new crate is vetted before it lands ([01 · Stack and build](../01-stack-and-build.md))". BUILD-13: "and the vetting result from doc 10".
   - Proposed: Add a rule to 10 that defines vetting for Gradle artifacts and crates: coordinates and maintainer match the official repo, signatures or provenance, publish date, install or build scripts, and a static look at what the package runs at start and what it contacts. BUILD-13 and RUST-19 cite it.

23. **09-ui-and-accessibility.md, 05-privacy.md, 02-architecture.md · UI-1, ARCH-4, PRIV-8, PRIV-9** (contradiction, not fixed)
   - Problem: 09 puts all UI in commonMain. 05 needs Android-only code inside two of those screens: an `AndroidView` with an `EditText` on the home screen, and `ClipData` plus the `ClipEntry(ClipData)` constructor on the block screen. Neither compiles in commonMain, and ARCH-4 limits `expect`/`actual` to small factories. No rule says how a common screen gets an Android-only piece. My judgement on PRIV-8: Compose has an Android-only hook, `InterceptPlatformTextInput` (experimental, in androidx.compose.ui.platform), that lets the app edit the `EditorInfo` of a Compose text field, so the no-learning flag can probably be set with no View-based field. It is missing from the notes; check it before building the EditText.
   - Evidence: UI-1: "All UI lives in `shared/commonMain/ui`." PRIV-8: "this one field is a platform `EditText` hosted with `AndroidView` in the Android source set" and "Compose documents no way to set it". 05 Setup: `scope.launch { clipboard.setClipEntry(ClipEntry(clip)) }`.
   - Proposed: ARCH-4 adds the pattern: a common screen takes the platform piece as a parameter (a composable slot for the manual-check field, a `copyLink` lambda), implemented in `:androidApp` or `shared/androidMain`. PRIV-8 tries `InterceptPlatformTextInput` first and keeps the EditText as the fallback.

24. **05-privacy.md, 06-security.md · PRIV-6, PRIV-7** (unsupported, not fixed)
   - Problem: My judgement. An excluded task still appears in Recents while it is the task the person just left, with its snapshot. On API 29 to 32 `setRecentsScreenshotEnabled` does not exist, so a warning and its address can show there until another task is used. PRIV-6 states the opposite as fact, though it carries the Verify tag. The share, selected-text and APK entry activities have no Recents rule beyond the one line that names "APK screens".
   - Evidence: PRIV-6: "below API 33 only an excluded task keeps the thumbnail out". Plan checklist: "Recents: after a block screen, Recents shows no Cgat entry or thumbnail."
   - Proposed: PRIV-6 says what is promised per API level: 33 and up, no thumbnail; 29 to 32, no entry once the person has left the screen, and a thumbnail is possible while it is the current task unless `FLAG_SECURE` is set. Merge this with PRIV-7's `FLAG_SECURE` question so the owner answers both at once.

25. **05-privacy.md, 07-firebase.md, 11-play-compliance.md · PRIV-16, FIRE-12, PLAY-7** (unsupported, not fixed)
   - Problem: My judgement, from memory of earlier WorkManager releases; read 2.12.0's manifest to confirm. `work-runtime` declares WAKE_LOCK, ACCESS_NETWORK_STATE, RECEIVE_BOOT_COMPLETED and FOREGROUND_SERVICE. The docs read as if the app will carry none of them. They will appear in the allowlist and in Play's permission list, next to the plan's line that the real app asks for nothing. PRIV-16 also refers to a "first pass" the owner never saw.
   - Evidence: PRIV-16: "whatever WorkManager 2.12.0 declares, which was not researched" and "which corrects the first pass's guess of a wake lock and a boot receiver". FIRE-12: "There is no `WAKE_LOCK`, `RECEIVE_BOOT_COMPLETED`, `FOREGROUND_SERVICE` or `AD_ID`." Plan: "the real app asking for nothing is how people tell them apart".
   - Proposed: PRIV-16 lists the four as expected from WorkManager, to confirm in the merged manifest, drops the "first pass" sentence, and says which can be removed with `tools:node="remove"` (FOREGROUND_SERVICE, if no work ever runs in the foreground). Doc 11 notes what the Play listing will show.

26. **08-rust-engine.md · RUST-9, RUST-17** (unsupported, not fixed)
   - Problem: My judgement. Rust's sanitiser and branch-protection flags are nightly-only, and cargo-fuzz needs nightly too. Under one pinned stable toolchain an HWASan device run does not instrument the Rust code, so those tests would pass without checking it. The notes mark the branch-protection flag as nightly and unverified.
   - Evidence: RUST-9: "Pin Rust in `rust-toolchain.toml`." RUST-17: "Device tests run under HWASan, and release builds keep PAC/BTI and GWP-ASan where the toolchain allows it." Notes, rust_engine_android.md: "`-Z branch-protection` (nightly) — unverified".
   - Proposed: RUST-9 pins two toolchains: stable for the shipped library, and a dated nightly used only by the CI fuzz and sanitiser jobs. RUST-17 says which job uses which, and drops PAC/BTI from release builds until stable Rust supports it.

27. **07-firebase.md, 10-quality-gates.md, 05-privacy.md, 06-security.md, 11-play-compliance.md · FIRE-3, FIRE-7, QA-4, PRIV-10, SEC-19, PLAY-8** (unclear, not fixed)
   - Problem: Smaller gaps against "No analytics, enforced", "No footprints" and "Cheap hardening". (1) No automated check that the Performance plugin stays out; 07 says "None automated yet". (2) No rule bans an OkHttp logging interceptor or event listener that records addresses. (3) The plan keeps Firebase's automatic app-start and screen traces; 07 expects the app-start trace to be wrong and looks for a way to switch screen traces off. (4) PLAY-8 lacks the plan's listing sentence about permissions. (5) SEC-19 says no secrets ship, and the Firebase API key and app ID will be in the APK.
   - Evidence: Plan: "the build fails if Performance's automatic network monitoring is switched on". Plan: "its HTTP client keeps no request log". Plan: "Firebase's automatic app-start and screen-rendering traces, plus custom traces with fixed names". 07 verify list: "How to switch off only the automatic screen traces." Plan: "Never ask for SMS, accessibility, contacts or notification-reading access, and say so in the store listing." SEC-19: "Secrets in the APK | none; public keys only".
   - Proposed: QA-3's scan adds the Performance plugin ID in build files, and QA-4's denylist adds `com.squareup.okhttp3:logging-interceptor`. PRIV-10 adds "no logging interceptor or event listener". 07 states whether screen traces are kept (they use fixed activity names) and lists it as a plan change if not. PLAY-8 adds the listing sentence. SEC-19's row notes that Firebase's API key and app ID ship in the APK and Firebase does not treat them as secrets.

28. **09-ui-and-accessibility.md, 08-rust-engine.md · none (RUST-3 returns "offsets"; UI-15 covers font size only)** (unclear, not fixed)
   - Problem: Gap against the plan's design decisions, with my judgement on the risk. The block screen shows attacker-chosen text. No rule says how an address is rendered: text direction, length, or which font draws letters Plus Jakarta Sans lacks. A right-to-left override character, a 250-character host or a fallback font can make the screen misstate the address it warns about.
   - Evidence: Plan: "The block screen shows the address as it looks and as it really is (xn--…), highlights the fake letter, and names the impersonated brand in text, never with its logo."
   - Proposed: Add a UI rule: every address on screen comes from the engine's output, is drawn in one style with left-to-right isolation, is never auto-linked, and is middle-truncated with the registrable domain always visible; Details shows the xn-- form. Test with worst-case hosts at font scale 2.0.

29. **all eleven · BUILD-7/QA-9, BUILD-16/PERF-11, ARCH-1/PERF-5, PERF-6/SEC-9/LEAK-8, PRIV-2/QA-3/RUST-6, PRIV-16/FIRE-12/QA-5/PLAY-7, PRIV-17/FIRE-17, PERF-20/RUST-10 to 12/PLAY-2, PERF-25/doc 11 vitals table, PRIV-13/SEC-18, PRIV-18/SEC-15, LEAK-5/QA-13, SEC-13/LEAK-9, UI-5/SEC-19** (minor, not fixed)
   - Problem: Rules stated twice with the same substance and drifting detail. The risk is the next edit changing one copy. Drift today: ARCH-1 bars an HTTP client and ViewModels from the router and PERF-5 does not; the router skeleton exists twice (03 with the trace section, 06 with `onNewIntent`); the 16 KB check runs on "Every CI build" in 03 and 08 and on "Every release build" in 11; PRIV-2's list of banned calls is shorter than QA-3's.
   - Evidence: ARCH-1: "no Compose, no Navigation, no ViewModel, no DI framework, no HTTP client and no Firebase" against PERF-5: "no class from Compose, a DI container, Firebase or navigation". 03 check for PERF-20: "Every CI build" against 11 check for PLAY-2: "Every release build".
   - Proposed: One owner each, and the other doc keeps a one-line pointer. Version catalog: BUILD-7 (QA-9 keeps locking only). R8 on: PERF-11. What the router may load: ARCH-1 (PERF-5 keeps the measurement). Router lifecycle and the one skeleton: SEC-9. Logging ban: PRIV-2 for the rule, QA-3 for the pattern list. Permissions: QA-5. Firebase retention text: FIRE-17. ABIs, alignment and packaging: RUST-10 to RUST-12. Vitals thresholds: doc 11. Private-address refusal: PRIV-13. APK copy: SEC-15. Leak rule: LEAK-5. StrictMode detectors: LEAK-9. Orientation: UI-5.

30. **01, 02, 03, 05, 06, 07, 08, 09, 10, 11 · Open questions sections** (unclear, not fixed)
   - Problem: The same question is asked in several docs, sometimes with different recommendations. The owner would answer them one doc at a time and could answer twice. Repeats: 32-bit ARM (01, 03 PERF-20, 08); list signature check at start (03, 08); when Firebase starts (03, 07); keep Performance Monitoring (07, 11 question 3, 10 QA-4 on Remote Config, 01 on OkHttp 4.12); NoDisplay against Translucent (03, 06); main-thread check and the 2 s limit (03, 08 RUST-7); DataStore against SharedPreferences (01, 02, 03); `in` against `id` (03, twice in 09); in-app language picker (09, 03 PERF-19); `useLegacyPackaging` default (03, 08); AGP 9.1.1 against 9.3 (01, with 10's screenshot and detekt questions depending on it); engine location and builds outside Play (08, 11). 06 question 1 also reopens minSdk, which the plan lists under "Decided on 29 November 2026".
   - Evidence: 01: "armeabi-v7a in release builds ... Decided with doc 08." 03 PERF-20: "Keeping 32-bit ARM is our call". 08: "Shipping `armeabi-v7a` adds a third build ... I recommend keeping it". 03: "The plan re-verifies the list file's hash and signature at app start." 08: "The same question is in doc 03".
   - Proposed: Each question lives in one owner doc and the others link to it, or all "Needs your decision" items move to one decisions page that the docs cite by number. Owners: ABIs and binding in 08; the router's thread model, budgets and list verification in 03; Firebase scope and timing in 07; toolchain in 01; language in 09; minSdk in 06 with a note that it reopens a dated plan decision.

31. **03, 05, 06, 07, 08, 10 · Budgets table, PRIV-10 (Setup), SEC-11, SEC-16, PERF-22, FIRE-3, FIRE-17, RUST-13, QA-15** (unclear, not fixed)
   - Problem: Decisions that sit inside a rule or a table and are missing from that doc's "Needs your decision" list. (1) Short-link reveal takes up to 5 s against a shared 3 s lookup budget; 03 notes the conflict in a table cell and 05 hard-codes both numbers. (2) FIRE-3 drops the Performance plugin that the plan applies. (3) SEC-16 wipes the trusted list when the key fails to unwrap. (4) PERF-22 adds a battery-not-low constraint, so updates stop on low battery. (5) SEC-11 restarts the 2-second timer on every focus change. (6) FIRE-17 switches off Crash Insights in the console. (7) RUST-13 sets a 2 MB ceiling per ABI. (8) QA-15 keeps real scam samples out of the app repo.
   - Evidence: 03 Budgets: "Short-link reveal | At most 5 hops and 5 s in total (the plan does not say how this fits the 3 s budget)". 05 Setup: "timeouts per call: 3 s lookups, 5 s reveal in total". FIRE-3: "This differs from the plan, which applies the plugin with `instrumentationEnabled false`". SEC-16: "If the key is gone or the blob fails to unwrap, wipe the trusted list and start again."
   - Proposed: Give each doc a short "Changes to the plan" list at the top of Open questions, with one line per item and the rule ID, so the owner sees every deviation without reading the rule text. The 3 s against 5 s conflict needs an answer before the checking sheet is built; my pick is that the reveal runs inside the same 3 s and the sheet moves on with "tujuan belum diketahui".

32. **09, 02, 06, 10, 01, 03 · UI open questions, ARCH-4, SEC-2, QA-11, QA-13, BUILD-3 table, PERF-19 (Setup)** (minor, not fixed)
   - Problem: Small inconsistencies. (1) 09 says the Android 17 targeting page "was not read"; 05, 06 and 11 cite it. (2) ARCH-4 and 02's tree include a locale `expect`/`actual`; UI-8 says no in-app picker in v1, so nothing needs it. (3) SEC-2's `onNewIntent` path cannot run for a standard-launch-mode activity that finishes in onCreate; harmless, but it reads as a real path. (4) QA-13 and the testing table put the 5 ms list-speed gate in the Macrobenchmark module; a per-lookup percentile is a microbenchmark of the engine, and no doc says where the 5-million-entry fixture comes from. (5) QA-11 names the task `:shared:connectedAndroidTest` for a source set called `androidDeviceTest`. (6) 01's module table omits the Compose compiler plugin on `:androidApp`, which the template applies and `setContent` needs. (7) SEC-6 cites `RoleManagerCompat` and UI-17 needs `ui-test-junit4-accessibility`; neither library is on an approved list. (8) 03's snippet nests `androidResources { localeFilters }` inside `defaultConfig`.
   - Evidence: 09: "The Android 17 behaviour-changes page for apps targeting 37 was not read". ARCH-4: "the locale entry point in doc 09". UI-8: "no in-app picker in v1". SEC-2: "`onNewIntent` calls `setIntent` and runs the same path." 10 table: "Startup and list speed | `:benchmark` | Macrobenchmark 1.5.0".
   - Proposed: (1) Replace the line in 09 with a pointer to doc 11's platform table. (2) Drop the locale `actual` from 02 until a picker is approved. (3) Keep `onNewIntent` and label it as defence only. (4) Move the list-speed gate to a device benchmark in `:engine` and name the fixture's source. (5) Verify the task name in the prototype and use one name. (6) Add the plugin to the table. (7) Use platform `RoleManager` (minSdk 29 has it) and add the accessibility test artifact to 10's table with a version. (8) Move the block to `android { androidResources { } }`.
