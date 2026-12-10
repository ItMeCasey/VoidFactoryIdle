package com.itmecasey.voidfactoryidle.neoforge.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.resources.Identifier;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.common.NeoForge;

/**
 * Puts the space background (the home wallpaper without the platform island) behind every screen that is shown without a world (world list, create world, options, mods, accessibility...),
 * scaled to cover the window. The screens' own background tile is made mostly transparent by the game's resources, so the wallpaper shows
 * through. In a world the screens are drawn normally.
 */
public final class MenuBackground {
    private static final Identifier WALLPAPER = Identifier.fromNamespaceAndPath("voidfactoryidle", "textures/gui/background.png");
    private static final int TEXTURE_WIDTH = 1920;
    private static final int TEXTURE_HEIGHT = 1080;

    private MenuBackground() {}

    public static void install() {
        NeoForge.EVENT_BUS.addListener(MenuBackground::onScreenRender);
    }

    private static void onScreenRender(ScreenEvent.Render.Pre event) {
        if (Minecraft.getInstance().level != null) {
            return;
        }
        GuiGraphicsExtractor graphics = event.getGuiGraphics();
        int width = graphics.guiWidth();
        int height = graphics.guiHeight();
        // cover: show as much of the picture as fits the window's shape, centered
        double screenAspect = (double) width / height;
        double pictureAspect = (double) TEXTURE_WIDTH / TEXTURE_HEIGHT;
        int regionWidth = TEXTURE_WIDTH;
        int regionHeight = TEXTURE_HEIGHT;
        if (screenAspect > pictureAspect) {
            regionHeight = (int) Math.round(TEXTURE_WIDTH / screenAspect);
        } else {
            regionWidth = (int) Math.round(TEXTURE_HEIGHT * screenAspect);
        }
        float u = (TEXTURE_WIDTH - regionWidth) / 2.0F;
        float v = (TEXTURE_HEIGHT - regionHeight) / 2.0F;
        graphics.blit(RenderPipelines.GUI_TEXTURED, WALLPAPER, 0, 0, u, v, width, height, regionWidth, regionHeight, TEXTURE_WIDTH, TEXTURE_HEIGHT);
    }
}
