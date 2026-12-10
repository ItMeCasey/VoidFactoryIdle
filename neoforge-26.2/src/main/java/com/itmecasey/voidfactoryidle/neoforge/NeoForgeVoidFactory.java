package com.itmecasey.voidfactoryidle.neoforge;

import com.itmecasey.voidfactoryidle.VoidFactory;
import com.itmecasey.voidfactoryidle.data.SellValues;
import com.itmecasey.voidfactoryidle.save.VoidFactorySavedData;
import com.itmecasey.voidfactoryidle.script.ModJsBridge;
import com.itmecasey.voidfactoryidle.script.VoidFactoryApi;
import net.minecraft.server.MinecraftServer;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.registries.datamaps.RegisterDataMapTypesEvent;
import net.neoforged.neoforge.server.ServerLifecycleHooks;

/**
 * NeoForge entry point. The game itself is ModJS scripts (the pack in modjs_pack/); this mod only keeps what scripts cannot: the run
 * state in the world's saved data, the sell-value data map, and the {@code VoidFactory} script global that reads and writes them.
 */
@Mod(VoidFactory.MODID)
public final class NeoForgeVoidFactory {
    public NeoForgeVoidFactory(IEventBus modBus) {
        modBus.addListener(NeoForgeVoidFactory::registerDataMaps);

        ScriptPack.install();
        VoidFactoryApi.connect(() -> {
            MinecraftServer server = ServerLifecycleHooks.getCurrentServer();
            return server == null ? null : VoidFactorySavedData.of(server).state();
        }, SellValues::valueOfId);
        ModJsBridge.install("VoidFactory", new VoidFactoryApi());
        if (FMLEnvironment.getDist() == Dist.CLIENT) {
            modBus.addListener(com.itmecasey.voidfactoryidle.neoforge.client.MachineRenderers::register);
            ModJsBridge.installClient("VoidFactoryClient", new com.itmecasey.voidfactoryidle.neoforge.client.ClientApi());
            com.itmecasey.voidfactoryidle.neoforge.client.MenuBackground.install();
            com.itmecasey.voidfactoryidle.neoforge.client.UiShell.install();
            com.itmecasey.voidfactoryidle.neoforge.client.ManualSwing.install();
        }
    }

    private static void registerDataMaps(RegisterDataMapTypesEvent event) {
        event.register(SellValues.TYPE);
    }
}
