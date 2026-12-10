package com.itmecasey.voidfactoryidle.neoforge;

import com.itmecasey.voidfactoryidle.VoidFactory;
import java.nio.file.Files;
import java.nio.file.Path;
import net.neoforged.fml.ModList;
import net.neoforged.neoforgespi.language.IModFileInfo;

/**
 * Gives ModJS the game's scripts, which ship inside this mod's jar under {@code modjs_pack/}. ModJS adds the pack as an extra script
 * root, so its startup, server and client scripts, assets and data load before the game folder's own files (which can override them).
 * Called from the mod constructor, which runs before ModJS because the mod is ordered BEFORE it.
 */
final class ScriptPack {
    private ScriptPack() {}

    static void install() {
        try {
            Path pack = locate();
            if (pack == null || !Files.isDirectory(pack)) {
                VoidFactory.LOGGER.error("The script pack modjs_pack/ is missing from the mod, so the game has no content");
                return;
            }
            Class.forName("com.itmecasey.modjs.script.ScriptManager").getMethod("addRoot", Path.class).invoke(null, pack);
            VoidFactory.LOGGER.info("Added the script pack {} to ModJS", pack);
        } catch (ClassNotFoundException | NoSuchMethodException e) {
            VoidFactory.LOGGER.error("ModJS is missing or too old (it needs ScriptManager.addRoot): {}", e.toString());
        } catch (ReflectiveOperationException | RuntimeException e) {
            VoidFactory.LOGGER.error("Could not add the script pack to ModJS", e);
        }
    }

    /** The modjs_pack folder of this mod: a plain folder in a dev run, a folder inside the jar when the mod is packaged. */
    private static Path locate() {
        IModFileInfo info = ModList.get().getModFileById(VoidFactory.MODID);
        if (info == null) {
            return null;
        }
        for (Path root : info.getFile().getContents().getContentRoots()) {
            Path pack = root.resolve("modjs_pack");
            if (Files.isDirectory(pack)) {
                return pack;
            }
        }
        return null;
    }
}
