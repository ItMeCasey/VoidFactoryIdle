package com.itmecasey.voidfactoryidle.save;

import com.itmecasey.voidfactoryidle.VoidFactory;
import com.itmecasey.voidfactoryidle.core.EconomyState;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.Map;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.util.datafix.DataFixTypes;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;

/**
 * The run state in the overworld's standard saved-data store, so every player and dimension of the world shares one set of Coins,
 * Astral Shards, shop purchases and Monument progress, and it saves, backs up and copies with the world.
 */
public final class VoidFactorySavedData extends SavedData {
    private static final Codec<Map<String, Long>> COUNTS = Codec.unboundedMap(Codec.STRING, Codec.LONG);

    public static final Codec<VoidFactorySavedData> CODEC = RecordCodecBuilder.create(i -> i.group(
            Codec.LONG.optionalFieldOf("coins", 0L).forGetter(d -> d.state.coins()),
            Codec.LONG.optionalFieldOf("total_earned", 0L).forGetter(d -> d.state.totalEarned()),
            Codec.LONG.optionalFieldOf("astral_shards", 0L).forGetter(d -> d.state.astralShards()),
            Codec.LONG.optionalFieldOf("sell_multiplier_bp", EconomyState.BASE_MULTIPLIER_BP).forGetter(d -> d.state.sellMultiplierBp()),
            COUNTS.optionalFieldOf("purchases", Map.of()).forGetter(d -> d.state.purchases()),
            COUNTS.optionalFieldOf("monument_progress", Map.of()).forGetter(d -> d.state.monumentProgress()),
            COUNTS.optionalFieldOf("upgrades", Map.of()).forGetter(d -> d.state.upgrades()),
            COUNTS.optionalFieldOf("counters", Map.of()).forGetter(d -> d.state.counters()))
            .apply(i, VoidFactorySavedData::new));

    public static final SavedDataType<VoidFactorySavedData> TYPE = new SavedDataType<>(
            Identifier.fromNamespaceAndPath(VoidFactory.MODID, "run_state"), VoidFactorySavedData::new, CODEC,
            DataFixTypes.SAVED_DATA_COMMAND_STORAGE);

    private final EconomyState state;

    public VoidFactorySavedData() {
        this(0L, 0L, 0L, EconomyState.BASE_MULTIPLIER_BP, Map.of(), Map.of(), Map.of(), Map.of());
    }

    public VoidFactorySavedData(long coins, long totalEarned, long astralShards, long sellMultiplierBp, Map<String, Long> purchases,
            Map<String, Long> monumentProgress, Map<String, Long> upgrades, Map<String, Long> counters) {
        this.state = new EconomyState(coins, totalEarned, astralShards, sellMultiplierBp, purchases, monumentProgress, upgrades, counters);
        this.state.setOnChange(this::setDirty);
    }

    public EconomyState state() {
        return state;
    }

    public static VoidFactorySavedData of(MinecraftServer server) {
        return server.overworld().getDataStorage().computeIfAbsent(TYPE);
    }
}
