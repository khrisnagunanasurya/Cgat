# 11 · Google Play and platform compliance
> Status: draft for review · Researched 2026-11-29 · Applies to: `:androidApp`, the Play Console listing, the privacy policy

A dated list of what Google Play and Android require of Cgat in late 2026 and early 2027, with what the template already satisfies, what we still build, and what only Play support can answer. Two items block the first release until someone outside the code acts: developer verification for `id.sndirian.cgat`, and Play's answer on how lookups are declared in the Data safety form. Privacy mechanisms are in [05](05-privacy.md), security in [06](06-security.md), Firebase in [07](07-firebase.md).

## Rules

### Store requirements

| Requirement | Date | What Cgat does | Status |
|---|---|---|---|
| New apps and updates target API 36 or higher | 2026-08-31; an extension to 2026-11-01 existed and has passed | Targets 37 | Done in template |
| Apps targeting API 35 and up support 16 KB pages; non-compliant updates can't be released | 2027-02-01 | AGP 9.1.1 packages uncompressed, aligned libraries; the Rust `.so` is built with NDK r30 and checked on every CI build (RUST-10 to RUST-12) | To build |
| Developer verification on certified Android 8+ phones | Enforced in Indonesia since 2026-09-30; global "in 2027 and beyond" | Verify the developer identity and register `id.sndirian.cgat` with its signing key. Play registers most apps automatically; builds distributed outside Play need manual registration | Needs a decision (which account). Doc 01 holds the F-Droid question: no such build in v1 |
| Play App Signing | At the first release | Enrol when creating the first release | To build; whether it is mandatory was not confirmed |
| Data safety form matches what the app and its SDKs send | Before the first production release, and on every change | Draft in Setup; lookups unresolved | Needs confirmation from Play support |
| Privacy policy linked in Play Console and in the app | Before the first release | One policy in Bahasa Indonesia and English naming every host in PRIV-12 and Firebase's retention (FIRE-17) | To build; the requirement text was not fetched, the plan cites it |
| No restricted permission without a declared core use | Always | Requests none of them (PLAY-7) | To build (the manifest gate, QA-5) |
| App is not debuggable | Every upload | Release build type only; QA-5 checks it | Done in template |
| Deceptive behaviour and impersonation | Always | Brands named in text, no logos, no "official", warnings in Cgat's own style | To build; lawyer review is in the plan |
| Holding the browser role without rendering pages | Before launch | Describe the role plainly in the listing | Needs confirmation from Play support; no policy found either way |
| `VpnService` declaration | After v1 only | No VPN in v1 | Not applicable yet |

### Android vitals that Play acts on

This table owns the thresholds; PERF-25 points here.

| Metric | Bad-behaviour threshold | Note |
|---|---|---|
| User-perceived crash rate | 1.09% overall, 8% on one phone model | Play uses the last 28 days |
| User-perceived ANR rate | 0.47% overall, 8% on one phone model | In `onCreate` the router runs the engine call and one settings read, and never touches the Keystore, the trusted-list database or the network (PERF-6); doc 03 owns the budget |
| Excessive partial wake locks | 5% | Keeps the list-update worker short |
| Slow start | Cold 5 s, warm 2 s, hot 1.5 s or longer, measured as time to first frame | No source says whether a tap that never draws is counted |
| Memory use, bitmap memory, code optimization | "may see store visibility impact starting from February 2027" | Apps over 10 MB of DEX need at least 25% optimization, obfuscation and shrinking |

### Platform changes that reach Cgat at targetSdk 37

| Change | Since | Effect on Cgat | Where |
|---|---|---|---|
| Edge-to-edge always on, predictive back on by default | Android 16 | Screens draw behind the bars and use the back callback APIs | Doc 09 |
| Orientation and resizability locks ignored at 600dp and wider, no opt-out | Android 16; opt-out gone at 37 | Verdict screens work in landscape and in a window | Doc 09 |
| Safer intents opt-in, intent-redirection hardening by default | Android 16 | SEC-13 | 06 |
| JobScheduler quotas by standby bucket, applied to WorkManager | Android 16 | Both periodic works (list update, role check; PERF-22) may be delayed, so the tap-triggered update stays | Doc 03 |
| Local network permission mandatory | Android 17 | Never requested; private addresses refused (PRIV-13) | 05 |
| Certificate Transparency and ECH on by default | Android 17 | Left on (PRIV-14) | 05 |
| `setContentCaptureEnabled(false)` ignored | Android 17 | One `FLAG_SECURE` decision, with Recents thumbnails below API 33 (PRIV-6, PRIV-7) | 05 |
| Native libraries loaded with `System.load()` must be read-only | Android 17 | The engine loads from the APK with `System.loadLibrary` | Doc 08 |
| Per-app limit of 50,000 Keystore keys | Android 17 | One key (SEC-16) | 06 |
| App memory limits | Android 17 | Watch `ApplicationExitInfo` for the limiter's exit reason | Doc 04 |
| 16 KB compatibility mode gains a `fatal` setting (`bionic.linker.16kb.app_compat.enabled fatal`); we read it as misaligned libraries aborting | Android 17 | Same check as the 2027-02-01 rule | Doc 08 |
| Implicit URI grants for `ACTION_SEND` end | Android 18 | Shared APKs need the sender's explicit grant (SEC-15) | 06 |

### PLAY-1 · Stay a target level ahead of the deadline `[Play]` `[Our call]`

Cgat targets 37 while Play requires 36. When a new requirement is announced, raise the target in the release after the SDK is stable, not at the deadline. **Why:** the extension date for the 2026 deadline, 2026-11-01, has passed; the research did not check for a further extension. **Source:** [Target API level requirements](https://support.google.com/googleplay/android-developer/answer/11926878) (quotes are the fetch tool's summary of the page)

### PLAY-2 · Prove 16 KB support on every CI build `[Play]` `[Google]`

RUST-10 to RUST-12 own the ABIs, alignment and packaging. Their check, `zipalign -c -P 16 -v 4` on the APK and `check_elf_alignment.sh` on the Rust library, runs on every CI build; this rule keeps Play's deadline in view. **Why:** "Starting February 1, 2027, if your app updates don't support 16 KB memory page sizes, you won't be able to release these updates", and a prebuilt `.so` is exactly what the rule catches. **Source:** [16 KB page sizes](https://developer.android.com/guide/practices/page-sizes)

### PLAY-3 · Finish developer verification before the first public build `[Play]` `[Plan]`

Verify the developer identity, then register the package name and signing key. Builds distributed outside Play need manual registration, so settle that for every channel that will carry a build. **Why:** since 2026-09-30, installs in Indonesia on certified phones check it, and an unregistered build outside Play takes the slower install path. **Source:** [Developer verification](https://developer.android.com/developer-verification)

### PLAY-4 · Enrol in Play App Signing at the first release `[Plan]` `[Verify]`

**Why:** the plan depends on it for protection against repackaged copies. The Play help page says "When you create your first release, you can configure Play App Signing"; the research did not find a sentence that makes it mandatory. **Source:** [Play App Signing](https://support.google.com/googleplay/android-developer/answer/9859152)

### PLAY-5 · Change the Data safety form whenever the network test changes `[Play]` `[Plan]`

The form declares what the proxy test (doc 10) observes, nothing less. A new destination host or a new SDK means a form review in the same pull request. **Why:** Play defines collection as "transmitting data from your app off a user's device", libraries and SDKs included. **Source:** [Data safety help](https://support.google.com/googleplay/android-developer/answer/10787469)

### PLAY-6 · Declare lookups as collected until Play support says otherwise `[Our call]` `[Verify]`

Treat host names, registrable domains and short links sent in lookups as web browsing history: collected, optional, with the first-launch screen as the disclosure. Do not write "no data collected" in the listing before Play answers. This is stricter than the plan, which declares lookups as web browsing history "processed ephemerally" and asks Play support whether the listing can keep saying no data collected. **Why:** Play's ephemeral exemption covers data "only stored in memory and retained for no longer than necessary to service the specific request in real-time", and we don't control what a DNS service or registry keeps. The user-initiated exemption the plan leans on applies to sharing, and the research found no matching exemption from declaring collection. **Source:** [Data safety help](https://support.google.com/googleplay/android-developer/answer/10787469)

### PLAY-7 · Request no permission that needs a declaration form `[Play]` `[Plan]` `[Our call]` `[Verify]`

No `REQUEST_INSTALL_PACKAGES`, `QUERY_ALL_PACKAGES`, SMS, accessibility, contacts, notification access or `VpnService` in v1. The manifest gate (QA-5) owns the permission list and the check.

The Play listing will still show permissions. Besides `INTERNET`, `HIDE_OVERLAY_WINDOWS` and `POST_NOTIFICATIONS`, WorkManager is expected to add `WAKE_LOCK`, `ACCESS_NETWORK_STATE`, `RECEIVE_BOOT_COMPLETED` and `FOREGROUND_SERVICE` (PRIV-16, to confirm against the merged manifest; `FOREGROUND_SERVICE` can be removed if no work runs in the foreground). None is on the plan's never-ask list, but they sit next to the plan's line that "the real app asking for nothing is how people tell them apart". So the listing names what Cgat never asks for (PLAY-8) and does not say it asks for nothing. **Why:** Play limits `REQUEST_INSTALL_PACKAGES` to apps whose core function includes "Sending or receiving app packages" and "Enabling user-initiated installation of app packages", asks for a Permissions Declaration Form, and counts the use invalid "When the required task can be done with a less intrusive method." Reading an APK's manifest needs none of it. The research confirmed a form only for this permission; the plan rules out SMS, accessibility, contacts and notification-reading access and puts `VpnService`, with its own declaration, after v1, and `QUERY_ALL_PACKAGES` is kept out by SEC-5. **Source:** [REQUEST_INSTALL_PACKAGES policy](https://support.google.com/googleplay/android-developer/answer/12085295)

### PLAY-8 · Name brands in text and claim nothing we can't show `[Play]` `[Plan]`

Write "pretends to be BCA"; never show a brand's logo, never call anything "official", and never style a warning like an Android or browser dialog. The listing says what Cgat checks and that new scams can slip through. It also says that Cgat never asks for SMS, accessibility, contacts or notification-reading access, which the plan requires: "Never ask for SMS, accessibility, contacts or notification-reading access, and say so in the store listing." **Why:** Play bans apps "that falsely claim to be the official app of an established entity", apps that mimic "functionality or warnings from the operating system or other apps", and security claims the app doesn't deliver. The policy text fetched does not address naming a brand descriptively, so the plan's lawyer review still applies. **Source:** [Deceptive Behavior](https://support.google.com/googleplay/android-developer/answer/9888077)

### PLAY-9 · Watch the vitals Play acts on `[Play]`

Review crash rate, ANR rate and wake locks in Play Console after each release, against the table above. **Why:** Play treats these as bad-behaviour thresholds, and three more checks (memory, bitmap memory, code optimization) may affect store visibility from February 2027. **Source:** [Android vitals](https://developer.android.com/topic/performance/vitals), [App startup time in Android vitals](https://developer.android.com/google/play/vitals/launch-time.md.txt)

### PLAY-10 · Do not design around Play Integrity `[Google]` `[Verify]`

**Why:** its verdicts are meant to be checked by "your backend server", and Cgat has none. The plan's "automatic protection" installer check matched no page in the research; look for it in Play Console before counting on it. **Source:** [Play Integrity overview](https://developer.android.com/google/play/integrity/overview)

## Setup

Data safety form, draft. Categories are our reading of Play's definitions and Firebase's disclosure page; Google gives no per-SDK mapping.

| Data type | Collected | Shared | Optional | Basis |
|---|---|---|---|---|
| Crash logs | Yes, after consent | No (Firebase acts as a service provider) | Yes | Crashlytics: "Collects stack traces when an application crashes." |
| Diagnostics | Yes, after consent | No | Yes | Performance Monitoring timings; pseudonymous diagnostics must still be declared |
| Device or other IDs | Yes, after consent | No | Yes | Firebase installation ID, Crashlytics installation UUID |
| Approximate location | To confirm | No | Yes | Performance Monitoring: "Collects the IP address to map performance events to the countries they originate from." |
| Web browsing history (lookups) | Yes, until Play answers (PLAY-6) | To confirm | Yes, has a switch | Host name, registrable domain or short link sent to the lookup services |

The draft assumes Crashlytics' heap dump uploads on API 37 and up (FIRE-13 in 07, which recommends holding the Firebase BoM at 35.1.0) are resolved first. A heap dump can hold links, which none of these rows declares.

"Optional" holds only if every person can opt in or out, which the first-launch screen and the Privasi switches provide. All of it is encrypted in transit: "Firebase encrypts the data in transit using HTTPS", and our own client speaks HTTPS only (SEC-17).

Two questions to send Play policy support before launch:

1. Cgat holds the default-browser role, checks each link on the device, and hands safe links to the browser the person chose. It renders no pages. Is that an accepted use of the role, and how should the listing describe it?
2. During a check, Cgat can send a site's host name to two DNS-over-HTTPS safety services, its registrable domain to the domain registry, and a short link to the short-link service. People can switch this off. Which data type, and which of collected, shared, optional and ephemeral, apply?

## How we check it

| Rule | Check | When |
|---|---|---|
| PLAY-1 | `targetSdk` in `gradle/libs.versions.toml` reviewed against Play's page | Each release |
| PLAY-2 | RUST-11's alignment check (`zipalign -c -P 16 -v 4`, `check_elf_alignment.sh`); `bundletool dump config` on the bundle | Every CI build; the bundle check at release |
| PLAY-3, PLAY-4 | Manual: Play Console shows the package verified and enrolled | Once, before the first release |
| PLAY-5, PLAY-6 | Release checklist item "Google Play: the Data safety form still matches the app", compared with the proxy test's host list | Every release |
| PLAY-7 | Manifest gate; the Play Console's permission list for the uploaded build compared with `permissions.allowlist` | See QA-5; each release |
| PLAY-8 | None automated. Manual review of listing text and verdict screens, including the never-asks sentence | Each listing or copy change |
| PLAY-9 | Manual: Play Console vitals | After each release |
| PLAY-10 | None | n/a |

## Open questions

Changes to the plan

- PLAY-6: lookups are declared as collected until Play support answers, and the listing does not say "no data collected". The plan declares them as "processed ephemerally".
- PLAY-7, PLAY-8: the listing names what Cgat never asks for and does not claim it asks for nothing, because WorkManager's permissions will show on Play.
- PLAY-10: nothing counts on the plan's "automatic protection" installer check until it is found in Play Console.
- Data safety draft: an "Approximate location" row is marked "to confirm" for Performance Monitoring's IP-to-country mapping. The plan's declaration has no such row.
- Store table, developer verification: the plan asks how the F-Droid build is registered; doc 01 proposes no F-Droid build in v1.

Open decisions

1. Developer verification: which developer account registers `id.sndirian.cgat`. Whether a build ships outside Play is doc 01's flavor question (its call: no F-Droid or Firebase-free flavor in v1). Any channel outside Play that does carry a build is registered by hand; how each is covered is not in what was read.
2. Data safety wording for lookups (PLAY-6): send question 2 above to Play support now, or launch with the conservative declaration and revisit.
3. Whether Performance Monitoring stays, given its "approximate location" entry, is doc 07's question.

Verify with Play support or in Play Console

1. Both questions in Setup.
2. Whether Play App Signing is mandatory for a new app, and whether the plan's "automatic protection" installer check exists under that name.
3. The exact privacy-policy requirement text, and the full Impersonation and User Data policy pages, which the research did not fetch.
4. Whether Android vitals records a startup sample for a tap that finishes without drawing a frame.
5. The target-API quotes came through a summarising fetch tool. Re-read the page before quoting it in public material.

## Sources

- [Target API level requirements](https://support.google.com/googleplay/android-developer/answer/11926878)
- [16 KB page sizes](https://developer.android.com/guide/practices/page-sizes)
- [Developer verification](https://developer.android.com/developer-verification)
- [Data safety help](https://support.google.com/googleplay/android-developer/answer/10787469)
- [Play App Signing](https://support.google.com/googleplay/android-developer/answer/9859152)
- [REQUEST_INSTALL_PACKAGES policy](https://support.google.com/googleplay/android-developer/answer/12085295)
- [Deceptive Behavior](https://support.google.com/googleplay/android-developer/answer/9888077), [Device and network abuse](https://support.google.com/googleplay/android-developer/answer/9888379)
- [Play Integrity overview](https://developer.android.com/google/play/integrity/overview)
- [Android vitals](https://developer.android.com/topic/performance/vitals), [App startup time in Android vitals](https://developer.android.com/google/play/vitals/launch-time.md.txt)
- Android [16 targeting](https://developer.android.com/about/versions/16/behavior-changes-16), [16 all apps](https://developer.android.com/about/versions/16/behavior-changes-all), [17 targeting](https://developer.android.com/about/versions/17/behavior-changes-17), [17 all apps](https://developer.android.com/about/versions/17/behavior-changes-all) behaviour changes
- [Firebase Play data disclosure](https://firebase.google.com/docs/android/play-data-disclosure), [Firebase privacy and security](https://firebase.google.com/support/privacy)
- Build plan, "Store policies and compliance" (not in this repository)
- Quotes and gaps: `research_notes/Cgat Android foundation 2026/privacy_security_play.md`, `intent_ui_security_gaps.md`, `firebase_gaps.md`, and the vitals sections of `startup_performance_r8.md` and `performance_native_gaps.md`
