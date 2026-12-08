# Integration architecture

## Standalone operational and Discord builds

The network's platform helpers and CI supply a Gradle init script that excludes
only the org.geysermc namespace from JitPack. The plugin-declared OpenCollab
origins and all dependency versions remain intact; unrelated Nexus/JitPack
lookups remain enabled. The hook applies to included Gradle projects as well
as the root. Plugin source and standalone canonical builds are not rewritten.

Hosted CI installs Apache Maven 3.9.11 from Maven Central with a committed
SHA-512 checksum before any Maven build. This reproduces the locally verified
tool version instead of inheriting runner-image changes. StartupGuardian's
tests, Checkstyle, PMD/CPD and SpotBugs all remain enabled. No plugin dependency
or implementation changes are made by this infrastructure selection.

`plugins/enthusia-autoclicker` pins wsg138/EnthusiaAutoClicker, but verification
selects only `server-plugin/`, not the root client-mod Gradle build. Java 21
Maven clean verify, PMD 3.26.0 and the canonical public API/no-Bukkit-or-JUnit
packaging assertions run before artifact provenance is written. No client mod
is copied to a backend. This is build ownership, not live runtime approval.

The network owns immutable pins for `wsg138/StartupGuardian`, `FainNeito/DiscordSRV` and `FainNeito/InteractiveChat-DiscordSRV-Addon`. Keep all three outside the Gradle composite: StartupGuardian requires Maven on Java 21; the Discord forks use their own Gradle/Maven lifecycles on Java 25. `scripts/build-standalone.py` verifies a clean gitlink checkout, selects the actual required Java installation, invokes the canonical quality gate and records ignored artifact provenance. Root buildAll/cleanAll invoke it; both platform helpers already call those tasks. Neither plugin source nor stored player state, permissions, configuration or server processes change.

DiscordSRV and the add-on are backend plugins, not Velocity replacements. The add-on pins 2026.1.2.0 and requires the corresponding real InteractiveChat dependency; no unpublished 2026.1.3.0 dependency, stub API or binary overlay is introduced. Its full reactor includes 26.2 and 26.3 adapters and executable presentation proofs. Runtime InteractiveChat backend/proxy coordination, EnthusiaStaff service compatibility, Discord notification/rendering and vanish/staffmode privacy acceptance remain deployment gates.

These artifacts are intentionally excluded from the existing automatic deploy helper. A new build entry is not approval to replace production files or activate StartupGuardian's whitelist/restart policies. Preserve existing Display private access and the separate Holidays/Friends trusted-build gates in PR #168.

## EnthusiaCommend

The Commend gitlink follows authoritative `wsg138/EnthusiaCommend` main at
`580eed61b8639c40ba07252cd1377b5c0dfea501` (2.14.0-test9). The old BadgersMC
fork pin was `2083061b8aeaa7fb3adaf89746f91a45e3a03e59` (2.13.1). The upstream
watcher already follows wsg138, so checkout and monitoring now agree.
EnthusiaAdvancements discovers `EnthusiaCommend-*.jar` through its existing
fileTree contract; a version-specific alias or binary overlay is unnecessary.
Plugin implementation stays in its source repository. The merged Policy v2
foundations remain unwired, and this infrastructure update activates nothing.

## Layer Dependency Rules

The monorepo owns infrastructure orchestration and immutable Git submodule pins. Plugin domain/application/platform code remains in each authoritative repository. This change introduces no application imports or runtime adapters.

## Forbidden Domain Annotations

forbidden: [org.springframework.*, jakarta.persistence.*, javax.persistence.*, com.fasterxml.jackson.*, io.micronaut.*, lombok.*]

## EnthusiaKOTH

KOTH stays outside the Gradle 9 composite: `buildKoth` uses its Gradle 8 wrapper with explicit `KOTH_JAVA_HOME` or `JAVA_HOME_21_X64`. Its real Guilds contract suite uses the discoverable Java 25 launcher. `buildAll` depends on this task and its freshly built Guilds artifact; `cleanAll` also cleans KOTH. Missing providers or a wrong runner fail instead of skipping verification.

The Git pins are KOTH `e2e720cc1d108260e05b768a4d4275c430d8ce74`, Guilds `352406f2498afc412a976289f43e158da92317e0`, and Advancements `2736261976480891fcf298ad4305e7dc44910eca`. Guilds requires the moderation API built from EnthusiaStaff `8539bb8c77d7ecaf083546dda7ca8ccbfa8064e6`, matching Guilds CI. A shared Python helper stages that compile dependency for both platform helpers and hosted builds. It refuses dirty dependency source and cleans the API output before selecting exactly one JAR.

KOTH's menu V1 service is navigation only. EnthusiaTags PR #30 adds `/rewards` entry points; until its canonical merge and pin update, the network retains the existing Tags provider and KOTH's own commands. No rewards or eligibility state are copied into Tags.

Supplying `ENTHUSIA_LORE_API_JAR` additionally verifies KOTH's read-only readiness contract against the real provider artifact. Without it, the helper explicitly reports omitted LoreItems contract verification. The optional V1 query fails closed on older runtimes while preserving delivery compatibility; companion LoreItems PR #40 must pass upstream checks and merge before release use. The network does not pin an unmerged companion candidate.

The full Advancements renderer and pilot remain distinct build profiles. TEST currently runs the pilot; KOTH verified display notifications are compatible with that provider. Do not replace it with the full renderer or install both without a separate runtime migration. Thresholds, reward pools, tag grants and exclusive templates remain inactive until TEST calibration. TEST ownership records must never be imported into the lifetime production registry.

The platform helpers and CI copy the freshly built Guilds and Market artifacts into `build/compile-api` before running the composite. These compile inputs remain stable while included builds rewrite their own shaded outputs. This prevents dependent compilers from reading an incomplete provider JAR; the copies contain the real pinned providers rather than API fixtures.

## EnthusiaSignature

`plugins/enthusia-signature` references `FainNeito/ItemSignature`. Its independent Maven build targets Java 21 and produces `target/EnthusiaSignature-1.3.0.jar`; do not register it as a Gradle composite build. Existing network Java 25 builders also support its Java 21 bytecode. The optional native spear listener is capability-gated by the plugin.

Unix/Windows helpers and CI run its complete verification separately from Maven compile dependencies that skip tests. Upstream watch follows its main branch. No item data, defaults, permissions, other submodule pins, or deployment actions change.

The Halloween pin includes the offline Nexo importer and its nine checks. Network helpers and CI install its pinned PyYAML requirement and run those checks alongside Maven verification. Purchased textures and generated packs stay outside Git. The additive installation contains fifteen textures and one glyph catalog with `is_emoji: false`; it requires no plugin JAR upgrade. Source pinning, live file placement, Nexo regeneration, and client acceptance are separate operations.

## EnthusiaArmorStands

`plugins/enthusia-armorstands` pins private `FainNeito/EnthusiaArmorStands` at merged commit `bb03231483b007375f792de660cc4f959c1c2300`. Its Maven build is independent of Gradle composite dependency substitution. Both platform helpers and trusted CI use Java 25 and run its full clean verification; the result is `target/EnthusiaArmorStands-0.1.0-SNAPSHOT.jar`.

CI and upstream-watch require the read-only `ENTHUSIAARMORSTANDS_READ_TOKEN` secret for the source repository. Fork PRs do not receive it, so they skip private checkout and verification with an explicit warning. A public/fork CI pass cannot satisfy the private integration gate. No source visibility or token grants are changed by this integration.

The existing backend deploy helper does not copy this Maven artifact. Replacing BedrockArmorstands requires a separate authorized deployment with backup, removal of the old active JAR, and restart. Both permission nodes default true in source; production must receive the reviewed rank allow/deny policy in its actual LuckPerms server context before activation. TEST grants (`server=test`) do not secure production. User-confirmed TEST acceptance is independent of this build change.
