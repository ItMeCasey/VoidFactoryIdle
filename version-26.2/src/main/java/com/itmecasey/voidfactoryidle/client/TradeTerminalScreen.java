package com.itmecasey.voidfactoryidle.client;

import com.itmecasey.voidfactoryidle.core.ShopCatalog;
import com.itmecasey.voidfactoryidle.core.ShopEntry;
import com.itmecasey.voidfactoryidle.menu.TradeTerminalMenu;
import java.util.Locale;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;

/**
 * The Trade Terminal screen: Coins and Astral Shards on top, the shop list, a Sell all button for the sell slots, and the inventory.
 * Drawn with plain fills so it needs no texture; the layout is in menu-relative coordinates (the pose is translated by leftPos/topPos
 * while labels and slots draw).
 */
public class TradeTerminalScreen extends AbstractContainerScreen<TradeTerminalMenu> {
    private static final int PANEL = 0xFF2B2B33;
    private static final int PANEL_EDGE = 0xFF111116;
    private static final int SLOT = 0xFF14141A;
    private static final int ROW = 0xFF3A3A46;
    private static final int ROW_HOVER = 0xFF4C4C5C;
    private static final int TEXT = 0xFFE6E6EE;
    private static final int TEXT_DIM = 0xFF8A8A96;
    private static final int TEXT_BOUGHT = 0xFF7FD68A;
    private static final int COINS = 0xFFFFD24A;
    private static final int SHARDS = 0xFFB48CFF;

    private static final int ROW_X = 8;
    private static final int ROW_Y = 38;
    private static final int ROW_W = 160;
    private static final int ROW_H = 14;
    private static final int SELL_X = 108;
    private static final int SELL_Y = 109;
    private static final int SELL_W = 60;
    private static final int SELL_H = 12;

    public TradeTerminalScreen(TradeTerminalMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title, 176, 234);
    }

    @Override
    public void extractBackground(GuiGraphicsExtractor g, int mouseX, int mouseY, float a) {
        super.extractBackground(g, mouseX, mouseY, a);
        g.fill(leftPos - 1, topPos - 1, leftPos + imageWidth + 1, topPos + imageHeight + 1, PANEL_EDGE);
        g.fill(leftPos, topPos, leftPos + imageWidth, topPos + imageHeight, PANEL);
        for (net.minecraft.world.inventory.Slot slot : menu.slots) {
            int x = leftPos + slot.x;
            int y = topPos + slot.y;
            g.fill(x - 1, y - 1, x + 17, y + 17, SLOT);
        }
    }

    @Override
    protected void extractLabels(GuiGraphicsExtractor g, int mouseX, int mouseY) {
        g.text(font, title, 8, 5, TEXT, false);
        g.text(font, Component.translatable("gui.voidfactoryidle.coins", format(menu.coins())), 8, 17, COINS, false);
        g.text(font, Component.translatable("gui.voidfactoryidle.astral_shards", format(menu.astralShards())), 8, 27, SHARDS, false);

        int relX = mouseX - leftPos;
        int relY = mouseY - topPos;
        for (int i = 0; i < ShopCatalog.ENTRIES.size(); i++) {
            ShopEntry entry = ShopCatalog.ENTRIES.get(i);
            int y = ROW_Y + i * ROW_H;
            boolean hovered = inside(relX, relY, ROW_X, y, ROW_W, ROW_H - 1);
            g.fill(ROW_X, y, ROW_X + ROW_W, y + ROW_H - 1, hovered ? ROW_HOVER : ROW);
            boolean bought = menu.bought(i);
            boolean locked = entry.requires() != null && !menu.bought(indexOf(entry.requires()));
            boolean oneTimeDone = bought && !entry.repeatable();
            int color = oneTimeDone ? TEXT_BOUGHT : locked || menu.coins() < entry.cost() ? TEXT_DIM : TEXT;
            g.text(font, Component.translatable(entry.nameKey()), ROW_X + 4, y + 3, color, false);
            String cost = oneTimeDone ? "✓" : format(entry.cost());
            g.text(font, cost, ROW_X + ROW_W - 4 - font.width(cost), y + 3, color, false);
        }

        boolean sellHover = inside(relX, relY, SELL_X, SELL_Y, SELL_W, SELL_H);
        g.fill(SELL_X, SELL_Y, SELL_X + SELL_W, SELL_Y + SELL_H, sellHover ? ROW_HOVER : ROW);
        Component sell = Component.translatable("gui.voidfactoryidle.sell_all");
        g.text(font, sell, SELL_X + (SELL_W - font.width(sell)) / 2, SELL_Y + 2, TEXT, false);
    }

    @Override
    public boolean mouseClicked(MouseButtonEvent event, boolean doubleClick) {
        double relX = event.x() - leftPos;
        double relY = event.y() - topPos;
        if (inside(relX, relY, SELL_X, SELL_Y, SELL_W, SELL_H)) {
            send(TradeTerminalMenu.BUTTON_SELL_ALL);
            return true;
        }
        for (int i = 0; i < ShopCatalog.ENTRIES.size(); i++) {
            if (inside(relX, relY, ROW_X, ROW_Y + i * ROW_H, ROW_W, ROW_H - 1)) {
                send(i);
                return true;
            }
        }
        return super.mouseClicked(event, doubleClick);
    }

    private void send(int buttonId) {
        if (minecraft != null && minecraft.gameMode != null) {
            minecraft.gameMode.handleInventoryButtonClick(menu.containerId, buttonId);
        }
    }

    private static int indexOf(String id) {
        for (int i = 0; i < ShopCatalog.ENTRIES.size(); i++) {
            if (ShopCatalog.ENTRIES.get(i).id().equals(id)) {
                return i;
            }
        }
        return 0;
    }

    private static boolean inside(double x, double y, int left, int top, int w, int h) {
        return x >= left && x < left + w && y >= top && y < top + h;
    }

    private static String format(long value) {
        return String.format(Locale.ROOT, "%,d", value);
    }
}
