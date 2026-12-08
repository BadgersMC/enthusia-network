<p align="center">
  <img src="assets/enthusia-logo.png" width="220" alt="Enthusia logo — a fiery beast emblem in dark orange and gold">
</p>

<h1 align="center">Enthusia&nbsp;Network</h1>

<p align="center"><em>the plugin ecosystem behind Enthusia SMP</em></p>

<p align="center">
  <a href="https://github.com/BadgersMC/enthusia-network/actions/workflows/upstream-watch.yml"><img src="https://github.com/BadgersMC/enthusia-network/actions/workflows/upstream-watch.yml/badge.svg" alt="Upstream watch"></a>
  <img src="https://img.shields.io/badge/plugins-26-C2410C" alt="26 plugins">
  <img src="https://img.shields.io/badge/core-Paper_26.2-F5B841" alt="Core: Paper 26.2">
  <img src="https://img.shields.io/badge/core-Java_25-DC2626" alt="Core: Java 25">
  <img src="https://img.shields.io/badge/status-active-0A0A0A" alt="Active">
  <a href="https://github.com/BadgersMC"><img src="https://img.shields.io/badge/upstream-BadgersMC-F5B841" alt="Upstream: BadgersMC"></a>
  <a href="https://github.com/wsg138"><img src="https://img.shields.io/badge/upstream-wsg138-C2410C" alt="Upstream: wsg138"></a>
  <a href="https://github.com/Hermes-Enthusia"><img src="https://img.shields.io/badge/upstream-Hermes--Enthusia-0A0A0A" alt="Upstream: Hermes-Enthusia"></a>
  <a href="https://github.com/Rosewood-Development"><img src="https://img.shields.io/badge/upstream-Rosewood-F5B841" alt="Upstream: Rosewood Development"></a>
</p>

---

**Enthusia Network** is a monorepo for the **Enthusia SMP** server plugin ecosystem. Every plugin lives in its own git submodule with independent history — this repo pins them together and provides a unified build.

Built on the work of **[BadgersMC](https://github.com/BadgersMC)**, **[wsg138 (p2wn)](https://github.com/wsg138)**, **[NotBorlyn](https://github.com/NotBorlyn)**, and **[Rosewood Development](https://github.com/Rosewood-Development)**.

## Server Plugins

### Standalone operational and Discord builds

The network also pins [StartupGuardian](https://github.com/wsg138/StartupGuardian),
[the owner DiscordSRV fork](https://github.com/FainNeito/DiscordSRV),
[InteractiveChat](https://github.com/BadgersMC/InteractiveChat), and
[its Discord add-on](https://github.com/BadgersMC/InteractiveChat-DiscordSRV-Addon).
It also pins [EnthusiaAutoClicker](https://github.com/wsg138/EnthusiaAutoClicker)
and builds **only `server-plugin/`**, with Java 21 Maven clean verify, PMD and
public API packaging checks. The client mod is not a backend plugin.
`buildAll` and both build helpers run their full canonical verification outside
the Gradle composite. Set `JAVA_HOME_21_X64` and `JAVA_HOME_25_X64`, and provide
Maven and Python 3.11+ on PATH. Logs and source/version/SHA-256/test evidence go
to ignored `build/standalone/`. A single build can be run with
`python scripts/build-standalone.py discordsrv` (or another standalone module name).
On Windows, use a short checkout path or enable Git's `core.longpaths` for the
recursive checkout: the add-on contains long Java package/file names.

These are backend artifacts, not proxy replacements, and are excluded from the
automatic deployment helper. The chat pair targets Minecraft 26.2 and 26.3 on Java 25.
Run `python scripts/build-standalone.py interactivechat-discord-addon` to build
the pinned InteractiveChat provider first and verify the add-on against it.
The helper verifies the vendored PlatformScheduler checksums and records both
source commits, artifact hashes and proof counts.
Backend/proxy compatibility and actual Discord/client visibility, item images
and chat presentation require separate staging acceptance. Existing private
build gates remain in force. See [architecture and delivery boundaries](docs/implementation.md).

| Plugin | Description | Author |
|--------|-------------|--------|
| [enthusia-advancements](plugins/enthusia-advancements) | Config-driven custom advancement trees (guilds, economy, combat) | Badger |
| [luma-guilds](plugins/luma-guilds) | Guild system — claims, vaults, ranks, relations, Chapter progression | Badger |
| [rosechat](plugins/rosechat) | Chat platform - canonical Enthusia fork tracking Rosewood upstream | Rosewood Development + Enthusia |
| [enthusia-market](plugins/enthusia-market) | Market stall + shop system with guild integration (replaces ItemShops + ARM-Bridge) | Badger |
| [enthusia-biomes](plugins/enthusia-biomes) | Custom biome generation via NMS (paperweight) | Badger |
| [luma-sg](plugins/luma-sg) | Survival Games minigame | Badger |
| [enthusia-currency](plugins/enthusia-currency) | Physical token economy with Vault integration | BadgersMC fork (p2wn) |
| [playtime-plugin](plugins/playtime-plugin) | Playtime tracking | p2wn |
| [mace-guard](plugins/mace-guard) | Mace combat restrictions | p2wn |
| [faster-sleep](plugins/faster-sleep) | Accelerated sleep mechanic | p2wn |
| [enthusia-teleport](plugins/enthusia-teleport) | Teleportation system | p2wn |
| [enthusia-tags](plugins/enthusia-tags) | Player tags / prefixes | p2wn |
| [enthusia-commend](plugins/enthusia-commend) | Player commendation system | p2wn |
| [enthusia-signature](plugins/enthusia-signature) | Permanent item signatures and item-bound stat trackers | FainNeito |
| [enthusia-armorstands](plugins/enthusia-armorstands) | Thirteen Bedrock-style poses with independent pose/arms permissions and protection-event handling | Enthusia |
| [diary-keeper](plugins/diary-keeper) | Player diary / journal system | p2wn |
| [warzone-duels](plugins/warzone-duels) | 1v1 duels with WarzoneRotator integration | p2wn |
| [enthusia-toilet-flush](plugins/enthusia-toilet-flush) | Graceful scheduled backend, proxy, and full-network restarts with drain/rejoin queue | BadgersMC + p2wn |
| [enthusia-holidays](plugins/enthusia-holidays) | Reusable holiday events: collectible hunts, Advent calendar, Secret Santa and holiday guild menu themes | FainNeito |
| [enthusia-friends](plugins/enthusia-friends) | Friends, player profiles and Block Everywhere across chat, mail, teleports and duels (Paper + Velocity) | FainNeito |
| [enthusia-express](plugins/enthusia-express) | Player mail: packages, letters and announcements, with block lists and an event delivery API | FainNeito |
| [enthusia-donor](plugins/enthusia-donor) | Donation perks, auto-link, SQLite-backed transactions | Hermes-Enthusia fork (upstream: NotBorlyn) |
| [enthusia-donor-npcs](plugins/enthusia-donor-npcs) | Leaderboard donor NPCs (FancyNPCs-based) | Hermes-Enthusia fork (upstream: NotBorlyn) |
| [enthusia-giveaway](plugins/enthusia-giveaway) | Scheduled giveaways with admin GUI and live winner announcements | Badger |
| [enthusia-votes](plugins/enthusia-votes) | Vote rewards — streaks, vote parties, Raw Gold payouts | Badger |
| [enthusia-display](plugins/enthusia-display) | Kotlin per-viewer nametag, TAB and chat preferences, with a Velocity companion | Enthusia |

## What's in it

- 🏰 **Guilds.** LumaGuilds — claims, vaults, ranks, relations, Chapter progression, weekly quests, and guild-driven advancement trees.
- 💬 **Chat.** RoseChat - canonical `BadgersMC/Enthusia-RoseChat`, carrying EnthusiaStaff/moderation integrations while tracking Rosewood upstream.
- 💰 **Economy.** EnthusiaCurrency's physical token economy with Vault integration, plus EnthusiaMarket's guild-integrated stall system.
- ⚔️ **Combat & minigames.** MaceGuard's combat restrictions, WarzoneDuels' 1v1 duels, and LumaSG's Survival Games.
- 🌋 **World.** EnthusiaBiomes' NMS custom biome generation.
- 🎮 **Life.** Playtime tracking, teleportation, tags, commendations, diary/journal, faster sleep — the daily-server QoL stack.
- 🎁 **Donations.** Donor perks and leaderboard NPCs, maintained on the Hermes-Enthusia fork.
- 🚽 **Operations.** EnthusiaToiletFlush coordinates scheduled backend, proxy, and full-network restarts with graceful draining, maintenance mode, and queued rejoin.
- 🎉 **Events.** Scheduled giveaways with live winner announcements, vote rewards (streaks, vote parties, Raw Gold payouts), and EnthusiaHolidays' seasonal hunts, Advent calendar and Secret Santa.
- 🤝 **Social.** EnthusiaFriends' friends list, profiles and Block Everywhere, plus EnthusiaExpress player mail.

## Quick Start

```bash
# Clone with all submodules
git clone --recurse-submodules https://github.com/BadgersMC/enthusia-network.git
cd enthusia-network

# Build everything through the repo helper. It builds the pinned canonical
# Enthusia RoseChat artifact first, then the composite plugins and biomes.
./scripts/build-all.sh

# Build the standalone plugins individually (biomes needs Gradle 9.x;
# the p2wn/wsg138 and donor plugins build from their own repos)
cd plugins/enthusia-biomes && ./gradlew shadowJar && cd ../..

# Or use the build script for everything
./scripts/build-all.sh

# Deploy to server
./scripts/deploy.sh /path/to/server/plugins
```

On Windows:
```cmd
scripts\build-all.bat
```

## Build System

The network build verifies `enthusia-tags` through `scripts/build-tags.sh`, including its pinned dependency bootstrap and the pilot API from the network renderer submodule. Git Bash, Python 3 and Node.js are required alongside Maven and Java 25 for this verification. The resulting pilot renderer is a separate artifact from the root Gradle renderer; see [active playtime integration gates](docs/playtime-integration.md) before selecting a runtime profile.

This repo uses **Gradle composite builds**. The root `settings.gradle.kts` includes each plugin via `includeBuild()`, which means:

- Plugins can reference each other by GAV coordinates instead of relative JAR paths
- `./gradlew buildAll` builds the included Gradle projects; the build helpers also verify standalone Maven plugins
- Each plugin retains its own `build.gradle.kts` and can still be built standalone

### Separate builds: EnthusiaArmorStands, EnthusiaSignature, RoseChat, EnthusiaDisplay, EnthusiaToiletFlush, EnthusiaHolidays, EnthusiaFriends, EnthusiaExpress and enthusia-biomes

`plugins/enthusia-armorstands` pins merged `FainNeito/EnthusiaArmorStands` source at `bb03231483b007375f792de660cc4f959c1c2300`. Both build helpers and trusted CI run `mvn -B -ntp clean verify` on Java 25, producing `target/EnthusiaArmorStands-0.1.0-SNAPSHOT.jar`. It remains outside Gradle's composite, as does the existing Signature Maven build. Private source access requires `ENTHUSIAARMORSTANDS_READ_TOKEN` in CI; fork CI cannot replace trusted private verification. See [the integration contract](ci/enthusia-armorstands/README.md).

ArmorStands is not automatically copied by the generic backend deploy helper: remove the old active BedrockArmorstands JAR only during a separately authorized, backed-up replacement and restart. Both permissions default true in source, so apply the approved Devotee/Glorious/Media/Founder allow/deny policy in the production LuckPerms server context before activation; existing `server=test` rules do not apply there.

`plugins/enthusia-signature` is pinned to the reviewed `FainNeito/ItemSignature` repository. Both build helpers and CI run `mvn -B -ntp clean verify`, including its tracker regression suite. The shaded artifact is `plugins/enthusia-signature/target/EnthusiaSignature-1.3.5.jar`. Its Maven build stays outside the Gradle composite; `./gradlew buildAll` alone does not build Maven plugins. [Integration requirements and evidence](docs/tasks.md) document the pin and verification boundaries.

Tracker removal remains disabled by default. Item data, MiniMessage signing, DiaryKeeper protection, and optional Nexo integration retain the upstream defaults. Native spear lunge support is capability-gated; live player acceptance is tracked in the plugin's `TESTING.md`.

The pinned source also provides the [Halloween glyph importer](plugins/enthusia-signature/resourcepack/halloween/README.md). Build helpers and CI run its nine collision/preservation checks with Python and pinned PyYAML. Licensed images remain outside Git. The generated glyphs are excluded from guild emojis and need no Signature JAR upgrade; installing their files does not regenerate or activate Nexo's pack.

`plugins/rosechat` is pinned to `BadgersMC/Enthusia-RoseChat` and uses its own Gradle build. It is built first so LumaGuilds compiles against the exact RoseChat API that will be deployed. It is intentionally not an `includeBuild()` member.

`plugins/enthusia-toilet-flush` is pinned to the canonical `BadgersMC/EnthusiaToiletFlush` repository while upstream-watch tracks p2wn's `wsg138/EnthusiaToiletFlush` as its true upstream. Root `buildAll` invokes the plugin's own wrapper through `buildToiletFlush`, running both Velocity and Paper-companion checks before packaging both shaded JARs. The Velocity artifact belongs on the proxy only; the Paper companion belongs on each managed backend. The generic backend deploy helper intentionally does not auto-deploy this dual-target pair.

`plugins/enthusia-holidays`, `plugins/enthusia-friends` and `plugins/enthusia-express` are pinned to their canonical `FainNeito` repositories. Root `buildAll` runs each plugin's own wrapper through `buildHolidays`, `buildFriends` (Paper 26.2 target) and `buildExpress`, which test and package them. EnthusiaHolidays and EnthusiaFriends are private: CI checks them out with the `ENTHUSIA_PRIVATE_PLUGINS_READ_TOKEN` secret on trusted runs and skips them on fork PRs, as it does EnthusiaDisplay. EnthusiaFriends ships a Paper backend JAR and a Velocity proxy JAR, so the generic backend deploy helper leaves it to manual deployment; it deploys EnthusiaHolidays and EnthusiaExpress.

`enthusia-biomes` uses [paperweight](https://github.com/PaperMC/paperweight) and is also built independently from the root composite.

`plugins/enthusia-display` pins the reviewed merged standalone source at `1734f4329ecb8cd10203fed162e4c0bc3ae27a72`. Root `buildAll` invokes its standalone backend and proxy tests/JAR tasks through `buildDisplay`, using the freshly built pinned RoseChat API. It requires Python 3 and the patched UnlimitedNameTags 2.0.2 and PlaceholderAPI 2.12.3 compile JARs; set the dependency paths before running the build helpers. CI requires approved URLs and hashes. See [the Display build contract and evidence](ci/enthusia-display/README.md).

The backend deploy helper selects only `EnthusiaDisplay.jar`. Its `EnthusiaDisplayProxy-0.1.5-test.jar` belongs on Velocity and requires separate deployment authorization. Building these artifacts does not activate the plugin or restart a server.

## RoseChat lineage

RoseChat has one canonical Enthusia source here: **`BadgersMC/Enthusia-RoseChat`**. The monorepo pins a reviewed commit from that repository; Rosewood Development remains the external upstream whose changes are periodically reconciled into the Enthusia fork.

RoseChat remains subject to its repository license and upstream terms. This monorepo stores only the Git submodule reference and build orchestration; RoseChat source and release artifacts remain in the canonical RoseChat repository/build pipeline.

See [`ci/rosechat/README.md`](ci/rosechat/README.md) for build and dependency notes.

## Upstream Watch

`.github/workflows/upstream-watch.yml` runs hourly and compares every submodule pin against its **true upstream main** (BadgersMC / wsg138 / Hermes-Enthusia / Rosewood Development — note some `.gitmodules` URLs point at BadgersMC forks of wsg138 repos). When a pin falls behind, it auto-files a `⬆️ <name> upstream:` issue with a diff summary; when a pin catches up, the issue auto-closes. Existing issues act as the "already seen" state (same pattern as the [Fuji](https://github.com/BadgersMC/Fuji) upstream watch).

## Working with Submodules

```bash
# Pull latest for all submodules
git submodule update --remote --merge

# Work on a specific plugin
cd plugins/luma-guilds
git checkout -b feature/my-feature
# ... make changes, commit, push ...

# Update the monorepo to point to new commit
cd ../..
git add plugins/luma-guilds
git commit -m "chore: bump luma-guilds to latest"
```

> The upstream-watch CI will flag stale pins automatically — prefer bumping pins via a PR rather than pushing to `main` directly.

## Repository Layout

```text
enthusia-network/
├── settings.gradle.kts     # Composite build config
├── build.gradle.kts        # Root tasks (buildAll, cleanAll)
├── .github/workflows/
│   └── upstream-watch.yml  # Auto-files issues when submodule pins fall behind
├── plugins/
│   ├── enthusia-advancements/
│   ├── luma-guilds/
│   ├── rosechat/            # canonical Enthusia RoseChat pin
│   ├── enthusia-display/    # backend plus proxy/ companion
│   ├── enthusia-market/
│   ├── enthusia-biomes/
│   ├── enthusia-currency/
│   ├── luma-sg/
│   ├── playtime-plugin/
│   ├── mace-guard/
│   ├── faster-sleep/
│   ├── enthusia-teleport/
│   ├── enthusia-tags/
│   ├── enthusia-commend/
│   ├── enthusia-signature/ # Maven build: target/EnthusiaSignature-1.3.5.jar
│   ├── diary-keeper/
│   ├── warzone-duels/
│   ├── enthusia-toilet-flush/ # Velocity restart coordinator + Paper companion
│   ├── enthusia-holidays/  # private
│   ├── enthusia-friends/   # private; Paper backend + Velocity proxy
│   ├── enthusia-express/
│   ├── enthusia-donor/
│   ├── enthusia-donor-npcs/
│   ├── enthusia-giveaway/
│   └── enthusia-votes/
└── scripts/
    ├── build-all.sh / .bat  # Build everything
    └── deploy.sh            # Copy JARs to server
```

## Credits

Enthusia Network is a monorepo — every plugin stands on its original author's work. Enormous thanks to:

- **[wsg138 (p2wn)](https://github.com/wsg138)** — author of the bulk of the server stack: EnthusiaCurrency, PlayTimePlugin, MaceGuard, FasterSleep, EnthusiaTeleport, EnthusiaTags, EnthusiaCommend, DiaryKeeper, WarzoneDuels, major EnthusiaToiletFlush restart safety/recovery work, and the original EnthusiaAdvancements work. Most of the "fork" pins in this repo point at BadgersMC forks of p2wn's upstream repos.
- **[NotBorlyn](https://github.com/NotBorlyn)** — author of EnthusiaDonor and EnthusiaDonorNPCs, now maintained on the [Hermes-Enthusia fork](https://github.com/Hermes-Enthusia).
- **[BadgersMC](https://github.com/BadgersMC)** — LumaGuilds, EnthusiaMarket, EnthusiaBiomes, LumaSG, and the ongoing EnthusiaAdvancements development.
- **[Rosewood Development](https://github.com/Rosewood-Development)** — RoseChat and RoseGarden, including the official Paper 26.2/Java 25 migration used as our canonical chat base.
- The **PaperMC** ecosystem — [Paper](https://github.com/PaperMC/Paper), [Gradle](https://gradle.org/), [paperweight](https://github.com/PaperMC/paperweight), and every dependency the plugins build against.

If you run a server on this stack, credit the plugin authors — they did the hard parts.

## License

Each plugin submodule carries its own license and attribution (see each repo's `LICENSE`). The monorepo glue (build scripts, CI, docs) is available under the same spirit — see the individual plugin repos for licensing details.
