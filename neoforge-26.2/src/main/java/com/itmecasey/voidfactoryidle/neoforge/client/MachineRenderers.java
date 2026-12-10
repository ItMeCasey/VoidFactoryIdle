package com.itmecasey.voidfactoryidle.neoforge.client;

import com.itmecasey.voidfactoryidle.VoidFactory;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/** Attaches the {@link MachineRenderer} to ModJS's scripted block entity type (id {@code modjs:script}), if ModJS has registered one. */
public final class MachineRenderers {
    private MachineRenderers() {}

    @SuppressWarnings({"unchecked", "rawtypes"})
    public static void register(EntityRenderersEvent.RegisterRenderers event) {
        BlockEntityType type = BuiltInRegistries.BLOCK_ENTITY_TYPE.getOptional(Identifier.fromNamespaceAndPath("modjs", "script")).orElse(null);
        if (type == null) {
            VoidFactory.LOGGER.warn("ModJS has no scripted block entity type, so the machines have no moving parts");
            return;
        }
        event.registerBlockEntityRenderer(type, context -> new MachineRenderer());
    }
}
