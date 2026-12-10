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
 * <p>The terminal's script (startup_scripts/blocks.js) puts everything in the button label as {@code icon|name|price|currency|tooltip}
 * because ModJS screens only know plain labels; {@link UiShell} swaps each such button for this class.
 */
final class TerminalButton extends Button.Plain {
    private static final int ICON = 12;
    private static final int PRICE_COIN = 0xFFF2A03D;
    private static final int PRICE_SHARDS = 0xFF8A5CFF;
    private static final int PRICE_RESEARCH = 0xFF35B6C4;

    private final ItemStack icon;
    private final String name;
    private final String price;
    /** 0 for Coins, 1 for Astral Shards, 2 for Research Points: it picks the price color. */
    private final int currency;

    private TerminalButton(Button original, String[] parts, OnPress onPress) {
        super(original.getX(), original.getY(), original.getWidth(), original.getHeight(), Component.literal(parts[1]), onPress, DEFAULT_NARRATION);
        Identifier id = Identifier.tryParse(parts[0]);
        this.icon = id == null ? ItemStack.EMPTY : new ItemStack(BuiltInRegistries.ITEM.getValue(id));
        this.name = parts[1];
        this.price = parts[2];
        this.currency = parts[3].isEmpty() ? 0 : parts[3].charAt(0) - '0';
        setTooltip(Tooltip.create(Component.literal(parts[4])));
    }

    /** The replacement for a ModJS button whose label is in the {@code icon|name|price|currency|tooltip} form, or null for any other button. */
    static TerminalButton replacing(Button original, OnPress onPress) {
        String[] parts = original.getMessage().getString().split("\\|", 5);
        return parts.length == 5 ? new TerminalButton(original, parts, onPress) : null;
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
        graphics.text(font, name, x + 2 + ICON + 3, textY, 0xFFE8ECF2, false);
        graphics.text(font, price, x + getWidth() - 3 - font.width(price), textY, currency == 1 ? PRICE_SHARDS : currency == 2 ? PRICE_RESEARCH : PRICE_COIN, false);
    }
}
