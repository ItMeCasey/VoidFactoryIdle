package com.itmecasey.voidfactoryidle.neoforge.client;

import com.itmecasey.voidfactoryidle.VoidFactory;
import java.util.Comparator;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.options.AccessibilityOptionsScreen;
import net.minecraft.client.gui.screens.worldselection.CreateWorldScreen;
import net.minecraft.client.gui.screens.worldselection.SelectWorldScreen;
import net.minecraft.world.level.storage.LevelSummary;

/**
 * The main menu buttons that need real game calls, as the {@code VoidFactoryClient} global in client scripts: continue the last game, start
 * a new one, and open the accessibility options. Each falls back to a screen the player can use, so a button never does nothing.
 */
public final class ClientApi {
    /** Called by the HUD script once a second: the numbers the terminal and lab screens use to show states. All text, because amounts can be huge. */
    public void setState(String coins, String shards, String researchPoints, String ownedCsv, String lockedCsv, String tilePrice) {
        ClientState.set(coins, shards, researchPoints, ownedCsv, lockedCsv, tilePrice);
    }

    /**
     * Development only: moves the game's own mouse position (in scaled GUI coordinates) so a screenshot run can hover a button. It does nothing unless
     * run/modjs/dev_client.json exists, and it never touches the operating system's cursor.
     */
    public void devMouse(double x, double y) {
        if (!java.nio.file.Files.exists(net.neoforged.fml.loading.FMLPaths.GAMEDIR.get().resolve("modjs").resolve("dev_client.json"))) {
            return;
        }
        try {
            Object handler = Minecraft.getInstance().mouseHandler;
            for (String[] field : new String[][] {{"xpos"}, {"ypos"}}) {
                java.lang.reflect.Field f = handler.getClass().getDeclaredField(field[0]);
                f.setAccessible(true);
                double scale = Minecraft.getInstance().getWindow().getGuiScale();
                f.setDouble(handler, (field[0].equals("xpos") ? x : y) * scale);
            }
        } catch (ReflectiveOperationException | RuntimeException e) {
            VoidFactory.LOGGER.warn("devMouse failed: {}", e.toString());
        }
    }

    /** Loads the world played most recently; with no world to continue, opens the new game screen. */
    /** Opens the Guide on the given page (0 is the first). */
    public void openGuide(int page) {
        net.minecraft.client.Minecraft mc = net.minecraft.client.Minecraft.getInstance();
        mc.gui.setScreen(new GuideScreen(mc.gui.screen(), page));
    }

    public void continueGame() {
        Minecraft mc = Minecraft.getInstance();
        Screen back = mc.gui.screen();
        try {
            mc.getLevelSource().loadLevelSummaries(mc.getLevelSource().findLevelCandidates()).thenAcceptAsync(summaries -> {
                LevelSummary last = summaries.stream()
                    .filter(s -> !s.isLocked() && !s.isDisabled() && !s.requiresManualConversion() && s.primaryActionActive())
                    .max(Comparator.comparingLong(LevelSummary::getLastPlayed))
                    .orElse(null);
                if (last == null) {
                    newGame();
                } else {
                    mc.createWorldOpenFlows().openWorld(last.getLevelId(), () -> mc.gui.setScreen(back));
                }
            }, mc);
        } catch (Exception e) {
            VoidFactory.LOGGER.warn("Continue could not list the saved worlds, opening the world list: {}", e.toString());
            mc.gui.setScreen(new SelectWorldScreen(back));
        }
    }

    /** Development only (needs run/modjs/dev_client.json): creates a world as the New Game screen would, with this name. */
    public void devCreateWorld(String name) {
        if (java.nio.file.Files.exists(net.neoforged.fml.loading.FMLPaths.GAMEDIR.get().resolve("modjs").resolve("dev_client.json"))) {
            Minecraft mc = Minecraft.getInstance();
            NewGameScreen.begin(mc, mc.gui.screen(), name);
        }
    }

    /** Opens the New Game screen, which only asks for a name; leaving it returns to the screen the player came from. */
    public void newGame() {
        Minecraft mc = Minecraft.getInstance();
        mc.gui.setScreen(new NewGameScreen(mc.gui.screen()));
    }

    /** The versions shown in the corner of the main menu, read from the running game: Minecraft, NeoForge and ModJS, one per line. */
    public String versions() {
        StringBuilder line = new StringBuilder("Minecraft ").append(net.minecraft.SharedConstants.getCurrentVersion().name());
        for (String[] mod : new String[][] {{"neoforge", "NeoForge"}, {"modjs", "ModJS"}}) {
            net.neoforged.fml.ModList.get().getModContainerById(mod[0])
                .ifPresent(c -> line.append('\n').append(mod[1]).append(' ').append(c.getModInfo().getVersion()));
        }
        return line.toString();
    }

    public void accessibility() {
        Minecraft mc = Minecraft.getInstance();
        mc.gui.setScreen(new AccessibilityOptionsScreen(mc.gui.screen(), mc.options));
    }
}
