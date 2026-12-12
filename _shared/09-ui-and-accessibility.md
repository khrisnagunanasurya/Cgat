# 09 · UI and accessibility
> Status: draft for review · Researched 2026-11-29 · Applies to: `:shared` (`ui`, `composeResources`), Compose host activities in `:androidApp`

These are the platform rules every Cgat screen has to meet before any visual design is applied: edge-to-edge and back behaviour at targetSdk 37, Indonesian-first strings, the font pipeline, the Material 3 version we can rely on, and accessibility for people using TalkBack and the largest font size. The redesign builds on this doc; colours, layouts and visual direction are decided there.

## Rules

### UI-1 · Screens are Compose in `:shared`; activities only host them `[Google]` `[Our call]`
All UI lives in `shared/commonMain/ui`. `MainActivity` and `VerdictActivity` in `:androidApp` do window setup and call `setContent`; `VerdictActivity` is the one verdict activity and calls it only when a screen is needed (ARCH-1). The share, selected-text and APK entry activities hand their results to `VerdictActivity`, and `RouterActivity` has no UI. Where a common screen needs an Android-only piece (the manual-check field in PRIV-8, copying a link in PRIV-9), the composable takes it as a parameter, the pattern in ARCH-4. **Why:** Compose Multiplatform shares the screens with the later iOS app, and the window flags the warning screens need are Android APIs. **Source:** [Android KMP overview](https://developer.android.com/kotlin/multiplatform)

### UI-2 · Every Compose activity is edge-to-edge `[Google]`
Call `enableEdgeToEdge()` before `setContent` and set `android:windowSoftInputMode="adjustResize"`. **Why:** at targetSdk 36 and above the opt-out is "deprecated and disabled", so a screen that ignores insets draws under the system bars. **Source:** [Android 16 behavior changes](https://developer.android.com/about/versions/16/behavior-changes-16), Google `edge-to-edge` skill (local file, updated 2026-08-24)

### UI-3 · Take insets from `Scaffold`, pad everything else explicitly `[Google]` `[Verify]`
Screens use `Scaffold` and pass `innerPadding` to the content (as `contentPadding` for lists). Content outside a `Scaffold` uses `Modifier.safeDrawingPadding()`. Full-screen dialogs set `decorFitsSystemWindows = false`. For the keyboard, Google's skill prefers `Modifier.fitInside(WindowInsetsRulers.Ime.current)` over `imePadding()`. **Why:** the primary button on a warning screen must never sit under the navigation bar. Whether the inset APIs and the IME ruler compile in `commonMain` on Compose Multiplatform 1.12.2 is an inference in the notes. **Source:** Google `edge-to-edge` skill (local file)

### UI-4 · Back is handled by navigation, never by key events `[Google]` `[Verify]`
Do not override `onBackPressed` or listen for `KEYCODE_BACK`, and leave `enableOnBackInvokedCallback` at its default. In-app back goes through Navigation 3. On warning and block screens, system back does the same thing as the "Go back" button. **Why:** at targetSdk 36 and above predictive back is on by default and "`onBackPressed` is not called and `KeyEvent.KEYCODE_BACK` is not dispatched anymore". No source confirms that Navigation 3 on Compose Multiplatform gives predictive back with no extra code. **Source:** [Android 16 behavior changes](https://developer.android.com/about/versions/16/behavior-changes-16)

### UI-5 · No orientation or size locks; layouts must reflow `[Google]`
Do not set `screenOrientation`, `resizableActivity` or aspect-ratio limits. Every screen scrolls, constrains its content width on wide windows, and keeps its state in a ViewModel so rotation loses nothing. For the verdict screens that state includes the link on show: PRIV-1 in [05 · Privacy](05-privacy.md) names the verdict ViewModel as the one allowed place, until `VerdictActivity` finishes. **Why:** at targetSdk 37 these restrictions are ignored on displays of at least sw600dp, and rotation recreates the activity. **Source:** [Android 16 behavior changes](https://developer.android.com/about/versions/16/behavior-changes-16)

### UI-6 · Strings live in `composeResources`, Indonesian as the default `[JetBrains]` `[Plan]`
Indonesian goes in `composeResources/values/strings.xml`, English in `values-en/`. No user-visible text is hardcoded in a composable, including accessibility labels. Copy follows the plan: casual "kamu", no jargon. **Why:** an unmatched locale falls back to the unqualified folder, so every phone gets Indonesian unless it asks for English, and the default folder sidesteps the `in`/`id` qualifier question for app strings. **Source:** [Compose Multiplatform resources setup](https://kotlinlang.org/docs/multiplatform/compose-multiplatform-resources-setup.html), [Localize strings](https://kotlinlang.org/docs/multiplatform/compose-localize-strings.html)

### UI-7 · Android resources mirror the same two languages `[Google]` `[Verify]`
The few Android-side strings (app label, notification channel, the watchdog notice) use `res/values/` for Indonesian and `res/values-en/` for English. Always keep the unqualified folder. Where a qualifier for Indonesian is unavoidable (the locale config in UI-8), use `in`, the form in Google's own sample. **Why:** Android's legacy code for Indonesian is `in`; no source says how either Android or Compose resources treat `id` today. **Source:** [Per-app language preferences](https://developer.android.com/guide/topics/resources/app-languages), [Providing resources](https://developer.android.com/guide/topics/resources/providing-resources)

### UI-8 · Follow the system's per-app language; no in-app picker in v1 `[Google]` `[Our call]`
Declare `android:localeConfig` with a hand-written `locales_config.xml` listing `in` and `en`, so Android 13 and later show Cgat under Settings > Apps > Language. Below Android 13 the app follows the system language. Do not add AppCompat for this. **Why:** `generateLocaleConfig` only reads Android `res` folders, and the AppCompat route needs `AppCompatActivity` plus a service whose storage "causes a blocking read on the main thread". An in-app picker would use JetBrains' documented `LocalAppLocale` `expect`/`actual` workaround, which is extra code the plan does not ask for. **Source:** [Per-app language preferences](https://developer.android.com/guide/topics/resources/app-languages), [Manage local resource environment](https://kotlinlang.org/docs/multiplatform/compose-resource-environment.html)

### UI-9 · Plus Jakarta Sans ships in `composeResources/font` `[JetBrains]` `[Plan]`
The app ships the one variable file from google/fonts, `font/plus_jakarta_sans.ttf` (176,288 bytes, 79,198 compressed in the APK), for the three weights the redesign uses (400, 600, 700); the three static files would be 387,248 bytes (measured 2026-12-04, licence in `shared/OFL-PlusJakartaSans.txt`). Build `Typography` inside a `@Composable` function, because `Font(Res.font.…)` is composable. No downloadable fonts. **Why:** Compose Multiplatform supports TTF, OTF and variable fonts on all platforms, and a downloaded font would be a network request the plan does not list. **Source:** [Compose Multiplatform resources usage](https://kotlinlang.org/docs/multiplatform/compose-multiplatform-resources-usage.html)

### UI-10 · Build on plain Material 3; treat Expressive as unavailable `[JetBrains]` `[Verify]`
Use `MaterialTheme` from JetBrains Material 3 `1.12.0-alpha03` (based on AndroidX Material 3 `1.5.0-alpha22`) with our own colour scheme. Do not design around `MaterialExpressiveTheme` or Expressive components, and do not use dynamic colour. **Why:** no source confirms Expressive in the multiplatform artifact; `MotionScheme.expressive()` appears in JetBrains' API reference but AndroidX marks it experimental. Dynamic colour is not confirmed in common code, and the warning screens need fixed, tested contrast. **Source:** [Compose Multiplatform 1.12.0 release](https://github.com/JetBrains/compose-multiplatform/releases/tag/v1.12.0), [MotionScheme in the CMP API reference](https://kotlinlang.org/api/compose-multiplatform/material3/androidx.compose.material3/-motion-scheme/-companion/index.html)

### UI-11 · Every touch target is at least 48dp `[Google]`
Material buttons, icon buttons and list items already enforce it. A custom clickable element sets a 48dp minimum size, or uses `Modifier.minimumInteractiveComponentSize()` when it must look smaller. **Why:** Google recommends "a focusable area, or touch target size, of at least 48dpx48dp", and our audience includes older people on small low-end screens. **Source:** [Make apps more accessible](https://developer.android.com/guide/topics/ui/accessibility/apps), [Compose accessibility API defaults](https://developer.android.com/develop/ui/compose/accessibility/api-defaults)

### UI-12 · Contrast is measured, and status never rests on colour alone `[Google]` `[Plan]`
Text smaller than 18sp (or bold and smaller than 14sp) needs a contrast ratio of at least 4.5:1; all other text at least 3:1. Every status (safe, suspicious, dangerous, each row on the checking sheet) also has an icon and words. **Why:** the contrast numbers are Google's; the icon-and-words rule is the plan's, and the notes found no Google page for it. **Source:** [Make apps more accessible](https://developer.android.com/guide/topics/ui/accessibility/apps)

### UI-13 · Label by purpose, mark headings, describe state `[Google]`
`contentDescription` says what an element does, not how it looks, without the word "button", and is unique within a list. Decorative images pass `null`; `Text` needs none. Screen titles use `Modifier.semantics { heading() }`. Toggles and status rows set `stateDescription`. Clickable rows set `onClickLabel` and let `clickable` merge their children into one node. **Why:** these are the rules TalkBack output depends on. **Source:** [Make apps more accessible](https://developer.android.com/guide/topics/ui/accessibility/apps), [Compose semantics](https://developer.android.com/develop/ui/compose/accessibility/semantics), [API defaults](https://developer.android.com/develop/ui/compose/accessibility/api-defaults)

### UI-14 · The checking sheet announces each row once, politely `[Google]` `[Plan]`
Each check row is one merged semantics node whose result text carries `liveRegion = LiveRegionMode.Polite`, so TalkBack reads "Quad9: tidak ditandai" when the row finishes. Spinners and the 2-second "Open anyway" delay are never live regions; the button is disabled with a state description until it becomes tappable. Assertive is reserved (our call) for the verdict title when the sheet turns into a warning or block screen. **Why:** the plan requires TalkBack to announce each row as it changes; Google says to use Polite "in most cases", Assertive "sparingly", and no live region on content that updates frequently. The Compose Multiplatform 1.12.0 release notes list `LiveRegion` support among accessibility fixes that are mostly for iOS and web. **Source:** [Compose semantics](https://developer.android.com/develop/ui/compose/accessibility/semantics), [Compose Multiplatform 1.12.0 release](https://github.com/JetBrains/compose-multiplatform/releases/tag/v1.12.0)

### UI-15 · Layouts survive the largest font size `[Plan]` `[Our call]`
All text sizes are in `sp`. No text sits in a fixed-height container; rows wrap and screens scroll. We test at font scale 2.0, a number we chose because the notes found no Google page stating a required maximum. **Why:** the plan requires every screen to work at the largest font size, and Google's guidance is to "check that your app's layouts adapt correctly without breaking, overlapping, or hiding content". **Source:** [Scalable content](https://developer.android.com/develop/ui/compose/accessibility/scalable-content)

### UI-16 · Preview stateless screens from `commonMain` `[Google]`
Each `…Screen` composable has `@Preview` functions with sample state, including a font-scale 2.0 preview and a narrow-width preview. Previews never create a ViewModel. The tooling dependency stays on `androidRuntimeClasspath` and nowhere else: the template also had it as an `implementation` dependency of `androidMain`, which put two exported `PreviewActivity` entries in the release APK until the first build removed it (SEC-1). **Why:** previews from `commonMain` are supported, and Studio's preview renderer cannot instantiate a ViewModel. **Source:** [Android KMP overview](https://developer.android.com/kotlin/multiplatform), [Compose previews](https://developer.android.com/develop/ui/compose/tooling/previews), [Android KMP plugin](https://developer.android.com/kotlin/multiplatform/plugin)

### UI-17 · Accessibility is tested by machine and by hand `[Google]`
Device tests enable `enableAccessibilityChecks()` (needs `ui-test-junit4-accessibility`, Compose 1.8.0 or later, Android test rule only; doc 10's test table approves the artifact and its version). Before each release someone walks every screen with TalkBack on and with the font size at maximum, and runs Accessibility Scanner on the warning and block screens. **Why:** the automated checks cover contrast, touch-target size and traversal order; they do not judge whether the spoken text makes sense. **Source:** [Compose accessibility testing](https://developer.android.com/develop/ui/compose/accessibility/testing)

### UI-18 · Draw every address one way, from the engine's output `[Plan]` `[Our call]`
Every address on screen is a string the engine returned (RUST-3 in doc 08), never the incoming text. One shared composable draws it: one text style, wrapped in left-to-right isolation, never auto-linked, and middle-truncated so the registrable domain stays visible at any length. Details shows the `xn--` form; the block screen shows both forms, as the plan asks. **Why:** the block screen shows text an attacker chose. A right-to-left override, a 250-character host or a fallback font for letters Plus Jakarta Sans lacks can make the screen misstate the address it warns about. The plan asks for the address "as it looks and as it really is (xn--…)"; the isolation, the single style and the truncation are our call.

## Setup

```kotlin
// androidApp: every Compose host activity (VerdictActivity reaches setContent only when a screen is needed)
override fun onCreate(savedInstanceState: Bundle?) {
    enableEdgeToEdge()               // before setContent
    super.onCreate(savedInstanceState)
    setContent { /* screens from :shared */ }
}
```

```xml
<!-- androidApp/src/main/res/xml/locales_config.xml -->
<locale-config xmlns:android="http://schemas.android.com/apk/res/android">
    <locale android:name="in"/> <!-- Indonesian; "in" against "id" is in Open questions -->
    <locale android:name="en"/>
</locale-config>
<!-- AndroidManifest.xml: <application android:localeConfig="@xml/locales_config" ...> -->
```

```
shared/src/commonMain/composeResources/
├── values/strings.xml       Indonesian (default)
├── values-en/strings.xml    English
└── font/                    Plus Jakarta Sans (one variable file, or the weights in use)
```

```kotlin
// shared/commonMain/ui/theme: Font is composable, so Typography is too
@Composable
fun cgatTypography(): Typography {
    val family = FontFamily(
        Font(Res.font.plus_jakarta_sans, FontWeight.Normal),   // verify: file name and variable-axis weights
        Font(Res.font.plus_jakarta_sans, FontWeight.SemiBold),
    )
    return Typography(/* text styles in sp, set by the redesign */)
}

// a checking-sheet row: one node, polite announcement of the result
Row(Modifier.semantics(mergeDescendants = true) {}) {
    Icon(statusIcon, contentDescription = null)
    Text(checkName)
    Text(resultText, Modifier.semantics { liveRegion = LiveRegionMode.Polite })   // verify: read once per change inside a merged node
}
```

Text input and clipboard flags for the manual-check field (`KeyboardType.Uri`, no autocorrect, no keyboard learning) are privacy rules and sit in [05 · Privacy](05-privacy.md). Overlay and obscured-touch protection for the warning screens sits in [06 · Security](06-security.md).

## How we check it

| Rule | Check | When |
|---|---|---|
| UI-1 | `commonMain` compiles with no Android import, so an Android-only piece can only arrive as a parameter (ARCH-4's check) | Every build |
| UI-2, UI-3 | Device test or screenshot on a gesture-navigation and a three-button phone: primary button is above the navigation bar | None yet; manual before release |
| UI-4 | Manual: back gesture on every screen, including warning and block | Before release |
| UI-5 | Manual at 600dp and 840dp widths and in split screen; rotate on each screen. LEAK-7's device test (doc 04) covers rotation on a warning | Before release |
| UI-6 | Source scan for string literals in `Text(` calls under `ui/` | None yet |
| UI-7, UI-8 | Manual on Android 13+: set per-app language to English and back; on API 29: switch system language | Before release |
| UI-9 | APK Analyzer: font bytes in the release build | Before release |
| UI-11, UI-12 | `enableAccessibilityChecks()` in device tests; Accessibility Scanner on verdict screens | Every release |
| UI-13, UI-14 | Manual TalkBack walk-through with a script for the checking sheet | Every release |
| UI-15 | `@Preview(fontScale = 2f)` per screen; manual pass at the largest system font size | Every pull request that touches a screen; before release |
| UI-17 | CI device-test job | Every release |
| UI-18 | Screenshot or device test of the address composable with worst-case hosts (a right-to-left override, a 250-character host, letters the font lacks) at font scale 2.0: the registrable domain is visible, the order matches the engine's output, nothing is a link | None yet; every pull request that touches the composable |

## Open questions

### Changes to the plan
- UI-18: adds left-to-right isolation, one text style and middle truncation to every address. The plan asks only for the address as it looks and as it really is.
- UI-15: reads the plan's "largest font size" as font scale 2.0.
- UI-14: adds an assertive announcement for the verdict title. The plan asks only that TalkBack announces each row as it changes.

### Open decisions
- In-app language picker in v1, or system per-app language only (our call)? A picker means the `LocalAppLocale` workaround plus `LocaleManager`, and if the app ships as a bundle, language splits must be disabled (doc 03).
- Light and dark themes both in v1? `isSystemInDarkTheme()` works in common code; two themes double the contrast checks on every status colour. Until this is decided the app draws the redesign's light theme in both modes and sets the system bar icon colours itself (2026-12-04).
- Large screens: is a width-constrained phone layout enough for tablets and foldables in v1, or does the redesign include a two-pane layout (which brings Material 3 Adaptive)?
- Font-scale 2.0 as the test ceiling: accept, or pick the largest value on a specific reference phone?

### Verify in the first prototype build
- Do `composeResources` strings follow Android's per-app language setting on Android 13+ with a plain `ComponentActivity`? No source answers this. Test: set the per-app language to English in Settings and reopen each screen.
- `in` versus `id`: does `locales_config.xml` accept `id`, and does a `values-id` folder (if ever needed) resolve on API 29 and on a current phone?
- `WindowInsets.safeDrawing`, `Modifier.safeDrawingPadding()` and `WindowInsetsRulers.Ime` compile and behave in `commonMain` on Compose Multiplatform 1.12.2.
- Predictive back animation in Navigation 3 on Compose Multiplatform 1.12.2 without extra code.
- `stateDescription` and `minimumInteractiveComponentSize` compile in `commonMain` (`heading()` and `liveRegion` do, checked 2026-12-04); TalkBack reads a checking-sheet row once when its result changes.
- Variable-font weight rendering on an API 29 phone (it renders 400, 600 and 700 on API 35, checked 2026-12-04).
- `enableAccessibilityChecks()` works against screens that come from `:shared`, run from `:androidApp` device tests (common Compose tests cannot run as Android local tests).
- UI-18's mechanics: how the address composable isolates direction (Unicode isolate characters or a fixed text direction), and whether Compose's middle ellipsis can keep the registrable domain visible or we cut the string ourselves from what the engine returns.
- Android 17 changes for apps targeting 37 are in the platform table of [11 · Play compliance](11-play-compliance.md); confirm on the prototype that none of them changes insets, back or font scaling.

## Sources
- [Android 16 behavior changes for apps targeting 36](https://developer.android.com/about/versions/16/behavior-changes-16), [Android 17 behavior changes, all apps](https://developer.android.com/about/versions/17/behavior-changes-all)
- [Per-app language preferences](https://developer.android.com/guide/topics/resources/app-languages), [Providing resources](https://developer.android.com/guide/topics/resources/providing-resources)
- [Make apps more accessible](https://developer.android.com/guide/topics/ui/accessibility/apps), [Compose semantics](https://developer.android.com/develop/ui/compose/accessibility/semantics), [API defaults](https://developer.android.com/develop/ui/compose/accessibility/api-defaults), [accessibility testing](https://developer.android.com/develop/ui/compose/accessibility/testing), [scalable content](https://developer.android.com/develop/ui/compose/accessibility/scalable-content)
- [Compose previews](https://developer.android.com/develop/ui/compose/tooling/previews), [Android KMP overview](https://developer.android.com/kotlin/multiplatform), [Android KMP plugin](https://developer.android.com/kotlin/multiplatform/plugin)
- Compose Multiplatform: [resources setup](https://kotlinlang.org/docs/multiplatform/compose-multiplatform-resources-setup.html), [resources usage](https://kotlinlang.org/docs/multiplatform/compose-multiplatform-resources-usage.html), [localize strings](https://kotlinlang.org/docs/multiplatform/compose-localize-strings.html), [local resource environment](https://kotlinlang.org/docs/multiplatform/compose-resource-environment.html), [accessibility](https://kotlinlang.org/docs/multiplatform/compose-accessibility.html), [testing](https://kotlinlang.org/docs/multiplatform/compose-test.html), [1.12.0 release](https://github.com/JetBrains/compose-multiplatform/releases/tag/v1.12.0)
- Google `edge-to-edge` and `adaptive` skills (local files in the android-skills plugin, quoted in the notes)
- Quotes: `research_notes/Cgat Android foundation 2026/compose_ui_build_gaps.md` (sections 1 to 4, 8) and `kmp_architecture_build.md` (sections 9, 10).
