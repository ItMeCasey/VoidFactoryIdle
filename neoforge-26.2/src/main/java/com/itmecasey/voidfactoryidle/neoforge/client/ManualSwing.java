package com.itmecasey.voidfactoryidle.neoforge.client;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.InteractionHand;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

import java.util.Set;

/**
 * The hand swing for the manual speed up: right-clicking a node with an empty hand, or crouching and right-clicking a machine, is handled by
 * the game's scripts (scripts/server_scripts/game.js), which cancel the click, and a cancelled click shows no arm movement. This plays the
 * swing on the client so pushing the factory by hand looks like doing something.
 */
public final class ManualSwing {
    private static final Set<String> MACHINES = Set.of("crusher", "washer", "smelter", "infuser", "alloy_furnace", "press", "assembler", "void_reactor", "centrifuge");

    private ManualSwing() {}

    public static void install() {
        NeoForge.EVENT_BUS.addListener(ManualSwing::onRightClickBlock);
    }

    private static void onRightClickBlock(PlayerInteractEvent.RightClickBlock event) {
        if (!event.getLevel().isClientSide() || event.getHand() != InteractionHand.MAIN_HAND) {
            return;
        }
        Identifier id = BuiltInRegistries.BLOCK.getKey(event.getLevel().getBlockState(event.getPos()).getBlock());
        if (!"voidfactoryidle".equals(id.getNamespace())) {
            return;
        }
        String path = id.getPath();
        boolean node = path.endsWith("_node") && event.getItemStack().isEmpty();
        boolean machine = MACHINES.contains(path) && event.getEntity().isShiftKeyDown();
        if (node || machine) {
            event.getEntity().swing(InteractionHand.MAIN_HAND);
        }
    }
}
