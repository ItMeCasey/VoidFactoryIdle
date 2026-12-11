package com.itmecasey.voidfactoryidle.neoforge.client;

import com.google.gson.Gson;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.itmecasey.voidfactoryidle.VoidFactory;
import java.io.InputStreamReader;
import java.io.Reader;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.item.ItemStack;

/**
 * The in-game guide: a list of pages on the left (controls, belts, nodes, every machine with its recipes, research, skills, the Monument,
 * Void Collapse, the shop and every item) and the open page on the right, scrolled with the mouse wheel. The content is written into
 * {@code guide.json} from the game's own data files by scripts/make_guide.py, so it never disagrees with the game.
 */
final class GuideScreen extends Screen {
    private static final Identifier CONTENT = Identifier.fromNamespaceAndPath(VoidFactory.MODID, "guide.json");
    private static final int WIDTH = 440;
    private static final int HEIGHT = 250;
    private static final int TAB_X = 8;
    private static final int TAB_Y = 26;
    private static final int TAB_W = 118;
    private static final int TAB_H = 11;
    private static final int BODY_X = 134;
    private static final int ICON = 12;

    private record Page(String title, ItemStack icon, List<JsonObject> rows) {}

    private static volatile List<Page> pages;

    private final Screen back;
    private int selected;
    private double scroll;
    private int contentHeight;
    private final List<Object[]> hovers = new ArrayList<>();   // {x, y, w, h, ItemStack} of the icons drawn this frame

    GuideScreen(Screen back) {
        this(back, 0);
    }

    GuideScreen(Screen back, int page) {
        super(Component.literal("Guide"));
        this.back = back;
        this.selected = Math.max(0, page);
    }

    private static ItemStack stack(String id) {
        Identifier identifier = Identifier.tryParse(id);
        return identifier == null ? ItemStack.EMPTY : new ItemStack(BuiltInRegistries.ITEM.getValue(identifier));
    }

    private static List<Page> pages() {
        List<Page> loaded = pages;
        if (loaded != null) {
            return loaded;
        }
        List<Page> list = new ArrayList<>();
        try (Reader reader = new InputStreamReader(Minecraft.getInstance().getResourceManager().getResourceOrThrow(CONTENT).open())) {
            JsonObject root = new Gson().fromJson(reader, JsonObject.class);
            for (JsonElement element : root.getAsJsonArray("pages")) {
                JsonObject o = element.getAsJsonObject();
                List<JsonObject> rows = new ArrayList<>();
                for (JsonElement row : o.getAsJsonArray("rows")) {
                    rows.add(row.getAsJsonObject());
                }
                list.add(new Page(o.get("title").getAsString(), stack(o.get("icon").getAsString()), rows));
            }
        } catch (Exception e) {
            VoidFactory.LOGGER.warn("guide.json could not be read: {}", e.toString());
        }
        pages = list;
        return list;
    }

    private int left() {
        return (this.width - WIDTH) / 2;
    }

    private int top() {
        return (this.height - HEIGHT) / 2;
    }

    private int bodyWidth() {
        return WIDTH - BODY_X - 10;
    }

    private int bodyHeight() {
        return HEIGHT - TAB_Y - 8;
    }

    @Override
    public void onClose() {
        this.minecraft.gui.setScreen(this.back);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public boolean mouseClicked(MouseButtonEvent event, boolean doubleClick) {
        if (event.button() == 0) {
            double x = event.x() - left() - TAB_X;
            double y = event.y() - top() - TAB_Y;
            if (x >= 0 && x < TAB_W && y >= 0) {
                int index = (int) (y / TAB_H);
                if (index < pages().size()) {
                    selected = index;
                    scroll = 0;
                    return true;
                }
            }
        }
        return super.mouseClicked(event, doubleClick);
    }

    @Override
    public boolean mouseScrolled(double x, double y, double scrollX, double scrollY) {
        scroll = Math.max(0, Math.min(Math.max(0, contentHeight - bodyHeight()), scroll - scrollY * 18));
        return true;
    }

    @Override
    public void extractRenderState(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float a) {
        super.extractRenderState(graphics, mouseX, mouseY, a);
        Font font = this.font;
        int left = left();
        int top = top();
        graphics.fill(left - 1, top - 1, left + WIDTH + 1, top + HEIGHT + 1, UiShell.EDGE);
        graphics.fill(left, top, left + WIDTH, top + HEIGHT, UiShell.GLASS);
        graphics.text(font, "Guide", left + 8, top + 8, UiShell.AMBER, false);
        graphics.fill(left + 6, top + 20, left + WIDTH - 6, top + 21, UiShell.SLOT_EDGE);
        graphics.fill(left + BODY_X - 5, top + TAB_Y, left + BODY_X - 4, top + HEIGHT - 8, UiShell.SLOT_EDGE);
        List<Page> list = pages();
        if (list.isEmpty()) {
            graphics.text(font, "The guide could not be loaded.", left + BODY_X, top + TAB_Y, UiShell.TEXT, false);
            return;
        }
        for (int i = 0; i < list.size(); i++) {
            int y = top + TAB_Y + i * TAB_H;
            boolean over = mouseX >= left + TAB_X && mouseX < left + TAB_X + TAB_W && mouseY >= y && mouseY < y + TAB_H;
            if (i == selected) {
                graphics.fill(left + TAB_X, y, left + TAB_X + TAB_W, y + TAB_H, 0x55F2A03D);
            } else if (over) {
                graphics.fill(left + TAB_X, y, left + TAB_X + TAB_W, y + TAB_H, 0x33FFFFFF);
            }
            icon(graphics, list.get(i).icon(), left + TAB_X + 1, y + 1, 9);
            graphics.text(font, font.plainSubstrByWidth(list.get(i).title(), TAB_W - 14), left + TAB_X + 13, y + 2, i == selected ? UiShell.TEXT : UiShell.MUTED, false);
        }
        hovers.clear();
        int x0 = left + BODY_X;
        int y0 = top + TAB_Y;
        graphics.enableScissor(x0, y0, x0 + bodyWidth(), y0 + bodyHeight());
        int y = y0 - (int) scroll;
        Page page = list.get(selected);
        graphics.text(font, page.title(), x0, y, UiShell.AMBER, false);
        y += 16;
        for (JsonObject row : page.rows()) {
            y = drawRow(graphics, font, row, x0, y);
        }
        contentHeight = y + (int) scroll - y0 + 4;
        graphics.disableScissor();
        // a scroll bar when the page is longer than the window
        if (contentHeight > bodyHeight()) {
            int barHeight = Math.max(12, bodyHeight() * bodyHeight() / contentHeight);
            int barY = y0 + (int) ((bodyHeight() - barHeight) * (scroll / (contentHeight - bodyHeight())));
            graphics.fill(left + WIDTH - 7, y0, left + WIDTH - 5, y0 + bodyHeight(), UiShell.SLOT);
            graphics.fill(left + WIDTH - 7, barY, left + WIDTH - 5, barY + barHeight, UiShell.AMBER);
        }
        if (mouseX >= x0 && mouseX < x0 + bodyWidth() && mouseY >= y0 && mouseY < y0 + bodyHeight()) {
            for (Object[] hover : hovers) {
                int hx = (Integer) hover[0];
                int hy = (Integer) hover[1];
                if (mouseX >= hx && mouseX < hx + ICON && mouseY >= hy && mouseY < hy + ICON) {
                    graphics.setTooltipForNextFrame(font, (ItemStack) hover[2], mouseX, mouseY);
                    break;
                }
            }
        }
    }

    private static void icon(GuiGraphicsExtractor graphics, ItemStack stack, int x, int y, int size) {
        if (stack.isEmpty()) {
            return;
        }
        float scale = size / 16.0F;
        graphics.pose().pushMatrix();
        graphics.pose().translate(x, y);
        graphics.pose().scale(scale, scale);
        graphics.item(stack, 0, 0);
        graphics.pose().popMatrix();
    }

    private int drawRow(GuiGraphicsExtractor graphics, Font font, JsonObject row, int x, int y) {
        String type = row.get("t").getAsString();
        int width = bodyWidth() - 6;
        switch (type) {
            case "gap" -> {
                return y + 6;
            }
            case "head" -> {
                graphics.text(font, row.get("text").getAsString(), x, y + 2, UiShell.AMBER, false);
                graphics.fill(x, y + 12, x + width, y + 13, UiShell.SLOT_EDGE);
                return y + 16;
            }
            case "text" -> {
                List<FormattedCharSequence> lines = font.split(Component.literal(row.get("text").getAsString()), width);
                for (int i = 0; i < lines.size(); i++) {
                    graphics.text(font, lines.get(i), x, y + i * 10, UiShell.TEXT, false);
                }
                return y + lines.size() * 10 + 3;
            }
            case "item" -> {
                List<FormattedCharSequence> lines = font.split(Component.literal(row.get("text").getAsString()), width - ICON - 4);
                ItemStack stack = stack(row.get("icon").getAsString().contains(":") ? row.get("icon").getAsString() : VoidFactory.MODID + ":" + row.get("icon").getAsString());
                icon(graphics, stack, x, y, ICON);
                hovers.add(new Object[] {x, y, stack});
                for (int i = 0; i < lines.size(); i++) {
                    graphics.text(font, lines.get(i), x + ICON + 4, y + 2 + i * 10, UiShell.TEXT, false);
                }
                return y + Math.max(ICON, lines.size() * 10 + 2) + 3;
            }
            case "recipe" -> {
                int cx = x;
                cx = drawStacks(graphics, font, row.getAsJsonArray("in"), cx, y);
                graphics.text(font, "->", cx + 2, y + 2, UiShell.MUTED, false);
                cx += font.width("->") + 8;
                drawStacks(graphics, font, row.getAsJsonArray("out"), cx, y);
                String time = row.get("secs").getAsString();
                graphics.text(font, time, x + width - font.width(time), y + 2, UiShell.MUTED, false);
                return y + ICON + 6;
            }
            default -> {
                return y;
            }
        }
    }

    /** Draws icon-and-count pairs separated by plus signs; returns the x after the last one. */
    private int drawStacks(GuiGraphicsExtractor graphics, Font font, JsonArray array, int x, int y) {
        int cx = x;
        for (int i = 0; i < array.size(); i++) {
            JsonObject o = array.get(i).getAsJsonObject();
            ItemStack stack = stack(o.get("id").getAsString());
            icon(graphics, stack, cx, y, ICON);
            hovers.add(new Object[] {cx, y, stack});
            String count = o.get("count").getAsInt() + "";
            graphics.text(font, count, cx + ICON + 1, y + 2, UiShell.TEXT, false);
            cx += ICON + 1 + font.width(count) + 4;
            if (i < array.size() - 1) {
                graphics.text(font, "+", cx, y + 2, UiShell.MUTED, false);
                cx += font.width("+") + 5;
            }
        }
        return cx;
    }
}
