package net.enthusia.capes;

import com.google.inject.Inject;
import com.velocitypowered.api.event.Subscribe;
import com.velocitypowered.api.event.connection.PluginMessageEvent;
import com.velocitypowered.api.event.player.ServerPostConnectEvent;
import com.velocitypowered.api.event.proxy.ProxyInitializeEvent;
import com.velocitypowered.api.plugin.annotation.DataDirectory;
import com.velocitypowered.api.proxy.Player;
import com.velocitypowered.api.proxy.ProxyServer;
import com.velocitypowered.api.proxy.messages.MinecraftChannelIdentifier;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.HexFormat;
import java.util.Properties;
import java.util.concurrent.atomic.AtomicBoolean;
import org.geysermc.geyser.api.GeyserApi;
import org.geysermc.geyser.session.GeyserSession;
import org.slf4j.Logger;

public final class CapeProxy {
    private static final MinecraftChannelIdentifier CHANNEL = MinecraftChannelIdentifier.from(CapeState.CHANNEL);
    private final ProxyServer proxy;
    private final Logger logger;
    private final Path directory;
    private final AtomicBoolean captureFailed = new AtomicBoolean();
    private byte[] secret;
    private String backend;
    private boolean logFingerprints;

    @Inject
    public CapeProxy(ProxyServer proxy, Logger logger, @DataDirectory Path directory) {
        this.proxy = proxy;
        this.logger = logger;
        this.directory = directory;
    }

    @Subscribe
    public void initialize(ProxyInitializeEvent event) throws IOException {
        Path settings = directory.resolve("config.properties");
        if (!Files.exists(settings)) {
            Files.createDirectories(directory);
            Files.writeString(settings, "backend=SMP\nsecret=\nlog-fingerprints=false\n");
        }
        Properties config = new Properties();
        try (var input = Files.newInputStream(settings)) {
            config.load(input);
        }
        String key = config.getProperty("secret", "").trim();
        backend = config.getProperty("backend", "SMP").trim();
        logFingerprints = Boolean.parseBoolean(config.getProperty("log-fingerprints", "false"));
        if (!key.matches("[0-9a-fA-F]{64}") || backend.isEmpty()) {
            logger.info("Bedrock cape relay is inactive until a backend and 32-byte key are configured");
            return;
        }
        secret = HexFormat.of().parseHex(key);
        proxy.getChannelRegistrar().register(CHANNEL);
        logger.info("Bedrock cape relay enabled for {}", backend);
    }

    @Subscribe
    public void blockClientMessages(PluginMessageEvent event) {
        if (CHANNEL.equals(event.getIdentifier())) event.setResult(PluginMessageEvent.ForwardResult.handled());
    }

    @Subscribe
    public void connected(ServerPostConnectEvent event) {
        if (secret == null || captureFailed.get()) return;
        Player player = event.getPlayer();
        player.getCurrentServer().filter(connection -> backend.equals(connection.getServerInfo().getName()))
                .ifPresent(connection -> proxy.getScheduler().buildTask(this, () -> {
                    if (player.getCurrentServer().orElse(null) != connection) return;
                    sendCape(player, connection);
                }).delay(Duration.ofSeconds(2)).schedule());
    }

    private void sendCape(Player player, com.velocitypowered.api.proxy.ServerConnection connection) {
        try {
            if (!(GeyserApi.api().connectionByUuid(player.getUniqueId()) instanceof GeyserSession session)) return;
            var data = session.getClientData();
            if (data == null) return;
            String fingerprint = CapeState.fingerprint(data.getCapeImageWidth(), data.getCapeImageHeight(), data.getCapeData());
            if (logFingerprints && fingerprint != null) logger.info("Equipped Bedrock cape fingerprint: {}", fingerprint);
            connection.sendPluginMessage(CHANNEL, CapeState.sign(player.getUniqueId(), System.currentTimeMillis(), fingerprint, secret));
        } catch (LinkageError | IllegalStateException e) {
            if (captureFailed.compareAndSet(false, true)) logger.warn("Bedrock cape capture is unavailable on this Geyser build", e);
        }
    }
}
