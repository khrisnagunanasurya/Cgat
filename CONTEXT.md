# Cgat - where the project stands and how to work in it

## Where it stands

- The first slice of the structure is built: `:shared` and `:androidApp` sit in their packages, with one screen (home), the two string files, the locked manifest settings and warnings as errors. The rule docs are in `_shared/` with the engine test corpus.
- The engine side exists as a thin slice (2026-12-03): `rust/` with `cgat-core` (the entry rules and the WHATWG parse through `url` 2.5.9, held to the WPT files and `parser.tsv`; every link still ends in an error code, except a host with a broken `xn--` label, which is blocked since 2026-12-04) and `cgat-ffi` (one C export and the JNI shim), and `:engine` with the cargo task and `Engine.kt`. The owner chose hand-written JNI (RUST-1). The corpus is in `rust/testdata/engine/`.
- The gates exist (2026-12-03): lint with warnings as errors, `checkBannedCalls`, `checkDeniedDependencies`, `checkManifest` with three allowlist files in `androidApp/`, and two host-only CI workflows. A new permission, provider or exported component fails the build until its allowlist line is added on purpose.
- The router and the verdict activity exist as a thin slice (2026-12-03): `RouterActivity` reads the link, asks the engine and always ends on `VerdictActivity`: the "can't check" warning with "Jangan buka" and "Salin link", or, for a host with a broken `xn--` label, the block screen with only "Tutup". Nothing is forwarded yet, because the engine returns no safe verdict and no address. `RouteDecisionTest` runs on the JVM; `RouterActivityTest` and `EngineTest` are device tests and passed on an API 37 arm64 phone.
- The redesign ("Palang", approved 2026-12-04; the mockup is not public) is in Compose for those two screens: the light theme, Plus Jakarta Sans and the shared action buttons are in `shared/…/ui/theme` and `ui/components`. Home and every other screen on the mockup are not translated yet; Home's three states wait for forwarding and the blocklist.
- Not built yet: the link checks themselves, forwarding to a browser, the settings, the overlay protection on the warning (SEC-10, SEC-12), `:benchmark` and the entry activities.
- `_shared/` is a draft the owner is still reviewing. Its rules are the working rules, but the open items in [_shared/README.md](_shared/README.md) and the open decisions in docs 12 and 13 are undecided. If a task depends on one of them, ask before building it: in a Discussion, or in the issue the task comes from.
- The build plan lives outside the repo; the docs in `_shared/` quote what they need from it.

## How to work here

- The code folders (`androidApp/`, `shared/`, `engine/`, `rust/`) carry no `CONTEXT.md` of their own, unlike the repo root and `_tools/`: their contracts are the docs in `_shared/`, and doc 13 says which rule owns which path, so each rule keeps one home.
- Build the smallest thing that satisfies the rule. Create a folder with its first real file, never as a placeholder (STRUCT-13).
- A test sits at the same path as the file it tests (STRUCT-5). Logic goes in the lowest place that can test it without a device: Rust core, then `commonMain`, then `androidMain`, then `:androidApp` (STRUCT-6). Write fakes (`Fake…` in a `testing` package), not mocks.
- When a doc and the code disagree, stop and say so; fix the doc in the same change if the code is right.
- When something a doc marks `[Verify]` gets checked, update the doc with the result and drop the tag.
- A decision the owner makes goes into the doc that owns it, and its row leaves the open list in [_shared/README.md](_shared/README.md).
- The blocklist itself is not in this repository. The current intent is to build and publish it from a separate public one; only the engine that reads it and its test data live here.
- Screens are designed in a mockup first, then translated to Compose; the mockup is a starting point, not a spec.
- Only the owner merges. Outside contributors send pull requests from forks. CI runs two host-only jobs, `android` and `rust`, and both must pass. The owner runs the device tests and the Maestro flows (QA-17) before merging a change to an activity, a worker or a screen.
