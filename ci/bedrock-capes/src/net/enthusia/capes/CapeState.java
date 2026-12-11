package net.enthusia.capes;

import java.nio.ByteBuffer;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.UUID;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

record CapeState(long issuedAt, String fingerprint) {
    static final String CHANNEL = "enthusia:bedrock_cape";
    private static final int BODY_LENGTH = 57;
    private static final int SIGNATURE_LENGTH = 32;
    private static final long MAX_AGE_MILLIS = 15_000;
    private static final byte[] NO_CAPE = new byte[32];

    static String fingerprint(int width, int height, byte[] rgba) {
        if ((width != 64 && width != 128 && width != 256) || height != width / 2
                || rgba == null || rgba.length != width * height * 4) return null;
        try {
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(rgba));
        } catch (GeneralSecurityException e) {
            throw new IllegalStateException(e);
        }
    }

    static byte[] sign(UUID player, long now, String fingerprint, byte[] secret) {
        ByteBuffer message = ByteBuffer.allocate(BODY_LENGTH + SIGNATURE_LENGTH);
        message.put((byte) 1).putLong(player.getMostSignificantBits()).putLong(player.getLeastSignificantBits());
        message.putLong(now).put(fingerprint == null ? NO_CAPE : HexFormat.of().parseHex(fingerprint));
        message.put(signature(message.array(), secret));
        return message.array();
    }

    static CapeState verify(byte[] message, UUID carrier, long now, byte[] secret) {
        if (message.length != BODY_LENGTH + SIGNATURE_LENGTH || message[0] != 1) return null;
        ByteBuffer body = ByteBuffer.wrap(message);
        body.get();
        UUID player = new UUID(body.getLong(), body.getLong());
        long issuedAt = body.getLong();
        if (!player.equals(carrier) || issuedAt < now - MAX_AGE_MILLIS || issuedAt > now + 5_000) return null;
        if (!MessageDigest.isEqual(signature(message, secret), Arrays.copyOfRange(message, BODY_LENGTH, message.length))) {
            return null;
        }
        byte[] fingerprint = new byte[32];
        body.get(fingerprint);
        return new CapeState(issuedAt, Arrays.equals(fingerprint, NO_CAPE) ? null : HexFormat.of().formatHex(fingerprint));
    }

    private static byte[] signature(byte[] message, byte[] secret) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(secret, "HmacSHA256"));
            mac.update(message, 0, BODY_LENGTH);
            return mac.doFinal();
        } catch (GeneralSecurityException e) {
            throw new IllegalStateException(e);
        }
    }
}
