# Integration tasks

- [ ] INFRA-007: Route Geyser lookups away from unrelated JitPack metadata.
  References: REQ-021; run 37804344757; scripts/network-repositories.init.gradle.
  Spec/proof: Votes compileClasspath resolution fails on JitPack timing out for
  org.geysermc.geyser:api:2.4.2-SNAPSHOT before task execution. Pinned Votes
  already declares OpenCollab; preserve those origins and all versions/pins.
  Engine: no gameplay change; network init-script content filter excludes only
  org.geysermc groups from JitPack. CI and both platform helpers pass the script.
  Architecture/refine: Gradle 8.10 standalone and network Gradle 9.1 included
  resolution probes pass for unchanged Geyser/Floodgate/Cumulus dependencies.
  Full Votes production classpath, compile and shadowJar pass in the Gradle 9.1
  included probe. The broader test run fails compiling existing LayerRulesTest
  against Konsist 0.17.3 (predicate/API misuse); it is not a test pass. Source
  repair belongs in canonical Votes, separate from this unchanged network pin.
  EARS/YAML/whitespace pass; fresh network CI remains pending.

- [ ] INFRA-006: Reproduce the verified Maven toolchain in hosted builds.
  References: REQ-021; hosted run 37800713821; standalone-build-verification.md.
  Spec: select checksum-verified Maven 3.9.11 before any Maven invocation.
  Proof: the retry passes all add-on modules/proofs, then fails loading
  StartupGuardian SpotBugs with VelocityEngine.setProperties API incompatibility.
  Runner image 20261004.327.1 supplies Maven 3.10.0; the local clean gate uses
  Maven 3.9.11. Controlled local comparison reproduces the same API error on
  Maven 3.10.0 and passes the identical SpotBugs goal on Maven 3.9.11; red/green
  logs and portable SPEAR state record this result. Hosted proof remains.
  Engine: no gameplay change; infrastructure selects the previously verified
  Maven release without skipping or modifying static checks/tests.
  Architecture/refine: pinned official archive SHA-512 verified; YAML/order,
  EARS and whitespace pass. Clean Maven 3.9.11 StartupGuardian verification
  passes locally, including SpotBugs. Hosted exact-head verification remains.

- [ ] INFRA-005: Add canonical server AutoClicker build and verify remaining repository contracts.
  References: REQ-021; docs/standalone-build-verification.md.
  Source: wsg138/EnthusiaAutoClicker main a29dac939687ed9cac1004d1e76c80bfd2666357.
  Local server-plugin Maven clean verify passes 39 tests and PMD 3.26.0.
  Build integration must retain nested project selection and API packaging gates.
  SPEAR: infrastructure-only; no gameplay engine changes. Helper regressions,
  exact-head CI/review and Paper/client acceptance are distinct gates.
  KOTH main f80adebb10f5be991abe20de41e505ebceb3d5a5 passes 158 tests;
  Trivia main a293dafb3427567ed40b72f20ba706b98b463202 passes 41 tests.
  Both canonical Java 21 clean test/shadowJar builds passed using Nexus 2.1.1,
  not the network's 2.3.0 substitution. KOTH uses a excluded compile shim and
  Trivia a checked-in legacy RoseChat API; real pinned companion contracts must
  be verified before integrating their builds. No server changes.
  Follow-up delivered: KOTH upstream #11 fixes system-bank dispatch, with nine
  new adapter regressions and 167 total passing local tests. Trivia upstream
  #56 verifies the actual cf8a7b04 network RoseChat artifact; explicit property,
  environment and default builds pass 41 tests. Review/hosted checks and source
  merge remain gates; no unmerged KOTH/Trivia gitlinks were added.

- [ ] INFRA-021: Add canonical standalone operational and Discord plugin builds.
  Follow-up: add-on owner #2 merged by explicit authorization as e04e2dbd.
  Its clean network-helper build passes all 46 modules and 55 proof checks;
  canonical merged hosted run 37796559490 also passes. Network 37796972150
  clears the duplicate model but fails a legacy CraftBukkit download with
  Connection reset. Exact-head combined and trusted/private gates remain open.
  References: REQ-021; docs/implementation.md, Standalone operational and Discord builds.
  Evidence: network main 559bfabc2187ab796a3be889f032383a8041f819 lacks these modules. StartupGuardian main 97e5032489f6dfa03c8878a725f6025f121a87e3 is merged PR #8 and requires Java [21,22)/Maven >=3.9. Owner DiscordSRV master 318ced607368d34d9fde7c238afea7deb6ab654d and add-on master 746cf2e33de06dc9e0dd36ebc1668fea5ce6e42f each contain merged owner PR #1. Their canonical hosted workflows prescribe full Gradle verification and the complete 46-module Maven reactor respectively. The owner explicitly selected both forks for monorepo ownership.
  SPEAR: infrastructure routing skips plugin behavioral prove/engine because no plugin implementation changes. Verify helper failure paths, exact pins, orchestration, canonical quality gates and artifacts. Root has no independent EARS/state tools; reuse the existing Signature portable helpers. Full network/private hosted checks and live/client acceptance remain separate gates. No production access or deployment.
  Verification: all three clean pinned canonical builds passed locally. StartupGuardian 1.1.1: 77 tests, zero failures/errors/skips, complete Maven static-analysis gates. DiscordSRV 1.30.5: 14 tests, zero failures/errors/skips, clean test/shadowJar/spotlessCheck. Add-on 2026.1.2.0: all 46 Maven reactor modules passed, executing 21 item-name, 24 plain-chat and 10 Staff visibility checks. Helper regression, EARS and whitespace validation pass; source and artifact SHA-256 evidence is recorded in docs/standalone-build-verification.md. Exact-head network CI/review and trusted private combined build remain pending; this task is not marked completed or approved for production.

ID reconciliation (2026-12-07): merging main b422c93 (PR #168) into PR #171 kept main's merged REQ-003/INFRA-004 (Express). PR #171's KOTH IDs were renumbered: REQ-003 -> REQ-004, REQ-004 -> REQ-005, INFRA-004 -> INFRA-028. INFRA-025/006/007 are unchanged. Historical hosted runs, commits and PR comments may cite the old KOTH IDs. Follow-up (not done in this merge): stale Guilds/Advancements/KOTH pins and the competing #191 Staff API bootstrap need one consolidated review.

- [ ] INFRA-025: Verify merged KOTH readiness and the optional real LoreItems contract.
  References: REQ-005; docs/implementation.md; docs/koth-release-preparation.md.
  Source: KOTH PR #9 merged as b6f4a50716005f6c8cd88e778ef69dd1343d5ef2 after exact-head hosted Build 37898143016 passed, manual review completed and no unresolved review threads. Network helper requires a supplied provider file and runs actualLoreApiTest when present; omission is explicitly reported. Missing supplied input was rejected before Gradle invocation.
  SPEAR: infrastructure route skips behavioral prove/engine; source behavior is verified in the authoritative plugin suites, and the orchestration is verified by combined build and missing-input checks. No fabricated historical red/green test. EARS/state helpers govern the infrastructure record. Canonical LoreItems PR #40 merge and hosted approval, owning network merge, trusted combined build and deferred TEST acceptance remain gates; keep this task open until integration gates are met.

- [ ] INFRA-028: Pin and verify the merged KOTH dependency set (formerly PR #171 INFRA-004).
  Integration follow-up (2026-10-09): Hosted Build 37882730858 passed for 843cfbbe280b0717a5ea4206e2a8e61595669259, including public composite, KOTH real-provider verification and Tags/pilot. All reported annotations were non-blocking runner/action maintenance notices or the explicit private Display skip. Manual review found no blocking source findings; CodeRabbit skipped automatic review. The connected GitHub integration rejected merging PR #171 with access denied. Corrected the release note's stale Advancements pin; these documentation-only edits preserve all verified build inputs. Maintainer merge, trusted Display-inclusive build and deferred server acceptance remain gates; do not clear INFRA-028 or claim production readiness. Check the documentation commit's PR status separately.
  AxKoth retirement: owner authorized removal; Advancements PR #22 merged at 2736261976480891fcf298ad4305e7dc44910eca after 53 full-renderer local tests, clean shadowJar/dependency verification and four successful exact-head checks (CodeRabbit skipped automatic review; manual review performed). Pilot hosted verification passed separately. Retired capture tokens remain parseable but cannot progress, receive administrative grants or pay rewards. The network now pins this canonical merge; combined hosted verification and maintainer merge remain gates. No server actions.
  Release preparation: docs/koth-release-preparation.md and ci/koth/*.fragment.yml now record the deferred activation sequence and inactive merge fragments. Holiday reconciliation is complete at source/API level: canonical PR #222 is an ancestor of the pinned Guilds, old/new cosmetic API and theme declarations match, offsets remain -8/-162, and 58 existing holiday/menu cases passed with zero failures/errors/skips. Proprietary Nexo assets remain external and require later client acceptance. No server writes or testing were performed for this follow-up. Hosted run 37878739616 repeated the truncated AxKothAPI/axapi downloads; direct official downloads and bounded retries reproduced the external failure. Hosted success and maintainer merge remain required; INFRA-028 is not complete.
  References: REQ-004; docs/implementation.md, EnthusiaKOTH.
  Evidence: KOTH PRs #3-6 and its actualGuildApiTest build contract; LumaGuilds PR #220 and .github/workflows/unit-test.yml Staff API pin; Advancements PR #21 and pilot/pom.xml; network build.gradle.kts, scripts/build-all.*, .github/workflows/build.yml; Python stdlib argparse, os, pathlib, subprocess, sys and shutil follow existing scripts/build-display.py orchestration.
  SPEAR: Infrastructure orchestration and immutable pins introduce no plugin domain/application changes. The DOC/INFRA route skips behavioral prove/engine; actual builds, missing-input checks, provider contract tests and hosted CI establish verification. Use the existing pinned Signature tools/spear EARS and state helpers from the network root.
  Verification: Merged KOTH clean tests passed 296 ordinary cases (one provider-only skip) and all 16 real Guilds contract cases. Guilds discovered 1608 tests with five skips and zero failures; the Advancements pilot passed 40, full renderer 50, Signature 77 and asset importer nine. Clean Market and Display (71 backend plus six proxy cases) builds passed against real compile APIs. The first combined hosted run 37876543691 passed dependency, Tags/pilot, Guilds and Market stages but failed on truncated upstream AxKoth dependency downloads. A local composite run exposed concurrent writes to Guilds' shaded compile input; stable provider copies address this orchestration failure. The JDK 21 root `buildAll` rerun passed, including KOTH clean tests/provider verification, Display and ToiletFlush checks. PowerShell staged the platform helper prerequisites; neither complete build-all shell script was executed locally. Exact-head hosted verification remains pending; fork CI skips private Display, which passed locally against real APIs.
  TEST: An inactive candidate archive containing merged KOTH, Guilds and the pilot renderer was uploaded to the TEST server root, outside active plugins. Round-trip archive SHA-256: `e97a876448d608f11c344eecb2173f0acf3b8f112488441bd077f60343c8fb64`; per-plugin commits/versions/hashes are included in its manifest. TEST's warzone validate passed with 17 modifiers/four kits. Active Tags/LoreItems/Signature APIs are compatible; Staff's six moderation API classes match the pinned compile API. Its older Guilds lacks the alliance API, and its config lacks the newer Discord guild-role section: explicitly disable that writer before upgrading. Reconcile its existing holiday-menu candidate before replacing Guilds. No activation, restart, reward issuance or player acceptance occurred. Keep thresholds and reward definitions inactive and TEST ownership isolated. Network PR #171 remains a merge gate; this account has no merge/retry control on that repository. Multiplayer cases, accepted arena geometry and genuine FainNeito item signing require players.

- [x] INFRA-004: Reconcile the Express main pin with the authorized production upload evidence.
  References: REQ-003; docs/express-main-upload-evidence-20261010.md.
  Evidence: Fetched canonical network main `559bfabc2187ab796a3be889f032383a8041f819` and PR #168 head `d60f4c9aa81e9bd143238d03337b07f373b66b14`; Express gitlink already equals refreshed canonical main `a650216c6e795f900988b05d788de68b9d4a9866`. Preserve the existing pin and add the upload record.
  SPEAR: Infrastructure documentation skips behavioral prove/engine because no plugin code, build orchestration, runtime imports, or gitlinks change. Use the existing ItemSignature EARS/state helpers with ignored root state. Architecture preserves authoritative source ownership and separates standalone artifact upload from combined-build and activation gates.
  Verification: EARS and whitespace checks pass; the local uploaded JAR SHA-256 and byte count match the receipt; all gitlinks remain unchanged. Prior PR-head public combined build passed, skipping private Display/Holidays/Friends. New-head hosted verification and trusted private-plugin coverage remain separate gates. No production operations are performed by this update.

- [x] INFRA-030: Pin the requested canonical Commend main source.
  References: REQ-030; docs/commend-main-pin-verification.md.
  SPEAR: spec selects the exact merged source and canonical repository; prove
  checks the old pin and fresh checkout behavior. Behavioral red/green and
  engine changes do not apply to an immutable infrastructure pin. Architecture
  retains the wildcard companion JAR contract and every other plugin pin.
  Refine: canonical source checks and pin/requirements validation are recorded
  in the verification document; combined hosted CI remains a separate gate.
  Local Maven clean verify passes: 248 discovered, 241 executed, zero failures
  or errors; seven Linux-only filesystem cases are disabled on Windows.
  Canonical PMD generation, EARS validation and whitespace checks pass.
  The portable state helper records infrastructure spec -> arch -> refine;
  no artificial behavioral red/green result was recorded.

- [ ] INFRA-031: Integrate merged EnthusiaArmorStands without changing existing pins.
  References: REQ-031; docs/implementation.md, EnthusiaArmorStands.
  Evidence: FainNeito/EnthusiaArmorStands PR #1 merged as `bb03231483b007375f792de660cc4f959c1c2300`; network main `559bfab`; .gitmodules; scripts/build-all.sh; scripts/build-all.bat; .github/workflows/build.yml; .github/workflows/upstream-watch.yml. See ci/enthusia-armorstands/README.md for verification and CI access gates.
  SPEAR: Infrastructure-only pin/build orchestration. No plugin behavior changes, so behavioral prove/engine phases do not apply; verification consists of clean pinned build, descriptor/pin checks, EARS, YAML and exact-head CI. Use the existing pinned Signature SPEAR helper from the network root; do not modify that submodule. No automatic deploy, production permissions or restart.
  Verification: pinned submodule Maven clean verify passed 22 tests on Java 25; Windows network helper also passed its new ArmorStands step. EARS and YAML parse passed. Existing 22 pins are unchanged. Task stays open pending exact-head and trusted whole-network checks with private credentials.
  Combined-build limit: Windows helper continued through legacy Maven dependencies, Signature's 77 tests and nine importer checks, then failed in the unchanged Playtime artifact PowerShell query (literal caret argument). Upstream PR #190 carries the integration and remaining private credential/combined-build gates.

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

Wand follow-up (2026-10-09): REQ-004 pin advances to merged KOTH PR #10 (`fea6ebdc5f7982e73d3181260a8b22e4a0524207`). Standalone hosted Build 38001085464 and 325 ordinary local tests passed. Existing INFRA-008/INFRA-005 release and integration gates remain open; Java/Bedrock outline visibility is deferred to TEST. Recheck the new network head and combined provider build.

- [x] INFRA-026: Pin merged KOTH setup cleanup (INFRA).
  References: REQ-004; docs/implementation.md and docs/koth-release-preparation.md.
  Evidence: FainNeito/EnthusiaKOTH PR #11, merged 23dba1b7ed71315c8ff32e786707a4bb0d68e0a4; exact head 03142a0231ae142173293fad1efa170a9e595968 passed hosted Build 38068563963, 329 ordinary cases and actual Tags/KOTH navigation artifact contract. Source tree is identical between reviewed head and merge. Tags PR #30 at a94be809a7dfa402c6ce142ef9103eeda00ec4eb passed both hosted workflows and Codacy with zero issues; integration cannot merge upstream (403). Only the KOTH gitlink and evidence change. No new imports or domain boundaries; immutable infrastructure pin skips behavioral prove/engine. Existing network merge, provider, TEST and client gates remain separate.
  Verification: canonical network scripts/build-koth.py passed clean merged-source test, actualGuildApiTest and shadowJar: 329 ordinary cases passed (two provider-only skips), 16 real Guilds cases passed. No LoreItems input supplied; helper explicitly omitted that optional suite. The first combined invocation omitted the canonical USE_MAVEN_LOCAL_NEXUS setting; the second omitted Display API inputs. After supplying the existing pinned local Nexus and real UNT/PAPI inputs, buildAll passed including private Display (77 existing cases, cached test tasks), KOTH clean tests/contracts and ToiletFlush checks. Final KOTH artifact SHA-256 9fda843fb01a55b2e25abec6fa6c9c39c9e8dd89736331dd367d0369a7ece3a3. Hosted Build 38069514733 at af10b2a4c563aa14e12805a2b13cc2607deeadd8 was still running; this evidence-only follow-up needs its own exact-head check. INFRA-008/INFRA-005, maintainer merge, canonical Tags integration and server acceptance remain open gates. No server actions.

- [x] INFRA-027: Pin merged arena display names (INFRA).

  Evidence: KOTH PR #13 merged at e2e720cc1d108260e05b768a4d4275c430d8ce74; reviewed head 498e8089153717c7d8d3a087ef2740bc21630d46 passed hosted Build 38083966839. Merge and reviewed source trees match. The display name remains presentation only; schedule, reward and progression IDs remain stable. Only the KOTH gitlink and integration evidence change. Immutable pin updates have no separate behavioral prove/engine; standalone behavioral regression and SPEAR evidence are in KOTH docs/arena-names.md. Existing upstream main has no new commits beyond this integration branch base.

  Verification: canonical network KOTH helper and final local buildAll passed against the merged pin: 342 ordinary cases passed (2 provider-only skips), 16 actual Guilds API cases passed, zero failures/errors. Private Display and ToiletFlush checks completed in the combined build; no LoreItems input supplied, explicitly omitted. Initial local invocations omitted Python/stable compile inputs or supplied the narrower Playtime API; the final invocation used the installed Python runtime, stable Guilds/Market providers, full Playtime provider, local Nexus and real UNT/PAPI inputs. KOTH SHA-256: c2fdf2dff0fad333bf4923bc1d5dea6b2d18987f0985172601f3f77bf79db817. Network exact-head hosted CI and maintainer merge remain gates. TEST deployment, restart, client appearance and player acceptance remain deferred; no server actions.

- [ ] INFRA-029: Resolve the pinned Advancements Nexus 2.2.0 dependency from source rather than JitPack.
  Evidence: run 38085133850 failed resolving both historical Nexus coordinates after Frengor returned 503. Nexus v2.2.0 commit a2775c59dcf0458264224f522e3200bf0890969f published both native Maven modules successfully on JDK 21; Gradle 9.1.0 included-build offline dependencyInsight selected both exact net.badgersmc modules and passed. Existing 2.3.0 publication remains unchanged. Local standalone helper tests 16/16 and Bash syntax check passed. Full composite build and hosted CI remain gates.

- [x] INFRA-009: Pin merged EnthusiaSignature 1.3.5 config update release.
  References: REQ-009; docs/implementation.md, EnthusiaSignature.
  Evidence: FainNeito/ItemSignature PR #9 merged ab811962defb267e19045c38207e4c5c7e58297d; 90-test clean verify and passing PR checks; plugin ConfigUpdateTest and TESTING.md; existing Maven CI/helper build paths.
  SPEAR: infrastructure-only pin/docs update; prove/engine do not apply, plugin behavioral proof is in TDD-019 upstream. Preserve all other pins. Hosted combined build and canonical merge remain delivery gates; no production JAR/config/restart changes from this pin task.

  Verification: clean merged plugin checkout passed Maven clean verify (90 tests, zero failures/errors/skips); EARS passed; only the signature gitlink changed. Combined hosted checks and canonical pin merge remain pending.
