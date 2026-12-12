# 14 · End-to-end flows
> Status: draft for review · Written 2026-12-03 · Applies to: `maestro/`, `_tools/e2e.sh`

The owner asked on 2026-12-03 for a Maestro plan with thorough flows. The build plan names no test tool. It asks for "End-to-end taps from WhatsApp, SMS, Gmail and Telegram on Android" on every release, and for a release checklist "in CI and on a real Android phone". This doc says how Maestro covers the parts of that a person can see, and lists every flow by id: the ones that run today and the ones each later slice must add. Where a check needs something Maestro cannot see (the clipboard, Recents, an overlay, the network, Logcat, the disk), the release table at the end says which other test owns it.

Tags: `[Plan]` required by the build plan · `[Our call]` our decision or inference · `[Verify]` not trusted until it has run.

## Rules

### E2E-1 · Run on our own machine, with Maestro's analytics off `[Our call]`
`_tools/e2e.sh <device serial>` installs the debug build (or the APK named in `E2E_APK`), makes Cgat the default browser, sets the app language to Indonesian and runs every flow in `maestro/flows/` on that one emulator or phone. It runs when the device tests do: before every release, and before merging a change to an activity, an entry point or a screen (QA-17). No workflow runs Maestro, on any trigger. The script sets `MAESTRO_CLI_NO_ANALYTICS`, `MAESTRO_CLI_ANALYSIS_NOTIFICATION_DISABLED` and `MAESTRO_DISABLE_UPDATE_CHECK`. Extra arguments go to `maestro test`, so `--include-tags=warning` runs one group. **Why:** hosted emulator runs proved expensive in a sibling project (QA-17), and Maestro's analytics can be switched on for every project on a machine, which would send details of these runs out.

### E2E-2 · Flows use reserved test names only `[Our call]`
Every link in a flow uses a name reserved for testing: `example.com`, `example.net`, `example.org`, or a name under `.example`, `.test` or `.invalid`. No flow uses a host from the engine corpus, a real brand or a real short-link service. **Why:** TEST-9; a flow that reaches a real browser must not open a real site, and a reserved name can never be registered. **Source:** [RFC 2606](https://www.rfc-editor.org/rfc/rfc2606), [RFC 6761](https://www.rfc-editor.org/rfc/rfc6761)

### E2E-3 · One flow per journey; ids never change `[Our call]`
A flow file is `maestro/flows/e2eNN-short-name.yaml`, and its `name:` starts with its id (`E2E-02 …`). An id is never renumbered or reused; a dropped flow keeps its row below, marked dropped. Each flow carries tags for its group (`router`, `warning`, `home`, `look`) so one group can run alone. Flows do not depend on each other or on their order. **Why:** the same reason as TEST-2: a failure report names a flow that still means the same thing next month.

### E2E-4 · Flows read Indonesian `[Plan]` `[Our call]`
The script sets the app language with `cmd locale set-app-locales id.sndirian.cgat --locales id`, and flows assert the Indonesian strings, the default language. English is checked by the screen tests (QA-11). Maestro has no command to change the language. **Why:** Indonesian is what most people see, and asserting real text also catches a missing or wrong string.

### E2E-5 · No `clearState` inside a flow `[Our call]`
On Android `clearState` runs `pm clear`, which also wipes the app language the script set (checked 2026-12-03: the next four flows saw English and failed). A flow that needs a fresh install, such as first launch, is tagged `fresh`, and the script runs each `fresh` flow on its own after clearing the app's data and setting the language again. That part of the script is written with the first `fresh` flow (STRUCT-13).

### E2E-6 · A screen is not done until its flows pass `[Our call]`
A change that adds or changes an activity, an entry point or a screen adds or updates its rows in the catalog and its flow files in the same change, and the author runs `_tools/e2e.sh` before merging (QA-17). Flows check what a person sees. Logic stays in the lowest test that can reach it (STRUCT-6), so a flow never tests a rule the engine or a ViewModel test already covers; it tests that the rule reaches the screen.

### E2E-7 · Leave the device as it was `[Our call]`
The script records the default browser, night mode, auto-rotate, the screen rotation and Cgat's app language before it installs anything, and puts them back on exit, failed run included; one failed restore step does not skip the rest. It force-stops Cgat last, so no warning keeps a test link. Two things stay behind: the last test link copied to the clipboard (adb cannot clear it on a stock phone) and Maestro's driver apps. A flow that turns the screen or changes a setting also undoes it in `onFlowComplete`. The run fails when Cgat crashed during it (a count from the crash log, no stack trace printed), because a flow that ends on `assertNotVisible` passes after a crash too. **Why:** the same script runs on the owner's own phone.

## Setup

```sh
_tools/e2e.sh emulator-5580                           # every flow
_tools/e2e.sh emulator-5580 --include-tags=warning    # one group
E2E_APK=<apk> _tools/e2e.sh <serial>                  # a prebuilt APK, installed with adb and no Gradle
```

Gradle beside a running emulator can run out of memory on a machine with limited RAM, so build the APKs first with every emulator stopped, then start the emulator and pass the APK in `E2E_APK`. Without `E2E_APK` the script refuses to run while any emulator is up. To run the flows on the release build, sign it with the local debug key for the test (`apksigner sign --ks ~/.android/debug.keystore …`) and run it on a phone: release builds carry ARM libraries only, so on the x86_64 emulator every link would end as "can't check" and the flows would pass without the engine.

On an emulator the script first sends an SMS from 555-1234 through the emulator console for E2E-32; on a phone it adds `--exclude-tags=sms`.

The emulator used so far is `maestro_ci_35` (API 35, Google APIs, Chrome, Google Messages and Files), started read-only so the run leaves the image unchanged. Two runs can share it only if both start it read-only and on different ports; the command below uses port 5580:

```sh
$ANDROID_HOME/emulator/emulator -avd maestro_ci_35 -read-only -port 5580 -no-window -no-audio -no-boot-anim -no-snapshot
```

Maestro 2.10.0 is installed in `~/.maestro`. Reports and screenshots go to `~/.maestro/tests/` unless `--test-output-dir` says otherwise. Maestro installs its own driver apps on the device for the run.

## Catalog

Status: **Runs** means the flow exists and passed. On 2026-12-04 all 12 current flows, E2E-14 included, passed on the API 35 emulator (66 seconds). On 2026-12-03 the 11 before it passed there in 62 seconds, with the device state checked afterwards. Earlier versions of them passed three runs in a row there (53 to 58 seconds) and once at font scale 2.0, and the first nine passed on a low-end arm64 phone (API 37) on both the debug build and the R8 release build; the phone has not run the current versions yet. **Runs in part** means the flow checks what exists today and the row says what waits. **Waits** names the slice that must exist first.

### The router and the "can't check" warning

| ID | Journey and what the flow checks | Rules | Status |
|---|---|---|---|
| E2E-01 | The launcher opens home: the name and the tagline in Indonesian | UI-6 | Runs |
| E2E-02 | A tapped link the engine cannot check ends on the warning: "Hati-hati · Cgat", title, body, the advice, "Jangan buka", "Salin link", and no "Open anyway" in any wording | SEC-3, SEC-20 | Runs |
| E2E-03 | From home, a link, then "Jangan buka": the warning closes and home is back | SEC-9 | Runs |
| E2E-04 | "Salin link" keeps the warning open and reads "Link disalin" for 2 seconds, then "Salin link" again. Maestro cannot read the system clipboard, so the copied text and the sensitive flag are a device test (PRIV-9) | PRIV-9 | Runs |
| E2E-05 | Turning the phone keeps the warning, and "Salin link" still shows, which it does only while the ViewModel holds the link | PRIV-1, LEAK-7 | Runs |
| E2E-06 | A warning left behind Home, home opened, then a second link: one Back returns to home, so no older warning waits underneath. The warning shows no address, so which link it holds is `RouterActivityTest`'s check | SEC-9 | Runs |
| E2E-07 | An `http` link goes through the router like an `https` one. A placeholder until the engine gives a safe verdict: today every link ends on the warning, so the flow passes whether `http` is refused or not. It then gains a control, the same safe test host over `https`, that forwards | SEC-2 | Runs |
| E2E-08 | A link over 8 KB ends as "can't check" with no "Open anyway". A placeholder like E2E-07: it gains a control, the same safe test host under the cap, that forwards | SEC-2 | Runs |
| E2E-09 | The warning in dark mode, saved as a screenshot for review. Until the owner decides on a dark theme (doc 09) the screen stays light, with dark bar icons | UI-12 | Runs |
| E2E-42 | Opening Cgat from the launcher while a warning waits shows home, never the warning: the warning has its own task | SEC-8, SEC-9 | Runs |

### Verdicts

These need the engine's checks, forwarding (SEC-3, SEC-4) and a way to make a reserved name safe, suspicious or dangerous (decision 1 below).

| ID | Journey and what the flow checks | Rules | Status |
|---|---|---|---|
| E2E-10 | A safe link on a well-known test site opens in the chosen browser, and no Cgat screen appears | PERF-6, SEC-3, SEC-4 | Waits: engine checks, forwarding, test list |
| E2E-11 | A suspicious link shows the warning: "Kembali" is the main button, reasons in plain words, strongest first, and "Open anyway" is disabled for 2 seconds, then works | SEC-11 | Waits: same |
| E2E-12 | "Open anyway" opens the link once; the same link tapped again warns again | Plan: one-time choice | Waits: same |
| E2E-13 | Ticking "Percayai situs ini" before "Open anyway": the next tap on that site opens with no warning | ARCH-13 | Waits: same, trusted list |
| E2E-14 | A dangerous link shows the block screen: no "Open anyway", no trust box, the address as it looks and as it really is (`xn--`), "Tanya keluarga" and "Sudah terlanjur klik?". Today's flow uses the one dangerous link the engine knows, a host with a broken `xn--` label (TEST-3): "Berbahaya · Cgat", the block title, "Jangan teruskan pesan yang berisi link ini.", "Dicek di HP ini oleh Cgat", no "Salin link", and "Tutup" back to home | UI-18, SEC-3 | Runs in part. The address waits for the engine's reply format; the two buttons are not on the redesign's block screen |
| E2E-15 | A lookalike of a test brand written with other letters is blocked, and both forms of its address show | UI-18 | Waits: same, test brand |
| E2E-16 | A trusted test site that a list update then blocks is blocked on the next tap | Plan: remembered domains | Waits: same, debug list update |

### The checking sheet and lookups

These need the lookups and a local stand-in for the outside services (decision 2 below).

| ID | Journey and what the flow checks | Rules | Status |
|---|---|---|---|
| E2E-17 | A check slower than 300 ms shows the sheet, with each row named as it finishes | Plan: checking sheet, UI-14 | Waits: lookups, stand-in |
| E2E-18 | "Batal" on the sheet cancels, and nothing opens | Plan | Waits: same |
| E2E-19 | In airplane mode the sheet moves on within 3 seconds and shows "Umur tidak diketahui" | Plan: 3-second limit | Waits: same |
| E2E-20 | "Simpan sebagai situs tepercaya kalau lolos semua cek" is ticked by default; unticked, the next tap checks again | Plan: remembered domains | Waits: same |
| E2E-21 | Automatic lookups off, a short link: "Tujuan link ini tersembunyi", then "Lihat tujuan", then "Link ini menuju" and "Buka tujuan" | Plan: short links, SEC-18 | Waits: same |
| E2E-22 | A short-link service that shows its own page: "Tujuan tidak bisa dilihat" with "Kembali" and "Tetap buka sekali ini" | Plan | Waits: same |
| E2E-23 | A short link that leads to a dangerous test site ends on the block screen | Plan | Waits: same |

### First launch and the browser role

All tagged `fresh` (E2E-5).

| ID | Journey and what the flow checks | Rules | Status |
|---|---|---|---|
| E2E-24 | First launch says "Cgat oleh Sndirian"; becoming the default browser shows the system dialog; accepting leads to "Choose the browser"; picking Chrome ends on home showing protection on | SEC-6 | Waits: first launch |
| E2E-25 | Refusing the role opens the system default-apps screen with the one-line explanation | SEC-6 | Waits: same |
| E2E-26 | First launch shows the reports switch off and the automatic-lookups switch with its explanation | FIRE-9 | Waits: same |
| E2E-27 | Another browser takes the role (set by the script): home says protection is off, and its restore button brings the role back. The watchdog notice is a device test (WorkManager) | SEC-6 | Waits: same, home status |

### Settings and Privasi

| ID | Journey and what the flow checks | Rules | Status |
|---|---|---|---|
| E2E-28 | "Open safe links in" lists the browsers with "Ask every time"; with "Ask every time" the chooser never lists Cgat | SEC-4, SEC-5 | Waits: settings, forwarding |
| E2E-29 | "Ingat situs yang sudah dicek" off, "Hapus ingatan" and "Hapus semua" each empty the trusted list; Privasi shows a count and no site names | PRIV-1, ARCH-13 | Waits: settings, trusted list |
| E2E-30 | Turning automatic lookups off empties the trusted list, and the next short link shows "Tujuan link ini tersembunyi" | Plan | Waits: same, lookups |
| E2E-31 | "Kirim laporan error dan performa" is off by default and can be switched on and off; the network side is QA-7's | FIRE-9 | Waits: settings |

### Other ways in

| ID | Journey and what the flow checks | Rules | Status |
|---|---|---|---|
| E2E-32 | A link in an SMS, tapped in Google Messages, reaches Cgat, and "Jangan buka" returns to the message. The script sends the SMS through the emulator console first, so this one runs on an emulator only | Plan: taps from SMS | Runs |
| E2E-33 | A message shared from Google Messages to Cgat gets its links checked | SEC-2 | Waits: share entry |
| E2E-34 | Selecting text with a link in Google Messages offers Cgat in the selection menu and checks it | SEC-2 | Waits: selected-text entry |
| E2E-35 | An APK opened from Files shows "Ini aplikasi, bukan undangan atau foto", the app's real name and its risky permissions, offers no install, and says "Cgat tidak bisa memastikan aplikasi ini aman" for what it does not flag. The script copies a test APK to Download first | SEC-15 | Waits: APK entry |

### Help, contacts and sharing

| ID | Journey and what the flow checks | Rules | Status |
|---|---|---|---|
| E2E-36 | "Sudah terlanjur klik?" opens from home and from every warning and block screen | Plan | Waits: help screen |
| E2E-37 | Official contacts open from home and from a screen that names a test brand | Plan | Waits: contacts screen |
| E2E-38 | "Tanya keluarga" opens the share sheet with text only, no image | PRIV-19 | Waits: block screen |
| E2E-39 | "Cara kerja Cgat" opens from every warning and block screen | Plan | Waits: help screen |

### How every screen looks

| ID | Journey and what the flow checks | Rules | Status |
|---|---|---|---|
| E2E-40 | Every screen at the largest font size on a narrow device: nothing is cut off and every button can be reached by scrolling. The script sets `font_scale` and puts it back, since Maestro has no command for it | UI-15 | Waits: the redesign |
| E2E-41 | Every screen in dark mode, saved as screenshots (E2E-09 does the warning today) | UI-12 | Waits: the redesign |

## The plan's release checklist, mapped

| Plan item | Who checks it |
|---|---|
| Taps from WhatsApp, SMS, Gmail and Telegram reach Cgat and safe links open in the chosen browser | SMS: E2E-32 on the emulator. WhatsApp, Gmail and Telegram (in-app browser on and off): by hand on the phone, because they need real accounts (decision 3) |
| Network: the proxy sees only list hosts and listed lookup hosts | QA-7's proxy session; the flows tagged `session` (E2E-10, 11, 14, 21) drive the taps; E2E-14 gets that tag once it shows the address |
| Logs: no line from Cgat's process | QA-3's Logcat test, run during that same session |
| Disk, backup | Rooted-phone and backup tests (PRIV-5, SEC-16) |
| Recents: no entry or thumbnail after a block screen | Device test with `dumpsys activity recents`; Maestro has no key for Recents |
| Overlay: touches ignored, "Open anyway" dead for 2 seconds | SEC-10's device test with a test overlay; E2E-11 checks the 2 seconds without one |
| Intent abuse | Device test in `:androidApp`; Maestro can only send a plain link |
| Lookups only on a tap when automatic lookups are off | E2E-21 and E2E-30, with QA-7 for what is sent |
| Crash reports carry no link | FIRE tests (doc 07) |
| Build checks, Data safety form | CI gates (doc 10) and the Play checklist (doc 11) |

## Open questions

Open decisions:
1. **A test list for debug builds.** Flows E2E-10 to E2E-16 need reserved names that the engine treats as safe, suspicious or dangerous, and a test brand. Our proposal: a small list built from reserved names, signed with a test key that only debug builds trust, kept in `androidApp/src/debug/`. Release builds would never contain the key, and QA-5 would fail a release that did. It adds a second trust path in debug builds only.
2. **A local stand-in for the outside services.** Flows E2E-17 to E2E-23 and E2E-30 would otherwise contact the real short-link services, DNS services and registries. Our proposal: debug builds point the lookup hosts at a small server on the host machine (the emulator reaches it at `10.0.2.2`), the same one QA-7's proxy session uses.
3. **Which taps stay manual.** WhatsApp, Gmail and Telegram need signed-in accounts on the test phone, so we propose checking them by hand on every release, with SMS automated on the emulator.

Verify:
- The `name:` header key is not shown on the Maestro docs pages read so far; it works here on Maestro 2.10.0.
- The package names of the driver apps Maestro installs on the device, so the owner knows what to remove from a personal phone after a run.

Checked on 2026-12-03 on the API 35 emulator:
- With Cgat holding the browser role (`cmd role add-role-holder`), `openLink` delivered every test link to `RouterActivity`, with strict intent matching on.
- A 9 KB link sent by `openLink` reached the router and ended on the warning.
- `clearState` cleared the per-app language (E2E-5).
- The script put Chrome back as the default browser and night mode back to off after a failed run and after a passing one.
- Google Messages on the read-only image asks once per boot whether to sign in; E2E-32 taps "Use Messages without an account" when it shows. It shows "Tap to load preview" under a link and fetches nothing by itself. The SMS notification also has an "Open link" button.
- At font scale 2.0 the warning's title, body and both buttons still fit on the screen without scrolling. (Superseded 2026-12-04: the redesigned screens have a pinned action bar; at 2.0 in landscape the body scrolls under it, checked on emulator-5580.)
- After "Salin link", Android's clipboard preview shows dots instead of the link, so the sensitive flag (PRIV-9) reaches the screen. The preview stays a few seconds and can sit over the next flow's screen.

Checked on 2026-12-03 on the low-end arm64 phone (API 37, Chrome the default browser before the run):
- `openLink` reached Cgat once the script made it the default browser, and the script put Chrome and night mode back afterwards.
- The R8 release build passed the same nine flows. The system log showed `libcgat_engine.so` loading from the APK and no "No implementation found" line for the JNI method, so R8 kept the native binding. The flows alone cannot show that, because an engine that fails to load also ends on "can't check" (SEC-20).

## Sources

- Build plan (not in this repository): "Testing and red-teaming" and "Release checklist"
- Maestro docs: [commands](https://docs.maestro.dev/reference/commands-available), [selectors](https://docs.maestro.dev/reference/selectors/core-selectors.md), [hooks](https://docs.maestro.dev/maestro-flows/flow-control-and-logic/hooks.md), [workspace configuration](https://docs.maestro.dev/reference/workspace-configuration.md), [environment variables](https://docs.maestro.dev/maestro-cli/environment-variables.md), [killApp](https://docs.maestro.dev/reference/commands-available/killapp.md), [clearState](https://docs.maestro.dev/reference/commands-available/clearstate.md)
