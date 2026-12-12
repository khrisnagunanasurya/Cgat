# 06 · Security: Cgat's attack surface
> Status: draft for review · Researched 2026-11-29 · Applies to: `:androidApp` (router, entry activities, the verdict activity), `:shared` (verdict UI), `:engine`

Cgat sits between every other app and the browser, so its entry points take hostile input all day. This doc fixes how the exported activities read intents, how a safe link is handed on, how the warning screens resist overlays, and which manifest and build settings stay locked. One finding is still an open decision: Google's only stated fix for task hijacking is minSdk 30, and the plan fixed minSdk 29 on 2026-11-29. What the app stores and sends is in [05](05-privacy.md).

## Rules

### SEC-1 · Export only the entry points `[Google]` `[Our call]`

Exported: the router (web links), the three entry activities (the share target for `ACTION_SEND` text, the text-selection action for `ACTION_PROCESS_TEXT`, the APK opener) and the launcher activity. Every other activity, service, receiver and provider is `android:exported="false"`, including `VerdictActivity` and anything a library adds that we can override. Help and contacts opened from a warning are hosted by `VerdictActivity`'s own navigation, so they need no further activity (our call). QA-5 in doc 10 compares the exported components against a checked-in list. **Why:** an exported activity that needs no outside caller is the raw material of the "activity sandwich" tapjacking variant. **Source:** [Tapjacking](https://developer.android.com/privacy-and-security/risks/tapjacking), Google's `android-intent-security` skill (2026-11-10)

### SEC-2 · Read one string from an incoming intent and nothing else `[Plan]` `[Google]` `[Our call]` `[Verify]`

The router reads `intent.dataString` once and passes it to the engine. It never reads extras, flags, clip data or a selector, never calls `Intent.parseUri`, and never decides anything from `Uri.host` or a string prefix. The share and text-selection entry points read only `EXTRA_TEXT` or `EXTRA_PROCESS_TEXT` as text, inside a `try` that turns a bad parcel into an error code. This rule owns the size caps, both our starting values: 8 KB per link, checked at the router, in the Kotlin wrapper and in Rust (RUST-4 in doc 08 cites this number), and 100 KB for shared text, which Kotlin splits into links before the engine sees any of it. Input over a cap ends as "can't check". `onNewIntent` calls `setIntent` and runs the same path as a defence only: a standard-launch-mode activity that finishes in `onCreate` should never receive it. The one other read is `getReferrer()` (SEC-7), which can return a caller-supplied `EXTRA_REFERRER`. **Why:** Google warns that host checks with `startsWith` or `contains`, used incorrectly, may "force the application to improperly trust a potentially malicious host", and a parsing difference between checker and browser is how checkers get bypassed. The reference says only that `getDataString()` is "the same as `getData()`, but returns the URI as an encoded String", so byte-for-byte fidelity to what the sender wrote is for the intent-abuse tests to prove. **Source:** [Unsafe URI loading](https://developer.android.com/privacy-and-security/risks/unsafe-uri-loading), [Intent.getDataString](https://developer.android.com/reference/android/content/Intent#getDataString())

### SEC-3 · Build the outgoing intent from scratch `[Plan]` `[Google]` `[Our call]`

Never call `startActivity(receivedIntent)`. The hand-off is a new `ACTION_VIEW` intent holding the engine's normalised `http` or `https` address, `CATEGORY_BROWSABLE` and a target package. No extras, no clip data, no selector, and no `FLAG_GRANT_*` flag. "Open anyway" follows the same rule. When the engine produced a normalised address before it failed, the button forwards that address. When it produced none (an unreadable link, input over the cap, a failure before parsing), the warning offers "Copy link" and no "Open anyway". That second case changes the plan, which gave every such warning "Open anyway"; the owner approved it on 2026-12-03. **Why:** otherwise another app can use Cgat to pass data or URI permissions to the browser, and forwarding the raw string would reopen the parser-difference gap that SEC-2 closes. **Source:** Google's `android-intent-security` skill; build plan, "Choosing which browser opens safe links"

### SEC-4 · Forward in two steps, and never to ourselves `[Plan]` `[Google]` `[Verify]`

Step 1, only when "open in app" is on and only on API 30 and up: start the intent with `FLAG_ACTIVITY_REQUIRE_NON_BROWSER` and `FLAG_ACTIVITY_REQUIRE_DEFAULT`, so a link that belongs to an installed app opens there. Step 2, on `ActivityNotFoundException`: start it again with `setPackage(chosenBrowser)` and neither flag. The stored browser is nullable. Null means "Ask every time": the system chooser with our own component excluded, so nobody can pick Cgat and loop. The same chooser appears when the stored browser was uninstalled. **Why:** Google documents step 1 as the way to "let a non-browser app open a URL if possible", but its fallback is a Custom Tab; browser-to-browser forwarding with `setPackage` is standard API with no Google recipe. On API 29 the two flags do not exist, so an unflagged implicit intent would resolve back to Cgat and loop. **Source:** [Package visibility use cases](https://developer.android.com/training/package-visibility/use-cases), [Intent flags](https://developer.android.com/reference/android/content/Intent#FLAG_ACTIVITY_REQUIRE_NON_BROWSER)

### SEC-5 · Declare one `<queries>` intent for browsers `[Google]`

List browsers with `queryIntentActivities` against a `VIEW` + `BROWSABLE` + `https` query, then drop our own package. Never request `QUERY_ALL_PACKAGES`. **Why:** launching needs no package visibility at all; only listing does, and "the list doesn't include browser apps if the user has configured the URL to open in a non-browser app by default", so Settings must cope with a short list. **Source:** [Package visibility use cases](https://developer.android.com/training/package-visibility/use-cases)

### SEC-6 · Request the browser role through `RoleManager`, and poll for its loss `[Google]` `[Plan]` `[Our call]` `[Verify]`

Use the platform `RoleManager`, which minSdk 29 has, so no compat library is needed. Check `isRoleAvailable`, launch `createRequestRoleIntent(ROLE_BROWSER)` for a result, and treat anything but `RESULT_OK` as refused. On refusal, open the system's default-apps settings screen with the plan's one-line explanation; the intent action for that screen is not in the research and is a prototype check. Check `isRoleHeld` every time the app opens, and in a unique periodic work of its own with no constraints, so the watchdog still runs offline and on low battery (PERF-22 in doc 03 lists both periodic works). The watchdog notice opens an activity through an immutable `PendingIntent`, never through a service or receiver. **Why:** the research found no public listener for role changes, and the browser exemption from Android 12's notification-trampoline rule is documented as temporary. The separate work is our call: the list update's network and battery constraints would otherwise stop the watchdog too. **Source:** [RoleManager](https://developer.android.com/reference/android/app/role/RoleManager); build plan, "Choosing which browser opens safe links"

### SEC-7 · Treat the referrer as a hint `[Google]`

`getReferrer()` may fill the "Link ini dari WhatsApp" line and add a weak signal. It never raises or lowers a verdict alone and never gates a feature. **Why:** "this is *not* a security feature -- you can not trust the referrer information, applications can spoof it." **Source:** [Activity.getReferrer](https://developer.android.com/reference/android/app/Activity#getReferrer())

### SEC-8 · Give every exported activity an empty task affinity `[Google]` `[Our call]`

Set `taskAffinity=""` on each exported activity and leave `allowTaskReparenting` at its default of false. This is our partial mitigation, built from the attribute definitions. Google's StrandHogg page recommends only `minSdkVersion` 30 and says version 2 of the attack "can only be prevented by this SDK version patch", so Android 10 phones stay exposed. **Why:** the attack works "by manipulating the `allowTaskReparenting` and `taskAffinity` settings". **Source:** [StrandHogg](https://developer.android.com/privacy-and-security/risks/strandhogg), [activity element](https://developer.android.com/guide/topics/manifest/activity-element)

### SEC-9 · Make the router finish on every path, and show one verdict screen for the newest link `[Google]` `[Our call]` `[Verify]`

This rule owns the router's lifecycle and the only router skeleton (Setup). PERF-6 in doc 03 owns what the router computes, and docs 03 and 08 link here for the skeleton. The router is a plain `Activity` with `noHistory`, `excludeFromRecents`, standard launch mode and no orientation lock. It does its work in `onCreate` and calls `finish()` in a `finally` block. It starts the browser or `VerdictActivity` itself, before finishing. Nothing is forwarded from a service, a receiver or a notification action. `VerdictActivity` is started with `FLAG_ACTIVITY_NEW_TASK or FLAG_ACTIVITY_CLEAR_TASK`, by the router and by the entry activities, so there is one verdict screen at a time and it always shows the newest link. With `NEW_TASK` alone, a verdict task left open with Home would come back to the front in its old state and the new link would be dropped. That is a reviewer's reading of the flag, not a research finding, so the device test below decides.

**Why:** `Theme.NoDisplay` is for activities that "finish themselves before being resumed", and Android allows an activity start when the app "has an activity that started very recently" or "called `finish()` on an activity very recently". The same page says Android 14 and up also need an "explicit opt-in" on top of those conditions, and the research did not establish what that asks of a direct `startActivity` from the router. No Google page covers a no-window activity forwarding a `VIEW` intent, so both points and the theme choice (doc 03) need a device test on Android 14 to 17. **Source:** [R.style](https://developer.android.com/reference/android/R.style#Theme_NoDisplay), [Background activity starts](https://developer.android.com/guide/components/activities/background-starts)

### SEC-10 · Protect verdict screens against overlays in three layers `[Google]` `[Plan]` `[Verify]`

1. `window.setHideOverlayWindows(true)` on API 31 and up, with the normal-level `HIDE_OVERLAY_WINDOWS` permission. 2. `filterTouchesWhenObscured = true` on the decor view, which covers full occlusion and is what Android 10 and 11 rely on. 3. `dispatchTouchEvent` on the activity drops any event flagged `FLAG_WINDOW_IS_OBSCURED` or `FLAG_WINDOW_IS_PARTIALLY_OBSCURED` and shows a line asking the person to close what covers the screen. Layer 3 is our untested suggestion; Google publishes no Compose recipe. **Why:** for partial occlusion "there are no default protections", and Google notes the fix "can interfere with benign apps" such as screen filters. The reference says `setHideOverlayWindows` stops "non-system overlay windows" and lists no exceptions, so do not claim it blocks accessibility overlays. **Source:** [Tapjacking](https://developer.android.com/privacy-and-security/risks/tapjacking), [Window.setHideOverlayWindows](https://developer.android.com/reference/android/view/Window#setHideOverlayWindows(boolean)), [MotionEvent](https://developer.android.com/reference/android/view/MotionEvent#FLAG_WINDOW_IS_OBSCURED)

### SEC-11 · Keep "Open anyway" dead for 2 seconds `[Plan]` `[Our call]`

The button enables 2 seconds after the screen is shown. Our addition: the timer restarts when the window regains focus. It does not exist on a block screen. **Why:** an overlay or a scripted tap needs the button live at a moment the person isn't reading. **Source:** build plan, "Design decisions"

### SEC-12 · Mark verdict screens accessibility-data sensitive `[Google]` `[Our call]` `[Verify]`

On API 34 and up, set `accessibilityDataSensitive` on the verdict content so only services that declare `isAccessibilityTool="true"` can read it or act on it. **Why:** from API 36 this "also blocks simulated touch gestures injected with `AccessibilityService.dispatchGesture`" by other services, which is the banking-trojan route to "Open anyway". TalkBack must still read every row; test before trusting it. The same page says the attribute is "implicitly" enabled by `android:filterTouchesWhenObscured="true"` in layout XML. Whether the setter in SEC-10 does the same is untested, and if it does, decision 3 below is already made. **Source:** [Tapjacking](https://developer.android.com/privacy-and-security/risks/tapjacking)

### SEC-13 · Opt in to strict intent matching, and run the intent detectors in debug `[Google]`

Set `android:intentMatchingFlags="enforceIntentFilter"` on `<application>`. Debug builds run StrictMode's unsafe-intent-launch and implicit-URI-grant detectors; LEAK-9 in doc 04 owns the detector list. Never call `Intent.removeLaunchSecurityProtection()`. **Why:** Google plans "to eventually make strict intent resolution the default behavior", and Android 16 already blocks general intent redirection by default. **Source:** [Android 16 targeting](https://developer.android.com/about/versions/16/behavior-changes-16), [Android 16 all apps](https://developer.android.com/about/versions/16/behavior-changes-all), [Android 17 all apps](https://developer.android.com/about/versions/17/behavior-changes-all)

### SEC-14 · Make every `PendingIntent` immutable and explicit `[Google]`

Use `FLAG_IMMUTABLE` and an explicit component, for the watchdog notice and any later one. No sticky broadcasts. **Why:** a mutable `PendingIntent` without a fixed target lets another app rewrite what our notification launches. **Source:** Google's `android-intent-security` skill

### SEC-15 · Read an APK, never run or pass it on `[Plan]` `[Our call]` `[Verify]`

This rule owns the APK copy; PRIV-18 in doc 05 points here. The APK opener copies the content URI's bytes into `cacheDir` under a random name, up to a size cap, reads the app's name and requested permissions, and deletes the copy in a `finally` block. The reader is the platform's: `PackageManager.getPackageArchiveInfo` with `GET_PERMISSIONS` on the copy, wrapped in a catch-all that ends in "Cgat can't read this file". It never installs, never loads code from the file, never forwards the URI or its grant, and never requests `REQUEST_INSTALL_PACKAGES`. **Why:** Play limits that permission to apps whose core function is installing packages. From Android 18 the system stops granting URI permissions implicitly for `ACTION_SEND`, so a share from an app that grants nothing will fail to open, and the screen must say so. The platform reader is our call, from a reviewer's memory of the API and not from the research. It parses a hostile file inside Cgat's process, so the abuse tests decide: the reader moves into the Rust engine only if they crash the platform one. **Source:** [REQUEST_INSTALL_PACKAGES policy](https://support.google.com/googleplay/android-developer/answer/12085295), [Android 17 all apps](https://developer.android.com/about/versions/17/behavior-changes-all)

### SEC-16 · Use the Keystore directly: one AES-256-GCM wrapping key `[Google]` `[Plan]` `[Our call]`

Generate one key in `AndroidKeyStore` (encrypt and decrypt, GCM, no padding) and use it to wrap the 32-byte HMAC secret. No StrongBox, no user authentication, no `androidx.security:security-crypto`. All Keystore calls run off the main thread: the router never touches the Keystore or the trusted list (PERF-6 in doc 03), and the unwrap runs in `VerdictActivity`. If the key is gone or the blob fails to unwrap, wipe the trusted list and start again. **Why:** Google deprecated every `security-crypto` API in 1.1.0 "in favour of existing platform APIs and direct use of Android Keystore", says StrongBox "is slower, more resource-constrained", and says apps "should avoid using `AndroidKeyStore` on their main thread". **Source:** [Cryptography](https://developer.android.com/privacy-and-security/cryptography), [Keystore](https://developer.android.com/privacy-and-security/keystore), [Security releases](https://developer.android.com/jetpack/androidx/releases/security)

### SEC-17 · Ship an explicit Network Security Config, with no pinning `[Google]` `[Plan]`

One `base-config`: cleartext off, system certificates only. Omit `usesCleartextTraffic`, which Google plans to deprecate. A `debug-overrides` block may trust user certificates for the proxy tests; it applies only to debuggable builds. No `<pin-set>`. **Why:** the list is already signed, and Google's own page warns that without a backup key a pinned app "must push out an update" when a host rotates keys. Certificate Transparency is on by default at targetSdk 37. **Source:** [Network security config](https://developer.android.com/privacy-and-security/security-config), [Android 17 all apps](https://developer.android.com/about/versions/17/behavior-changes-all)

### SEC-18 · Treat every lookup reply as hostile `[Plan]`

Lookups go only to hosts on the signed lists, over HTTPS, at public addresses, re-checked on each hop: PRIV-10 in doc 05 owns the client and its host allowlist, and PRIV-13 the address check. This rule keeps the reply caps. Cap reply size (64 KB for RDAP, one DNS message for DoH), never read a body after a `GET` fallback, and hand bytes to the fuzzed Rust engine. Never connect to an address a reply contains. **Why:** a short-link service or a registry can be made to answer with anything, and the reply is the only outside input the engine parses. **Source:** build plan, "Rules for the reveal request", "How the registry lookup works"

### SEC-19 · Lock the manifest and release build `[Google]` `[Plan]` `[Our call]`

QA-5 in doc 10 owns the one manifest gate that checks these settings, and when it runs.

| Setting | Value | Basis |
|---|---|---|
| `android:allowBackup` | `false` | PRIV-5 |
| `android:debuggable` | never written by hand; release is not debuggable | "app stores do not accept apps that are marked debuggable" |
| `android:usesCleartextTraffic` | omitted | SEC-17 |
| `android:screenOrientation`, `resizeableActivity` | omitted | ignored on large screens at targetSdk 36, no opt-out at 37 (UI-5 in doc 09) |
| `android:enableOnBackInvokedCallback` | default (predictive back on) | Android 16 targeting changes |
| `android:allowNativeHeapPointerTagging` | default `true` | "Disabling this feature doesn't address the underlying code health issue" |
| `android:memtagMode` | unset for now | Off by default; the Rust engine makes `async` worth a test on an MTE phone (doc 08) |
| `android:hasFragileUserData` | `false` | No prompt to keep data on uninstall |
| R8, shrinking | on for release | PERF-11 in doc 03 owns it |
| Secrets in the APK | none of ours; public keys only. Firebase's API key and app ID ship in the APK, and Firebase does not treat them as secrets | Plan. The Firebase line comes from the cross-doc review, not from the notes |

### SEC-20 · Every tap ends in a forward or in `VerdictActivity` `[Plan]` `[Our call]` `[Verify]`

A tap ends in exactly one of two things: the link is forwarded, or `VerdictActivity` opens. The router wraps the check in a `catch` of `Throwable` and, on any failure, starts `VerdictActivity` with a fixed "can't check" code. That covers what RUST-5 in doc 08 cannot: a missing or unloadable `.so`, a corrupt settings file, a `SecurityException` from `startActivity`. A failed settings read falls back to defaults (the system chooser) and does not abort the tap. One intent has nothing to check: a `VIEW` intent with no link opens the home screen. **Why:** the plan says a link "is never dropped and never opened silently". Cgat holds the browser role, so a router that crashes leaves the phone unable to open links. Catching `Throwable` is our call, from a reviewer's judgement of the failure cases, and the device tests have not been run. **Source:** build plan, "How checking works"

## Setup

`androidApp/src/main/AndroidManifest.xml` (backup attributes are in 05):

```xml
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.HIDE_OVERLAY_WINDOWS" />
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />

    <queries>
        <intent>
            <action android:name="android.intent.action.VIEW" />
            <category android:name="android.intent.category.BROWSABLE" />
            <data android:scheme="https" />
        </intent>
    </queries>

    <!-- intentMatchingFlags is an Android 16 attribute. It builds with minSdk 29, and lint reports only UnusedAttribute for it (2026-12-02). On API 37 an explicit start with no matching action is refused as
         "Activity class does not exist" (2026-12-03), so tests and benchmarks start an activity with an action its filter has.
         verify: an API 29 phone -->
    <application
        android:networkSecurityConfig="@xml/network_security_config"
        android:intentMatchingFlags="enforceIntentFilter">

        <!-- verify: NoDisplay versus Translucent.NoTitleBar is measured in doc 03; attribute values are our synthesis -->
        <activity
            android:name=".router.RouterActivity"
            android:exported="true"
            android:theme="@android:style/Theme.NoDisplay"
            android:noHistory="true"
            android:excludeFromRecents="true"
            android:taskAffinity="">
            <intent-filter>
                <action android:name="android.intent.action.VIEW" />
                <category android:name="android.intent.category.DEFAULT" />
                <category android:name="android.intent.category.BROWSABLE" />
                <data android:scheme="http" />
                <data android:scheme="https" />
            </intent-filter>
        </activity>

        <!-- the one verdict activity: checking, warning, block, "new or flagged", and help or contacts opened from them -->
        <activity
            android:name=".verdict.VerdictActivity"
            android:exported="false"
            android:excludeFromRecents="true"
            android:taskAffinity="" />

        <!-- The three entry activities share these attributes: exported, empty affinity, out of Recents.
             Each reads its one input (SEC-2) and hands the result to VerdictActivity, started as in SEC-9.
             The APK opener hands over the app name and permission list it read (SEC-15), never the file or its URI;
             VerdictActivity shows "this file is an app" (our call).
             verify: class names, MIME filters and themes are ours. PROCESS_TEXT starts on the caller's task. -->
        <activity android:name=".entry.ShareActivity" android:exported="true"
            android:excludeFromRecents="true" android:taskAffinity="">
            <intent-filter>
                <action android:name="android.intent.action.SEND" />
                <category android:name="android.intent.category.DEFAULT" />
                <data android:mimeType="text/plain" />
            </intent-filter>
        </activity>
        <!-- .entry.SelectedTextActivity: same attributes; action PROCESS_TEXT, text/plain -->
        <!-- .entry.ApkActivity: same attributes; actions VIEW ("open with") and SEND, application/vnd.android.package-archive -->
    </application>
</manifest>
```

`androidApp/src/main/res/xml/network_security_config.xml`:

```xml
<network-security-config>
    <base-config cleartextTrafficPermitted="false">
        <trust-anchors><certificates src="system" /></trust-anchors>
    </base-config>
</network-security-config>
```

Router and hand-off (`id.sndirian.cgat.router`). This is the only router skeleton in these docs; doc 03 adds the trace section around the body (PERF-7). It was built on 2026-12-03 as `RouterActivity.kt` and `RouteDecision.kt`, without the parts that have nothing to work on yet: `forward` (the engine returns no safe verdict and no address), the settings read and `AfterHandOff`. The decision is the pure function `routeFor`, tested on the JVM. `CANT_CHECK` is -100; the engine's own codes are -1 to -8, and its one verdict so far is `BrokenXn` (1, TEST-3). `VerdictActivity` exists with the "can't check" screen and a block screen for `BrokenXn`, and no overlay layers yet: SEC-10 and SEC-12 wait for decisions 2 and 3.

```kotlin
// verify: an outline, not compiled. The engine and settings calls are placeholders.
class RouterActivity : Activity() {                       // plain Activity: no Compose, no AppCompat
    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        try { route(intent) } finally { finish() }        // SEC-9
    }
    // defence only: a standard-mode activity that finishes in onCreate should never get this (SEC-2)
    override fun onNewIntent(intent: Intent) { setIntent(intent); try { route(intent) } finally { finish() } }

    private fun route(incoming: Intent) {
        var raw: String? = null
        try {
            if (incoming.action == Intent.ACTION_VIEW) raw = incoming.dataString   // the only field read (SEC-2)
            when {
                incoming.action != Intent.ACTION_VIEW -> showVerdict(CANT_CHECK, null)
                raw == null -> openHome()                 // a VIEW intent with no link (SEC-20)
                else -> {
                    val settings = settingsOrDefaults()   // a failed read means defaults (SEC-20)
                    val result = Engine.check(raw)        // engine and settings only (PERF-6 in doc 03); caps in SEC-2
                    if (result.forwardNow) forward(result.url, settings.browser, settings.preferApps)
                    else showVerdict(result.code, raw)    // not safe, or outside the well-known filter
                }
            }
        } catch (t: Throwable) {                          // SEC-20: missing .so, corrupt file, SecurityException
            showVerdict(CANT_CHECK, raw)
        }
        AfterHandOff.run(applicationContext)              // ARCH-1 in doc 02: only after startActivity has returned
    }

    private fun showVerdict(code: Int, link: String?) = startActivity(
        Intent(this, VerdictActivity::class.java)         // explicit, non-exported target
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK)   // SEC-9: newest link wins
            .putExtra(EXTRA_CODE, code)
            .putExtra(EXTRA_LINK, link))                  // the one link extra, never setData (PRIV-1 in doc 05)
}

// url is the engine's normalised address, never the incoming string. browser == null means "Ask every time" (SEC-4).
fun Context.forward(url: String, browser: String?, preferApps: Boolean) {
    fun view() = Intent(Intent.ACTION_VIEW, Uri.parse(url))
        .addCategory(Intent.CATEGORY_BROWSABLE).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    if (preferApps && Build.VERSION.SDK_INT >= 30) try {
        startActivity(view().addFlags(
            Intent.FLAG_ACTIVITY_REQUIRE_NON_BROWSER or Intent.FLAG_ACTIVITY_REQUIRE_DEFAULT))
        return
    } catch (_: ActivityNotFoundException) { /* only browsers handle it */ }
    if (browser != null) try { startActivity(view().setPackage(browser)); return }   // verify: no Google recipe
        catch (_: ActivityNotFoundException) { /* the browser was uninstalled */ }
    chooseBrowserExcludingSelf(url)                       // verify: createChooser with EXTRA_EXCLUDE_COMPONENTS
}
```

Verdict activity (`id.sndirian.cgat.verdict`):

```kotlin
override fun onCreate(state: Bundle?) {
    super.onCreate(state)
    if (Build.VERSION.SDK_INT >= 31) window.setHideOverlayWindows(true)
    window.decorView.filterTouchesWhenObscured = true
    // verify: setter name and TalkBack behaviour on API 34+
    if (Build.VERSION.SDK_INT >= 34)
        window.decorView.setAccessibilityDataSensitive(View.ACCESSIBILITY_DATA_SENSITIVE_YES)
}

// verify: our suggestion, not a Google recipe. Test with a screen filter, a chat bubble and the notification shade.
override fun dispatchTouchEvent(ev: MotionEvent): Boolean {
    val covered = MotionEvent.FLAG_WINDOW_IS_OBSCURED or MotionEvent.FLAG_WINDOW_IS_PARTIALLY_OBSCURED
    if (ev.flags and covered != 0) { showCoveredHint(); return true }
    return super.dispatchTouchEvent(ev)
}
```

Wrapping key (run off the main thread; assembled from the Keystore guide's recommendations):

```kotlin
val spec = KeyGenParameterSpec.Builder("trusted_list_wrap", PURPOSE_ENCRYPT or PURPOSE_DECRYPT)
    .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
    .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
    .setKeySize(256)                                      // verify: our assembly from the guide, not a Google sample
    .build()                                              // no StrongBox, no user authentication
KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore").run { init(spec); generateKey() }
```

## How we check it

| Rule | Check | When |
|---|---|---|
| SEC-1, SEC-19 | QA-5's manifest gate (doc 10), which also compares exported components against a checked-in list | Set by doc 10 |
| SEC-2, SEC-3 | Intent-abuse test: hostile intents with extras, permission flags, odd schemes and malformed links produce nothing but a clean `http` or `https` hand-off or a verdict. An unreadable link shows "Copy link" and no "Open anyway". A link over 8 KB and a shared text over 100 KB end as "can't check" | Every release |
| SEC-2 | Browser-parity corpus in the engine; fuzzing | Every engine change; nightly |
| SEC-4, SEC-5, SEC-6 | End-to-end taps from WhatsApp, SMS, Gmail and Telegram on real phones, including Android 10; uninstall the chosen browser and tap again; with "Ask every time", the chooser never lists Cgat; refuse the role and see the default-apps screen; move the role away while offline and see the watchdog notice | Every release |
| SEC-7 | Unit test: a spoofed referrer alone never changes a verdict | Every build |
| SEC-8 | None beyond the manifest check. No test reproduces StrandHogg | n/a |
| SEC-9 | StrictMode in debug; a tap on Android 14, 15, 16 and 17 always reaches the browser. On API 29 and a current phone: open a warning, press Home, send a second suspicious link, assert the second address shows | Debug runs; every release |
| SEC-10, SEC-11 | Overlay test: with a test overlay drawn on top, warning and block screens ignore touches, and "Open anyway" stays disabled for 2 seconds | Every release |
| SEC-12 | Manual TalkBack pass on API 34 and up | Every release |
| SEC-13, SEC-14 | StrictMode detectors in debug (LEAK-9); Android Lint | Debug runs; every build |
| SEC-15 | None yet. Proposed abuse tests: an oversized APK, a malformed manifest and a share with no read grant each end in the result screen or "Cgat can't read this file", never a crash, and `cacheDir` is empty after | n/a |
| SEC-16 | Rooted-phone test: the trusted-list file and a backup contain no site name and no usable key | Every release |
| SEC-17, SEC-18 | Lookup-safety test through a proxy with slow, oversized and malformed replies | Every release |
| SEC-20 | Device tests: with the `.so` missing from the APK, and with a corrupt settings file, a tap ends in the "can't check" warning or in a forward through the chooser, never in a crash. A `VIEW` intent with no data opens the home screen | Every release |

## Open questions

Decided by the owner on 2026-12-03: a link the engine could not read gets "Copy link" and no "Open anyway" (SEC-3), and there is one verdict screen at a time, so a second suspicious link replaces an open warning (SEC-9). Also decided that day: a Kotlin-side failure ends as the "can't check" warning, and a `VIEW` intent with no link opens the home screen (SEC-20).

Changes to the plan

- SEC-2: a link over 8 KB or shared text over 100 KB ends as "can't check". The plan has no size cap.
- SEC-11: the 2-second timer on "Open anyway" restarts when the window regains focus. The plan has one 2-second pause.
- SEC-16: the trusted list is wiped when the wrapping key is gone or fails to unwrap. The plan does not say what happens then.
- SEC-6: the role check runs as its own periodic work with no constraints, apart from the list update.
- SEC-12: verdict screens are marked accessibility-data sensitive on API 34 and up. The plan does not mention it.
- SEC-15: the platform's package parser reads a shared APK inside Cgat's process. The plan names no reader.
- SEC-4: "open in app" needs API 30 flags, so on Android 10 the plan's first step cannot run as written (decision 4).
- SEC-8: decision 1 reopens minSdk 29, which the plan lists as decided on 2026-11-29.

Open decisions

1. minSdk 29 or 30 (SEC-8). Raising it to 30 is the only fix Google names for task hijacking; it drops Android 10, which the plan kept because the browser role starts there. Staying at 29 means accepting that exposure on Android 10 phones. This reopens a plan decision dated 2026-11-29, and the other docs point here for it.
2. Touches on a partly covered warning (SEC-10). Dropping them is what the plan asks for, and it will also block people who run a screen-filter or bubble app until they close it. Confirm the hint line, or relax the rule to the "Open anyway" button only.
3. `accessibilityDataSensitive` on verdict screens (SEC-12). It blocks injected taps from non-tool accessibility services on Android 16 and up, and hides the screen from assistive apps that don't declare themselves accessibility tools.
4. "Open in app" on Android 10 (SEC-4). The plan's first step needs API 30 flags. Skip it on Android 10 (links then always go to the browser), or write a manual resolver for that one version. The other docs point here for it.
5. Decided on 2026-12-03: "Open anyway" with no checked address (SEC-3) is "Copy link" only.
6. Size caps (SEC-2): 8 KB per link and 100 KB for shared text are starting values. Doc 08 points here for the number.
7. Asked elsewhere, so answer there: `Theme.NoDisplay` against `Theme.Translucent.NoTitleBar` in doc 03, the trusted-list cap in doc 02, screenshots against `FLAG_SECURE` in doc 05.

Verify in the first prototype build

1. A `Theme.NoDisplay` router that forwards and finishes in `onCreate` is never blocked as a background launch on Android 14 to 17.
2. `dataString` returns exactly the bytes the sender supplied, for each trick URL in the parity corpus.
3. `FLAG_ACTIVITY_REQUIRE_NON_BROWSER` throws when only browsers match while Cgat holds the role, and opens an installed app for a link that app claims.
4. `createRequestRoleIntent(ROLE_BROWSER)` still shows a dialog on Android 17, and which intent action opens the default-apps screen after a refusal (SEC-6).
5. Which windows trip `FLAG_WINDOW_IS_PARTIALLY_OBSCURED` (shade, keyboard, bubbles, screen filters), and whether `setHideOverlayWindows` hides accessibility overlays.
6. `intentMatchingFlags="enforceIntentFilter"` does not stop real senders' `VIEW` intents from arriving.
7. An APK shared from WhatsApp opens on Android 17, and what happens when the sender grants no read permission.
8. Whether to add `setUnlockedDeviceRequired(true)` to the wrapping key. The research found no documentation for it.
9. SEC-9: `NEW_TASK or CLEAR_TASK` replaces an open verdict task on API 29 and on a current phone, and `NEW_TASK` alone brings the old warning back (the reviewer's reading).
10. SEC-20: the two failure tests (missing `.so`, corrupt settings file) end in a warning or a forward, and starting `VerdictActivity` from the `catch` still works after a `SecurityException`.
11. SEC-15: `getPackageArchiveInfo` with `GET_PERMISSIONS` returns the name and permissions from a `cacheDir` copy and survives the abuse files; the size cap for the copy; whether the opener holds the URI grant long enough to finish copying.
12. The entry activities: their filters and themes, that the share sheet and the "open with" dialog list them, and that none leaves a Recents entry (PRIV-6 in doc 05). Names used above that the research notes do not contain, to check against the reference pages: `ACTION_PROCESS_TEXT`, `EXTRA_PROCESS_TEXT`, `FLAG_ACTIVITY_CLEAR_TASK`, `EXTRA_EXCLUDE_COMPONENTS`, `getPackageArchiveInfo` and the `<debug-overrides>` element.

Checked on 2026-12-03 on a low-end arm64 phone (API 37) with the debug build, by `RouterActivityTest` and by hand:

- A `VIEW` intent to the router ends on `VerdictActivity` with the engine's code and the link in the one extra. The start is allowed when the sender is adb or the test; a real sending app has not been tried (item 1).
- Item 9: with a warning open, Home, then a second link, one task and one `VerdictActivity` remain, holding the second link. `NEW_TASK` alone and API 29 are not tried.
- SEC-20: a `VIEW` intent with no link opens the home screen. The router starts it with `MAIN` and `LAUNCHER`, the action and category its filter has (SEC-13).
- The system log prints `(has extras)` for the hand-off and no address. It does print the host of the sender's own intent (`dat=https://example.com/...`), which Cgat cannot change.

## Sources

- [Tapjacking](https://developer.android.com/privacy-and-security/risks/tapjacking), [StrandHogg](https://developer.android.com/privacy-and-security/risks/strandhogg), [Unsafe URI loading](https://developer.android.com/privacy-and-security/risks/unsafe-uri-loading)
- [Intent reference](https://developer.android.com/reference/android/content/Intent), [Package visibility use cases](https://developer.android.com/training/package-visibility/use-cases)
- [Activity.getReferrer](https://developer.android.com/reference/android/app/Activity#getReferrer()), [activity element](https://developer.android.com/guide/topics/manifest/activity-element), [application element](https://developer.android.com/guide/topics/manifest/application-element), [R.style](https://developer.android.com/reference/android/R.style#Theme_NoDisplay)
- [Background activity starts](https://developer.android.com/guide/components/activities/background-starts), [Android 12 notification trampolines](https://developer.android.com/about/versions/12/behavior-changes-12#notification-trampoline)
- [RoleManager](https://developer.android.com/reference/android/app/role/RoleManager)
- [Window.setHideOverlayWindows](https://developer.android.com/reference/android/view/Window#setHideOverlayWindows(boolean)), [HIDE_OVERLAY_WINDOWS](https://developer.android.com/reference/android/Manifest.permission#HIDE_OVERLAY_WINDOWS), [AOSP manifest](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/core/res/AndroidManifest.xml), [MotionEvent](https://developer.android.com/reference/android/view/MotionEvent#FLAG_WINDOW_IS_OBSCURED), [PointerEvent.motionEvent](https://developer.android.com/reference/kotlin/androidx/compose/ui/input/pointer/PointerEvent#motionEvent())
- [Cryptography](https://developer.android.com/privacy-and-security/cryptography), [Keystore](https://developer.android.com/privacy-and-security/keystore), [Security releases](https://developer.android.com/jetpack/androidx/releases/security), [Network security config](https://developer.android.com/privacy-and-security/security-config)
- Android [15](https://developer.android.com/about/versions/15/behavior-changes-15), [16 targeting](https://developer.android.com/about/versions/16/behavior-changes-16), [16 all apps](https://developer.android.com/about/versions/16/behavior-changes-all), [17 targeting](https://developer.android.com/about/versions/17/behavior-changes-17), [17 all apps](https://developer.android.com/about/versions/17/behavior-changes-all) behaviour changes
- [Arm MTE](https://source.android.com/docs/security/test/memory-safety/arm-mte), [REQUEST_INSTALL_PACKAGES policy](https://support.google.com/googleplay/android-developer/answer/12085295)
- Google `android-intent-security` skill, local copy dated 2026-11-10
- Build plan (not in this repository)
- Quotes and gaps: `research_notes/Cgat Android foundation 2026/privacy_security_play.md`, `intent_ui_security_gaps.md`
