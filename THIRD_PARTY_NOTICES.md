# Third-party notices

This repository holds test data, a font, a launcher icon and build files that other people made. They keep their own licences, listed below; [LICENSE](LICENSE) (MPL-2.0) covers the rest of the repository. Each entry names the files, the licence and where the licence text is kept. The app ships the font and the icon; the test data is read only by the engine's tests.

## Engine test data (`rust/testdata/engine/`)

**web-platform-tests URL data.** `wpt/urltestdata.json`, `wpt/toascii.json` and `wpt/IdnaTestV2.json`, copied byte for byte from https://github.com/web-platform-tests/wpt at commit `7171919fcff069da8967607ec3729a326542a851`. 3-Clause BSD License, copyright web-platform-tests contributors. Text: [wpt/LICENSE.md](rust/testdata/engine/wpt/LICENSE.md).

**Unicode IDNA test data.** `wpt/IdnaTestV2.json` is a JSON form of Unicode's `IdnaTestV2.txt`. Unicode License V3, copyright 1991-2026 Unicode, Inc. Text: [wpt/LICENSE-Unicode.txt](rust/testdata/engine/wpt/LICENSE-Unicode.txt).

**Phishing.Database.** Every row of `real-scams.tsv` comes from https://github.com/Phishing-Database/Phishing.Database. `legit.tsv` used the same feed only to drop hosts it lists. MIT License, copyright 2018-2025 Mitchell Krog, Nissar Chababy and Phishing.Database Contributors. Text: [LICENSE-Phishing.Database.txt](rust/testdata/engine/LICENSE-Phishing.Database.txt). We replaced third parties' email addresses, some query values and opaque path segments (tokens, ids and encoded addresses) in the rows with placeholders; [real-scams-sources.md](rust/testdata/engine/real-scams-sources.md) lists what changed.

**Majestic Million.** Rows of `legit.tsv` whose `source` column names Majestic Million come from "The Majestic Million" by Majestic, https://majestic.com/reports/majestic-million, licensed under Creative Commons Attribution 3.0 Unported, https://creativecommons.org/licenses/by/3.0/. We selected and filtered rows and added our own columns; each row keeps Majestic's name and rank. Details: [legit-sources.md](rust/testdata/engine/legit-sources.md).

**Wikidata.** Rows of `legit.tsv` and `brands-seed.tsv` that cite Wikidata use official-website statements (property P856) from https://www.wikidata.org, dedicated to the public domain under CC0 1.0, https://creativecommons.org/publicdomain/zero/1.0/.

## Font

**Plus Jakarta Sans.** `shared/src/commonMain/composeResources/font/plus_jakarta_sans.ttf`, from https://github.com/tokotype/PlusJakartaSans. SIL Open Font License 1.1, copyright 2020 The Plus Jakarta Sans Project Authors. Text: [shared/OFL-PlusJakartaSans.txt](shared/OFL-PlusJakartaSans.txt).

## App icon

**Android robot.** `androidApp/src/main/res/drawable/ic_launcher_foreground.xml` and the `ic_launcher.png` and `ic_launcher_round.png` files in each `androidApp/src/main/res/mipmap-*` folder show the Android robot from the Android Studio project template. The Android robot is reproduced or modified from work created and shared by Google and used according to terms described in the Creative Commons 3.0 Attribution License, https://creativecommons.org/licenses/by/3.0/.

## Build files

**Gradle Wrapper.** `gradlew`, `gradlew.bat` and `gradle/wrapper/gradle-wrapper.jar`, from Gradle. Apache License 2.0, copyright 2015 the original author or authors. The licence notice is at the top of `gradlew`; the full text is at https://www.apache.org/licenses/LICENSE-2.0.

## Dependencies

Rust crates (`rust/Cargo.lock`) and Android libraries (`gradle/libs.versions.toml`) are downloaded at build time and are not stored here. cargo-deny allows only MIT, Apache-2.0 and Unicode-3.0 for third-party crates, and MPL-2.0 for our own two crates (`rust/deny.toml`).
