package com.itmecasey.voidfactoryidle.neoforge;

import com.itmecasey.voidfactoryidle.ModContent;
import com.itmecasey.voidfactoryidle.client.TradeTerminalScreen;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.RegisterMenuScreensEvent;

/** Client-only wiring, kept in its own class so a dedicated server never loads the client types it names. */
final class NeoForgeClientSetup {
    private NeoForgeClientSetup() {}

    static void install(IEventBus modBus) {
        modBus.addListener(NeoForgeClientSetup::registerScreens);
    }

    private static void registerScreens(RegisterMenuScreensEvent event) {
        event.register(ModContent.TRADE_TERMINAL_MENU, TradeTerminalScreen::new);
    }
}
