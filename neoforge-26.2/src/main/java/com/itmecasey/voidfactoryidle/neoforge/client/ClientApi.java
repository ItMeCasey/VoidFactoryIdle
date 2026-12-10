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
    /** Loads the world played most recently; with no world to continue, opens the new game screen. */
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

    /** Opens the create world screen; leaving it returns to the screen the player came from. */
    public void newGame() {
        Minecraft mc = Minecraft.getInstance();
        Screen back = mc.gui.screen();
        CreateWorldScreen.openFresh(mc, () -> mc.gui.setScreen(back));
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

    /** The game's own copyright line from the vanilla main menu (the title.credits text), in the player's language. */
    public String copyright() {
        return net.minecraft.client.resources.language.I18n.get("title.credits");
    }

    public void accessibility() {
        Minecraft mc = Minecraft.getInstance();
        mc.gui.setScreen(new AccessibilityOptionsScreen(mc.gui.screen(), mc.options));
    }
}
