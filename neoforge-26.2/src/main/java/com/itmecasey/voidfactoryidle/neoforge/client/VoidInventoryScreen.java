package com.itmecasey.voidfactoryidle.neoforge.client;

import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.inventory.Slot;

/**
 * The player inventory without the crafting grid, the armor and off-hand slots or the character picture (the game has no crafting
 * and no armor). It is the vanilla inventory menu underneath, so item moving, shift-click and the hotbar keys behave as usual; only the
 * three rows of storage and the hotbar row are shown and can be clicked.
 */
final class VoidInventoryScreen extends AbstractContainerScreen<InventoryMenu> {
    /** The menu puts the storage rows at y 84 to 138 and the hotbar at 142; everything above that is crafting, armor and off hand. */
    private static final int STORAGE_TOP = 84;
    private static final int PANEL_TOP = 60;
    private static final int PANEL_BOTTOM = 166;
    private static final int PANEL_WIDTH = 176;

    VoidInventoryScreen(Player player) {
        super(player.inventoryMenu, player.getInventory(), Component.literal("Inventory"));
    }

    @Override
    protected void init() {
        super.init();
        // center the shown part of the 176 x 166 menu area, not the whole of it
        this.topPos = (this.height - (PANEL_BOTTOM - PANEL_TOP)) / 2 - PANEL_TOP;
        // the Guide opens from here
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Guide"), button -> this.minecraft.gui.setScreen(new GuideScreen(this)))
                .bounds(this.leftPos + PANEL_WIDTH - 46, this.topPos + PANEL_TOP + 2, 40, 12).build());
    }

    private static boolean shown(Slot slot) {
        return slot.y >= STORAGE_TOP;
    }

    @Override
    protected void extractSlots(GuiGraphicsExtractor graphics, int mouseX, int mouseY) {
        // the slot frames first, so an item never sits under a neighbor's frame
        for (Slot slot : this.menu.slots) {
            if (shown(slot)) {
                graphics.fill(slot.x - 1, slot.y - 1, slot.x + 17, slot.y + 17, UiShell.SLOT_EDGE);
                graphics.fill(slot.x, slot.y, slot.x + 16, slot.y + 16, UiShell.SLOT);
            }
        }
        super.extractSlots(graphics, mouseX, mouseY);
    }

    @Override
    protected void extractSlot(GuiGraphicsExtractor graphics, Slot slot, int mouseX, int mouseY) {
        if (shown(slot)) {
            super.extractSlot(graphics, slot, mouseX, mouseY);
        }
    }

    /** The hidden slots cannot be hovered, so they cannot be clicked or hold a highlight. */
    @Override
    protected boolean isHovering(int left, int top, int width, int height, double mouseX, double mouseY) {
        return top >= STORAGE_TOP && super.isHovering(left, top, width, height, mouseX, mouseY);
    }

    @Override
    protected boolean hasClickedOutside(double mouseX, double mouseY, int left, int top) {
        return mouseX < left || mouseY < top + PANEL_TOP || mouseX >= left + PANEL_WIDTH || mouseY >= top + PANEL_BOTTOM;
    }

    @Override
    public void extractBackground(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float a) {
        super.extractBackground(graphics, mouseX, mouseY, a);
        int left = this.leftPos;
        int top = this.topPos + PANEL_TOP;
        graphics.fill(left - 1, top - 1, left + PANEL_WIDTH + 1, this.topPos + PANEL_BOTTOM + 1, UiShell.EDGE);
        graphics.fill(left, top, left + PANEL_WIDTH, this.topPos + PANEL_BOTTOM, UiShell.GLASS);
        // a thin rule under the title and another above the hotbar row
        graphics.fill(left + 6, top + 16, left + PANEL_WIDTH - 6, top + 17, UiShell.SLOT_EDGE);
        graphics.fill(left + 6, this.topPos + 139, left + PANEL_WIDTH - 6, this.topPos + 140, UiShell.SLOT_EDGE);
    }

    @Override
    protected void extractLabels(GuiGraphicsExtractor graphics, int mouseX, int mouseY) {
        graphics.text(this.font, this.title, 8, PANEL_TOP + 5, UiShell.TEXT, false);
    }
}
