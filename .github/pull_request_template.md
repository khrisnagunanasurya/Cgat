## What and why

<!-- What does this change, and why? -->

Fixes #

## How I tested

<!-- The commands you ran (see _tools/CONTEXT.md). For a UI change, also the phone or emulator and the Android version. -->

## Screenshots

<!-- For a UI change: before and after, with no real links in them. Delete this section otherwise. -->

## Checklist

- [ ] No link, host or typed text is logged, stored, or put in an exception message or crash key, debug builds included (PRIV-1).
- [ ] Text on screen comes from `composeResources`, Indonesian in `values/` and English in `values-en/` (UI-6).
- [ ] Engine test cases are new rows; no id was renumbered or reused (TEST-1, TEST-2).
- [ ] If this changes an activity, a worker or a screen: I know the maintainer runs the device tests and Maestro flows before merging (QA-17). I ran them myself: yes / no
- [ ] Commits follow `type(scope): summary` and cite rule IDs.
- [ ] I have read and tested every line, and I can explain it. AI wrote these parts (or "none"):

## New or upgraded dependency

<!-- Delete this section if the pull request adds or upgrades no library, plugin or crate. -->

Measured case (BUILD-13):

- What it replaces, and why a few lines of our own code won't do:
- Release APK size change (APK Analyzer):
- What it runs at process start (content providers, initializers, static init):
- Permissions and transitive dependencies it adds:

Vetting (QA-16):

- Coordinates and maintainer match the official repository:
- Signatures or provenance:
- Publish date of this version:
- Install or build scripts (a Gradle plugin's applied code, a crate's `build.rs`, proc macros):
- What it runs at start and what it contacts (static look):
- For a crate: `cargo deny` and `cargo vet` pass (RUST-19):
