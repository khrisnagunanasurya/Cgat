# 05 · Privacy: what Cgat keeps and what it sends
> Status: draft for review · Researched 2026-11-29 · Applies to: `:androidApp`, `:shared`, `:engine`

This doc turns the plan's two privacy tables ("No footprints on the phone" and "What leaves the phone") into platform mechanisms, and says for each one what the research confirmed. Cgat keeps settings, the public blocklist, keyed hashes of trusted sites, WorkManager's job database and, after consent, queued crash reports. It sends list downloads, three kinds of lookup and, after consent, crash and performance reports. Anything else on disk or on the wire is a bug. Attack surface is in [06](06-security.md), Firebase in [07](07-firebase.md), store declarations in [11](11-play-compliance.md).

## Rules

### Coverage of the plan's tables

| "No footprints" row | Rule | Mechanism | What the research found |
|---|---|---|---|
| App log | PRIV-2 | No log calls in source, build check, R8 strip (QA-3 in doc 10) | No Google page on logging rules was fetched; the check is ours |
| Files and databases | PRIV-3, PRIV-4 | Fixed file inventory, ours under `noBackupFilesDir` | Confirmed: that directory is always left out of backups |
| Web data | PRIV-10 | No WebView; one OkHttp client with no cookie jar, cache or request log | Client settings are ours, not checked against OkHttp 5 docs |
| Backups and transfers | PRIV-5 | `allowBackup="false"` plus two rule files | Syntax confirmed; the exclude-everything files are our construction |
| Recents screen | PRIV-6 | Excluded tasks, `setRecentsScreenshotEnabled(false)` | Confirmed: the call covers only the thumbnail. Not met on Android 10 to 12 while the verdict is the current task, unless `FLAG_SECURE` is set |
| Keyboard learning | PRIV-8 | URI keyboard, no autocorrect, no-learning request | The flag is "not a guarantee"; Compose documents no way to set it, so an experimental hook is tried first |
| Clipboard | PRIV-9 | `EXTRA_IS_SENSITIVE` | Confirmed as "essentially a rendering hint" |
| Crash traces | PRIV-1, PRIV-17 | Codes instead of messages, no NDK add-on | See 07 and 08. Not met yet: Crashlytics 21.1.0 uploads heap dumps on API 37 and up, and a heap dump can hold a link (FIRE-13 in 07, a blocker) |
| Notifications | PRIV-11 | Fixed text, no link | Visibility constants confirmed |
| Lookup answers | PRIV-12 | Memory only | Plan rule; nothing to confirm on the platform |
| APK files | PRIV-18, SEC-15 in 06 | Copy in `cacheDir`, deleted in `finally` | Confirmed: the cache directory is never backed up |

| "What leaves the phone" row | Rule | The other side sees |
|---|---|---|
| List download | PRIV-10 | An IP address fetching the same public files as everyone |
| Hand-off to the browser | SEC-3 in 06 | The link, inside the phone only |
| Short-link reveal | PRIV-12 | The short link and an IP address |
| Domain age | PRIV-12 | The registrable domain and an IP address |
| Site reputation | PRIV-12 | The host name and an IP address |
| Report a mistake | none | An email the person reads and sends from their own mail app |
| "Tanya keluarga" (in the plan's design decisions, not its table) | PRIV-19 | The person's chosen app and contact get the reasons and the site's name |
| Crash and performance reports | PRIV-17 | Stack trace, device model, installation IDs, timings, IP address |
| Analytics, ads, tracking | PRIV-16; QA-4 and QA-5 in doc 10 | Nothing: no such SDK ships |

### PRIV-1 · A link lives in three places and nowhere else `[Plan]` `[Our call]` `[Verify]`

This rule owns where a link may live. ARCH-16 in doc 02 and LEAK-6 in doc 04 point here. The three places:
1. The local variables of the router or an entry activity, from the intent to the hand-off.
2. One explicit intent extra to the non-exported `VerdictActivity`, when a screen is needed. Never `setData`: the system log can print the host of an intent's data, and a task's root intent may be written to the recent-tasks files with its data (the second point is a reviewer's memory, unconfirmed).
3. That activity's ViewModel, until the activity finishes.

No other field, log line, file, exception message, crash key, trace name, saved state or notification may hold a link, a host or typed text. Errors carry fixed codes. The system holds the intent extra for as long as the verdict task lives, outside Cgat's process, and Cgat cannot wipe it. The task goes on "Go back", on "Open anyway", when a newer verdict replaces it (SEC-9 in doc 06) and when LEAK-7 in doc 04 closes it after process death. If the person presses Home, the task and its extra stay until one of those happens or the system trims the task. **Why:** Kotlin strings can't be reliably wiped, so the only control is to copy as little as possible, and the verdict screen cannot show, copy or open an address it does not hold. Places 2 and 3 widen the plan's "never copy the link anywhere"; the owner approved them on 2026-12-03. **Source:** build plan, "What happens when a link is tapped".

### PRIV-2 · Ship no log calls `[Plan]` `[Our call]`

No logging call and no logging library in any `main` source set, Kotlin or Rust. This rule owns the ban. QA-3 in doc 10 owns the list of banned patterns, the build check, the R8 backstop and the two-part Logcat test; RUST-6 and RUST-19 in doc 08 cover the engine's crates. **Why:** Logcat is the easiest place for a link to leak. **Source:** build plan, "No footprints on the phone"; the research found no Google page on logging rules.

### PRIV-3 · Keep a fixed inventory of files `[Plan]` `[Verify]`

The app writes only: settings, the signed blocklist with its manifest and the previous version, the other signed data files that ship with it (well-known filter, watchlist, brands, short-link and registry lists), the highest key epoch and manifest time seen, the trusted-list database, the wrapped HMAC key, WorkManager's job database and, after consent, Firebase's queued reports. WorkManager's database holds, for each job, the worker's class name, its constraints, its schedule and run times and its attempt count (from memory of the library; read the file in the prototype). It never holds a link or a host, because no work request carries input data. One row records a tap: the one-time list update that a tap requests when the list is more than six hours old (PERF-23 in doc 03) is stored with the time it was enqueued. A new file needs a line here and in the disk test. Firebase's own files are not listed yet (Open questions). **Why:** the release checklist compares the data folder against this list on a rooted phone. **Source:** build plan, "No footprints on the phone".

### PRIV-4 · Put every file we create under `noBackupFilesDir` `[Google]` `[Our call]`

DataStore, the SQLite database, the list files and the wrapped key go in `context.noBackupFilesDir`. APK temp copies go in `cacheDir`. One exception: if settings fall back to `SharedPreferences` (ARCH-12 in doc 02), that file lives in `shared_prefs/`, and only PRIV-5's exclusion rules keep it out of backups. **Why:** the system always leaves `getNoBackupFilesDir()`, `getCacheDir()` and `getCodeCacheDir()` out of Auto Backup, so this holds even if a rule file is wrong. Firebase and WorkManager pick their own paths, which PRIV-5 covers. **Source:** [Auto Backup](https://developer.android.com/identity/data/autobackup)

### PRIV-5 · Exclude everything from cloud backup and device transfer `[Google]` `[Verify]`

Set `allowBackup="false"`, a `dataExtractionRules` file with both `<cloud-backup>` and `<device-transfer>` present, and a `fullBackupContent` file for Android 10 and 11. Each section lists all nine domains, because `path` takes no wildcards and a missing section means that mode is fully enabled. **Why:** on some manufacturers' phones `allowBackup="false"` stops cloud backup but still allows device-to-device transfer. The files in Setup are our construction from the documented syntax; Google publishes no exclude-everything sample. **Source:** [Auto Backup](https://developer.android.com/identity/data/autobackup)

### PRIV-6 · Leave no Recents entry, and say what each Android version can promise `[Plan]` `[Google]` `[Verify]`

The router is `noHistory` and `excludeFromRecents`. `VerdictActivity` starts in its own task with `excludeFromRecents="true"`, cleared for each new link (SEC-9 in doc 06), and calls `setRecentsScreenshotEnabled(false)` on API 33 and up. The share, selected-text and APK entry activities follow the same Recents rule. What that gives:
- API 33 and up: no Recents thumbnail.
- API 29 to 32: no Recents entry once the person has left the screen. While the verdict is still the current task, Recents can show it with a thumbnail of the address, unless `FLAG_SECURE` is set (PRIV-7).

**Why:** `setRecentsScreenshotEnabled` affects only the thumbnail and does not exist below API 33. `excludeFromRecents` counts only when the activity is the root of a new task, so the verdict screen must never sit on the sending app's task. The API 29 to 32 line is a reviewer's reading of Android's behaviour, not a research finding, so the device test decides. If it holds, the plan's "no entry, no thumbnail" is not met on those versions without `FLAG_SECURE`. **Source:** [activity element](https://developer.android.com/guide/topics/manifest/activity-element), [Activity.setRecentsScreenshotEnabled](https://developer.android.com/reference/android/app/Activity#setRecentsScreenshotEnabled(boolean))

### PRIV-7 · Keep screenshots allowed on verdict screens `[Plan]` `[Google]`

`FLAG_SECURE` is not set, so people can screenshot a scam to warn family. That choice has two costs, which make one decision for you (Open questions). The first is the Android 10 to 12 thumbnail in PRIV-6. The second is Content Capture: for targetSdk 37, `setContentCaptureEnabled(false)` no longer works and `FLAG_SECURE` is the only switch left, so the phone's Content Capture service can read the text of a verdict screen, site name included. **Why:** the plan chose screenshots over a hidden screen and does not mention this Android 17 change. That the service then reads a verdict screen's text is our reading of the change, not a quoted sentence. **Source:** build plan, "How the Android app does it"; [Android 17 targeting](https://developer.android.com/about/versions/17/behavior-changes-17)

### PRIV-8 · Ask the keyboard not to learn the manual check field `[Google]` `[Our call]` `[Verify]`

The field uses `KeyboardOptions(keyboardType = KeyboardType.Uri, autoCorrectEnabled = false)`. `IME_FLAG_NO_PERSONALIZED_LEARNING` is a bit in `EditorInfo.imeOptions`, and Compose documents no way to set it (`PlatformImeOptions` carries only a private IME string). Try first: Compose's Android-only `InterceptPlatformTextInput` hook, which lets the app edit the `EditorInfo` of a Compose field. The hook is experimental, is missing from the research notes and comes from a reviewer's memory, so the prototype must show the flag arriving at the keyboard. Fallback: a platform `EditText` hosted with `AndroidView`, with the flag set. Either way the common home screen takes the field as a composable slot, implemented in `shared/androidMain` or `:androidApp` (ARCH-4 in doc 02), because neither version compiles in `commonMain`. The plan also turns suggestions off; the research fetched no flag for that, so the input type that does it is a prototype check. A Paste button and the share target mean most people never type a link. **Why:** the reference says the flag "is not a guarantee, and some IMEs may not respect it", so the privacy policy must not promise that the keyboard forgets. **Source:** [EditorInfo](https://developer.android.com/reference/android/view/inputmethod/EditorInfo#IME_FLAG_NO_PERSONALIZED_LEARNING), [KeyboardOptions](https://developer.android.com/reference/kotlin/androidx/compose/foundation/text/KeyboardOptions), [PlatformImeOptions](https://developer.android.com/reference/kotlin/androidx/compose/ui/text/input/PlatformImeOptions)

### PRIV-9 · Mark copied links sensitive, and read the clipboard only on a tap `[Plan]` `[Google]`

"Copy link" sets `ClipDescription.EXTRA_IS_SENSITIVE`, which hides the preview on Android 13 and up. Never describe it as protection. Read the clipboard only when the person taps Paste. The common screen takes a `copyLink` lambda, and the `ClipData` code behind it lives in `shared/androidMain` or `:androidApp` (ARCH-4 in doc 02). **Why:** the extra "does not change clipboard behavior or add additional security", and the first read triggers Android's "App pasted from Clipboard" notice. **Source:** [ClipDescription](https://developer.android.com/reference/android/content/ClipDescription#EXTRA_IS_SENSITIVE), [Clipboard](https://developer.android.com/reference/kotlin/androidx/compose/ui/platform/Clipboard)

### PRIV-10 · Send every request through one stateless client `[Plan]` `[Our call]`

This rule owns the HTTP client's configuration and the host allowlist. ARCH-14 in doc 02 keeps the `Fetcher` interface in front of it, and SEC-18 in doc 06 keeps the reply caps. All of Cgat's own requests use one OkHttp 5.x client with no cookie jar, no cache, redirects not followed, HTTP/2, explicit timeouts (budgets in doc 03), a fixed User-Agent, no Referer, public addresses only (PRIV-13), no logging interceptor and no event listener. The allowlist is enforced inside the client: an interceptor refuses any host missing from the signed lists before a socket opens, so no caller can reach an unlisted host by mistake. No other networking API (`HttpURLConnection`, WebView, a second client) appears in our code. **Why:** one choke point is what makes "what leaves the phone" testable through a proxy, and the plan says the client keeps no request log. **Source:** build plan, "What leaves the phone", "No footprints on the phone" and "Rules for the reveal request".

### PRIV-11 · Put no link in a notification `[Plan]` `[Google]`

The watchdog notice has fixed text. A future notice that could name a site uses `VISIBILITY_SECRET`, or a public version with generic text. Ask for `POST_NOTIFICATIONS` on the screen that explains the watchdog, not at cold first launch. **Why:** Google says to request it "in the correct context, so that it's explicitly clear what the notifications are used for". **Source:** [Notification](https://developer.android.com/reference/android/app/Notification#VISIBILITY_SECRET), [Notification runtime permission](https://developer.android.com/develop/ui/views/notifications/notification-permission)

### PRIV-12 · Send the minimum for each lookup `[Plan]`

A DNS safety service gets the host name. A registry gets the registrable domain. A short-link service gets the short link. None gets a path or query that isn't its own, the destination site is never contacted, and answers stay in memory for that one check. With automatic lookups off, nothing is sent without a tap. **Why:** the lookup hosts are the only third parties that learn where someone is going. **Source:** build plan, "Outside checks", "Checking how new a domain is", "Revealing short links safely".

### PRIV-13 · Refuse local-network targets and never request `ACCESS_LOCAL_NETWORK` `[Google]` `[Our call]`

The client resolves listed hosts itself and drops any private, loopback, link-local or carrier-NAT address on every hop. This rule owns the refusal; SEC-18 in doc 06 points here. **Why:** for targetSdk 37, traffic to private, carrier-NAT, link-local, multicast and broadcast addresses needs a runtime permission in the Nearby devices group, enforced "deep in the networking stack" for all networking APIs. Loopback is not on that list; refusing it comes from the plan. The plan already forbids following a redirect into a home network, so one check serves both. **Source:** [Android 17 targeting](https://developer.android.com/about/versions/17/behavior-changes-17)

### PRIV-14 · Keep Android 17's network defaults on `[Google]` `[Verify]`

Do not opt out of Certificate Transparency or Encrypted Client Hello, both on by default for targetSdk 37. **Why:** ECH hides the host name in the TLS handshake, but only "if the networking library used by the app" has integrated ECH and the server supports it. Whether OkHttp 5.5.1 negotiates ECH with our hosts is untested, so the privacy policy must not claim it yet. **Source:** [Network security config](https://developer.android.com/privacy-and-security/security-config), [Android 17 targeting](https://developer.android.com/about/versions/17/behavior-changes-17)

### PRIV-15 · Store the trusted list as keyed hashes only `[Plan]` `[Google]`

Rows are 16-byte HMAC-SHA-256 values with no site names, visit times or visit counts. ARCH-13 in doc 02 owns the table: its one other column (an expiry day), its cap (10,000, still an open decision because the plan says 2,000 in one place and 10,000 in another) and which row is evicted. The expiry day reveals the day of a check, and that question sits in doc 02's Open questions. The 32-byte key is random per install and wrapped by an Android Keystore key (SEC-16 in 06). **Why:** Keystore key material "never enters the application process" and is not part of any backup, so a copied database matches nothing, and a reinstall starts empty. **Source:** [Keystore](https://developer.android.com/privacy-and-security/keystore); build plan, "Remembering domains that passed".

### PRIV-16 · Hold the merged manifest to a permission allowlist `[Plan]` `[Firebase]` `[Verify]`

QA-5 in doc 10 owns the gate and when it runs. This rule says what its permission list may hold. Ours: `INTERNET`, `HIDE_OVERLAY_WINDOWS` and `POST_NOTIFICATIONS`. From Firebase: `INTERNET` and `ACCESS_NETWORK_STATE` only, read from the AAR manifests of Crashlytics 21.1.0, Performance 23.0.1 and their transports (read them again if FIRE-13 pins an older version). Expected from WorkManager 2.12.0: `WAKE_LOCK`, `ACCESS_NETWORK_STATE`, `RECEIVE_BOOT_COMPLETED` and `FOREGROUND_SERVICE`. Those four come from a reviewer's memory of earlier releases and must be confirmed in the merged manifest. `FOREGROUND_SERVICE` can be removed with `tools:node="remove"` if no work ever runs in the foreground, which is the design today. Never: SMS, contacts, an accessibility service, a notification listener, `QUERY_ALL_PACKAGES`, `REQUEST_INSTALL_PACKAGES`, `SYSTEM_ALERT_WINDOW`, `ACCESS_LOCAL_NETWORK`, `AD_ID`. **Why:** every permission shows on the Play listing, and the plan wants people to tell the real app from a fake by how little it asks for. Doc 11 says what the listing will show. **Source:** [firebase-crashlytics AAR](https://dl.google.com/dl/android/maven2/com/google/firebase/firebase-crashlytics/21.1.0/firebase-crashlytics-21.1.0.aar), [firebase-perf AAR](https://dl.google.com/dl/android/maven2/com/google/firebase/firebase-perf/23.0.1/firebase-perf-23.0.1.aar)

### PRIV-17 · Send reports only after consent `[Plan]` `[Firebase]`

Firebase does not initialise before consent (doc 07), so no installation ID should exist until then; FIRE-4 confirms that on a device. FIRE-17 in doc 07 owns what Firebase keeps, for how long, and the words the privacy policy uses for it. Switching reports off deletes unsent ones, which the policy may say only once the device test in FIRE-8 passes. **Why:** pseudonymous IDs still count as collected data. **Source:** [Firebase privacy and security](https://firebase.google.com/support/privacy), [Play data disclosure](https://firebase.google.com/docs/android/play-data-disclosure)

### PRIV-18 · Never keep or record an opened APK `[Plan]`

SEC-15 in doc 06 owns the copy: a random name in `cacheDir`, a size cap, deleted in a `finally` block. The privacy half stays here: never use or record the sender's file name. **Why:** the name of an attachment can itself identify a person or a chat. **Source:** build plan, "Features beyond the link check".

### PRIV-19 · "Tanya keluarga" shares text only in v1 `[Plan]` `[Our call]`

The button opens the share sheet with plain text: the reasons in plain words and the site's name. It sends no image, stores no contact and writes no file. The text is built when the person taps and travels only in the share intent's `EXTRA_TEXT`. **Why:** an image needs a file that holds a host (PRIV-1 and PRIV-3 forbid one), a `FileProvider` (a new provider on QA-5's list) and a URI grant. The plan says "text and image", so this is still an open decision. The alternative, written down so it can be built later: draw the image to a random name in `cacheDir`, share it through a non-exported `FileProvider` with a one-time read grant, delete it when `VerdictActivity` finishes, sweep leftovers the next time a screen opens, and add the file to PRIV-3, the disk test and QA-5's provider list. **Source:** build plan, "Design decisions".

## Setup

`androidApp/src/main/AndroidManifest.xml`, on `<application>` (the template has `allowBackup="true"` today):

```xml
<application
    android:allowBackup="false"
    android:dataExtractionRules="@xml/data_extraction_rules"
    android:fullBackupContent="@xml/backup_rules"
    android:hasFragileUserData="false">
```

`androidApp/src/main/res/xml/data_extraction_rules.xml` (Android 12 and up):

```xml
<!-- verify: our construction; Google publishes no exclude-everything sample. Test with bmgr and a real phone-to-phone transfer. -->
<data-extraction-rules>
    <cloud-backup>
        <exclude domain="root" path="." />
        <exclude domain="file" path="." />
        <exclude domain="database" path="." />
        <exclude domain="sharedpref" path="." />
        <exclude domain="external" path="." />
        <exclude domain="device_root" path="." />
        <exclude domain="device_file" path="." />
        <exclude domain="device_database" path="." />
        <exclude domain="device_sharedpref" path="." />
    </cloud-backup>
    <device-transfer>
        <!-- repeated in full on purpose: an empty or missing section enables the mode -->
        <exclude domain="root" path="." />
        <exclude domain="file" path="." />
        <exclude domain="database" path="." />
        <exclude domain="sharedpref" path="." />
        <exclude domain="external" path="." />
        <exclude domain="device_root" path="." />
        <exclude domain="device_file" path="." />
        <exclude domain="device_database" path="." />
        <exclude domain="device_sharedpref" path="." />
    </device-transfer>
    <!-- verify: API 36.1 adds <cross-platform-transfer platform="ios">. Whether a missing section enables it is unconfirmed. -->
</data-extraction-rules>
```

`androidApp/src/main/res/xml/backup_rules.xml` (Android 10 and 11): root `<full-backup-content>` with the same nine `<exclude>` lines and no wrapper sections. Verify: this file is also our construction.

Verdict screens and "Copy link" (the clipboard lines are our construction from the documented APIs):

```kotlin
// in VerdictActivity's onCreate, and in each entry activity that can show a frame
if (Build.VERSION.SDK_INT >= 33) setRecentsScreenshotEnabled(false)   // thumbnail only; screenshots still work

// the Android side of the copyLink lambda (PRIV-9)
// verify: assembled from the ClipDescription and Compose Clipboard references, not a Google sample
val clip = ClipData.newPlainText("link", url).apply {
    description.extras = PersistableBundle().apply { putBoolean(ClipDescription.EXTRA_IS_SENSITIVE, true) }
}
scope.launch { clipboard.setClipEntry(ClipEntry(clip)) }               // clipboard = LocalClipboard.current
```

The one HTTP client:

```kotlin
// verify: written from memory of the OkHttp 5 API, not from a fetched page
val client = OkHttpClient.Builder()
    .cookieJar(CookieJar.NO_COOKIES)                    // the default, stated so a change shows up in review
    .cache(null)
    .followRedirects(false).followSslRedirects(false)   // the reveal follows hops itself, one check per hop
    .protocols(listOf(Protocol.HTTP_2, Protocol.HTTP_1_1))
    .dns(PublicAddressesOnly)                           // PRIV-13
    .addInterceptor(HostAllowlist(signedLists))         // refuses unlisted hosts before a socket opens;
                                                        // also sets the fixed User-Agent and drops Referer
    .build()                                            // no logging interceptor, no EventListener
// Timeouts are set per call from doc 03's budgets. Doc 03's pick, still open: lookups and the
// short-link reveal share one 3 s budget. List downloads get their own, longer timeout.
```

## How we check it

| Rule | Check | When |
|---|---|---|
| PRIV-1, PRIV-2 | Source scan and the two-part Logcat test, both defined by QA-3 in doc 10: no line holds a scripted link, path or host beyond what the system logs on hand-off, and lines under Cgat's PID carry only allowlisted tags | Every build; every release |
| PRIV-1 | Device test: the intent that starts `VerdictActivity` has no data and one link extra. LEAK-7's rotation and process-death tests (doc 04) | Every release |
| PRIV-1, PRIV-17 | Forced engine error produces a report with no link; nothing is sent before the switch is on | Every release |
| PRIV-3, PRIV-4, PRIV-15 | Rooted test phone: the data folder is unchanged after the session apart from settings, the trusted-list file and WorkManager's database, and none of them shows a site name | Every release |
| PRIV-5 | `adb shell bmgr` backup run plus one real device-to-device transfer; the app's data must be absent | Every release |
| PRIV-6 | After a block screen and after each entry activity: no Cgat entry in Recents once the person has left, and no thumbnail on a phone at API 33 or above. On one phone at API 29 to 32, record whether a thumbnail shows while the verdict is the current task | Every release |
| PRIV-7 | None; it is a decision | n/a |
| PRIV-8 | None yet. Proposed: an instrumented test reads the field's `EditorInfo.imeOptions` for the flag | n/a |
| PRIV-9, PRIV-11 | None yet | n/a |
| PRIV-10, PRIV-12, PRIV-13 | Network test through a local proxy: only list hosts, plus the listed lookup host during a lookup, never a destination, never a private address, never more than the host or registrable domain. QA-4 denies OkHttp's `logging-interceptor` | Every release; every build |
| PRIV-14 | None yet. One-off packet capture to see whether ECH is negotiated | Prototype |
| PRIV-16 | QA-5's manifest gate, QA-4's dependency denylist and QA-6's tracker scan (doc 10) | Set by doc 10 |
| PRIV-18 | SEC-15's checks in doc 06 | n/a |
| PRIV-19 | Device test: the share intent from a warning carries `EXTRA_TEXT` only, with no stream and no URI grant, and the disk test finds no new file | Every release |

## Open questions

Decided by the owner on 2026-12-03: the link also lives in one intent extra and in the verdict ViewModel (PRIV-1).

Changes to the plan

- PRIV-19: "Tanya keluarga" shares text only in v1. The plan says text and image.
- PRIV-6: on Android 10 to 12 a Recents thumbnail of a warning is possible while it is the current task. The plan promises no entry and no thumbnail.
- PRIV-7: at targetSdk 37 the phone's Content Capture service can read a verdict screen unless `FLAG_SECURE` is set. The plan does not mention it.
- PRIV-3: WorkManager's database is a file the plan's inventory lacks, and it stores the time of a tap-triggered update request, with no link.
- PRIV-16: WorkManager is expected to add four permissions (wake lock, network state, boot completed, foreground service). The plan wants the app to ask for nothing sensitive.
- PRIV-10: lookups and the short-link reveal share one 3 s timeout, where the plan gives the reveal 5 s. Doc 03 owns the pick.
- PRIV-15: the expiry-day column reveals the day of a check, against the plan's "never the time of a visit". Doc 02 (ARCH-13) owns it.
- Crash traces: the plan's "no memory dumps" is not met while Crashlytics 21.1.0 uploads heap dumps on API 37 and up. Doc 07 (FIRE-13) owns it.

Open decisions

1. Screenshots or a hidden screen (PRIV-6 and PRIV-7, one answer). Without `FLAG_SECURE`, people can screenshot a warning, the system's Content Capture service can read the site name on it, and on Android 10 to 12 Recents can show a thumbnail while the warning is the current task. With `FLAG_SECURE`, none of the three happens, and "Tanya keluarga" (text only, PRIV-19) is the one way left to pass a warning on.
2. "Tanya keluarga" as text only in v1 (PRIV-19), or the image version with its temp file, provider and URI grant.
3. PRIV-1's reading of "never copy the link": approve the one intent extra and the verdict ViewModel, knowing the system holds the extra while the task lives.
4. Asked elsewhere, so answer there: the trusted-list cap and the expiry-day column in doc 02 (ARCH-13), and Crashlytics heap dumps in doc 07 (FIRE-13).

Verify in the first prototype build

1. Device-to-device transfer on at least one non-Pixel phone, and a `bmgr` cloud backup: Cgat's data must not arrive.
2. Whether Android 12 and up ignores `fullBackupContent` when `dataExtractionRules` is present. The docs imply it; no sentence says it.
3. Whether a missing `<cross-platform-transfer>` section (API 36.1) enables transfer to iOS, and its exact exclude syntax.
4. Recents on an Android 10, 11 or 12 phone: whether a verdict screen launched from WhatsApp shows a thumbnail while it is the current task, and that the entry is gone once the person leaves (PRIV-6).
5. ECH: does OkHttp 5.5.1 negotiate it with Quad9, Cloudflare and the list hosts?
6. The permissions WorkManager 2.12.0 adds to the merged manifest (PRIV-16 expects four), and whether removing `FOREGROUND_SERVICE` breaks anything. Run `./gradlew :androidApp:processReleaseMainManifest` and read the output.
7. Not researched: whether `View.setImportantForContentCapture` on the Compose host still keeps a screen out of Content Capture at targetSdk 37. If it does, the Content Capture half of decision 1 goes away.
8. PRIV-1: whether the recent-tasks files or `dumpsys activity` show the verdict intent's extra, and whether a root intent's data is written to disk (the reason for never using `setData`). Seen so far (2026-12-03, API 37): the system log prints `(has extras)` for the hand-off, and the host of the sender's own `VIEW` intent.
9. Where WorkManager's database sits and what its rows hold (PRIV-3), and the files Firebase creates (installation ID, session and report files, and on API 37 and up the heap dumps under `profiling/` that FIRE-13 covers), so PRIV-3 and the disk test can list them.
10. PRIV-8: whether `InterceptPlatformTextInput` delivers the no-learning flag to the keyboard on API 29 and on a current phone. If not, build the `EditText` fallback, and find which input type turns suggestions off (the research covered autocorrect and the flag only).
11. Keystore unwrap time on a low-end phone. Doc 03 owns the budget; the unwrap now runs in `VerdictActivity`, off the main thread (SEC-16 in doc 06).

## Sources

- [Auto Backup](https://developer.android.com/identity/data/autobackup)
- [activity element](https://developer.android.com/guide/topics/manifest/activity-element)
- [Activity.setRecentsScreenshotEnabled](https://developer.android.com/reference/android/app/Activity#setRecentsScreenshotEnabled(boolean))
- [Android 17 behaviour changes, apps targeting 37](https://developer.android.com/about/versions/17/behavior-changes-17)
- [EditorInfo](https://developer.android.com/reference/android/view/inputmethod/EditorInfo#IME_FLAG_NO_PERSONALIZED_LEARNING), [KeyboardOptions](https://developer.android.com/reference/kotlin/androidx/compose/foundation/text/KeyboardOptions), [PlatformImeOptions](https://developer.android.com/reference/kotlin/androidx/compose/ui/text/input/PlatformImeOptions)
- [ClipDescription](https://developer.android.com/reference/android/content/ClipDescription#EXTRA_IS_SENSITIVE), [Compose Clipboard](https://developer.android.com/reference/kotlin/androidx/compose/ui/platform/Clipboard)
- [Notification](https://developer.android.com/reference/android/app/Notification#VISIBILITY_SECRET), [Notification runtime permission](https://developer.android.com/develop/ui/views/notifications/notification-permission)
- [Network security config](https://developer.android.com/privacy-and-security/security-config), [Keystore](https://developer.android.com/privacy-and-security/keystore)
- [Firebase privacy and security](https://firebase.google.com/support/privacy), [Firebase Play data disclosure](https://firebase.google.com/docs/android/play-data-disclosure)
- Build plan, tab "Logic and privacy" (not in this repository)
- Quotes and gaps: `research_notes/Cgat Android foundation 2026/privacy_security_play.md`, `intent_ui_security_gaps.md`, `firebase_gaps.md`
