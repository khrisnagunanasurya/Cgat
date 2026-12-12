# Android intent handling, screen protection and Play policy gaps for a default-browser-role link checker (as of 2026-11-29)

Method: developer.android.com reference pages fetched as `.md.txt` (same content as the HTML page) and grepped locally, plus WebFetch for Play Console help and Play Integrity. Reference pages carry no "last updated" date in the text I read; all passages below were live on 2026-11-29. Items marked "possibly outdated" are older than 2025 or the page gives no recent date. Nothing about the app was sent to outside services. "Inferences" are mine, not source claims.

## FLAG_ACTIVITY_REQUIRE_NON_BROWSER / REQUIRE_DEFAULT, forwarding to a specific browser, `<queries>`

### Takeaway
Both flags (API 30) make `startActivity()` throw `ActivityNotFoundException` instead of launching; they are for "prefer a non-browser app, else fall back" and are the wrong tool for a browser that forwards to a browser. Google documents no browser-to-browser forwarding recipe. Package visibility is not needed to call `startActivity()`; `<queries>` is needed only to enumerate browsers via `queryIntentActivities()`.

### Cited Findings
- REQUIRE_NON_BROWSER (API 30): "If set in an intent passed to `Context#startActivity`, this flag will only launch the intent if it resolves to a result that is not a browser. If no such result exists, an `ActivityNotFoundException` will be thrown." — [Intent reference](https://developer.android.com/reference/android/content/Intent#FLAG_ACTIVITY_REQUIRE_NON_BROWSER)
- REQUIRE_DEFAULT (API 30): "this flag will only launch the intent if it resolves to a single result. If no such result exists or if the system chooser would otherwise be displayed, an `ActivityNotFoundException` will be thrown." — [Intent reference](https://developer.android.com/reference/android/content/Intent#FLAG_ACTIVITY_REQUIRE_DEFAULT)
- Google's guidance for native-app-first: "Even if your app can open URLs using Custom Tabs, it's recommended that you let a non-browser app open a URL if possible. To provide this capability in your app, attempt a call to `startActivity()` using an intent that sets the `FLAG_ACTIVITY_REQUIRE_NON_BROWSER` intent flag. If the system throws an `ActivityNotFoundException`, your app can then open the URL in a Custom Tab." — [Package visibility use cases](https://developer.android.com/training/package-visibility/use-cases)
- Throw conditions: the exception is thrown when "The call would have launched a browser app directly" or "The call would have shown the user a disambiguation dialog where the only options are browser apps." — same page
- Sample intent in that guide: `Intent(ACTION_VIEW, Uri.parse(url)).apply { addCategory(CATEGORY_BROWSABLE); flags = FLAG_ACTIVITY_NEW_TASK or FLAG_ACTIVITY_REQUIRE_NON_BROWSER }`; combined with REQUIRE_DEFAULT the system must "directly launch a non-browser app", and the fallback runs when "1. Only browser apps can handle the intent. 2. The user has set a browser app as the default app. 3. The user hasn't set any app as the default for handling this URL." — same page
- No `<queries>` for plain launches: "Because the `startActivity()` method doesn't require package visibility to start another application's activity, you don't need to add a `<queries>` element to your app's manifest ... This is true for both implicit and explicit intents that open a URL." — same page
- To list browsers: "include the following `<intent>` element as part of the `<queries>` element": `<intent><action android:name="android.intent.action.VIEW" /><category android:name="android.intent.category.BROWSABLE" /><data android:scheme="https" /></intent>`. Caveat: "The list doesn't include browser apps if the user has configured the URL to open in a non-browser app by default." — same page
- `CATEGORY_BROWSABLE`: "Activities that can be safely invoked from a browser must support this category." — [Intent reference](https://developer.android.com/reference/android/content/Intent)
- Custom Tabs browsers need `<action android:name="android.support.customtabs.action.CustomTabsService" />` in `<queries>` (not needed if the https BROWSABLE query is present). — [Package visibility use cases](https://developer.android.com/training/package-visibility/use-cases)

### Inferences
- Do not set either flag on the forwarded intent: the app itself is a browser (it holds the role), so REQUIRE_NON_BROWSER would throw whenever the target is a browser.
- Forward to a chosen browser with `Intent(ACTION_VIEW, uri).addCategory(CATEGORY_BROWSABLE).setPackage(chosenPkg)` (or `setComponent`). The Google docs I fetched show `addCategory(CATEGORY_BROWSABLE)` but no `setPackage` browser example; `setPackage` is standard `Intent` API, not shown here.
- To discover installed browsers use the https `<queries>` intent above, and add an `http` data variant if you also want to see http-only handlers. Because the app is itself a browser it would appear in the list; filter out its own package.
- An app that wants "native app if one handles it, else browser" can use the documented REQUIRE_NON_BROWSER pattern, but this checker should only run it if it wants to hand off to a verified-link app before any browser; that is a product decision.

### Gaps
- No Google source gives a browser-to-browser forwarding recipe or says what happens when the chosen browser is uninstalled between selection and launch (inferred: `ActivityNotFoundException`, per the first documented outcome list).

## `getDataString()` vs `getData()`, Uri parsing pitfalls, `getReferrer()` / `EXTRA_REFERRER`

### Takeaway
`getDataString()` is just `getData()` re-encoded as a nullable String. Google's only parsing warning is the "Unsafe URI Loading" page: parse the string into a `Uri`, check scheme and host, never use `startsWith`/`contains` on the host string. Google says outright that the referrer cannot be trusted.

### Cited Findings
- `getData()`: "Retrieve data this intent is operating on. This URI specifies the name of the data; often it uses the content: scheme ... Other schemes may be handled by specific activities, such as http: by the web browser." Returns "The URI of the data this intent is targeting or null." — [Intent.getData](https://developer.android.com/reference/android/content/Intent#getData())
- `getDataString()`: "The same as `getData()`, but returns the URI as an encoded String." Return "may be `null`". — [Intent.getDataString](https://developer.android.com/reference/android/content/Intent#getDataString())
- Unsafe URI Loading page (OWASP MASVS-CODE): "a URI consists of multiple parts, of which, at a minimum, the scheme and the host (of the authority part) must be verified (e.g. allowlisted) before the URI gets loaded to a WebView or is used internally by the application." Common mistakes: "Checking the host but not the scheme"; "Failing to parse the URI correctly, especially in cases where the URI is received as a string."; "Validating the scheme but not the host (insufficient host validation)." — [Unsafe URI loading](https://developer.android.com/privacy-and-security/risks/unsafe-uri-loading)
- Same page on string tests: "the app uses methods such as `startsWith`, `endsWith,` or `contains` of the `java.lang.String` class to validate the presence of a primary domain in the extracted string section. Used incorrectly, these methods may lead to faulty results and force the application to improperly trust a potentially malicious host." Fix: "When handling string URIs, it is important to parse the string as a URI and validate both the scheme and the host", with `Uri.parse(incomingUri)` then `uri.scheme == "https" && uri.host == trustedHostName`. — same page
- `Activity.getReferrer()` (API 22): "If the launching Intent contains an `EXTRA_REFERRER`, that will be returned as-is; otherwise, if known, an `android-app:` referrer URI containing the package name that started the Intent will be returned. This may return null". Then: "Note that this is *not* a security feature -- you can not trust the referrer information, applications can spoof it." — [Activity.getReferrer](https://developer.android.com/reference/android/app/Activity#getReferrer())
- `EXTRA_REFERRER` (API 17): "supplying information about who is launching that activity ... typically an http: or https: URI of the web site that the referral came from; it can also use the `android-app:` scheme to identify a native application"; `EXTRA_REFERRER_NAME` string is an alternative, but "the field here, if supplied, will always take precedence". — [Intent.EXTRA_REFERRER](https://developer.android.com/reference/android/content/Intent#EXTRA_REFERRER)

### Inferences
- Pages I found do not warn about `Uri.parse` leniency specifically (for example userinfo `https://good.com@evil.com`, backslashes, or an unparsed authority). The Google sample uses `Uri.parse(...).host`. Treat parsing differences between `android.net.Uri`, `java.net.URI` and the browser the link is forwarded to as an open risk and validate with the same parser the browser would use if possible. That is my reasoning, not a Google statement.
- Referrer: display it at most as an unverified hint ("opened from ..."), never in a trust decision.

### Gaps
- No Google page named "Unsafe use of Uri.parse"; the closest is Unsafe URI Loading, which is WebView-focused.
- No Google guidance found on `getDataString()` vs `getData()` beyond the one-line reference text.

## Task hijacking (StrandHogg), `taskAffinity`, `launchMode`, `noHistory`, `excludeFromRecents`, NoDisplay/Translucent themes, trampoline and BAL limits

### Takeaway
Google's StrandHogg page recommends only raising `minSdkVersion` to 30; it gives no per-activity manifest recipe. This app's minSdk is 29, so the page's mitigation is not met on API 29 devices. The manifest reference defines the attributes but does not recommend values for exported trampolines.

### Cited Findings
- Risk: "This vulnerability is exploited by manipulating the `allowTaskReparenting` and `taskAffinity` settings." "A malicious application can set the taskAffinity of one of its activities to match the packageName of a target application." — [StrandHogg](https://developer.android.com/privacy-and-security/risks/strandhogg)
- Mitigation: "Update to `android:minSdkVersion="30"`." "Android SDK versions 30 and newer (Android 11) contain the appropriate OS patches to avoid this vulnerability. While it is possible to partially mitigate version 1 of the StrandHogg attack through individual application configuration, version 2 of the attack can only be prevented by this SDK version patch." — same page. (A search snippet showed another locale of the page saying SDK 28; the English page I fetched says 30, so use 30.)
- `taskAffinity`: "By default, all activities in an application have the same affinity ... To specify that the activity doesn't have an affinity for any task, set it to an empty string." — [activity element](https://developer.android.com/guide/topics/manifest/activity-element)
- `allowTaskReparenting`: default `"false"`; "Normally, when an activity is started it's associated with the task of the activity that started it and it stays there for its entire lifetime." — same page
- `launchMode`: default `"standard"`; five modes (`standard`, `singleTop`, `singleTask`, `singleInstance`, `singleInstancePerTask`). The page gives no security recommendation. — same page
- `noHistory`: "Whether the activity is removed from the activity stack and finished, by calling its `finish()` method, when the user navigates away from it and it's no longer visible on screen ... The default value is `"false"`." "It doesn't remain in the activity stack for the task, so the user isn't able to return to it. In this case, `onActivityResult()` is never called". — same page
- `excludeFromRecents`: "Whether the task initiated by this activity is excluded from the Recents screen. That is, when this activity is the root activity of a new task, this attribute determines whether the task appears in the list of recent apps. It's `"true"` if the task is *excluded* ... The default value is `"false"`." — same page
- `Theme.NoDisplay` (API 3): "Default theme for activities that don't actually display a UI; that is, they finish themselves before being resumed." — [R.style](https://developer.android.com/reference/android/R.style#Theme_NoDisplay)
- `Theme.Translucent.NoTitleBar` (API 1): "Variant of Theme_Translucent with no title bar". No behavioural caveat in the reference. — [R.style](https://developer.android.com/reference/android/R.style#Theme_Translucent_NoTitleBar)
- Notification trampoline (Android 12): "apps that target Android 12 or higher can't start activities from services or broadcast receivers that are used as notification trampolines ... your app cannot call `startActivity()` inside of a service or broadcast receiver." Logcat: "Indirect notification activity start (trampoline) from PACKAGE_NAME, this should be avoided for performance reasons." — [Android 12 behavior changes](https://developer.android.com/about/versions/12/behavior-changes-12#notification-trampoline)
- Background activity launch: apps can start activities when "The app has a visible window, such as an activity in the foreground", or "The app has an activity that started very recently", or "The app called `finish()` on an activity very recently. This applies only when the app had either an activity in the foreground or an activity in the back stack of the foreground task at the time `finish()` was called." Android 14+ also needs an "explicit opt-in" in addition to those conditions. — [Background activity starts](https://developer.android.com/guide/components/activities/background-starts)
- Browser-role exemption from notification trampolines is temporary (first pass, [RoleManagerCompat](https://developer.android.com/reference/androidx/core/role/RoleManagerCompat)).

### Inferences
- Because the trampoline activity is launched by the system for a VIEW intent, it has a visible window when it calls `startActivity()` for the target browser, which fits the first BAL condition. Forwarding in `onCreate` and then `finish()` is also covered by the "called finish() very recently" condition. I found no page that describes BAL limits specific to forwarding a VIEW intent to another app; the BAL conditions apply to the starting app, not the target.
- Do not do the checking in a service or receiver and start the browser from there, and do not use a notification action to forward (Android 12 rule above).
- A full-screen warning screen (needs UI) cannot use `Theme.NoDisplay`, which requires finish before resume. Use `NoDisplay` only for a pure forward path, or `Translucent.NoTitleBar` plus Compose and an early `finish()`. The reference gives no caveat; the "finish before resume" requirement is only the sentence quoted above, so a no-UI activity that forgets `finish()` is a defect, not a documented crash.
- Reasonable configuration for the exported trampoline (my synthesis from the attribute definitions): `taskAffinity=""`, `allowTaskReparenting="false"` (default), `excludeFromRecents="true"` and `noHistory="true"` for the no-UI path. These are not Google recommendations and `noHistory` breaks `onActivityResult` flows. With minSdk 29 the app cannot adopt the only mitigation the StrandHogg page names (minSdk 30); API 29 devices stay exposed to the variant that configuration cannot fix, per that page.

### Gaps
- No Google page recommends `launchMode`, `noHistory` or `excludeFromRecents` values for exported activities.
- No documented guidance on `Theme.NoDisplay` behaviour beyond the one-line description (the exact crash message when `finish()` is not called is not in the sources fetched).
- The first-pass note says the app's Android 15 "Prevent launching arbitrary activities from other apps into your own task" change narrows hijacking; I did not re-fetch it here.

## Obscured touches in Jetpack Compose

### Takeaway
Google gives no Compose-specific page. `filterTouchesWhenObscured` is a `View` API, so it applies on the host `ComposeView` or the decor view. In Compose you can read the flags from `PointerEvent.motionEvent`, with documented limits.

### Cited Findings
- Risk page: "Tapjacking is the Android-app equivalent of the clickjacking web vulnerability: A malicious app tricks the user into clicking a security-relevant control (confirmation button etc.) by obscuring the UI with an overlay or by other means." — [Tapjacking](https://developer.android.com/privacy-and-security/risks/tapjacking)
- "Full occlusion is prevented by setting `View.setFilterTouchesWhenObscured(true)` in the code. This blocks touches passed by an overlay." Android 12+ "prevent full occlusion attacks by default, by blocking touch events from non-trusted overlays from another UID"; for System Alert Window and window animations "only touches from layers with opacity >= 0.8 are blocked". — same page
- "You can mitigate partial occlusion by manually ignoring touch events that have the `FLAG_WINDOW_IS_PARTIALLY_OBSCURED` flag. There are no default protections against this scenario." Caveat: "This mitigation can interfere with benign apps." — same page
- `View.setFilterTouchesWhenObscured`: "Sets whether the framework should discard touches when the view's window is obscured by another visible window at the touched location." — [View](https://developer.android.com/reference/android/view/View#setFilterTouchesWhenObscured(boolean))
- `MotionEvent.FLAG_WINDOW_IS_OBSCURED` (API 9): "the window that received this motion event is partly or wholly obscured by another visible window above it and the event directly passed through the obscured area." `FLAG_WINDOW_IS_PARTIALLY_OBSCURED` (API 29): "partly or wholly obscured by another visible window above it and the event did not directly pass through the obscured area." Both: "A security sensitive application can check this flag ... An appropriate response might be to drop the suspect touches or to take additional precautions to confirm the user's actual intent." — [MotionEvent](https://developer.android.com/reference/android/view/MotionEvent#FLAG_WINDOW_IS_OBSCURED)
- Compose: `PointerEvent.motionEvent` (added 1.9.0) is "The underlying Android MotionEvent that triggered this PointerEvent". Limits: "strictly read-only"; do not store it; "should *not* be used for primary input handling logic ... intended solely for accessing supplemental metadata"; it is `null` if the event was fabricated in Compose or "has already been dispatched within the Compose input system". — [PointerEvent](https://developer.android.com/reference/kotlin/androidx/compose/ui/input/pointer/PointerEvent#motionEvent())
- `pointerInteropFilter`: "A special PointerInputModifier that provides access to the underlying MotionEvents originally dispatched to Compose." — [compose.ui.input.pointer package](https://developer.android.com/reference/kotlin/androidx/compose/ui/input/pointer/package-summary)

### Inferences
- Simplest robust design: set `filterTouchesWhenObscured = true` on the `ComposeView` (or `window.decorView`) and override `dispatchTouchEvent` on the Activity to drop events where `event.flags and (FLAG_WINDOW_IS_OBSCURED or FLAG_WINDOW_IS_PARTIALLY_OBSCURED) != 0`. This sits before Compose and does not depend on the `PointerEvent.motionEvent` null cases. The `View` flag drops full-occlusion touches only, so the partial flag check is still needed. Not a Google-published Compose recipe.
- Whether `FLAG_WINDOW_IS_PARTIALLY_OBSCURED` fires for the status-bar shade, a keyboard or a floating bubble (false positives) is not stated; test on device.

### Gaps
- No Google source on `ComposeView` and `filterTouchesWhenObscured` together; no Google Compose sample for reading `FLAG_WINDOW_IS_OBSCURED`.

## `Window.setHideOverlayWindows` and `HIDE_OVERLAY_WINDOWS`

### Takeaway
API 31, a normal-level permission. The reference gives one sentence and lists no exceptions beyond "non-system".

### Cited Findings
- `setHideOverlayWindows(boolean hide)` (API 31): "Prevent non-system overlay windows from being drawn on top of this window. Requires `HIDE_OVERLAY_WINDOWS`." Parameter: "whether non-system overlay windows should be hidden." — [Window](https://developer.android.com/reference/android/view/Window#setHideOverlayWindows(boolean))
- Permission constant (API 31): "Allows an app to prevent non-system-overlay windows from being drawn on top of it", value `android.permission.HIDE_OVERLAY_WINDOWS`. — [Manifest.permission](https://developer.android.com/reference/android/Manifest.permission#HIDE_OVERLAY_WINDOWS)
- AOSP manifest: `<permission android:name="android.permission.HIDE_OVERLAY_WINDOWS" ... android:protectionLevel="normal" />`. — [AOSP core/res/AndroidManifest.xml (main)](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/core/res/AndroidManifest.xml)
- The tapjacking page lists `setHideOverlayWindows()` only as a mitigation for `SYSTEM_ALERT_WINDOW` overlays on Android 12+. — [Tapjacking](https://developer.android.com/privacy-and-security/risks/tapjacking)

### Inferences
- "Normal" means it is granted at install with no prompt. Add `<uses-permission android:name="android.permission.HIDE_OVERLAY_WINDOWS" />`.
- The wording "non-system" implies system overlays (and possibly accessibility overlays) still draw, but the reference does not list accessibility overlays either way. Do not claim it blocks accessibility-service overlays.

### Gaps
- No documented exception list (accessibility, Assistant, bubbles, system toasts) found.

## `FLAG_SECURE` vs `setRecentsScreenshotEnabled(false)`; screenshot detection

### Takeaway
`setRecentsScreenshotEnabled(false)` only affects the Recents thumbnail; user screenshots still work. `FLAG_SECURE` blocks screenshots and non-secure displays.

### Cited Findings
- `FLAG_SECURE`: "Window flag: treat the content of the window as secure, preventing it from appearing in screenshots or from being viewed on non-secure displays." — [WindowManager.LayoutParams](https://developer.android.com/reference/android/view/WindowManager.LayoutParams#FLAG_SECURE)
- `setRecentsScreenshotEnabled` (API 33): "If set to false, this indicates to the system that it should never take a screenshot of the activity to be used as a representation in recents screen. By default, this value is `true`." "in comparison to `FLAG_SECURE`, this only affects the behavior when the activity's screenshot would be used as a representation when the activity is not in a started state, i.e. in Overview. The system may still take screenshots of the activity in other contexts; for example, when the user takes a screenshot of the entire screen, or when the active `VoiceInteractionService` requests a screenshot". Also "the system may use the window background of the theme instead". — [Activity](https://developer.android.com/reference/android/app/Activity#setRecentsScreenshotEnabled(boolean))
- Android 17 (first pass): `setContentCaptureEnabled(false)` is ignored when targeting 37; `FLAG_SECURE` is the switch. — [Android 17 targeting](https://developer.android.com/about/versions/17/behavior-changes-17)

### Inferences
- If only Recents leakage matters, the Activity call suffices and keeps screenshots usable; if warning screens must not appear in screenshots, screen recordings or Content Capture, use `FLAG_SECURE`. Screenshot detection API: not researched (none wanted).

### Gaps
- None for the documented difference.

## Text input privacy and clipboard

### Takeaway
`IME_FLAG_NO_PERSONALIZED_LEARNING` exists (API 26) but is "not a guarantee". Compose `KeyboardOptions` exposes `keyboardType = Uri`, `autoCorrectEnabled`, `platformImeOptions`, but I found no documented Compose way to set that flag. `EXTRA_IS_SENSITIVE` is a rendering hint only.

### Cited Findings
- `IME_FLAG_NO_PERSONALIZED_LEARNING` (API 26): "used to request that the IME should not update any personalized data such as typing history and personalized language model based on what the user typed on this text editing object." "Applications need to be aware that the flag is not a guarantee, and some IMEs may not respect it." — [EditorInfo](https://developer.android.com/reference/android/view/inputmethod/EditorInfo#IME_FLAG_NO_PERSONALIZED_LEARNING)
- Compose `KeyboardOptions` constructor includes `autoCorrectEnabled: Boolean? = null`, `keyboardType`, `imeAction`, `platformImeOptions: PlatformImeOptions? = null`, `showKeyboardOnFocus`, `hintLocales`; `autoCorrectEnabled` "informs the keyboard whether to enable auto-correct suggestions"; the old `autoCorrect` is deprecated. The page's own samples use `KeyboardOptions(keyboardType = KeyboardType.Uri, ...)` and `autoCorrectEnabled = false`. — [KeyboardOptions](https://developer.android.com/reference/kotlin/androidx/compose/foundation/text/KeyboardOptions)
- `PlatformImeOptions(privateImeOptions: String?)` (Compose UI 1.6.0/1.7.0): "defines a String for supplying additional information options that are private to a particular IME implementation." — [PlatformImeOptions](https://developer.android.com/reference/kotlin/androidx/compose/ui/text/input/PlatformImeOptions)
- `ClipDescription.EXTRA_IS_SENSITIVE` (API 33), type boolean, "Indicates that a ClipData contains potentially sensitive information"; "Adding this extra does not change clipboard behavior or add additional security to the ClipData. Its purpose is essentially a rendering hint from the source application". — [ClipDescription](https://developer.android.com/reference/android/content/ClipDescription#EXTRA_IS_SENSITIVE)
- Compose `Clipboard` (since 1.8.0): `suspend fun getClipEntry(): ClipEntry?` and `suspend fun setClipEntry(ClipEntry?)`; `ClipEntry(clipData: ClipData)` (since 1.7.0) with `.clipData`. Warning on read: "Calling this function on Android will access the Clipboard's contents, and the first time it happens this will trigger a warning that says "App pasted from Clipboard"". Get it with `LocalClipboard.current`. — [Clipboard](https://developer.android.com/reference/kotlin/androidx/compose/ui/platform/Clipboard), [ClipEntry](https://developer.android.com/reference/kotlin/androidx/compose/ui/platform/ClipEntry)

### Inferences
- The flag is a bit in `EditorInfo.imeOptions` (an int), and `privateImeOptions` is a different, IME-specific string, so `PlatformImeOptions("flagNoPersonalizedLearning")` from the brief is not documented as equivalent; I found nothing saying it sets the flag. The documented bridge is a View-based text field (`AndroidView` with `imeOptions` including `IME_FLAG_NO_PERSONALIZED_LEARNING`), which would forgo the Compose field. Not tested.
- Snippet (my construction from the documented APIs, not a Google sample): `val clipboard = LocalClipboard.current; scope.launch { clipboard.setClipEntry(ClipEntry(ClipData.newPlainText("link", url).apply { description.extras = PersistableBundle().apply { putBoolean(ClipDescription.EXTRA_IS_SENSITIVE, true) } })) }`. Setting the clip does not trigger the "pasted" toast; reading does.

### Gaps
- No Google source for setting `IME_FLAG_NO_PERSONALIZED_LEARNING` from Compose, nor a `EXTRA_IS_SENSITIVE` usage snippet.

## Lock-screen notification visibility and POST_NOTIFICATIONS

### Takeaway
Use `VISIBILITY_PRIVATE` or `SECRET`; ask for `POST_NOTIFICATIONS` in context.

### Cited Findings
- `VISIBILITY_SECRET` (API 21): "Do not reveal any part of this notification on a secure lockscreen or while screen sharing." — [Notification](https://developer.android.com/reference/android/app/Notification#VISIBILITY_SECRET)
- `VISIBILITY_PRIVATE`: "Show this notification on all lockscreens, but conceal sensitive or private information on secure lockscreens. Conceal sensitive or private information while screen sharing." — [Notification](https://developer.android.com/reference/android/app/Notification#VISIBILITY_PRIVATE)
- "If your app targets Android 13 or higher, your app has complete control over when the permission dialog is displayed. Use this opportunity to explain to users why the app needs this permission, encouraging them to grant it." Best practice: "When you request notification permissions within your app, do so in the correct context, so that it's explicitly clear what the notifications are used for and why the user should opt in." — [Notification runtime permission](https://developer.android.com/develop/ui/views/notifications/notification-permission)

### Inferences
- Notifications that include a link host should be `VISIBILITY_SECRET` or use a public version with generic text.

### Gaps
- None for these two statements (the lock-screen guide page itself did not load; the reference constants suffice).

## Play policy: Data safety "ephemeral" and "user-initiated", browser-role, impersonation, App Signing, "automatic protection"

### Takeaway
Play defines ephemeral processing as memory-only and no longer than the real-time request; user-initiated sharing is exempt from disclosure only if the user reasonably expects it. No Play rule found about browser-role apps, and the impersonation text I got covers false affiliation, not naming brands descriptively. Play App Signing is not documented as mandatory on the page I fetched. Play Integrity needs a backend.

### Cited Findings
- Ephemeral: processing where "the data is only stored in memory and retained for no longer than necessary to service the specific request in real-time." It still goes in your form response but is not disclosed in the store listing. — [Data safety help](https://support.google.com/googleplay/android-developer/answer/10787469) (WebFetch returned the quoted phrases; page text not read in full by me)
- "Collect" = "transmitting data from your app off a user's device", including libraries and SDKs. "Share" = "transferring user data collected from your app to a third party"; transfers to a service provider (entity that "processes user data on behalf of the developer") are not sharing. — same page
- User-initiated exemption (sharing): not required to be disclosed when "based on a specific user-initiated action, where the user reasonably expects the data to be shared"; also qualifies "based on a prominent in-app disclosure and consent". — same page. The exemption is for sharing; I did not find a matching exemption from declaring collection when data leaves the device at the user's request, except the user-uploads-to-own-storage case: collection need not be declared if "the user chooses to upload their data directly to their own external drive or cloud storage account" and the app never accesses that data.
- Impersonation/Deceptive Behavior page (answer 9888077; the Impersonation section was not in the fetched content): "We don't allow apps that contain false or misleading information or claims"; "Apps that falsely claim to be the official app of an established entity" are prohibited; "Titles like "Justin Bieber Official" are not allowed without the necessary permissions or rights."; security-claim example: "An app that claims to be an antivirus app, but only contains a text guide explaining how to remove viruses." Apps must not mimic "functionality or warnings from the operating system or other apps." — [Deceptive Behavior](https://support.google.com/googleplay/android-developer/answer/9888077)
- Play App Signing page: "When you create your first release, you can configure Play App Signing to decide whether your app uses a Google-generated app signing key or an app signing key that you choose." The fetch did not show a mandatory-for-new-apps statement. — [Play App Signing](https://support.google.com/googleplay/android-developer/answer/9859152)
- Play Integrity: "your backend server can respond with appropriate actions"; verdicts include `appIntegrity`, `deviceIntegrity`, `accountDetails`; baseline checks `appRecognitionVerdict` is `PLAY_RECOGNIZED` and `appLicensingVerdict` is `LICENSED` are meant to be checked server-side ("configuring your app's backend server to behave differently"). Default quota "up to 10,000 total requests per day across all installs". — [Play Integrity overview](https://developer.android.com/google/play/integrity/overview)
- Browser/link policy search: a targeted search on support.google.com and developer.android.com returned no Play policy about default-browser or link-handling apps. — search result list (no relevant source)

### Inferences
- Because this app's DoH/RDAP or short-link requests are sent because the person checked a link, the "user-initiated" sharing language fits best for third-party lookups only if the transfer matches what the person reasonably expects; the page text I have does not say user-initiated requests are exempt from "collected". Confirm in Play Console before submission.
- Naming other brands: factual names (for example "Open in Firefox") are not addressed by the quoted lines; prohibited is claiming affiliation or "Official" status, and mimicking OS or other apps' warnings. Warning screens should not copy system or browser interstitial styling. Inference.
- "Automatic protection" was not found in the sources fetched. Without a backend, Play Integrity verdicts cannot be verified safely; the overview describes server-side use. A purely on-device app gains nothing from it. Inference.

### Gaps
- The exact "User Data policy" page (answer 10144311) and the full Impersonation policy text were not fetched or quoted.
- No fetched statement that Play App Signing is mandatory for new apps; the "automatic protection" feature name found no matching page.
- No Play policy found about browser-role or no-render link handlers.

## Manifest attributes `memtagMode`, `allowNativeHeapPointerTagging`, `hasFragileUserData`, `localeConfig`

### Takeaway
All four are documented; for a pure Kotlin app none is required. Recommended values below are my judgement.

### Cited Findings
- `android:memtagMode` (API 31, values `off`, `default`, `sync`, `async`): "Enable hardware memory tagging (ARM MTE) in this process. When enabled, heap memory bugs like use-after-free and buffer overflow are detected and result in an immediate ("sync" mode) or delayed ("async" mode) crash instead of a silent memory corruption." — [R.attr memtagMode](https://developer.android.com/reference/android/R.attr#memtagMode). AOSP: "If not specified MTE is disabled by default" and "Apps that enable MTE should be thoroughly tested on an MTE-compatible device before being shipped to Google Play." — [Arm MTE](https://source.android.com/docs/security/test/memory-safety/arm-mte)
- `android:allowNativeHeapPointerTagging`: "Whether the app enables the Heap pointer tagging feature. The default value of this attribute is `"true"`." "Disabling this feature doesn't address the underlying code health issue. Future hardware devices might not support this manifest tag." — [application element](https://developer.android.com/guide/topics/manifest/application-element)
- `android:hasFragileUserData`: "Whether to show the user a prompt to keep the app's data when the user uninstalls the app. The default value is `"false"`." — same page
- `android:localeConfig`: "A reference to an XML resource that specifies the list of locales supported by the application. This is used by the system to support per-app language preferences." — same page

### Inferences
- `memtagMode`: leave unset (off by default) or set `async` only after testing on an MTE device; with no native code the benefit is small. `allowNativeHeapPointerTagging`: leave default (`true`); do not disable. `hasFragileUserData`: leave `false`, since the app holds a local checked-link table the person should not be prompted to keep. `localeConfig`: set it if the app ships translations (per-app language picker); it is a localisation attribute, not a security one.

### Gaps
- None for the one-line meanings; recommended values are not in any source.
