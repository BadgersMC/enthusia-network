package net.enthusia.capes;

import dev.capes.CapesPlugin;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.plugin.java.JavaPlugin;

/** Disposable loopback server only. Does not synthesize a resource pack receipt. */
public final class JoinReceiptCheck extends JavaPlugin implements Listener {
    @Override
    public void onEnable() {
        if (!"127.0.0.1".equals(getServer().getIp()) || !getServer().hasWhitelist()) {
            throw new IllegalStateException("Use a whitelisted loopback fixture");
        }
        getServer().getPluginManager().registerEvents(this, this);
    }

    @EventHandler
    public void onJoin(PlayerJoinEvent event) {
        var player = event.getPlayer();
        getServer().getScheduler().runTaskLater(this, () -> check(player), 80L);
    }

    private void check(Player viewer) {
        var capes = getPlugin(CapesPlugin.class);
        Object delivery = capes.getPackDelivery();
        try {
            var has = delivery.getClass().getDeclaredMethod("has", Player.class, String.class);
            has.setAccessible(true);
            var packs = capes.getPackBuilder().all();
            if (!viewer.isOnline() || packs.size() < 2) throw new AssertionError("Incomplete fixture");
            for (var pack : packs) {
                if (!Boolean.TRUE.equals(has.invoke(delivery, viewer, pack.name()))) {
                    throw new AssertionError("Missing receipt for " + pack.id());
                }
                getLogger().info("Verified cape " + pack.id());
            }
        } catch (ReflectiveOperationException ex) {
            throw new IllegalStateException(ex);
        }
    }
}
