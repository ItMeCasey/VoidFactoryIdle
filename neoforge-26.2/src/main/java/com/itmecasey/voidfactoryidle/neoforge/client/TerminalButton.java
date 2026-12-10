package com.itmecasey.voidfactoryidle.neoforge.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.ItemStack;

/**
 * A shop button of the Trade Terminal: the item's icon at the left (drawn the way inventories draw it, so a block shows as its
 * isometric picture), the name next to it, the price at the right edge and a tooltip that says what the entry does.
 *
 * <p>The terminal's script (startup_scripts/blocks.js) puts everything in the button label as {@code icon|name|price|currency|tooltip|id}
 * because ModJS screens only know plain labels; {@link UiShell} swaps each such button for this class.
 */
final class TerminalButton extends Button.Plain {
    private static final int ICON = 11;
    private static final int PRICE_COIN = 0xFFF2A03D;
    private static final int PRICE_SHARDS = 0xFF8A5CFF;
    private static final int PRICE_RESEARCH = 0xFF35B6C4;
    private static final int PRICE_POOR = 0xFFC25A5A;

    private final ItemStack icon;
    private final String name;
    private final String price;
    /** 0 for Coins, 1 for Astral Shards, 2 for Research Points: it picks the price color. */
    private final int currency;
    private final String id;

    private TerminalButton(Button original, String[] parts, OnPress onPress) {
        super(original.getX(), original.getY(), original.getWidth(), original.getHeight(), Component.literal(parts[1]), onPress, DEFAULT_NARRATION);
        Identifier id = Identifier.tryParse(parts[0]);
        this.icon = id == null ? ItemStack.EMPTY : new ItemStack(BuiltInRegistries.ITEM.getValue(id));
        this.name = parts[1];
        this.price = parts[2];
        this.currency = parts[3].isEmpty() ? 0 : parts[3].charAt(0) - '0';
        this.id = parts[5];
        setTooltip(Tooltip.create(Component.literal(parts[4])));
    }

    /** The replacement for a ModJS button whose label is in the {@code icon|name|price|currency|tooltip|id} form, or null for any other button. */
    static TerminalButton replacing(Button original, OnPress onPress) {
        String[] parts = original.getMessage().getString().split("\\|", 6);
        return parts.length == 6 ? new TerminalButton(original, parts, onPress) : null;
    }

    @Override
    protected void extractContents(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float a) {
        extractDefaultSprite(graphics);
        Font font = Minecraft.getInstance().font;
        int x = getX();
        int y = getY();
        if (!icon.isEmpty()) {
            // the 16 pixel item picture, scaled to fit the row
            float scale = ICON / 16.0F;
            graphics.pose().pushMatrix();
            graphics.pose().translate(x + 2, y + (getHeight() - ICON) / 2.0F);
            graphics.pose().scale(scale, scale);
            graphics.item(icon, 0, 0);
            graphics.pose().popMatrix();
        }
        int textY = y + (getHeight() - 8) / 2;
        boolean owned = ClientState.owned(id);
        boolean locked = !owned && ClientState.locked(id);
        String shown = "platform_tile".equals(id) && !ClientState.tilePrice().isEmpty() ? ClientState.tilePrice() : price;
        boolean affordable = ClientState.canAfford(currency, shown);
        int nameColor = owned || locked ? 0xFF7C8494 : 0xFFE8ECF2;
        // the name never runs into the status or price at the right
        String status = owned ? "Owned" : locked ? "Locked" : ("platform_tile".equals(id) && !ClientState.tilePrice().isEmpty() ? ClientState.tilePrice() : price);
        int room = getWidth() - (2 + ICON + 3) - font.width(status) - 6;
        graphics.text(font, font.plainSubstrByWidth(name, Math.max(0, room)), x + 2 + ICON + 3, textY, nameColor, false);
        if (owned) {
            String done = "Owned";
            graphics.text(font, done, x + getWidth() - 3 - font.width(done), textY, 0xFF6FD08C, false);
        } else if (locked) {
            String lock = "Locked";
            graphics.text(font, lock, x + getWidth() - 3 - font.width(lock), textY, 0xFFB0B6C4, false);
        } else {
            int priceColor = !affordable ? PRICE_POOR : currency == 1 ? PRICE_SHARDS : currency == 2 ? PRICE_RESEARCH : PRICE_COIN;
            graphics.text(font, shown, x + getWidth() - 3 - font.width(shown), textY, priceColor, false);
        }
        if (owned || locked) {
            // dim the whole button so a finished or unavailable entry reads as such at a glance
            graphics.fill(x + 1, y + 1, x + getWidth() - 1, y + getHeight() - 1, 0x66100D1C);
        }
    }
}
