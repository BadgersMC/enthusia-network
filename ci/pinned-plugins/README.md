# Pinned standalone plugin CI (REQ-020)

`.github/workflows/pinned-plugins.yml` builds, tests and packages the seven public pinned plugins that the root Gradle composite and `build.yml` do not compile. It is independent of `build.yml`. Every matrix leg checks out only its own public submodule and reads no secrets. A missing `ENTHUSIADISPLAY_READ_TOKEN` or a fork PR therefore cannot block these checks. `build.yml` and its trusted Display gate are unchanged.

`scripts/pinned_plugins.py` is the single source of truth for the plugin list, JDK, pin check, build command and artifact inspection. CI and local runs both use it, and `scripts/test_pinned_plugins.py` unit-tests it.

## What each leg proves

1. **Exact pin**: the submodule `HEAD` equals the superproject gitlink (`git ls-tree HEAD -- plugins/<name>`). The `.gitmodules` URL and `origin` match the registry. Tracked files are unmodified, there are no untracked files in CI, and there are no nested submodules.
2. **Correct JDK**: the selected Java major version must equal the plugin's required JDK, or the build fails.
3. **Tests enabled**: Maven runs `clean verify` and Gradle runs `clean build`. No skip flags are used. When the pin has `src/test` sources, at least one JUnit test must execute with zero failures or errors. When it has none, provenance records "no test sources at pinned commit" and does not claim a test pass.
4. **Packaging**: each deployable JAR (excluding `original-*`, `-sources`, `-javadoc`, `-tests` and `-dev`) has exactly one `plugin.yml`. Its `main` class is packaged and its `version` is filtered.
5. **Provenance**: `build/pinned-plugins/<name>/` contains the JARs, `SHA256SUMS`, `provenance.json`, `build.log` and JUnit reports. `provenance.json` records the repo URL, pinned commit, superproject commit, tool and version, Java version, test totals, artifact SHA-256 values and CI run identifiers. The workflow uploads this directory as `pinned-plugin-<name>` with 14-day retention. **Nothing is deployed, released or attested.**

Permissions: the workflow default is `permissions: {}`. `plan` and `build` get `contents: read` and `result` gets none. Checkout uses `persist-credentials: false`.

## Coverage

| Plugin | Repository | Build | JDK | Tests at current pin | Artifact |
|---|---|---|---|---|---|
| mace-guard | wsg138/MaceGuard | `./mvnw -B -ntp clean verify` (Maven 3.9.11 wrapper) | 21 (enforcer `[21,22)`) | yes (JUnit 5 + Mockito) | `target/MaceGuard.jar` |
| faster-sleep | wsg138/FasterSleep | `mvn -B -ntp clean verify` | 25 (Paper API `26.2.build.39-alpha`) | none | `target/SleepMultiplier-*.jar` |
| enthusia-teleport | wsg138/EnthusiaTeleport | `mvn -B -ntp clean verify` | 21 | none | `target/EnthusiaTeleport-*.jar` |
| warzone-duels | wsg138/WarzoneDuels | `mvn -B -ntp clean verify` | 21 | yes (JUnit 5) | `target/WarzoneDuels-*.jar` (H2 shaded) |
| enthusia-donor | Hermes-Enthusia/EnthusiaDonor | `mvn -B -ntp clean verify` | 21 | none | `target/EnthusiaDonors-*.jar` |
| enthusia-donor-npcs | Hermes-Enthusia/EnthusiaDonorNPCs | `mvn -B -ntp clean verify` | 21 | none | `target/EnthusiaDonorNPCs-*.jar` |
| enthusia-biomes | BadgersMC/EnthusiaBiomes | root `gradlew clean build` run in the plugin dir (Gradle 9.1.0) | 21 | none | `build/libs/EnthusiaBiomes-*.jar` (incl. reobf output) |

Pins at authoring time (the workflow reads the live gitlinks and never hardcodes them):

| Plugin | Gitlink |
|---|---|
| mace-guard | `e18093c612eb0c7b58c29c229ac83c751fc97309` |
| faster-sleep | `72cb4aa6bb297ba5d58198d95b42de5f0e68a7df` |
| enthusia-teleport | `c08576ad69bbdffd8c7c2f76d97f682a66663a83` |
| warzone-duels | `475d245fb9b415332be6b0010216523a85475da7` |
| enthusia-donor | `03fb53b6ce339d1df3e0fd436b14cb03bb3298c0` |
| enthusia-donor-npcs | `f6735482003a7cf2e0816c754bd12526092c6d14` |
| enthusia-biomes | `414043a41516f86d5fed264b106060dc99ad9737` |

## Local use

Requires Git, Python 3.9+, Maven 3.9+ (except MaceGuard, which uses its wrapper), and JDKs 21 and 25. Point `JAVA_HOME_21` and `JAVA_HOME_25` at the JDKs; setup-java's `JAVA_HOME_<N>_X64` also works.

```bash
python3 scripts/test_pinned_plugins.py -v            # helper unit tests + pinned-source contract tests
python3 scripts/pinned_plugins.py list
python3 scripts/pinned_plugins.py verify-pin mace-guard
python3 scripts/pinned_plugins.py build mace-guard   # verify-pin + test + package + provenance
python3 scripts/pinned_plugins.py all                # every plugin, continues past failures
```

Outside CI, untracked files in a submodule only produce a warning. Modified tracked files always fail.

On Windows, MaceGuard's config-loader tests rewrite `src/main/resources/config.yml` with `"\n"`-based replacements, so they fail when `core.autocrlf=true` checks the file out with CRLF. Linux CI checks it out with LF. For a faithful local run, re-checkout that submodule with `git -C plugins/mace-guard -c core.autocrlf=false checkout -- .` (or use WSL/Linux).

## Known blockers and risks

- **enthusia-biomes ships no usable wrapper.** Upstream `.gitignore` excludes `gradle/`, so its `gradlew` has no `gradle-wrapper.jar`/properties. It also applies no Shadow plugin, so `shadowJar` (used by the README quick-start and the biomes step of `scripts/build-all.sh`/`.bat`) is not a task in that project. CI builds it with the monorepo's checked-in Gradle 9.1.0 wrapper (the version its `BUILD_SUCCESS.md` records) and `clean build`, which runs `reobfJar` via `assemble`. A local Windows run on 2026-12-07 confirmed that paperweight-userdev `2.0.0-beta.19` builds on Gradle 9.1.0 with JDK 21. It produced `EnthusiaBiomes-1.0.0.jar` and `EnthusiaBiomes-1.0.0-reobf.jar`, and both are inspected and uploaded. The retired `oss.sonatype.org` repository it declares was not needed for that resolution, but it remains a latent risk. The `build-all.*` biomes step is left unchanged and is expected to fail. The upstream fix is to commit a wrapper; locally, use `python3 scripts/pinned_plugins.py build enthusia-biomes`.
- **No test sources** in faster-sleep, enthusia-teleport, enthusia-donor, enthusia-donor-npcs or enthusia-biomes at their pins. Their legs prove compilation and packaging only.
- **FasterSleep** compiles against the Paper 26.2 API (Java 25 class files) with `source/target 21`, so JDK 25 is required. Its `plugin.yml` still declares `api-version: '1.21'`. This is an upstream observation only and is not changed here.
- **Moving dependencies.** `paper-api` `1.21.11-R0.1-SNAPSHOT` (teleport, warzone-duels, donor-npcs, biomes dev bundle) and `1.21-R0.1-SNAPSHOT` (donor) are snapshots, so builds are not bit-reproducible. MaceGuard pins the timestamped snapshot `1.21.11-R0.1-20251209.165129-1`, which depends on PaperMC snapshot retention. Third-party repos that must be reachable are `repo.papermc.io`, `maven.enginehub.org`, `repo.extendedclip.com`, `repo.playeranalytics.net` (Plan API) and `repo.fancyinnovations.com` (FancyNpcs 2.9.0).
- **Toolchain integrity.** The non-wrapper Maven plugins use the runner's preinstalled Maven (version recorded in provenance). Neither the MaceGuard Maven wrapper nor the root Gradle wrapper sets `distributionSha256Sum`.
- **Provenance is unsigned.** A signed SLSA attestation (`actions/attest-build-provenance`) would need `id-token: write` and `attestations: write` and would not run on fork PRs. It is deliberately out of scope.
- **Path filters.** The workflow only runs when these pins, the helper, the root wrapper or `.gitmodules` change, or on manual dispatch. If `Pinned plugins result` becomes a required check, PRs that do not touch these paths will not report it.
