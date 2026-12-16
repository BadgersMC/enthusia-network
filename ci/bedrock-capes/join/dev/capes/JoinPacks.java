package dev.capes;

import io.papermc.paper.connection.PlayerConfigurationConnection;
import io.papermc.paper.event.connection.configuration.AsyncPlayerConnectionConfigureEvent;
import java.net.URI;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import net.kyori.adventure.resource.ResourcePackInfo;
import net.kyori.adventure.resource.ResourcePackRequest;
import net.kyori.adventure.resource.ResourcePackStatus;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerJoinEvent;

/** Share the pre-join download window with Nexo. Don't touch either pack's assets. */
public final class JoinPacks implements Listener {
    private final CapesPlugin plugin;
    private final Map<UUID, Map<String, UUID>> sent;
    private final Map<UUID, Map<String, UUID>> loaded;
    private final Map<UUID, Attempt> pending = new ConcurrentHashMap<>();

    private record Attempt(PlayerConfigurationConnection connection, Map<UUID, String> offered,
                           Map<UUID, ResourcePackStatus> results) {}

    public JoinPacks(CapesPlugin plugin, Map<UUID, Map<String, UUID>> sent,
                     Map<UUID, Map<String, UUID>> loaded) {
        this.plugin = plugin;
        this.sent = sent;
        this.loaded = loaded;
        plugin.getServer().getPluginManager().registerEvents(this, plugin);
    }

    @EventHandler(priority = EventPriority.LOWEST)
    public void configure(AsyncPlayerConnectionConfigureEvent event) {
        var connection = event.getConnection();
        UUID player = connection.getProfile().getId();
        if (player == null) return;
        pending.entrySet().removeIf(e -> !e.getValue().connection().isConnected());
        pending.remove(player);
        if (plugin.getConfig().getBoolean("force-pack", false)
                || !plugin.getServer().getPluginManager().isPluginEnabled("Nexo")) return;
        try {
            var names = new HashMap<UUID, String>();
            var packs = new ArrayList<ResourcePackInfo>();
            var builder = plugin.getPackBuilder();
            synchronized (builder) {
                for (var cape : builder.all()) {
                    var url = URI.create(plugin.getWebServer().getPackUrl(cape));
                    packs.add(ResourcePackInfo.resourcePackInfo(cape.id(), url, cape.sha1()));
                    names.put(cape.id(), cape.name());
                }
            }
            if (packs.isEmpty()) return;
            var attempt = new Attempt(connection, names, new ConcurrentHashMap<>());
            var request = ResourcePackRequest.resourcePackRequest()
                    .packs(packs).replace(false).required(false)
                    .callback((id, status, audience) -> {
                        if (names.containsKey(id) && !status.intermediate()) {
                            attempt.results().put(id, status);
                        }
                    }).build();
            pending.put(player, attempt);
            connection.getAudience().sendResourcePacks(request);
        } catch (RuntimeException ex) {
            pending.remove(player);
            plugin.getLogger().warning("Using normal join delivery for capes: " + ex.getClass().getSimpleName());
        }
    }

    @EventHandler(priority = EventPriority.LOWEST)
    public void joined(PlayerJoinEvent event) {
        var player = event.getPlayer();
        UUID id = player.getUniqueId();
        Attempt attempt = pending.remove(id);
        if (attempt == null || !attempt.connection().isConnected()
                || !attempt.connection().getAddress().equals(player.getConnection().getAddress())) return;
        attempt.results().forEach((packId, status) -> {
            String name = attempt.offered().get(packId);
            var current = plugin.getPackBuilder().get(name);
            if (current == null || !packId.equals(current.id())) return;
            if (status == ResourcePackStatus.SUCCESSFULLY_LOADED || status == ResourcePackStatus.DECLINED) {
                sent.computeIfAbsent(id, ignored -> new ConcurrentHashMap<>()).put(name, packId);
                if (status == ResourcePackStatus.SUCCESSFULLY_LOADED) {
                    loaded.computeIfAbsent(id, ignored -> new ConcurrentHashMap<>()).put(name, packId);
                }
            }
        });
    }
}
