package net.enthusia.capes;

import dev.capes.CapesPlugin;
import java.util.HashMap;
import java.util.HexFormat;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.plugin.java.JavaPlugin;

public final class CapeBackend extends JavaPlugin implements Listener {
    private static final String MANAGED_PREFIX = "bedrock_";
    private final Map<UUID, Long> lastUpdate = new HashMap<>();
    private final Map<String, String> catalog = new HashMap<>();
    private CapesPlugin capes;
    private byte[] secret;

    @Override
    public void onEnable() {
        saveDefaultConfig();
        String key = getConfig().getString("secret", "").trim();
        if (!key.matches("[0-9a-fA-F]{64}")) {
            getLogger().info("Bedrock cape renderer is inactive until a 32-byte key is configured");
            return;
        }
        capes = JavaPlugin.getPlugin(CapesPlugin.class);
        secret = HexFormat.of().parseHex(key);
        var entries = getConfig().getConfigurationSection("catalog");
        if (entries != null) for (String fingerprint : entries.getKeys(false)) {
            String name = entries.getString(fingerprint, "");
            if (fingerprint.matches("[0-9a-f]{64}") && name.matches("bedrock_[a-z0-9_]+")
                    && capes.getStore().exists(name)) catalog.put(fingerprint, name);
            else getLogger().warning("Ignoring a cape catalog entry with an invalid fingerprint or missing reserved cape asset");
        }
        getServer().getPluginManager().registerEvents(this, this);
        getServer().getMessenger().registerIncomingPluginChannel(this, CapeState.CHANNEL, this::receive);
        getLogger().info("Bedrock cape renderer enabled with " + catalog.size() + " catalog entries");
    }

    private void receive(String channel, Player player, byte[] message) {
        CapeState state = CapeState.verify(message, player.getUniqueId(), System.currentTimeMillis(), secret);
        if (state == null || !player.isOnline()) return;
        UUID uuid = player.getUniqueId();
        if (state.issuedAt() <= lastUpdate.getOrDefault(uuid, Long.MIN_VALUE)) return;
        lastUpdate.put(uuid, state.issuedAt());
        String current = capes.getStore().getEquipped(uuid);
        if (current != null && !managed(current)) return;
        String next = catalog.get(state.fingerprint());
        if (Objects.equals(current, next)) return;
        capes.getStore().setEquipped(uuid, next);
        capes.getDisplayManager().refreshCape(player);
    }

    @EventHandler(priority = EventPriority.LOWEST)
    public void joined(PlayerJoinEvent event) {
        clearManagedCape(event.getPlayer());
    }

    @EventHandler(priority = EventPriority.LOWEST)
    public void quit(PlayerQuitEvent event) {
        lastUpdate.remove(event.getPlayer().getUniqueId());
        clearManagedCape(event.getPlayer());
    }

    @Override
    public void onDisable() {
        if (capes != null) getServer().getOnlinePlayers().forEach(this::clearManagedCape);
    }

    private boolean managed(String cape) {
        return cape != null && cape.startsWith(MANAGED_PREFIX);
    }

    private void clearManagedCape(Player player) {
        UUID uuid = player.getUniqueId();
        if (managed(capes.getStore().getEquipped(uuid))) {
            capes.getStore().setEquipped(uuid, null);
            capes.getDisplayManager().refreshCape(player);
        }
    }
}
