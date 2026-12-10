package com.itmecasey.voidfactoryidle.neoforge.client;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.Slot;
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
        NeoForge.EVENT_BUS.addListener(UiShell::onScreenForeground);
        NeoForge.EVENT_BUS.addListener(UiShell::onScreenInit);
        NeoForge.EVENT_BUS.addListener(UiShell::onPauseMenuInit);
        NeoForge.EVENT_BUS.addListener(UiShell::onCreateWorldOpening);
        NeoForge.EVENT_BUS.addListener(UiShell::onCreateWorldInit);
        NeoForge.EVENT_BUS.addListener(UiShell::onCreateWorldRender);
        NeoForge.EVENT_BUS.addListener(UiShell::onClientTick);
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

    private static final String SCRIPT_SCREEN = "com.itmecasey.modjs.client.ScriptContainerScreen";

    /**
     * The screens of scripted blocks (the Trade Terminal and the machines) are drawn by ModJS with grey vanilla slots. After the screen's
     * contents are drawn, the slots are painted again in the game's own dark style, with their items on top, and the panel gets an edge.
     */
    private static void onScreenForeground(ScreenEvent.Render.Foreground event) {
        Screen screen = event.getScreen();
        if (!(screen instanceof AbstractContainerScreen<?> container) || !screen.getClass().getName().equals(SCRIPT_SCREEN)) {
            return;
        }
        GuiGraphicsExtractor graphics = event.getGuiGraphics();
        Font font = Minecraft.getInstance().font;
        int left = container.getLeftPos();
        int top = container.getTopPos();
        graphics.outline(left - 1, top - 1, container.getImageWidth() + 2, container.getImageHeight() + 2, EDGE);
        // ModJS draws the "Inventory" label in the vanilla dark grey, which is unreadable on the dark panel: draw it again in the light text
        int labelX = (container.getImageWidth() - 176) / 2 + 8;
        int labelY = container.getImageHeight() - 94;
        graphics.fill(left + labelX - 1, top + labelY - 1, left + labelX + 52, top + labelY + 9, 0xFF181426);
        graphics.text(font, Component.literal("Inventory"), left + labelX, top + labelY, TEXT, false);
        graphics.fill(left + 7, top + 5, left + 7 + font.width(container.getTitle()) + 2, top + 15, 0xFF181426);
        graphics.text(font, container.getTitle(), left + 8, top + 6, TEXT, false);
        // the balance in the top right corner of the terminal and the lab
        String title = container.getTitle().getString();
        if (title.equals("Trade Terminal")) {
            String text = ClientState.grouped(ClientState.balance(0)) + " Coins   " + ClientState.grouped(ClientState.balance(1)) + " Shards";
            graphics.text(font, text, left + container.getImageWidth() - 8 - font.width(text), top + 6, 0xFFF2A03D, false);
        } else if (title.equals("Research Lab")) {
            String text = ClientState.grouped(ClientState.balance(2)) + " Research Points";
            graphics.text(font, text, left + container.getImageWidth() - 8 - font.width(text), top + 6, 0xFF35B6C4, false);
        }
        Slot hovered = container.getHoveredSlot();
        for (Slot slot : container.getMenu().slots) {
            int x = left + slot.x;
            int y = top + slot.y;
            graphics.fill(x - 1, y - 1, x + 17, y + 17, SLOT_EDGE);
            graphics.fill(x, y, x + 16, y + 16, SLOT);
            ItemStack stack = slot.getItem();
            if (!stack.isEmpty()) {
                graphics.item(stack, x, y);
                graphics.itemDecorations(font, stack, x, y);
            }
            if (slot == hovered) {
                graphics.fill(x, y, x + 16, y + 16, 0x50FFFFFF);
            }
        }
    }

    /** Swaps the Trade Terminal's plain ModJS buttons for {@link TerminalButton}s (icon, name, price, tooltip), keeping their order and action. */
    private static void onScreenInit(ScreenEvent.Init.Post event) {
        Screen screen = event.getScreen();
        if (!(screen instanceof AbstractContainerScreen<?> container) || !screen.getClass().getName().equals(SCRIPT_SCREEN)) {
            return;
        }
        List<Button> originals = new ArrayList<>();
        for (GuiEventListener listener : event.getListenersList()) {
            if (listener instanceof Button button && button.getMessage().getString().contains("|")) {
                originals.add(button);
            }
        }
        for (int index = 0; index < originals.size(); index++) {
            Button original = originals.get(index);
            int buttonIndex = index;
            TerminalButton replacement = TerminalButton.replacing(original, pressed -> {
                Minecraft mc = Minecraft.getInstance();
                if (mc.gameMode != null) {
                    mc.gameMode.handleInventoryButtonClick(container.getMenu().containerId, buttonIndex);
                }
            });
            if (replacement != null) {
                event.removeListener(original);
                event.addListener(replacement);
            }
        }
    }

    /**
     * The pause menu keeps Back to Game, Options and the way out. Advancements, Statistics and the row of feedback, bug report, server and
     * report icons belong to the game this one replaces, so they go and the three buttons close up.
     */
    private static void onPauseMenuInit(ScreenEvent.Init.Post event) {
        if (!(event.getScreen() instanceof net.minecraft.client.gui.screens.PauseScreen)) {
            return;
        }
        List<Button> keep = new ArrayList<>();
        for (GuiEventListener listener : new ArrayList<>(event.getListenersList())) {
            if (!(listener instanceof net.minecraft.client.gui.components.AbstractWidget widget)) {
                continue;
            }
            String label = widget.getMessage().getString();
            boolean wanted = listener instanceof Button && (label.startsWith("Back") || label.startsWith("Options") || label.startsWith("Disconnect")
                    || label.startsWith("Save") || label.startsWith("Quit"));
            if (wanted) {
                keep.add((Button) listener);
            } else if (listener instanceof net.minecraft.client.gui.components.Button || widget.getWidth() <= 40 || label.isEmpty()) {
                event.removeListener(listener);
            }
        }
        keep.sort(java.util.Comparator.comparingInt(Button::getY));
        if (!keep.isEmpty()) {
            int y = keep.get(0).getY();
            for (Button button : keep) {
                button.setY(y);
                y += button.getHeight() + 4;
            }
        }
    }

    /** Every way into the vanilla Create World screen (the world list's button included) goes to the New Game screen instead. */
    private static void onCreateWorldOpening(ScreenEvent.Opening event) {
        if (event.getNewScreen() instanceof net.minecraft.client.gui.screens.worldselection.CreateWorldScreen) {
            com.itmecasey.voidfactoryidle.VoidFactory.LOGGER.info("Create World screen opening, New Game flow active: {}", NewGameScreen.creating());
        }
        if (event.getNewScreen() instanceof net.minecraft.client.gui.screens.worldselection.CreateWorldScreen && !NewGameScreen.creating()) {
            event.setNewScreen(new NewGameScreen(event.getCurrentScreen()));
        }
    }

    /** When the New Game flow opened the vanilla screen, fill it in and press Create. */
    private static void onCreateWorldInit(ScreenEvent.Init.Post event) {
        if (event.getScreen() instanceof net.minecraft.client.gui.screens.worldselection.CreateWorldScreen create && NewGameScreen.creating()) {
            com.itmecasey.voidfactoryidle.VoidFactory.LOGGER.info("Create World screen built, filling it in");
            NewGameScreen.drive(create);
        }
    }

    /** The vanilla screen is never drawn: it is only a tool of the New Game flow. */
    private static void onCreateWorldRender(ScreenEvent.Render.Pre event) {
        if (event.getScreen() instanceof net.minecraft.client.gui.screens.worldselection.CreateWorldScreen) {
            event.setCanceled(true);
        }
    }

    private static String lastScreen = "";

    /** Logs every change of screen while a new game is being created, so a stalled creation shows where it stopped. */
    private static void onClientTick(net.neoforged.neoforge.client.event.ClientTickEvent.Post event) {
        if (!NewGameScreen.creating() && !NewGameScreen.recentlyCreating()) {
            return;
        }
        Screen screen = Minecraft.getInstance().gui.screen();
        String name = screen == null ? "none" : screen.getClass().getName();
        if (!name.equals(lastScreen)) {
            lastScreen = name;
            com.itmecasey.voidfactoryidle.VoidFactory.LOGGER.info("New Game: the screen is now {}", name);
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
