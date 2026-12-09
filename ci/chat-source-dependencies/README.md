# Source bootstrap, issue #206

The Loohp Maven repository returned HTTP 521 twice for network PR #176. Prefer
building reviewed source to hosting a new mirror. These commits match declared
Maven versions; they are not claimed to be byte-identical to an upstream release.

- BlockModelRenderer 1.1.4.0: LOOHP/BlockModelRenderer at 24649025c14713413b94f5518eaca87922c95d0b, JDK 21. Local full Maven clean install passed; upstream declares no test sources. Original shading emits overlap warnings. The standalone add-on build now bootstraps this actual library before verification.
- InteractiveChat 2026.1.2.0: LOOHP/InteractiveChat at 55528e1bacf497426fd299d358805d578ae78350, JDK 25, full 46-module reactor. An independent hosted source gate exercises it without private network plugins. Local offline install failed resolving uncached Adventure 5.1.1 dependencies; online install advanced to module V1_9 then failed on net.md-5:bungeecord-chat:1.9-SNAPSHOT. The full reactor is not yet verified. Do not switch the main add-on gate to this provider until the full build and compatibility check pass.
- BungeeCord Chat 1.9, 1.10, 1.11 and 1.12: matching historical source pins in the helper, JDK 8, targeted chat reactor with parent and tests enabled. All four local builds and installations passed. The first InteractiveChat retry advanced past 1.9 and then failed on 1.10; those versions are now included. Hosted verification and a full InteractiveChat retry remain necessary.
- Legacy CraftBukkit dependencies remain unresolved on clean runners. Official BuildTools is a candidate; review exact versions, supported JDKs, provenance and redistribution rights. Do not upload restricted binaries or substitute stubs.

The helper checks origin, immutable commit, clean source, Maven coordinates, Java
version and the built jar. It invokes clean install without skip flags, and
writes local SHA-256 provenance only on success. No source modifications,
binary cache uploads, deployment, private secrets or automatic artifact substitution.
Use Maven 3.9.11 and JDK 8/21/25 via JAVA_HOME_8_X64/JAVA_HOME_21_X64/JAVA_HOME_25_X64. Local proof used installed Maven 3.9.9.
The independent workflow uses read-only checkout and pinned Maven distribution.

Run python scripts/build-chat-deps.py BlockModelRenderer or InteractiveChat.
Before merging, prove full source publication and the unmodified add-on's
clean verify/proof checks on a fresh runner, including legacy dependencies.
This is partial progress, not a complete outage fix.
