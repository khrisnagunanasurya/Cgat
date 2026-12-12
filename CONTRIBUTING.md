# Contributing to Cgat

Thanks for helping. Cgat has one maintainer, [khrisnagunanasurya](https://github.com/khrisnagunanasurya), who reviews and merges every pull request. This file says how to get a change in without wasted work on either side.

## Language

- Issues and Discussions: Indonesian or English.
- Code, comments, commit messages and pull requests: English.
- Text on screen comes in both languages, Indonesian first (UI-6).

## Before you start

- **A bug fix** needs an issue. Find the existing one or open it, then send a pull request that says `Fixes #<number>`.
- **Anything bigger** (a new check, a new screen, a new dependency, a change to a rule in `_shared/`) starts as an issue or an [Ideas discussion](https://github.com/khrisnagunanasurya/Cgat/discussions/categories/ideas). Wait for a yes before you write the code, so you don't build something that can't merge.
- **A wrong verdict** (Cgat warned about a safe site or let a scam through) goes in the "Wrong verdict" issue form, with the domain only.
- **A vulnerability** never goes in an issue. Follow [SECURITY.md](SECURITY.md).

## Workflow

1. Fork the repository and create a branch from `main`.
2. Make the change. [`_shared/13-project-structure.md`](_shared/13-project-structure.md) says where each file and test goes.
3. Run the checks for the parts you touched (see [Tests](#tests)).
4. Open a pull request against `main` and fill in the template.
5. To catch up with `main`, rebase your branch on it instead of merging `main` into it.

Two CI checks must pass on every pull request: `android` and `rust`. Only the maintainer can merge, and review can take a few days.

## Commits

- Write the summary line as `type(scope): summary`, for example `fix(engine): reject an empty host label` or `docs(privacy): say where a link may live`. Common types are `feat`, `fix`, `test`, `docs`, `refactor`, `build` and `ci`.
- Keep one logical change per commit.
- Cite the rule ID (`PRIV-1`, `TEST-2`) in the commit or the code comment instead of restating the rule.

## Rules that are easy to break

Read [Rules that are easy to break](AGENTS.md#rules-that-are-easy-to-break) in `AGENTS.md` before your first change, and the doc in [`_shared/`](_shared/README.md) that owns the area you are changing. These are the ones new contributors break first:

- **A link is never written anywhere** (PRIV-1). No log line, `println`, exception message, file, database or crash key may hold a link, a host or typed text, debug builds included. Errors are codes.
- **No new library without a measured case** (BUILD-13) and the vetting in QA-16. The pull request template has a section for both.
- **Engine test cases are rows, and ids never change** (TEST-1, TEST-2). Add a row, not a test function, and never renumber or reuse an id.
- **Text on screen comes from `composeResources`** (UI-6), Indonesian in `values/` and English in `values-en/`, never a string literal in a composable.
- **Nobody opens a scam link** (TEST-9). `rust/testdata/` holds real scam links. Read those files as text only, never open, fetch, resolve or probe a host from them, and run any Python that reads them with `python3 -I`.

## Tests

[`_tools/CONTEXT.md`](_tools/CONTEXT.md) lists every build, test and gate command. At least run:

- for a change under `rust/`: `cargo test --locked`, clippy and rustfmt, and for a crate change `cargo deny` and `cargo vet` (RUST-19);
- for a Kotlin change: the JVM tests and the Gradle gates CI runs.

CI runs host checks only and never starts an emulator (QA-17). The maintainer runs the device tests and the Maestro flows in `maestro/` on a local device before every release and before merging a change to an activity, a worker or a screen. A pull request like that may wait for this step after CI passes. If you ran them yourself, say so in the pull request.

## AI-assisted pull requests

They are welcome. Cgat itself is built with AI coding agents, and `AGENTS.md` is the rule file they read. Before you send one:

- read every line and make sure you can explain it in review;
- run the tests yourself;
- say in the pull request which parts an AI wrote, and write the description yourself.

## Licence

There is no CLA: by sending a contribution, you agree that it is licensed under the [Mozilla Public License 2.0](LICENSE), the licence of this repository.

## Code of conduct

Everyone in the project follows the [Code of Conduct](CODE_OF_CONDUCT.md).
