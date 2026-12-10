package net.enthusia.capes;

import java.util.Arrays;
import java.util.UUID;

public final class CapeStateCheck {
    public static void main(String[] args) {
        UUID player = UUID.randomUUID();
        long now = System.currentTimeMillis();
        byte[] key = new byte[32];
        key[0] = 42;
        String fingerprint = CapeState.fingerprint(64, 32, new byte[8192]);
        require(fingerprint != null && fingerprint.length() == 64, "accept supported RGBA");
        require(CapeState.fingerprint(64, 64, new byte[16384]) == null, "reject unsupported dimensions");
        require(CapeState.fingerprint(64, 32, new byte[1]) == null, "reject malformed RGBA");
        byte[] packet = CapeState.sign(player, now, fingerprint, key);
        require(new CapeState(now, fingerprint).equals(CapeState.verify(packet, player, now, key)), "round trip");
        require(CapeState.verify(packet, UUID.randomUUID(), now, key) == null, "carrier mismatch");
        require(CapeState.verify(packet, player, now + 15001, key) == null, "expired packet");
        require(CapeState.verify(packet, player, now - 5001, key) == null, "future packet");
        require(CapeState.verify(packet, player, now, new byte[32]) == null, "wrong key");
        require(CapeState.verify(Arrays.copyOf(packet, 31), player, now, key) == null, "truncated packet");
        packet[30] ^= 1;
        require(CapeState.verify(packet, player, now, key) == null, "tampered fingerprint");
        byte[] clear = CapeState.sign(player, now, null, key);
        require(new CapeState(now, null).equals(CapeState.verify(clear, player, now, key)), "clear state");
        System.out.println("Cape state checks passed");
    }

    private static void require(boolean ok, String description) {
        if (!ok) throw new AssertionError(description);
    }
}
