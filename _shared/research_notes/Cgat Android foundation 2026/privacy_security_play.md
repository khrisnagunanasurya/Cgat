# Android privacy, security and Google Play requirements for a privacy-first default-browser link checker (state as of 2026-11-29)

Scope note: researched with about 30 tool calls, mostly fetches of developer.android.com and support.google.com pages, plus the local Google skill file `android-intent-security/SKILL.md` (last-updated 2026-11-10). Several key questions could not be confirmed from a fetched source (see Gaps in each section and the "Unconfirmed / needs a second pass" list at the end). Nothing from the app's identity was sent to any outside service. Anything under "Inferences" is mine, not a source claim.

## Backups and device transfer (allowBackup, dataExtractionRules, fullBackupContent)

### Takeaway
For minSdk 29 / targetSdk 37 you need both `android:dataExtractionRules` (Android 12+) and `android:fullBackupContent` (Android 10-11) plus `android:allowBackup="false"`, because on some OEM devices `allowBackup="false"` does not stop device-to-device (D2D) transfer. A missing `<cloud-backup>` or `<device-transfer>` section means that mode is fully enabled, so both sections must exist with excludes. Wildcards are not supported in `path`, so exclude each domain.

### Cited Findings
- Auto Backup includes shared prefs, `getFilesDir()`, databases (`getDatabasePath`), and `getExternalFilesDir()` by default; it always excludes `getCacheDir()`, `getCodeCacheDir()`, `getNoBackupFilesDir()`. — [Auto Backup](https://developer.android.com/identity/data/autobackup)
- `android:allowBackup` default is `true`; Google recommends setting it explicitly and says: "You might want to do this if your app can recreate its state through some other mechanism or if your app deals with sensitive information." — [Auto Backup](https://developer.android.com/identity/data/autobackup)
- "For apps targeting Android 12 (API level 31) or higher, this behavior varies. On devices from some device manufacturers, specifying `android:allowBackup="false"` disables cloud-based backup and restore (such as Google Drive backups) but doesn't disable device-to-device transfers for the app." — [Auto Backup](https://developer.android.com/identity/data/autobackup) (links to the Android 12 backup-restore page; not fetched)
- Android 12+ and targetSdk 31+: use `android:dataExtractionRules="@xml/..."` pointing to `<data-extraction-rules>` with sections `<cloud-backup [disableIfNoEncryptionCapabilities]>`, `<device-transfer>`, and (Android 16 QPR2, API 36.1) `<cross-platform-transfer platform="ios">`. — [Auto Backup](https://developer.android.com/identity/data/autobackup)
- "If there are no rules for a particular backup mode, such as if the `<device-transfer>` section is missing, that mode is fully enabled for all content except for `no-backup` and `cache` directories." — [Auto Backup](https://developer.android.com/identity/data/autobackup)
- `<include>`: "If you specify an `<include>` element, the system no longer includes any files by default and backs up only the files specified." `<exclude>` takes precedence over `<include>`. — [Auto Backup](https://developer.android.com/identity/data/autobackup)
- Valid `domain` values: `root`, `file`, `database`, `sharedpref`, `external`, `device_root`, `device_file`, `device_database`, `device_sharedpref`. `path` "does not support wildcard or regular expression syntax", `./` allowed, `..` not allowed, a directory rule is recursive. — [Auto Backup](https://developer.android.com/identity/data/autobackup)
- Android 11 and lower (and apps targeting 11 or lower on any OS) use `android:fullBackupContent="@xml/backup_rules"` with root `<full-backup-content>`. "Even if your app targets Android 12 or higher, you must also specify another set of XML backup rules to support devices that run Android 11 (API level 30) or lower." — [Auto Backup](https://developer.android.com/identity/data/autobackup)
- Android 16 QPR2 (API 36.1) adds iOS cross-platform transfer (`<cross-platform-transfer>`, `FLAG_CROSS_PLATFORM_TRANSFER_IOS`). The page is silent on any change to default D2D or cloud behaviour in Android 16/17; Android 17 behavior-change pages fetched (targeting and all-apps) contain no backup change. — [Auto Backup](https://developer.android.com/identity/data/autobackup), [Android 17 targeting](https://developer.android.com/about/versions/17/behavior-changes-17), [Android 17 all apps](https://developer.android.com/about/versions/17/behavior-changes-all)
- `disableIfNoEncryptionCapabilities` only affects cloud backup; "because D2D transfers aren't sent to the server, they continue to operate even on devices that don't support encryption." — [Auto Backup](https://developer.android.com/identity/data/autobackup)
- Google's tip: credentials/tokens should use Block Store rather than shared prefs or files. (Not relevant here: the app has no credentials.) — [Auto Backup](https://developer.android.com/identity/data/autobackup)

### Inferences
- Exact configuration that excludes everything from both, for this app (my construction from the documented syntax, not a Google-published snippet):
  - Manifest: `android:allowBackup="false"`, `android:dataExtractionRules="@xml/data_extraction_rules"`, `android:fullBackupContent="@xml/backup_rules"`.
  - `res/xml/data_extraction_rules.xml`: `<data-extraction-rules><cloud-backup><exclude domain="root" path="."/><exclude domain="file" path="."/><exclude domain="database" path="."/><exclude domain="sharedpref" path="."/><exclude domain="external" path="."/><exclude domain="device_root" path="."/><exclude domain="device_file" path="."/><exclude domain="device_database" path="."/><exclude domain="device_sharedpref" path="."/></cloud-backup><device-transfer>(same nine excludes)</device-transfer></data-extraction-rules>`. Omit `<cross-platform-transfer>` (the doc says no section = enabled, so also add an excluding section only if you ever target API 36.1 behaviour and want certainty; unverified whether an absent iOS section means enabled for iOS transfer, though the "missing section = fully enabled" sentence suggests it).
  - `res/xml/backup_rules.xml`: `<full-backup-content>` with the same nine excludes without the cloud/device wrappers (the legacy format also covers D2D on Android 10-11 devices).
  - Safer alternative to relying on `path="."` semantics: also keep the HMAC-wrapped key blob, DataStore files and the Room/SQLite table under `getNoBackupFilesDir()` (always excluded by the system per the page). I could not find a Google statement that `<exclude domain="root" path="."/>` is equivalent to excluding the other domains; hence list every domain.
- Why it matters here: the wrapped HMAC key and the keyed-hash table are only valid with the Keystore key on the original device. Keystore keys are not restored, so restoring the blob or table elsewhere would produce undecryptable data (my reasoning; Keystore non-exportability is cited in the Storage section).
- Test with `adb shell bmgr` and the D2D test path from Google's "Test backup and restore" page (not fetched).

### Gaps
- The Android 12 backup-restore page (device-transfer semantics, OEM variance list) was not fetched.
- No source found stating how the legacy `fullBackupContent` interacts with D2D on Android 12+ when targetSdk is 37 (presumed ignored; the doc implies `dataExtractionRules` takes over for targetSdk 31+).

## Intent security (exported trampoline, redirection, safer intents, PendingIntent, package visibility, forwarding links)

### Takeaway
Google's current guidance: export only what is needed, treat every incoming intent as untrusted, build a fresh explicit intent for the downstream browser instead of forwarding the received intent, strip `FLAG_GRANT_*` flags and selectors, use immutable PendingIntents, and opt in to strict matching with `android:intentMatchingFlags="enforceIntentFilter"` on components that don't need relaxed matching. Android 16 hardens intent redirection by default; Android 17 expands BAL protections and removes implicit URI grants in Android 18.

### Cited Findings
- Local official skill (Google LLC, last-updated 2026-11-10): "MUST explicitly set `android:exported="false"` for all components that don't need external communication." "NEVER process incoming intents in `onNewIntent` without applying the same security controls as `onCreate`." "MUST call `setIntent(newIntent)` inside `onNewIntent()` before processing payloads." — android-skills 1.0.24, `security/android-intent-security/SKILL.md`
- Same skill, nested-intent handling: "MUST reject or strip URI permission grant flags (`FLAG_GRANT_READ_URI_PERMISSION`, `FLAG_GRANT_WRITE_URI_PERMISSION`, `FLAG_GRANT_PERSISTABLE_URI_PERMISSION`, `FLAG_GRANT_PREFIX_URI_PERMISSION`)"; clear `selector`; resolve and check both `packageName` and `className` against an allowlist; use `IntentSanitizer` (androidx.core 1.9.0+) with `sanitizeByThrowing()`/`sanitizeByFiltering()` and no `allowFlags()`. Its code sample does `nestedIntent.selector = null` and `nestedIntent.component = target` before `startActivity`. — same file
- Same skill, PendingIntent: "MUST use `PendingIntent.FLAG_IMMUTABLE` by default"; "NEVER create a mutable `PendingIntent` without setting an explicit target component in the base `Intent`"; "NEVER use sticky broadcasts". — same file
- Android 16 "Safer Intents": "Explicit Intents Must Match the Target Component's Intent Filter" and "Intents Without an Action Cannot Match any Intent Filter". Opt in with `<application android:intentMatchingFlags="enforceIntentFilter">`; values `enforceIntentFilter`, `none` (disables all special rules; wins on conflict), `allowNullAction` (relaxes the null-action rule; use with `enforceIntentFilter`). Attribute allowed on `<application>`, `<activity>`, `<activity-alias>`, `<receiver>`, `<service>`, `<provider>`; component value overrides application value. Blocked intents log `Intent does not match component's intent filter:` and `Access blocked:` under tag `PackageManager`. "The plan is to eventually make strict intent resolution the default behavior." Applies only when multiple apps are involved. — [Android 16 targeting changes](https://developer.android.com/about/versions/16/behavior-changes-16)
- Android 15: `StrictMode.VmPolicy.Builder().detectUnsafeIntentLaunch()` logs unsafe intent usage. Android 15 also: "Prevent launching arbitrary activities from other apps into your own task" and `PendingIntent` creators block background activity launches by default. — [Android 15 targeting changes](https://developer.android.com/about/versions/15/behavior-changes-15)
- Android 16 (all apps): "Android 16 provides default security against general `Intent` redirection attacks"; opt-out via `Intent.removeLaunchSecurityProtection()` (SDK 36) for a nested intent. Describes redirection as the victim app launching "an untrusted sub-level intent in an extras field". — [Android 16 all apps](https://developer.android.com/about/versions/16/behavior-changes-all)
- Android 17 (targeting 37): BAL hardening extended to `IntentSender`; migrate from `MODE_BACKGROUND_ACTIVITY_START_ALLOWED` to `MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE`. — [Android 17 targeting](https://developer.android.com/about/versions/17/behavior-changes-17)
- Android 17 (all apps): "Starting in Android 18, the system will no longer automatically grant" URI permissions for `ACTION_SEND`, `ACTION_SEND_MULTIPLE`, `ACTION_IMAGE_CAPTURE` intents; detect with `StrictMode.VmPolicy.Builder().detectImplicitUriPermissionGrant()`. Relevant to the app's ACTION_SEND target only if it forwards content URIs (it handles text). — [Android 17 all apps](https://developer.android.com/about/versions/17/behavior-changes-all)
- Tapjacking page: "make sure that you don't export activities that don't need to be exported" (activity sandwich). — [Tapjacking](https://developer.android.com/privacy-and-security/risks/tapjacking)
- `Intent.CATEGORY_BROWSABLE`: "Activities that can be safely invoked from a browser must support this category." — [Intent reference](https://developer.android.com/reference/android/content/Intent)

### Inferences
- Trampoline design (my synthesis, consistent with the cited skill): never `startActivity(receivedIntent)`. Read `intent.data` (or `dataString`), parse and validate scheme in {http, https}, then build `Intent(ACTION_VIEW, uri)` with `addCategory(CATEGORY_BROWSABLE)`, set the chosen browser's package/component explicitly, do not copy extras, flags or `clipData`, and never set grant flags.
- Declare `android:intentMatchingFlags="enforceIntentFilter"` at `<application>` and let the exported activities that must accept loosely-formed VIEW intents carry `allowNullAction` only if testing shows real callers send no action (VIEW intents always carry an action; so likely unnecessary). Keep `none` off.
- Because the ROLE_BROWSER filter requires VIEW+BROWSABLE+DEFAULT+scheme http, every other component (WorkManager, receivers, services, providers) should be `exported="false"`.
- On Android 15+ BAL rules: the trampoline starts the real browser from a foreground activity, so it is a visible-app launch; do not start from a service/receiver/notification.

### Gaps
- Not confirmed from a fetched source (the Intent reference page is 615k characters and my fetch only covered the first 100k): `FLAG_ACTIVITY_REQUIRE_NON_BROWSER` and `FLAG_ACTIVITY_REQUIRE_DEFAULT` (API 30) definitions and semantics, `Intent.getDataString()` vs `getData()` guidance, `getReferrer()` trust level. From memory (unverified): these flags make `startActivity` throw `ActivityNotFoundException` unless a non-browser/default-app handler exists, which is the opposite of what a browser-role forwarder wants; and referrer (`Activity.getReferrer()`, `EXTRA_REFERRER`) is caller-supplied and spoofable by any app, so it can only be a hint, never a trust signal. Needs a second pass against developer.android.com/reference/android/content/Intent and /android/app/Activity.
- `<queries>` / package visibility for listing browsers: not fetched. Google's skill list has no entry; from memory, an `<intent>` query with `VIEW` + `BROWSABLE` + `http` data is the documented way to list browsers under package visibility (API 30+). Needs a source.
- Google page `privacy-and-security/risks/intent-redirection` and `unsafe-intent-launch` not fetched directly.
- Android 17's "Activity Security" bullet says opt-in standards are required but gives no manifest attribute names beyond BAL modes.
- `taskAffinity`/StrandHogg/`launchMode` guidance: no Google page found in this pass.

## Browser role (ROLE_BROWSER)

### Takeaway
Eligibility is a single activity with VIEW+BROWSABLE+DEFAULT and `http` scheme data (add `https` too). The role is requested with `RoleManager.createRequestRoleIntent(ROLE_BROWSER)`, checked with `isRoleHeld`/`isRoleAvailable`. Google documents no Play policy specific to holding the browser role; I found no source on it.

### Cited Findings
- `RoleManager` and `ROLE_BROWSER = "android.app.role.BROWSER"` added in API 29; "apps should not make assumption about the availability of roles. Instead, they should always query if the role is available using `isRoleAvailable`". — [RoleManager](https://developer.android.com/reference/android/app/role/RoleManager)
- Request flow: "the application will need user consent to become a role holder, which can be requested using `startActivityForResult` with the `Intent` obtained from `createRequestRoleIntent(String)`." Result is `RESULT_OK` if granted, otherwise `RESULT_CANCELED`. `isRoleHeld(String)` checks whether "the calling application is holding a particular role." — [RoleManager](https://developer.android.com/reference/android/app/role/RoleManager)
- Eligibility, verbatim manifest: `<activity><intent-filter><action android:name="android.intent.action.VIEW"/><category android:name="android.intent.category.BROWSABLE"/><category android:name="android.intent.category.DEFAULT"/><data android:scheme="http"/></intent-filter></activity>`. "The application will be able to handle that intent by default." — [RoleManagerCompat](https://developer.android.com/reference/androidx/core/role/RoleManagerCompat)
- Role privilege and caveat: browser role holders may start activities from notification clicks when targeting S "to give browsers time to adapt. This is temporary and browsers will be subjected to the same trampoline restrictions at some point in future releases." — [RoleManagerCompat](https://developer.android.com/reference/androidx/core/role/RoleManagerCompat)
- "When the application loses its role, these privileges will also be revoked." — [RoleManager](https://developer.android.com/reference/android/app/role/RoleManager)
- `Intent.CATEGORY_APP_BROWSER` is the "See also" for the role. — [RoleManager](https://developer.android.com/reference/android/app/role/RoleManager)

### Inferences
- Detect role loss: `isRoleHeld` has no change callback in the page I read, so re-check in `onStart`/`onResume` of the main activity and on app-open; I found no listener API (`OnRoleHoldersChangedListener` is a hidden/system API as far as I recall; unverified).
- Add `<data android:scheme="https"/>` in the same filter (or a sibling filter) so https links route to the app; the doc sample only shows http.
- Notification-click trampoline allowance for browsers is temporary: do not depend on starting the real browser from a notification action (use a visible activity).

### Gaps
- No Play policy found that restricts holding the browser role without being a full browser. Related policies fetched are in the Play section; none mention browser role. Needs a Play Console policy search or a Play support answer.
- Whether `createRequestRoleIntent(ROLE_BROWSER)` still shows the Android 10+ role dialog on Android 17 or routes to Settings: not confirmed.

## Tapjacking, overlays, screenshots, accessibility

### Takeaway
Use `Window.setHideOverlayWindows(true)` (API 31) with the `HIDE_OVERLAY_WINDOWS` permission, plus `filterTouchesWhenObscured`, and reject touches flagged `FLAG_WINDOW_IS_PARTIALLY_OBSCURED` on warning/block screens. `accessibilityDataSensitive` (API 34) hides view data from non-accessibility-tool services and, from API 36, blocks injected gestures from them. On Android 17, `FLAG_SECURE` is the only way left to stop Content Capture.

### Cited Findings
- Full occlusion: `View.setFilterTouchesWhenObscured(true)` or `android:filterTouchesWhenObscured="true"`. "Android S (12, SDK 31) and higher prevent full occlusion attacks by default, by blocking touch events from non-trusted overlays from another UID", except SAW and window animations only block layers with opacity >= 0.8. — [Tapjacking](https://developer.android.com/privacy-and-security/risks/tapjacking)
- Partial occlusion: "You can mitigate partial occlusion by manually ignoring touch events that have the `FLAG_WINDOW_IS_PARTIALLY_OBSCURED` flag. There are no default protections against this scenario." Caveat: can interfere with benign apps. — [Tapjacking](https://developer.android.com/privacy-and-security/risks/tapjacking)
- `accessibilityDataSensitive` (API 34): only services declaring `android:isAccessibilityTool="true"` can read the view's data or act on it. "On Android 16 (API level 36) and higher, `accessibilityDataSensitive` also blocks simulated touch gestures injected with `AccessibilityService.dispatchGesture` by services that don't declare `android:isAccessibilityTool="true"`." It is "implicitly" enabled by `android:filterTouchesWhenObscured="true"` in layout XML. — [Tapjacking](https://developer.android.com/privacy-and-security/risks/tapjacking)
- "On Android 12 (API level 31) and higher, apps can pass `true` into `Window.setHideOverlayWindows()`." — [Tapjacking](https://developer.android.com/privacy-and-security/risks/tapjacking)
- Activity sandwich is a named partial-occlusion variant; mitigations: partial-occlusion measures plus not exporting activities that need not be exported. — [Tapjacking](https://developer.android.com/privacy-and-security/risks/tapjacking)
- Android 17 (targeting 37): `ContentCaptureManager.setContentCaptureEnabled(false)` no longer disables Content Capture; "you must transition to using the `FLAG_SECURE` window layout parameter". — [Android 17 targeting](https://developer.android.com/about/versions/17/behavior-changes-17)
- Android 15 narrows the SAW exemption for starting foreground services (visible overlay required) — context for overlay abuse. — [Android 15 targeting](https://developer.android.com/about/versions/15/behavior-changes-15)
- The Tapjacking page is tagged `MASVS-PLATFORM`. — [Tapjacking](https://developer.android.com/privacy-and-security/risks/tapjacking)

### Inferences
- Because the permission name is not in the page text I fetched, confirm `android.permission.HIDE_OVERLAY_WINDOWS` (normal permission, API 31) against the manifest permission reference before documenting it as a requirement. The task brief lists it as allowed.
- Compose: `ComposeView` extends `View`, so `composeView.filterTouchesWhenObscured = true` (or `android:filterTouchesWhenObscured` on the host layout, or on the Activity's content view) applies to the whole Compose hierarchy. For finer control, handle obscured events via `View.setOnTouchListener`/`dispatchTouchEvent` on the host and drop events where `(event.flags and MotionEvent.FLAG_WINDOW_IS_PARTIALLY_OBSCURED) != 0`. No Google Compose-specific page was fetched; treat as unverified design.
- `setHideOverlayWindows(true)` should be set on the warning/block activity window and released when the screen leaves, since it also hides legitimate overlays (e.g. screen filters) — my reasoning.
- `FLAG_SECURE` vs `Activity.setRecentsScreenshotEnabled(false)` (API 33): not fetched; the page only confirms FLAG_SECURE as the Content Capture off-switch. Decide per screen: warning screens show only the link host, so recents leakage is a privacy question (my inference).

### Gaps
- `FLAG_SECURE` vs `setRecentsScreenshotEnabled` semantics, and any Android 16/17 overlay additions beyond the cited items: no source retrieved.
- Compose touch-obscured API: no Google source found.

## Storage and crypto (Keystore, Jetpack Security, DataStore, HMAC)

### Takeaway
Use Android Keystore directly (AES-256-GCM key to wrap the HMAC key, or HMAC-SHA256 key generated in Keystore) and do not use `androidx.security:security-crypto`, whose APIs are all deprecated with no more releases. StrongBox is not recommended for most apps. The per-app Keystore key cap in Android 17 is 50,000 for targeting 37.

### Cited Findings
- "All APIs in the `security-crypto` Jetpack library were deprecated in the stable release of version `1.1.0`. There won't be any subsequent releases of this library." — [Cryptography](https://developer.android.com/privacy-and-security/cryptography). Release notes: 1.1.0 (July 30, 2025) "Deprecated all APIs in favour of existing platform APIs and direct use of Android Keystore." — [Security releases](https://developer.android.com/jetpack/androidx/releases/security)
- Recommended algorithms: Cipher "AES in either CBC or GCM mode with 256-bit keys (such as `AES/GCM/NoPadding`)"; Mac "SHA-2 family HMAC (such as `HMACSHA256`)". "If you're using the Android Keystore system, you **must** specify a provider" (`"AndroidKeyStore"`). Always pass an explicit IV for PBE. — [Cryptography](https://developer.android.com/privacy-and-security/cryptography)
- Key material "never enters the application process"; it can be bound to TEE or secure element; check `KeyInfo.getSecurityLevel()` for `TRUSTED_ENVIRONMENT` or `STRONGBOX` (targeting API 29+). — [Keystore](https://developer.android.com/privacy-and-security/keystore)
- StrongBox (API 28+): supports HMAC-SHA256 with key sizes 8 to 64 bytes and AES 128/256, but "StrongBox is not necessary" for most apps: "it is slower, more resource-constrained, and supports fewer concurrent operations." Check `FEATURE_STRONGBOX_KEYSTORE`; request with `KeyGenParameterSpec.Builder.setIsStrongBoxBacked(true)`; on `StrongBoxUnavailableException` regenerate without it. — [Keystore](https://developer.android.com/privacy-and-security/keystore)
- "apps should avoid using `AndroidKeyStore` on their main thread". — [Keystore](https://developer.android.com/privacy-and-security/keystore)
- User authentication binding is "an advanced security feature that is generally useful only if" a post-generation app compromise must not bypass authentication. (Supports leaving auth off.) — [Keystore](https://developer.android.com/privacy-and-security/keystore)
- Android 17 per-app Keystore key limit: 50,000 for non-system apps targeting 37 (200,000 others); exceeding throws `KeyStoreException` with `ERROR_TOO_MANY_KEYS`. "Apps should avoid creating excessive numbers of keys." — [Android 17 all apps](https://developer.android.com/about/versions/17/behavior-changes-all)
- Android 17 targeting 37: native libs loaded with `System.load()` must be read-only or `UnsatisfiedLinkError`. — [Android 17 targeting](https://developer.android.com/about/versions/17/behavior-changes-17)

### Inferences
- Key design: one AES-256-GCM key (`KeyGenParameterSpec` with `PURPOSE_ENCRYPT or PURPOSE_DECRYPT`, `BLOCK_MODE_GCM`, `ENCRYPTION_PADDING_NONE`, random IV per wrap) wraps the HMAC secret held in a no-backup file; or generate the HMAC key directly with `KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_HMAC_SHA256, "AndroidKeyStore")` so it never leaves Keystore. The second removes the wrap but each `Mac.init` goes through keystore IPC. The brief says "HMAC key wrapped by Keystore", so the first matches the current design; the second is an alternative.
- `setUnlockedDeviceRequired(true)` (API 28) would break background WorkManager hashing on a locked device; skip it unless all key use happens in foreground (reasoning; setter not documented on the fetched page).
- Skip StrongBox and user authentication: the threat model is local offline brute force of hashed hosts, not coercion.
- DataStore vs SharedPreferences, Direct Boot, and per-operation HMAC latency: no Google source retrieved; from memory (unverified), DataStore is the Jetpack-recommended replacement and keyed-hash operations via Keystore are in the low-millisecond range per operation, so cache a software copy of the unwrapped key in memory for batch hashing.

### Gaps
- No source on `setUnlockedDeviceRequired`, Direct Boot, DataStore recommendation, or HMAC latency numbers. Needs a second pass (developer.android.com/training/data-storage, KeyGenParameterSpec reference, Android CDD for Keymint performance).

## Network (Network Security Config, pinning, DoH, HTTP clients, local network)

### Takeaway
Cleartext is off by default for apps targeting 28+, user CAs are not trusted by default for apps targeting 24+. Android 17 turns Certificate Transparency and ECH on by default for targeting 37. Google documents pinning mechanics and its risks but the page does not recommend pinning generally; for a fixed host list I would pin only via a backup-key set or not at all (my inference).

### Cited Findings
- Default `base-config` for targeting 28+: `cleartextTrafficPermitted="false"` with `<certificates src="system"/>` only; 24-27 allow cleartext but trust system CAs; 23 and lower also trust user CAs. — [Network security config](https://developer.android.com/privacy-and-security/security-config)
- Pinning: "you should always include a backup key so that if you are forced to switch to new keys or change CAs ... your app's connectivity is unaffected. Otherwise, you must push out an update." Pin-set `expiration` "may enable attackers to bypass your pinned certificates." Only SHA-256 SPKI pins are supported. — [Network security config](https://developer.android.com/privacy-and-security/security-config)
- Certificate Transparency: enabled by default for targeting 37 (opt out via `<certificateTransparency enabled="false"/>`); opt-in at API 36; unavailable at 35 and lower. Not performed with custom trust anchors. — [Network security config](https://developer.android.com/privacy-and-security/security-config)
- ECH: Android 17 (API 37) default `<domainEncryption mode="enabled"/>` for targeting 37 and "only if the networking library used by the app (for example, HttpEngine, WebView, or OkHttp) has integrated ECH support and the remote server also supports" it; otherwise ECH GREASE is sent. — [Android 17 targeting](https://developer.android.com/about/versions/17/behavior-changes-17), [Network security config](https://developer.android.com/privacy-and-security/security-config)
- Localhost: from API 37 an implicit config allows cleartext, no CT, no pinning for `localhost`/loopback. — [Network security config](https://developer.android.com/privacy-and-security/security-config)
- `usesCleartextTraffic`: "In a future release, we plan to deprecate"; use a network security config (API 24+). Since minSdk 29 you do not need `android:usesCleartextTraffic`. — [Android 17 all apps](https://developer.android.com/about/versions/17/behavior-changes-all)
- Android 15 restricts TLS 1.0/1.1 for targeting 35+. — [Android 15 targeting](https://developer.android.com/about/versions/15/behavior-changes-15)
- Local network: Android 16 opt-in (`RESTRICT_LOCAL_NETWORK` compat flag), Android 17 mandatory for targeting 37 via new runtime permission `ACCESS_LOCAL_NETWORK` in the `NEARBY_DEVICES` group. "These restrictions are implemented deep in the networking stack, and thus they apply to all networking APIs." Traffic to/from RFC1918, CGNAT 100.64/10, link-local, multicast and broadcast addresses requires it. Exception: "If a device's DNS server is on a local network, traffic to or from it (at port 53) doesn't require local network access permission." — [Android 17 targeting](https://developer.android.com/about/versions/17/behavior-changes-17), [Android 16 targeting](https://developer.android.com/about/versions/16/behavior-changes-16)
- Android 17 blocks cross-profile loopback traffic by default (all apps). — [Android 17 all apps](https://developer.android.com/about/versions/17/behavior-changes-all)

### Inferences
- Local-network risk for a link checker: a user link or DoH/RDAP result resolving to a private IP (e.g. `http://192.168.1.1`) would make the app's own checker connect to the LAN and fail with `EPERM` on 37. Decide policy: refuse to fetch private/loopback targets (also an SSRF defence) and never request `ACCESS_LOCAL_NETWORK`. DoH to a public resolver is internet traffic so unaffected; a user's DNS server on LAN is excepted only for port 53 traffic, not for DoH on 443.
- Network security config for this app: `<base-config cleartextTrafficPermitted="false">` with system trust only, omit `usesCleartextTraffic`, optionally `<domain-config>` entries for the fixed host list. Pinning: Google gives only the mechanics and risks; with GitHub CDN and short-link hosts that rotate certificates, the risk of lock-out outweighs the gain (my judgement; no Google statement "do not pin" found).
- HTTP client choice (OkHttp 5.x vs Ktor vs HttpEngine/Cronet), HTTP/2 support and size cost: no source retrieved. `HttpEngine` is named by Google as an ECH-capable library; OkHttp and WebView likewise. From memory (unverified): OkHttp 5 supports HTTP/2 out of the box (~0.5 MB class); Ktor needs an engine such as OkHttp or CIO. Needs a second pass.

### Gaps
- DoH client considerations (bootstrap IPs, system DNS leak, `Private DNS`), HTTP client benchmarks, Cronet/HttpEngine API levels: not retrieved.

## Other manifest hardening and clipboard/keyboard/notifications/logging

### Takeaway
Few attributes were confirmable. Confirmed: predictive-back flag, large-screen orientation rules, `pageSizeCompat`, `extractNativeLibs`/16 KB note, `EXTRA_IS_SENSITIVE` (API 33, only a rendering hint). Most other attributes in the brief were not retrieved.

### Cited Findings
- `android:enableOnBackInvokedCallback` on `<application>` or `<activity>`: predictive back is on by default for targeting 36 on Android 16+; `onBackPressed` is no longer called and `KEYCODE_BACK` is not dispatched; set to `false` only as a temporary opt-out. — [Android 16 targeting](https://developer.android.com/about/versions/16/behavior-changes-16)
- Edge-to-edge: opt-out `windowOptOutEdgeToEdgeEnforcement` is deprecated and disabled for targeting 36; Android 15 enforced edge-to-edge for targeting 35. — [Android 16 targeting](https://developer.android.com/about/versions/16/behavior-changes-16)
- Large screens (sw >= 600dp): `screenOrientation`, `resizeableActivity`, `minAspectRatio`, `maxAspectRatio`, `setRequestedOrientation()` are ignored for targeting 36; opt-out via `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` "will no longer be available for apps that target Android 17". Games excluded. — [Android 16 targeting](https://developer.android.com/about/versions/16/behavior-changes-16), [Android 17 targeting](https://developer.android.com/about/versions/17/behavior-changes-17)
- `android:extractNativeLibs`: with `false`, 16 KB ELF alignment may slightly increase binary size; AGP 8.5.1+ with uncompressed libs is 16 KB zip-aligned by default; `useLegacyPackaging = true` is only the fallback for AGP below 8.5.1 and costs install size. `android:pageSizeCompat` property enables/disables the 16 KB backcompat mode (SDK 36). — [16 KB page sizes](https://developer.android.com/guide/practices/page-sizes)
- `ClipDescription.EXTRA_IS_SENSITIVE` ("android.content.extra.IS_SENSITIVE", API 33): "Adding this extra does not change clipboard behavior or add additional security to the ClipData. Its purpose is essentially a rendering hint from the source application". Also `EXTRA_IS_REMOTE_DEVICE` (API 34); `setExcludedFromRemoteClipboard` appears at "version 37.2". — [ClipDescription](https://developer.android.com/reference/android/content/ClipDescription)
- JobScheduler/WorkManager (Android 16, all apps): quota is now based on standby bucket, top-state start and concurrent foreground service; affects "WorkManager, JobScheduler, and DownloadManager"; log `WorkInfo.getStopReason()`; `JobInfo.setImportantWhileForeground` no longer works. — [Android 16 all apps](https://developer.android.com/about/versions/16/behavior-changes-all)
- Android 17 all apps: app memory limits (`ApplicationExitInfo` description `"MemoryLimiter:AnonSwap"`), IME visibility not restored after unhandled config change; targeting 37: static final fields unmodifiable, new lock-free `MessageQueue`; passwords hidden for physical keyboards (`show_passwords_physical`). — [Android 17 all apps](https://developer.android.com/about/versions/17/behavior-changes-all), [Android 17 targeting](https://developer.android.com/about/versions/17/behavior-changes-17)
- Debug-only trust anchors apply only when `android:debuggable` is true; "app stores do not accept apps that are marked debuggable". — [Network security config](https://developer.android.com/privacy-and-security/security-config)
- Android 16 deprecates `announceForAccessibility`; use pane titles / live regions (Compose `semantics { paneTitle / liveRegion }`). — [Android 16 all apps](https://developer.android.com/about/versions/16/behavior-changes-all)

### Inferences
- Orientation: remove `screenOrientation` locks from the manifest; the full-screen warning screen must work in landscape and tablet windows on 36+, and from 37 the opt-out is gone.
- Clipboard: since `EXTRA_IS_SENSITIVE` is only a rendering hint, set it on any clip that carries a link you copied from the checker, but do not describe it as protection in the Data safety form or privacy policy.
- WorkManager: blocklist refresh is a periodic job, so expect quota enforcement; a stop reason log is cheap.

### Gaps
- Not retrieved: `android:memtagMode`, `allowNativeHeapPointerTagging`, `hasFragileUserData`, `localeConfig`, `noHistory`/`excludeFromRecents`, `taskAffinity`/StrandHogg guidance, `launchMode` advice, `IME_FLAG_NO_PERSONALIZED_LEARNING`, Compose `KeyboardOptions(autoCorrectEnabled=false, ...)`, lock-screen notification visibility (`VISIBILITY_PRIVATE/SECRET`), logging rules. Each needs its own fetch (developer.android.com/guide/topics/manifest/application-element, activity-element, Compose KeyboardOptions reference). From memory (unverified): `noHistory` or `excludeFromRecents` plus empty `taskAffinity=""` and `launchMode="singleTask"` are the community mitigations against task hijacking; Google's Android 15 "Prevent launching arbitrary activities from other apps into your own task" change (cited above) already narrows it for targeting 35+.

## Behaviour changes for targeting 36 and 37 that affect this app (summary)

### Takeaway
Items that touch the app: edge-to-edge always on (36), predictive back default (36), large-screen orientation/resizability ignored (36, no opt-out at 37), safer intents opt-in (36), intent redirection hardening default (36), local network permission mandatory (37), CT and ECH default (37), BAL hardening for IntentSender (37), `setContentCaptureEnabled` ignored (37), Keystore key cap (37), native lib read-only rule (37), JobScheduler quotas (36 all apps).

### Cited Findings
- All rows are cited in the sections above: [Android 15](https://developer.android.com/about/versions/15/behavior-changes-15), [Android 16 targeting](https://developer.android.com/about/versions/16/behavior-changes-16), [Android 16 all apps](https://developer.android.com/about/versions/16/behavior-changes-all), [Android 17 targeting](https://developer.android.com/about/versions/17/behavior-changes-17), [Android 17 all apps](https://developer.android.com/about/versions/17/behavior-changes-all).
- Android 16 QPR2 / API 36.1 and "version 37.2" constants appear in the references (iOS transfer, `ROLE_REGISTERED_APP_STORE`, `ROLE_SEARCH_ENGINE`, `ROLE_CONTENT_SAFETY` added in 37.2). — [Auto Backup](https://developer.android.com/identity/data/autobackup), [RoleManager](https://developer.android.com/reference/android/app/role/RoleManager)
- Android 17 additional all-app/targeting items fetched that do not affect this app: SMS OTP delay, CP2 changes, RemoteViews memory cap, Bluetooth, background audio hardening, touchpad pointer capture.

### Gaps
- The Android 17 "release notes" page, which the docs say has more detail, was not fetched.

## Google Play requirements (target API, 16 KB, Data safety, verification, policies)

### Takeaway
Target API: new apps and updates must target API 36 by 2026-08-31 (extension to 2026-11-01 was available); this app already targets 37. 16 KB support is required for updates from 2027-02-01. Developer verification enforcement began 2026-09-30 in Indonesia (with Brazil, Singapore, Thailand) for installs from participating stores on certified Android 8+ devices; Play auto-registers about 99% of apps. Data safety: the Play help text says collection means sending data off the device including via SDKs; Crashlytics diagnostics must be declared.

### Cited Findings
- Target API: "New apps and app updates must target Android 16 (API level 36) or higher to be submitted to Google Play" (phones/general), deadline August 31, 2026; existing apps must target Android 15 (API 35) to stay available to new users; "You will be able to request an extension to November 1, 2026". Wear OS and Automotive: API 35; TV and XR: API 34. — [Target API level requirements](https://support.google.com/googleplay/android-developer/answer/11926878) (extracted via fetch summary; wording of quotes is from the fetch tool's summary of the page)
- 16 KB: "all apps targeting Android 15 (API level 35) and higher must support 16 KB memory page sizes on 64-bit devices on Google Play. Starting February 1, 2027, if your app updates don't support 16 KB memory page sizes, you won't be able to release these updates." Pure Kotlin/Java apps "already support 16 KB devices"; native code needs AGP 8.5.1+ and NDK r28+ (NDK r28 compiles 16 KB-aligned by default); verify with `zipalign -c -P 16 -v 4` and `check_elf_alignment.sh`; Android 17 adds `bionic.linker.16kb.app_compat.enabled fatal`. — [16 KB page sizes](https://developer.android.com/guide/practices/page-sizes)
- Developer verification: "Effective September 30, 2026"; "Protections begin for all users who install apps from participating stores in Brazil, Indonesia, Singapore, and Thailand on certified devices running Android 8 (API level 26) or higher." Global rollout "in 2027 and beyond". Developer APIs and limited-distribution accounts launched August 2026. "Google Play automatically registers 99% of apps. Use Play Console to manually register remaining apps or those distributed outside Google Play." — [Developer verification](https://developer.android.com/developer-verification)
- Data safety: collection = "transmitting data from your app off a user's device", including by libraries and SDKs; sharing = transfer to a third party (another app on the same device counts); service providers acting on your instructions are exempt from "shared"; ephemeral data (in memory only, kept no longer than the real-time request) is not shown but "using data to build advertising profiles or other user profiles cannot be treated as ephemeral"; "optional" only if all users can opt in/out; crash logs and diagnostics are separate data types and pseudonymous diagnostics with a device identifier must still be disclosed as "Diagnostics". — [Data safety help](https://support.google.com/googleplay/android-developer/answer/10787469) (fetch-tool paraphrase plus short quotes; the page does not discuss user-provided URLs)
- `REQUEST_INSTALL_PACKAGES`: limited to apps whose "core functionality must include: Sending or receiving app packages, AND Enabling user-initiated installation of app packages", requires a Permissions Declaration Form; invalid use includes "When the required task can be done with a less intrusive method." Read-only APK inspection is not addressed; apps that don't install should remove the permission. — [REQUEST_INSTALL_PACKAGES policy](https://support.google.com/googleplay/android-developer/answer/12085295)
- Device and Network Abuse: "We don't allow apps that interfere with, disrupt, damage, or access in an unauthorized manner the user's device"; no wording on link interception or browsers; flag `FLAG_SECURE` circumvention is banned ("facilitate or create workarounds to bypass the FLAG_SECURE settings in other apps"). — [Device and network abuse](https://support.google.com/googleplay/android-developer/answer/9888379)
- The local Google `play-policy-insights` skill (resources `goal_data_safety.md`, `goal_permissions_and_apis.md`, `common_mandates.md`) mentions crash-reporting SDKs under Data safety (line 136) but my grep hit nothing on browser role, `REQUEST_INSTALL_PACKAGES`, `HIDE_OVERLAY_WINDOWS` or impersonation. — android-skills 1.0.24, `play/play-policy-insights/resources/goal_data_safety.md`

### Inferences
- Declaring the app (target 37, minSdk 29) passes the 2026 target-API rule. The 16 KB rule applies if any dependency ships `.so` files (Firebase Crashlytics NDK reporter, Performance; AGP 9.1.1 satisfies packaging). Run `zipalign -c -P 16` on the release APK.
- Data safety for this app (my reading of the cited definitions, not Google advice): Crashlytics and Performance send crash logs and diagnostics off device, so declare "Crash logs" and "Diagnostics", collected, likely not shared (Firebase acting as a service provider), required (not optional unless you ship an opt-out), purpose "App functionality / Analytics" per the form. Host-name lookups through DoH resolvers and RDAP/short-link requests send data (hosts, possibly full URLs for short-link expansion) off the device to third parties; whether it is "ephemeral" depends on the third party's retention, which you do not control. The safest reading is to declare "Web browsing history"-like data (user-provided link/host) as collected and shared with the resolver/registry operators for app functionality, or restrict what is sent (host only, no path) and document the choice. The Play page I fetched does not address user-provided URLs, so mark this for a Play Console review.
- Not requesting `REQUEST_INSTALL_PACKAGES` is consistent with the policy: reading a manifest from a temp copy needs no install permission.
- Impersonation/deceptive-behaviour policy relevance for naming other brands (e.g. listing browsers or short-link services by name): policy text not fetched; use factual names, no logos or implied affiliation (my advice).

### Gaps
- Not retrieved: Play Integrity / "automatic protection" and installer check, Play App Signing requirement text, privacy-policy requirement text, Deceptive Behavior and Impersonation policies, the exact Google Play policy on browser/link-handling apps, Indonesia-specific local requirements beyond verification. Developer verification FAQ (what Play-registered apps must still do) not fetched. The 2026-11-01 extension is already past as of today (2026-11-29); not confirmed whether it was extended again.

## OWASP MASVS / MASTG (MASA)

### Takeaway
Only one cited tie-in: Google's tapjacking page maps to MASVS-PLATFORM. No MASVS/MASTG page was fetched, so item-level mapping is a gap.

### Cited Findings
- "OWASP category: MASVS-PLATFORM: Platform Interaction" for tapjacking. — [Tapjacking](https://developer.android.com/privacy-and-security/risks/tapjacking) (links to https://mas.owasp.org/MASVS/09-MASVS-PLATFORM)

### Inferences
- From memory (unverified, needs mas.owasp.org check): the relevant MASVS groups are MASVS-STORAGE (backup exclusion, no sensitive data in logs), MASVS-CRYPTO (Keystore, approved algorithms), MASVS-NETWORK (TLS, cleartext off), MASVS-PLATFORM (exported components, intents, overlays, clipboard), MASVS-CODE (updates, debuggable), MASVS-RESILIENCE (optional for this app), MASVS-PRIVACY.

### Gaps
- No MASVS 2.x/MASTG 2026 page fetched; MASA program details not checked.

## Unconfirmed / needs a second pass (consolidated)
1. `FLAG_ACTIVITY_REQUIRE_NON_BROWSER` / `REQUIRE_DEFAULT`, `getDataString()` vs `getData()`, `getReferrer()` trust, `<queries>` for browsers.
2. `taskAffinity`/StrandHogg/`launchMode`/`noHistory`/`excludeFromRecents` guidance; `memtagMode`, `allowNativeHeapPointerTagging`, `hasFragileUserData`, `localeConfig`.
3. Compose obscured-touch handling; `FLAG_SECURE` vs `setRecentsScreenshotEnabled`.
4. IME flags and Compose `KeyboardOptions`; notification lock-screen visibility; logging rules.
5. `setUnlockedDeviceRequired`, Direct Boot, DataStore recommendation, HMAC latency.
6. HTTP client comparison and DoH client considerations.
7. Play: Integrity/installer check, App Signing, privacy policy, Deceptive Behavior/Impersonation, browser-role policy, user-provided URL handling in Data safety.
8. MASVS/MASTG item mapping.
9. The Android 12 backup-restore page and the D2D OEM variance.
