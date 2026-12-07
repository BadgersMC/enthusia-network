# Integration tasks

- [x] INFRA-004: Reconcile the Express main pin with the authorized production upload evidence.
  References: REQ-003; docs/express-main-upload-evidence-20261010.md.
  Evidence: Fetched canonical network main `559bfabc2187ab796a3be889f032383a8041f819` and PR #168 head `d60f4c9aa81e9bd143238d03337b07f373b66b14`; Express gitlink already equals refreshed canonical main `a650216c6e795f900988b05d788de68b9d4a9866`. Preserve the existing pin and add the upload record.
  SPEAR: Infrastructure documentation skips behavioral prove/engine because no plugin code, build orchestration, runtime imports, or gitlinks change. Use the existing ItemSignature EARS/state helpers with ignored root state. Architecture preserves authoritative source ownership and separates standalone artifact upload from combined-build and activation gates.
  Verification: EARS and whitespace checks pass; the local uploaded JAR SHA-256 and byte count match the receipt; all gitlinks remain unchanged. Prior PR-head public combined build passed, skipping private Display/Holidays/Friends. New-head hosted verification and trusted private-plugin coverage remain separate gates. No production operations are performed by this update.

- [x] INFRA-002: Pin merged Halloween asset tooling and verify it in network builds.
  References: REQ-002; docs/implementation.md, EnthusiaSignature.
  Evidence: FainNeito/ItemSignature PR #4, merged commit `2e60f42d29d67dc610d16d6564b2251e58731a13`; tools/resourcepack/test_prepare_halloween.py; resourcepack/halloween/requirements.txt; scripts/build-all.sh; scripts/build-all.bat; .github/workflows/build.yml.
  SPEAR: Infrastructure work skips prove/engine because no plugin behavior changes. The pinned plugin's portable state and EARS tools govern this cycle. Architecture preserves authoritative source ownership, all other gitlinks, and the separation of asset placement from runtime activation.
  Verification: Merged pinned source passed Maven clean verify (77 tests, zero failures/errors/skips), all nine importer regression checks, EARS validation, and whitespace checks. Exact-head combined network CI remains a merge gate; this record does not claim live/client activation. No plugin JAR will be uploaded for this asset addition.

- [x] INFRA-003: Replace the reviewed Tags candidate pin with canonical merged source.
  References: NET-C2-02 in docs/chapter2-release-reconciliation.md; docs/implementation.md infrastructure ownership.
  Evidence: wsg138/EnthusiaTags PR #23 merged as 28048ca64d460534fd8bac2d6295f7283b4aa27d; fetched origin/main; identical source tree to tested aa7a7d75507f1c880d7f81167f3b158884829eca. Only gitlink and evidence change. Behavioral prove/engine do not apply to an immutable build pin; hosted combined verification remains required and private Display must not be skipped for release acceptance.
  Verification: candidate-to-merge Git tree diff is empty; EARS and git diff whitespace checks pass. No runtime imports changed. Public combined hosted CI will run on the new PR head; this task's completed pin reconciliation is not a complete release gate.

- [x] INFRA-001: Add reviewed EnthusiaSignature to network builds and monitoring.
  References: REQ-001; docs/implementation.md, EnthusiaSignature.
  Evidence: .gitmodules; scripts/build-all.sh; scripts/build-all.bat; .github/workflows/build.yml; .github/workflows/upstream-watch.yml; FainNeito/ItemSignature PR #3 and main build https://github.com/FainNeito/ItemSignature/actions/runs/37249409319; plugins/enthusia-signature/pom.xml and TESTING.md.
  SPEAR: INFRA routing skips prove/engine because this changes build orchestration and a Git pin, not plugin behavior. The monorepo had no local SPEAR helpers; use the authoritative pinned plugin's `.agents/skills/spear-*` and `tools/spear/{state,ears}.mjs`, with state stored in the ignored root `.claude` directory. Architecture review preserves source ownership and all existing pins. Verification evidence will be recorded after execution; live client/server acceptance is separate.
  Verification: EARS validator passed. The pinned submodule's offline Maven clean verify passed on Java 25 targeting Java 21: 77 tests, zero failures/errors/skips. Git diff whitespace checks passed. No other gitlinks changed. Both helpers and CI run tests without skip flags; the watcher follows the same canonical repository. PR CI must still verify the combined network build before merge. No production upload or activation occurred.

- [x] INFRA-009: Pin merged EnthusiaSignature 1.3.5 config update release.
  References: REQ-009; docs/implementation.md, EnthusiaSignature.
  Evidence: FainNeito/ItemSignature PR #9 merged ab811962defb267e19045c38207e4c5c7e58297d; 90-test clean verify and passing PR checks; plugin ConfigUpdateTest and TESTING.md; existing Maven CI/helper build paths.
  SPEAR: infrastructure-only pin/docs update; prove/engine do not apply, plugin behavioral proof is in TDD-019 upstream. Preserve all other pins. Hosted combined build and canonical merge remain delivery gates; no production JAR/config/restart changes from this pin task.

  Verification: clean merged plugin checkout passed Maven clean verify (90 tests, zero failures/errors/skips); EARS passed; only the signature gitlink changed. Combined hosted checks and canonical pin merge remain pending.
