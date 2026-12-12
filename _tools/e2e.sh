#!/usr/bin/env bash
# Runs the Maestro flows (doc 14) on one local emulator or phone. Never in CI (QA-17).
# Usage: _tools/e2e.sh <device serial> [more `maestro test` options, such as --include-tags=warning]
# E2E_APK=<path> installs that APK instead of the debug build, such as a release build signed for testing.
set -euo pipefail
serial=${1:?usage: _tools/e2e.sh <device serial> [maestro test options]}
shift
cd "$(dirname "$0")/.."

# Nothing about the project leaves this machine (QA-17).
export MAESTRO_CLI_NO_ANALYTICS=true MAESTRO_CLI_ANALYSIS_NOTIFICATION_DISABLED=true MAESTRO_DISABLE_UPDATE_CHECK=true
sdk_adb="${ANDROID_HOME:-$HOME/Android/Sdk}/platform-tools/adb"
adb() { "$sdk_adb" -s "$serial" "$@"; }
get() { adb shell "$@" | tr -d '\r'; }
app=id.sndirian.cgat
role=android.app.role.BROWSER

# What the flows change, read before the install: installing can hand Cgat the browser role on a device with none.
browser=$(get cmd role get-role-holders "$role")
night=$(get cmd uimode night | awk '{print $3}')
auto_rotate=$(get settings get system accelerometer_rotation)
rotation=$(get settings get system user_rotation)
locales=$(get cmd locale get-app-locales "$app" 2>/dev/null | sed -n 's/.*\[\(.*\)\].*/\1/p' || true)

put_setting() { # `settings get` prints null for a key never set
    if [ "$2" = null ]; then adb shell settings delete system "$1" >/dev/null
    else adb shell settings put system "$1" "$2"; fi
}
restore() {
    local status=$?
    set +e # one failed step must not skip the rest
    adb shell am force-stop "$app" # closes a warning that still holds a test link
    if [ -n "$browser" ]; then adb shell cmd role add-role-holder "$role" "$browser"
    else adb shell cmd role remove-role-holder "$role" "$app"; fi
    adb shell cmd uimode night "$night" >/dev/null
    put_setting accelerometer_rotation "$auto_rotate"
    put_setting user_rotation "$rotation"
    adb shell cmd locale set-app-locales "$app" ${locales:+--locales "$locales"}
    exit "$status"
}
trap restore EXIT

if [ -n "${E2E_APK:-}" ]; then adb install -r "$E2E_APK" >/dev/null
elif "$sdk_adb" devices | grep -q '^emulator-'; then
    # Gradle beside an emulator has run out of memory (doc 14, Setup).
    echo "e2e: an emulator is running; build with every emulator stopped, then pass E2E_APK" >&2
    exit 1
else ANDROID_SERIAL=$serial ./gradlew -q :androidApp:installDebug; fi

adb shell input keyevent KEYCODE_WAKEUP
adb shell wm dismiss-keyguard
adb shell cmd role add-role-holder "$role" "$app" # a link a flow opens reaches Cgat, as it does for a person
adb shell cmd locale set-app-locales "$app" --locales id # flows read Indonesian, the default language (E2E-4)
# E2E-32 taps a link in an SMS, and only an emulator's console can deliver one.
if [[ $serial == emulator-* ]]; then adb emu sms send 5551234 "Cek paket kamu: https://example.com/e2e-32" >/dev/null
else set -- --exclude-tags=sms "$@"; fi

since=$(get date +%s).000
maestro test --udid "$serial" "$@" maestro/
# A crash on Jangan buka, Tutup or Back still passes a flow that ends on assertNotVisible. Counts only; no stack trace printed.
crashes=$(adb logcat -b crash -d -T "$since" | grep -cF -e "Process: $app, " -e ">>> $app <<<" || true)
if [ "$crashes" != 0 ]; then
    echo "e2e: $app crashed $crashes times during the run (adb logcat -b crash)" >&2
    exit 1
fi
