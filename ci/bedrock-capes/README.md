# Bedrock cape bridge

The Velocity plugin reads the equipped cape through Geyser and sends a signed fingerprint to SMP. The Paper plugin matches it to an approved cape already in the Capes catalog. A manually equipped server cape takes precedence. The bridge reads the cape on join or backend switch.

## Build and review

Run `build.ps1` with JDK 25 and a semicolon-delimited dependency classpath containing Velocity, Geyser build 1326, the Paper or Leaf API and its compile dependencies, Capes 1.1.1, Guice, and SLF4J. The build runs `CapeStateCheck` before packaging separate Velocity and SMP JARs. The release proxy source has no cape image capture code.

The Capes renderer tracks a separate display entity for each equipped cape. `tools/PatchCapeVisibility.java` adds the Bukkit player visibility check to the existing per-viewer decision. Compile or run it with JDK 25 and ASM Core and Tree. Pass the original Capes 1.1.1 JAR and a separate output filename. The tool verifies the exact original SHA-256. Only the renderer class is modified. The existing elytra equipment code and textures are preserved.

`VisibilityCheck` runs on a disposable Paper/Leaf server with Capes, an approved `bedrock_trial` test asset, and two local clients named `CapeOwnerQA` and `CapeViewerQA`. Register `capevisibilitycheck` in the fixture's `plugin.yml` and run it from the test console. The original renderer reproduced the leak. The patched renderer passed hide, display recreation while hidden, reveal, and elytra asset and hide checks. A genuine Bedrock 1.26.70 session on Geyser 1326 and a vanilla Java 26.3 observer with both SMP packs then verified the real EnthusiaStaff vanish and unvanish commands. A second Bedrock observer was unavailable.

## Production placement

- Place the relay on Velocity. Set its target to the exact registered SMP server name.
- Place the bridge backend and the patched Capes JAR on SMP. Keep one active Capes JAR filename and use a matching dedicated 32-byte hex key on Velocity and SMP. Create the catalog from approved textures and their matching fingerprints. Supply server-specific settings and keys outside Git.
- Put approved cape assets in `Capes/capes`. Configure Capes with a Java-client-reachable pack URL and verify the pack response and shader compatibility against the current SMP pack. Keep fingerprint logging off for general use.
- Keep the original deployment and config available for rollback. File staging and restart are separate operations. There are no Hub artifacts.
