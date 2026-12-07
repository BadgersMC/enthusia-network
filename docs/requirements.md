# Monorepo integration requirements

### REQ-001 — EnthusiaSignature build pin

WHEN the network build runs THE SYSTEM SHALL verify and package the reviewed EnthusiaSignature submodule with its tests enabled, retain all existing plugin pins, and report its shaded artifact.

Acceptance: Unix and Windows helpers and GitHub Build invoke `mvn -B -ntp clean verify`; the submodule points to merged ItemSignature commit `2e60f42d29d67dc610d16d6564b2251e58731a13`; upstream watch tracks its canonical repository.

### REQ-002 — Halloween asset verification

WHEN the network build verifies EnthusiaSignature THE SYSTEM SHALL run its Halloween importer regression checks using the pinned Python dependencies.

Acceptance: Unix and Windows helpers and CI run the nine importer checks from the pinned source. Licensed images remain outside Git, all other plugin pins remain unchanged, and live asset placement does not replace a plugin JAR or authorize activation.

### REQ-020 — Pinned standalone plugin verification

WHEN a pin, `.gitmodules`, the root Gradle wrapper or the verification helper changes for mace-guard, faster-sleep, enthusia-teleport, warzone-duels, enthusia-donor, enthusia-donor-npcs or enthusia-biomes THE SYSTEM SHALL check out only that public submodule and prove it equals the superproject gitlink. It SHALL then build it on the JDK its pinned build requires with tests enabled, inspect the packaged plugin JAR, and retain the JAR with provenance, without reading secrets or deploying.

Acceptance: `.github/workflows/pinned-plugins.yml` runs one matrix leg per plugin from `scripts/pinned_plugins.py`, independently of `build.yml` and the private Display token, with `contents: read` only. Each leg fails on a pin, URL, JDK, test, or packaging mismatch. Pins without test sources are reported as such, never as passed tests. `scripts/test_pinned_plugins.py` covers the helper. No plugin pin or upstream source changes.
