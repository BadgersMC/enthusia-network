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
import org.objectweb.asm.tree.FieldInsnNode;
import org.objectweb.asm.tree.InsnList;
import org.objectweb.asm.tree.JumpInsnNode;
import org.objectweb.asm.tree.MethodInsnNode;
import org.objectweb.asm.tree.MethodNode;
import org.objectweb.asm.tree.TypeInsnNode;
import org.objectweb.asm.tree.VarInsnNode;

/** Applies the visibility fix and optionally registers the SMP configuration listener. */
public final class PatchCapeVisibility {
    private static final String INPUT_SHA256 =
            "5496bfa8f26a62f2331e4ef4c4324f6ed0516317cf64b4c9905343ad7d3375f5";
    private static final String DISPLAY_MANAGER = "dev/capes/DisplayManager.class";
    private static final String PLAYER = "org/bukkit/entity/Player";

    public static void main(String[] args) throws Exception {
        if (args.length != 2 && args.length != 3) {
            throw new IllegalArgumentException("Usage: PatchCapeVisibility <original.jar> <patched.jar> [join-classes]");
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
                if (args.length == 3) {
                    for (String name : new String[]{"dev/capes/JoinPacks.class", "dev/capes/JoinPacks$Attempt.class"}) {
                        var extra = new JarEntry(name);
                        extra.setTime(0);
                        output.putNextEntry(extra);
                        Files.copy(Path.of(args[2]).resolve(name), output);
                        output.closeEntry();
                    }
                }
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
                            if (args.length == 3 && entry.getName().equals("dev/capes/PackDelivery.class")) {
                                output.write(installJoinListener(contents.readAllBytes()));
                            } else {
                                contents.transferTo(output);
                            }
                        }
                    }
                    output.closeEntry();
                }
            }
        }
    }

    private static byte[] installJoinListener(byte[] bytes) {
        ClassNode owner = new ClassNode();
        new ClassReader(bytes).accept(owner, 0);
        var ctor = owner.methods.stream().filter(m -> m.name.equals("<init>")
                && m.desc.equals("(Ldev/capes/CapesPlugin;)V")).findFirst().orElseThrow();
        var end = ctor.instructions.getLast();
        while (end.getOpcode() < 0) end = end.getPrevious();
        if (end.getOpcode() != Opcodes.RETURN) throw new IllegalStateException("unexpected constructor");
        var hook = new InsnList();
        hook.add(new TypeInsnNode(Opcodes.NEW, "dev/capes/JoinPacks"));
        hook.add(new VarInsnNode(Opcodes.ALOAD, 1));
        for (String field : new String[]{"sent", "loaded"}) {
            hook.add(new VarInsnNode(Opcodes.ALOAD, 0));
            hook.add(new FieldInsnNode(Opcodes.GETFIELD, owner.name, field, "Ljava/util/Map;"));
        }
        hook.add(new MethodInsnNode(Opcodes.INVOKESPECIAL, "dev/capes/JoinPacks", "<init>",
                "(Ldev/capes/CapesPlugin;Ljava/util/Map;Ljava/util/Map;)V", false));
        ctor.instructions.insertBefore(end, hook);
        var writer = new ClassWriter(ClassWriter.COMPUTE_MAXS);
        owner.accept(writer);
        return writer.toByteArray();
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
