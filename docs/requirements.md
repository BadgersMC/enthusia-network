# Monorepo integration requirements

### REQ-021 — Standalone canonical plugin builds

WHEN a network Gradle build resolves org.geysermc dependencies THE SYSTEM SHALL exclude JitPack from their lookup while retaining the plugin-declared OpenCollab repositories, dependency versions and other JitPack dependency lookups.

WHEN hosted network verification runs THE SYSTEM SHALL select checksum-verified
Apache Maven 3.9.11, matching the locally verified canonical quality gates,
rather than inheriting an unversioned runner tool. All static checks and tests
remain mandatory; this requirement changes build infrastructure only.

WHEN the network build runs THE SYSTEM SHALL verify and package clean pinned StartupGuardian, DiscordSRV, InteractiveChat Discord add-on and EnthusiaServerAutoClicker source using each repository's canonical quality gate and required Java version.

IF a required toolchain, clean source pin, artifact, or executed regression evidence is unavailable THEN THE SYSTEM SHALL fail verification without skipping quality gates or substituting binary overlays.

Acceptance: preserve all existing pins and private build gates; StartupGuardian uses Java 21 and Maven clean verify, DiscordSRV uses Java 25 and Gradle clean test shadowJar spotlessCheck, and the add-on uses Java 25 and the complete Maven clean verify reactor. Record source versions, hashes and test evidence. Server operations and automatic deployment remain outside this integration.

The AutoClicker repository SHALL build only its server-plugin directory on Java
21, run Maven clean verify and PMD 3.26.0, retain both public evidence API classes,
and reject packaged Bukkit/JUnit classes. Its client mod is not a server artifact.

### REQ-030 — Canonical Commend main pin

WHEN a fresh network checkout initializes EnthusiaCommend THE SYSTEM SHALL fetch wsg138/EnthusiaCommend and select merged main commit 580eed61b8639c40ba07252cd1377b5c0dfea501.

Acceptance: build version 2.14.0-test9, preserve every other gitlink and the existing EnthusiaAdvancements artifact discovery contract, and record canonical verification evidence. This pin update performs no deployment, restart, reload, or Policy v2 runtime activation.

### REQ-001 — EnthusiaSignature build pin

WHEN the network build runs THE SYSTEM SHALL verify and package the reviewed EnthusiaSignature submodule with its tests enabled, retain all existing plugin pins, and report its shaded artifact.

Acceptance: Unix and Windows helpers and GitHub Build invoke `mvn -B -ntp clean verify`; the submodule points to merged ItemSignature commit `2e60f42d29d67dc610d16d6564b2251e58731a13`; upstream watch tracks its canonical repository.

### REQ-002 — Halloween asset verification

WHEN the network build verifies EnthusiaSignature THE SYSTEM SHALL run its Halloween importer regression checks using the pinned Python dependencies.

Acceptance: Unix and Windows helpers and CI run the nine importer checks from the pinned source. Licensed images remain outside Git, all other plugin pins remain unchanged, and live asset placement does not replace a plugin JAR or authorize activation.

### REQ-003 — Express source and upload traceability

WHEN an Express production file upload is recorded THE SYSTEM SHALL associate the monorepo Express pin with the authoritative merged source, artifact version and SHA-256, backup location, API verification evidence, and activation limits.

Acceptance: `plugins/enthusia-express` remains pinned to canonical main commit `a650216c6e795f900988b05d788de68b9d4a9866`; docs/express-main-upload-evidence-20261010.md records the October 10 upload and separates local artifact hashing, remote metadata, combined-build gates, and runtime activation. No other plugin pins change and no restart or reload is issued by this evidence update.

### REQ-004 — Verified KOTH dependency set

WHEN the network build runs THE SYSTEM SHALL test and package the merged KOTH pin against the real merged LumaGuilds artifact, stage the pinned Staff moderation API required by Guilds, and retain the compatible EnthusiaAdvancements pilot provider.

Acceptance: KOTH runs its Java 21 wrapper, unit tests and Java 25 actualGuildApiTest; missing JDK 21 or provider JAR fails explicitly. The network updates only the KOTH, Guilds and Advancements gitlinks. Source pins, artifact hashes, hosted results and TEST acceptance remain separate evidence.

Traceability: renumbered from PR #171 REQ-003 during the 2026-12-07 reconciliation with main, whose merged REQ-003 (Express) took precedence.

### REQ-005 — Optional LoreItems provider verification

WHEN a real LoreItems provider JAR is supplied THE SYSTEM SHALL run the pinned KOTH read-only definition contract suite against that artifact and reject a missing supplied file.

Acceptance: `ENTHUSIA_LORE_API_JAR` enables `actualLoreApiTest`; absence is explicitly reported as omitted verification, never as passing provider acceptance. An unmerged companion test artifact is not a canonical release dependency. Existing Guilds checks and plugin pins remain required.

Traceability: renumbered from PR #171 REQ-004 during the 2026-12-07 reconciliation with main.

### REQ-009 - Automatic config update release pin
WHEN the network builds EnthusiaSignature THE SYSTEM SHALL use reviewed merged release 1.3.5 with missing-setting persistence, exact stock-help migration, custom-value preservation and the existing test-enabled build path.

### REQ-031 — EnthusiaArmorStands integration

WHEN the network build runs THE SYSTEM SHALL verify and package the merged EnthusiaArmorStands submodule with its regression tests enabled and preserve all existing plugin pins.

Acceptance: `plugins/enthusia-armorstands` pins private `FainNeito/EnthusiaArmorStands` commit `bb03231483b007375f792de660cc4f959c1c2300`. Unix and Windows helpers and trusted CI invoke `mvn -B -ntp clean verify` on Java 25. Trusted CI fails explicitly if private source access is unavailable; fork CI reports its incomplete private coverage. Upstream watch follows the same repository and private-read credential. This build integration neither deploys nor grants production permissions.
