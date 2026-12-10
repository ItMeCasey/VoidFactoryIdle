package com.itmecasey.voidfactoryidle.neoforge.client;

import java.util.Set;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.client.event.RenderGuiLayerEvent;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import net.neoforged.neoforge.common.NeoForge;

/**
 * The game's own screen chrome in play: the hotbar, no survival bars, and an inventory screen without the crafting grid. It uses the
 * same glass and amber palette as the scripted HUD (scripts/client_scripts/hud.js). The text uses the game's own font, which the
 * resource pack replaces (scripts/make_font.py). Menus before a world are handled by {@link MenuBackground} and the title script.
 */
public final class UiShell {
    // the palette shared with hud.js
    static final int GLASS = 0xE6181426;
    static final int EDGE = 0xFF2F2B45;
    static final int SLOT = 0xFF100D1C;
    static final int SLOT_EDGE = 0xFF2A2640;
    static final int AMBER = 0xFFF2A03D;
    static final int TEXT = 0xFFE8ECF2;
    static final int MUTED = 0xFF8798A8;

    /** Survival and experience bars: an idle factory has no health, food, air, armor or levels to show. */
    private static final Set<Identifier> HIDDEN_LAYERS = Set.of(
            VanillaGuiLayers.PLAYER_HEALTH,
            VanillaGuiLayers.ARMOR_LEVEL,
            VanillaGuiLayers.FOOD_LEVEL,
            VanillaGuiLayers.AIR_LEVEL,
            VanillaGuiLayers.VEHICLE_HEALTH,
            VanillaGuiLayers.EXPERIENCE_LEVEL,
            VanillaGuiLayers.CONTEXTUAL_INFO_BAR,
            VanillaGuiLayers.CONTEXTUAL_INFO_BAR_BACKGROUND);

    private static final int SLOTS = 9;
    private static final int PITCH = 20;

    private UiShell() {}

    public static void install() {
        NeoForge.EVENT_BUS.addListener(UiShell::onLayer);
        NeoForge.EVENT_BUS.addListener(UiShell::onScreenOpening);
    }

    private static void onLayer(RenderGuiLayerEvent.Pre event) {
        Identifier name = event.getName();
        if (HIDDEN_LAYERS.contains(name)) {
            event.setCanceled(true);
        } else if (name.equals(VanillaGuiLayers.HOTBAR)) {
            event.setCanceled(true);
            drawHotbar(event.getGuiGraphics());
        }
    }

    /** Swaps the vanilla survival inventory (with its crafting grid) for ours. Creative's own screen stays, it is the item browser. */
    private static void onScreenOpening(ScreenEvent.Opening event) {
        Player player = Minecraft.getInstance().player;
        if (player != null && event.getNewScreen() instanceof InventoryScreen && !player.hasInfiniteMaterials()) {
            event.setNewScreen(new VoidInventoryScreen(player));
        }
    }

    private static void drawHotbar(GuiGraphicsExtractor graphics) {
        Minecraft mc = Minecraft.getInstance();
        Player player = mc.player;
        if (player == null || mc.gui.hud.isHidden()) {
            return;
        }
        Inventory inventory = player.getInventory();
        Font font = mc.font;
        int width = SLOTS * PITCH + 4;
        int left = (graphics.guiWidth() - width) / 2;
        int top = graphics.guiHeight() - 28;
        graphics.fill(left - 1, top - 1, left + width + 1, top + 25, EDGE);
        graphics.fill(left, top, left + width, top + 24, GLASS);
        int selected = inventory.getSelectedSlot();
        for (int i = 0; i < SLOTS; i++) {
            int x = left + 4 + i * PITCH;
            int y = top + 4;
            boolean on = i == selected;
            graphics.fill(x - 2, y - 2, x + 18, y + 18, on ? AMBER : SLOT_EDGE);
            graphics.fill(x - 1, y - 1, x + 17, y + 17, SLOT);
            ItemStack stack = inventory.getItem(i);
            if (!stack.isEmpty()) {
                graphics.item(stack, x, y);
                graphics.itemDecorations(font, stack, x, y);
            }
        }
    }
}
