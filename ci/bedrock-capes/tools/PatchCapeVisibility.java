import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.jar.JarEntry;
import java.util.jar.JarFile;
import java.util.jar.JarOutputStream;
import org.objectweb.asm.ClassReader;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.AbstractInsnNode;
import org.objectweb.asm.tree.ClassNode;
import org.objectweb.asm.tree.InsnList;
import org.objectweb.asm.tree.JumpInsnNode;
import org.objectweb.asm.tree.MethodInsnNode;
import org.objectweb.asm.tree.MethodNode;
import org.objectweb.asm.tree.VarInsnNode;

/** Applies the viewer visibility check to the Capes build used in the local bridge lab. */
public final class PatchCapeVisibility {
    private static final String INPUT_SHA256 =
            "5496bfa8f26a62f2331e4ef4c4324f6ed0516317cf64b4c9905343ad7d3375f5";
    private static final String DISPLAY_MANAGER = "dev/capes/DisplayManager.class";
    private static final String PLAYER = "org/bukkit/entity/Player";

    public static void main(String[] args) throws Exception {
        if (args.length != 2) {
            throw new IllegalArgumentException("Usage: PatchCapeVisibility <original.jar> <patched.jar>");
        }
        Path original = Path.of(args[0]);
        Path patched = Path.of(args[1]);
        if (Files.exists(patched) && Files.isSameFile(original, patched)) {
            throw new IllegalArgumentException("Write the patched jar to a separate file");
        }
        String hash = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(original)));
        if (!INPUT_SHA256.equals(hash)) {
            throw new IllegalArgumentException("Expected the original Capes 1.1.1 lab jar, received SHA-256 " + hash);
        }
        try (JarFile input = new JarFile(original.toFile())) {
            byte[] displayManager;
            try (var classStream = input.getInputStream(input.getJarEntry(DISPLAY_MANAGER))) {
                displayManager = patch(classStream.readAllBytes());
            }
            try (var output = new JarOutputStream(Files.newOutputStream(patched))) {
                var entries = input.entries();
                while (entries.hasMoreElements()) {
                    JarEntry entry = entries.nextElement();
                    JarEntry copy = new JarEntry(entry.getName());
                    copy.setTime(entry.getTime());
                    output.putNextEntry(copy);
                    if (DISPLAY_MANAGER.equals(entry.getName())) {
                        output.write(displayManager);
                    } else {
                        try (var contents = input.getInputStream(entry)) {
                            contents.transferTo(output);
                        }
                    }
                    output.closeEntry();
                }
            }
        }
    }

    private static byte[] patch(byte[] original) throws IOException {
        ClassReader reader = new ClassReader(original);
        ClassNode displayManager = new ClassNode();
        reader.accept(displayManager, 0);
        MethodNode updateVisibility = displayManager.methods.stream()
                .filter(method -> method.name.equals("updateVisibility") && method.desc.equals(
                        "(Lorg/bukkit/entity/ItemDisplay;Lorg/bukkit/entity/Player;Ljava/lang/String;ZZ)V"))
                .findFirst()
                .orElseThrow(() -> new IOException("Missing Capes viewer visibility method"));

        MethodInsnNode packCheck = null;
        AbstractInsnNode packLookup = null;
        for (AbstractInsnNode instruction : updateVisibility.instructions) {
            if (instruction instanceof MethodInsnNode call) {
                if (call.owner.equals("dev/capes/CapesPlugin") && call.name.equals("getPackDelivery")) {
                    // The pack lookup starts with the receiver load before loading the plugin field.
                    packLookup = previousOpcode(previousOpcode(call));
                }
                if (call.owner.equals("dev/capes/PackDelivery") && call.name.equals("has")) {
                    packCheck = call;
                }
            }
        }
        if (packLookup == null || packLookup.getOpcode() != Opcodes.ALOAD
                || packCheck == null || !(nextOpcode(packCheck) instanceof JumpInsnNode reject)
                || reject.getOpcode() != Opcodes.IFEQ) {
            throw new IOException("Unexpected Capes viewer eligibility check");
        }

        // The wearable ItemDisplay is tracked separately from its owner. Use the existing
        // rejection path when Bukkit hides the owner from this particular viewer.
        InsnList ownerVisibility = new InsnList();
        ownerVisibility.add(new VarInsnNode(Opcodes.ALOAD, 7)); // viewer
        ownerVisibility.add(new VarInsnNode(Opcodes.ALOAD, 2)); // owner
        ownerVisibility.add(new MethodInsnNode(Opcodes.INVOKEINTERFACE, PLAYER, "canSee",
                "(Lorg/bukkit/entity/Player;)Z", true));
        ownerVisibility.add(new JumpInsnNode(Opcodes.IFEQ, reject.label));
        updateVisibility.instructions.insertBefore(packLookup, ownerVisibility);

        ClassWriter writer = new ClassWriter(reader, 0);
        displayManager.accept(writer);
        return writer.toByteArray();
    }

    private static AbstractInsnNode previousOpcode(AbstractInsnNode instruction) {
        do {
            instruction = instruction.getPrevious();
        } while (instruction != null && instruction.getOpcode() < 0);
        return instruction;
    }

    private static AbstractInsnNode nextOpcode(AbstractInsnNode instruction) {
        do {
            instruction = instruction.getNext();
        } while (instruction != null && instruction.getOpcode() < 0);
        return instruction;
    }
}
