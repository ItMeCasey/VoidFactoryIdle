package com.itmecasey.voidfactoryidle.neoforge;

import com.itmecasey.voidfactoryidle.ModContent;
import com.itmecasey.voidfactoryidle.VoidFactory;
import com.itmecasey.voidfactoryidle.block.TerminalSellHandler;
import com.itmecasey.voidfactoryidle.data.SellValues;
import com.itmecasey.voidfactoryidle.save.VoidFactorySavedData;
import com.itmecasey.voidfactoryidle.script.ModJsBridge;
import com.itmecasey.voidfactoryidle.script.VoidFactoryApi;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.MinecraftServer;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import net.neoforged.neoforge.registries.RegisterEvent;
import net.neoforged.neoforge.registries.datamaps.RegisterDataMapTypesEvent;
import net.neoforged.neoforge.server.ServerLifecycleHooks;

/** NeoForge entry point. Content and logic live in common/ and version-26.2/; this class only wires NeoForge into them. */
@Mod(VoidFactory.MODID)
public final class NeoForgeVoidFactory {
    public NeoForgeVoidFactory(IEventBus modBus) {
        modBus.addListener(NeoForgeVoidFactory::register);
        modBus.addListener(NeoForgeVoidFactory::registerCapabilities);
        modBus.addListener(NeoForgeVoidFactory::registerDataMaps);

        VoidFactoryApi.connect(() -> {
            MinecraftServer server = ServerLifecycleHooks.getCurrentServer();
            return server == null ? null : VoidFactorySavedData.of(server).state();
        }, SellValues::valueOfId);
        ModJsBridge.install("VoidFactory", new VoidFactoryApi());

        if (FMLEnvironment.getDist() == Dist.CLIENT) {
            NeoForgeClientSetup.install(modBus);
        }
    }

    private static void register(RegisterEvent event) {
        event.register(Registries.BLOCK, helper -> ModContent.registerBlocks((name, block) -> helper.register(ModContent.id(name), block)));
        event.register(Registries.ITEM, helper -> ModContent.registerItems((name, item) -> helper.register(ModContent.id(name), item)));
        event.register(Registries.BLOCK_ENTITY_TYPE, helper -> ModContent.registerBlockEntities((name, type) -> helper.register(ModContent.id(name), type)));
        event.register(Registries.MENU, helper -> ModContent.registerMenus((name, type) -> helper.register(ModContent.id(name), type)));
        event.register(Registries.CREATIVE_MODE_TAB, ModContent.id("main"), ModContent::creativeTab);
    }

    private static void registerCapabilities(RegisterCapabilitiesEvent event) {
        event.registerBlockEntity(Capabilities.Item.BLOCK, ModContent.TRADE_TERMINAL_BE, (be, side) -> new TerminalSellHandler(be));
    }

    private static void registerDataMaps(RegisterDataMapTypesEvent event) {
        event.register(SellValues.TYPE);
    }
}
