package net.enthusia.capes;

import dev.capes.CapesPlugin;
import io.papermc.paper.datacomponent.DataComponentTypes;
import net.kyori.adventure.key.Key;
import org.bukkit.Material;
import org.bukkit.entity.ItemDisplay;
import org.bukkit.entity.Player;
import org.bukkit.event.player.PlayerResourcePackStatusEvent;
import org.bukkit.inventory.ItemStack;
import org.bukkit.plugin.java.JavaPlugin;

/** Exercises the actual Capes renderer and Paper tracking with two local Java clients. */
public final class VisibilityCheck extends JavaPlugin {
    private static final String CAPE = "bedrock_trial";

    @Override
    public void onEnable() {
        getCommand("capevisibilitycheck").setExecutor((sender, command, label, args) -> {
            Player owner = getServer().getPlayerExact("CapeOwnerQA");
            Player viewer = getServer().getPlayerExact("CapeViewerQA");
            if (owner == null || viewer == null) {
                getLogger().warning("Both fixture clients must be online");
                return true;
            }
            run(owner, viewer);
            return true;
        });
    }

    private void run(Player owner, Player viewer) {
        CapesPlugin capes = JavaPlugin.getPlugin(CapesPlugin.class);
        var packId = capes.getPackBuilder().get(CAPE).id();
        // Supply the resource-pack acknowledgement independently of the fixture UI.
        getServer().getPluginManager().callEvent(new PlayerResourcePackStatusEvent(
                viewer, packId, PlayerResourcePackStatusEvent.Status.SUCCESSFULLY_LOADED));
        owner.getInventory().setChestplate(null);
        capes.getStore().setEquipped(owner.getUniqueId(), CAPE);
        capes.getDisplayManager().refreshCape(owner);
        later(() -> {
            check(isCapeTracked(owner, viewer), "visible owner has a tracked cape");
            viewer.hidePlayer(this, owner);
            later(() -> {
                check(!isCapeTracked(owner, viewer), "vanished owner's cape is removed from the viewer");
                capes.getDisplayManager().refreshCape(owner);
                later(() -> {
                    check(!isCapeTracked(owner, viewer), "new cape display stays hidden while owner is vanished");
                    viewer.showPlayer(this, owner);
                    later(() -> {
                        check(isCapeTracked(owner, viewer), "revealing the owner restores their cape");
                        owner.getInventory().setChestplate(ItemStack.of(Material.ELYTRA));
                        later(() -> {
                            var wings = owner.getInventory().getChestplate().getData(DataComponentTypes.EQUIPPABLE);
                            check(wings != null && Key.key("capes", CAPE).equals(wings.assetId()),
                                    "elytra retains the cape's equipment asset");
                            // Capes can keep its display mounted while the client draws the wing asset.
                            viewer.hidePlayer(this, owner);
                            later(() -> {
                                check(!isCapeTracked(owner, viewer), "an elytra wearer who vanishes has no tracked cape");
                                viewer.showPlayer(this, owner);
                                getLogger().info("CAPE VISIBILITY CHECK PASSED");
                            });
                        });
                    });
                });
            });
        });
    }

    private void later(Runnable check) {
        getServer().getScheduler().runTaskLater(this, check, 10L);
    }

    private boolean isCapeTracked(Player owner, Player viewer) {
        return owner.getPassengers().stream()
                .filter(ItemDisplay.class::isInstance)
                .anyMatch(display -> viewer.canSee(display) && display.getTrackedBy().contains(viewer));
    }

    private void check(boolean condition, String description) {
        if (!condition) {
            throw new AssertionError("CAPE VISIBILITY CHECK FAILED: " + description);
        }
        getLogger().info("Verified " + description);
    }
}
