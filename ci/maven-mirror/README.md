# Enthusia dependency mirror (issue #206)

Staging deployment and opt-in Maven routing; not an operational mirror yet. Sonatype Nexus Repository is unrelated to BadgersMC/Nexus. The AMD64 container digest was verified against Docker Hub on 2026-12-07.

## Initial scope
Run 47932641147 failed at the InteractiveChat Discord add-on reactor: Loohp returned HTTP 521 for BlockModelRenderer 1.1.4.0, InteractiveChat 2026.1.2.0, bungeecord-chat 1.9-SNAPSHOT and craftbukkit 1.9-R0.1-SNAPSHOT. The first two are absent from the default local Maven cache; BungeeCord has only failed-download markers; CraftBukkit has a timestamped candidate attributed to nms-repo that needs provenance and rights review. The full reactor has additional dependencies.

## Stage on an approved separate host
Linux AMD64, Docker Compose v2, persistent disk and at least 8 GiB available host RAM (container limit 5 GiB). Reserve loopback port 18081. Review the pinned image and security updates before deployment.

    docker compose -f ci/maven-mirror/compose.yml config
    docker compose -f ci/maven-mirror/compose.yml up -d
    docker compose -f ci/maven-mirror/compose.yml logs -f nexus

The admin interface binds only to 127.0.0.1:18081. Use an SSH tunnel for remote administration. Read the initial password from /nexus-data/admin.password in a trusted terminal, rotate immediately and disable anonymous access. Never expose port 8081 directly. The named volume persists database and cache. Never use compose down -v. Follow supported database/blob backup procedures and prove restore on an isolated instance.

## Repository configuration
- Create Maven2 proxy loohp-proxy with upstream https://repo.loohpjames.com/repository, mixed versions, strict layout, maximum component age -1, metadata age 60 minutes, negative cache 5 minutes and auto-blocking. Do not attach destructive cleanup policies.
- Create separate Maven2 hosted repositories enthusia-approved-releases (release policy, disable redeploy) and enthusia-approved-snapshots (snapshot policy; promote reviewed unique timestamped builds without overwriting approved bytes).
- Create private Maven2 group enthusia-maven, approved hosted repositories first, loohp-proxy last. During confirmed upstream outage, block outbound proxy requests to serve retained content. Missing components must fail.
- Restrict read/browse access by repository; separate promotion and admin permissions. No anonymous writes. Proxy content is not automatically approved for redistribution.
- Configure approved HTTPS reverse proxy/private gateway, exposing only the authorized Maven read endpoint, not administration or writes. Do not expose the group publicly unless EVERY accessible artifact can legally be redistributed. Restricted inputs must stay private.
- Record exact GAV, timestamped snapshot identity, origin/source commit, license and independently verified SHA-256 for each approved JAR, POM and metadata. Retain required source/notices. Never publish arbitrary cache contents or restricted CraftBukkit binaries. Seed the complete dependency closure; a proxy cannot recover uncached artifacts from a down origin.

## Enable only after verification
The helper adds ci/maven-mirror/settings.xml only for the InteractiveChat add-on when ENTHUSIA_LOOHP_MIRROR_URL is set. It mirrors only loohp-repo, not Central, Spigot or JitPack. No credentials, test skips or fallback to untrusted endpoints. The file replaces Maven user settings for that invocation.

Local smoke test with approved read access and the existing JDK 25/Maven 3.9.11 setup:

    $env:ENTHUSIA_LOOHP_MIRROR_URL = 'http://127.0.0.1:18081/repository/enthusia-maven/'
    python scripts/build-standalone.py interactivechat-discord-addon

Before enabling CI, prove full pinned reactor clean verify with a fresh Maven local repository and Loohp blocked. Check all three proof counters, artifact and approved dependency hashes. Verify TLS, access restrictions, retention, backup/restore and storage capacity.

Set GitHub Actions repository variable ENTHUSIA_LOOHP_MIRROR_URL only to an approved, publicly redistributable read-only HTTPS endpoint after this drill. If only private access is permissible, leave the variable unset and design trusted authenticated verification separately; do not expose credentials to fork PRs or publish restricted content. Manual private testing requires administrator-approved external Maven settings with a matching mirror/server ID and authorized read-only credential; do not commit them. When unset, the original build is unchanged.

## Verification boundary
Helper tests and Compose configuration validation pass. No runtime service or successful outage drill is claimed: Docker engine is stopped, no host selected, and the exact missing artifacts are not available locally.

References:
- https://hub.docker.com/r/sonatype/nexus3/tags
- https://help.sonatype.com/en/configurable-repository-fields.html
- https://maven.apache.org/guides/mini/guide-mirror-settings.html
