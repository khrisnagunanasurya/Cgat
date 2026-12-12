# _tools - the commands that build, test and check Cgat

Run every command from the repository root unless it says otherwise. `e2e.sh` here runs the Maestro flows (doc 14).

```sh
./gradlew :androidApp:assembleDebug       # build the app
./gradlew :shared:testAndroidHostTest     # JVM tests for :shared
# the gates CI runs (doc 10); add -x :engine:cargoNdk on a machine without the NDK
./gradlew checkBannedCalls :androidApp:checkDeniedDependencies :androidApp:checkManifest :androidApp:lintRelease
```

```sh
./gradlew :androidApp:assembleRelease             # R8 and resource shrinking on
./gradlew :androidApp:testDebugUnitTest           # JVM tests for :androidApp (the route decision)
./gradlew :shared:connectedAndroidDeviceTest      # local only, needs a device (QA-17)
./gradlew :androidApp:connectedDebugAndroidTest   # local only
_tools/e2e.sh <device serial>                     # the Maestro flows, local only (doc 14)
E2E_APK=<apk> _tools/e2e.sh <emulator serial>     # beside an emulator: build first with it stopped, no Gradle here
```

```sh
cd rust && cargo test --locked            # every cargo command runs from rust/
cargo clippy --locked --all-targets -- -D warnings && cargo fmt --all --check
cargo deny --locked check && cargo vet --locked   # crate audits (RUST-19), also in CI
./gradlew :engine:connectedDebugAndroidTest   # local only, needs a device
```

Gradle runs `cargo ndk` itself (`:engine:cargoNdk`), so `cargo` must be on the PATH of the Gradle daemon: after installing Rust, run `./gradlew --stop` once.

Corpus format check (TEST-1, TEST-2). It runs offline and CI runs it too:

```sh
cd rust/testdata/engine && python3 -I -B scripts/verify/check1_format.py
```

The other scripts in `scripts/verify/` read the raw feeds from `$CORPUS_WORK/downloads/`, which are not in the repo; `rust/testdata/engine/VERIFICATION.md` describes them.

What a machine needs: Rust 1.100.1 with clippy, rustfmt and the three Android targets (`rust/rust-toolchain.toml` pins them, so `rustup` installs them on first use), cargo-ndk 4.1.2, NDK 30.0.16248370 (the version in `gradle/libs.versions.toml`), cargo-deny 0.22.2 and cargo-vet 0.10.3. cargo-audit and the dated nightly are not used yet.
