# Security policy

## Supported versions

Cgat is pre-release and has no published builds yet, so only the `main` branch gets fixes. Once releases start, only the latest release is supported.

## Reporting a vulnerability

Report it privately at **https://github.com/khrisnagunanasurya/Cgat/security/advisories/new** ("Report a vulnerability" on the Security tab). This is the only channel. Never report a vulnerability in a public issue, pull request or discussion.

Include:

- what you tested: the commit or build, the Android version and the phone;
- the steps that show the problem;
- what an attacker gains.

**Never paste a real victim's link.** A link from a real message can carry a name, a phone number, a password-reset token or a one-time code. Show the problem with a link you made yourself. If you must name a real scam site, write the domain only and break it with brackets (`contoh[.]com`) so no browser or mail client opens it.

## What happens next

Cgat has one maintainer, so treat these as targets:

- an acknowledgement within 14 days;
- a first assessment, including whether it is in scope, within 30 days;
- updates on the private advisory until the fix ships, then a published advisory that credits you, unless you'd rather not be named.

Please don't publish details until the fix is out, or until we agree on a date together.

## Scope

In scope:

- **The Android app** (`androidApp/`, `shared/`, `engine/`). For example: a tapped link that reaches a browser without being checked; a link or host written to a log, file, database or crash report (PRIV-1 in [_shared/05-privacy.md](_shared/05-privacy.md)); a component or intent another app can abuse; or a way to cover or click through a warning.
- **The Rust engine** (`rust/`). For example: input that crashes or hangs the engine, or a parse that differs from the browser's, so the engine checks one host and the browser opens another, including IDN and punycode tricks.
- **The blocklist format and its signature check.** Planned but not built yet. Once they exist: any way to make the app accept a list we did not sign, or a damaged one.

Out of scope:

- A single scam that Cgat fails to warn about, or a safe site it warns about. Report those with the "Wrong verdict" issue form, domain only.
- Bugs in Android or in a browser. Those belong with their vendors.
- Attacks on the servers that will host the blocklist, or on outside services Cgat will query, such as Quad9.
