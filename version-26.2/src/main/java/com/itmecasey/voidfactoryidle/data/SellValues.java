package com.itmecasey.voidfactoryidle.data;

import com.itmecasey.voidfactoryidle.VoidFactory;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.registries.datamaps.DataMapType;

/**
 * What an item sells for, as a NeoForge data map on the item registry. Packs and scripts change prices by adding
 * {@code data/<namespace>/data_maps/item/sell_values.json} under the {@code voidfactoryidle} namespace:
 * {@code {"values": {"minecraft:cobblestone": {"coins": 1}}}}. An item with no entry cannot be sold.
 */
public final class SellValues {
    /** The Coins one item of a kind sells for. */
    public record SellValue(long coins) {
        public static final Codec<SellValue> CODEC = RecordCodecBuilder.create(i -> i.group(
                Codec.LONG.fieldOf("coins").forGetter(SellValue::coins)).apply(i, SellValue::new));
    }

    public static final DataMapType<Item, SellValue> TYPE = DataMapType
            .builder(Identifier.fromNamespaceAndPath(VoidFactory.MODID, "sell_values"), Registries.ITEM, SellValue.CODEC)
            .build();

    private SellValues() {}

    /** Coins for one item; 0 when it has no sell value. */
    public static long valueOf(Item item) {
        SellValue v = BuiltInRegistries.ITEM.wrapAsHolder(item).getData(TYPE);
        return v == null ? 0L : Math.max(0L, v.coins());
    }

    /** Coins for the whole stack, saturating instead of overflowing. */
    public static long valueOf(ItemStack stack) {
        if (stack.isEmpty()) {
            return 0L;
        }
        long each = valueOf(stack.getItem());
        return each != 0 && stack.getCount() > Long.MAX_VALUE / each ? Long.MAX_VALUE : each * stack.getCount();
    }

    /** The sell value of an item given by registry id, or 0 for an unknown id. */
    public static long valueOfId(String itemId) {
        Identifier id = Identifier.tryParse(itemId);
        if (id == null) {
            return 0L;
        }
        return BuiltInRegistries.ITEM.getOptional(id).map(SellValues::valueOf).orElse(0L);
    }
}
