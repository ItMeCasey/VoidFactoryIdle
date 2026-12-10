package com.itmecasey.voidfactoryidle;

import com.itmecasey.voidfactoryidle.block.TradeTerminalBlock;
import com.itmecasey.voidfactoryidle.block.TradeTerminalBlockEntity;
import com.itmecasey.voidfactoryidle.menu.TradeTerminalMenu;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;
import java.util.function.BiConsumer;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;

/** Every block, item, block entity and menu registered by Void Factory: Idle. */
public final class ModContent {
    public static final String MODID = VoidFactory.MODID;

    private static final Map<String, Block> BLOCKS = new LinkedHashMap<>();
    private static final Map<String, Item> ITEMS = new LinkedHashMap<>();

    public static final Block TRADE_TERMINAL;
    public static final BlockEntityType<TradeTerminalBlockEntity> TRADE_TERMINAL_BE;
    public static final MenuType<TradeTerminalMenu> TRADE_TERMINAL_MENU = new MenuType<>(TradeTerminalMenu::new, FeatureFlags.VANILLA_SET);

    static {
        TRADE_TERMINAL = block("trade_terminal", new TradeTerminalBlock(blockProps("trade_terminal")
                .mapColor(MapColor.METAL).strength(-1.0F, 3600000.0F).sound(SoundType.METAL).noLootTable()));
        TRADE_TERMINAL_BE = new BlockEntityType<>(TradeTerminalBlockEntity::new, Set.of(TRADE_TERMINAL));
    }

    private ModContent() {}

    public static Identifier id(String path) {
        return Identifier.fromNamespaceAndPath(MODID, path);
    }

    private static BlockBehaviour.Properties blockProps(String name) {
        return BlockBehaviour.Properties.of().setId(ResourceKey.create(Registries.BLOCK, id(name)));
    }

    private static Item.Properties itemProps(String name) {
        return new Item.Properties().setId(ResourceKey.create(Registries.ITEM, id(name)));
    }

    private static Block block(String name, Block block) {
        BLOCKS.put(name, block);
        ITEMS.put(name, new BlockItem(block, itemProps(name).useBlockDescriptionPrefix()));
        return block;
    }

    public static void registerBlocks(BiConsumer<String, Block> out) { BLOCKS.forEach(out); }
    public static void registerItems(BiConsumer<String, Item> out) { ITEMS.forEach(out); }

    public static void registerBlockEntities(BiConsumer<String, BlockEntityType<?>> out) {
        out.accept("trade_terminal", TRADE_TERMINAL_BE);
    }

    public static void registerMenus(BiConsumer<String, MenuType<?>> out) {
        out.accept("trade_terminal", TRADE_TERMINAL_MENU);
    }

    public static CreativeModeTab creativeTab() {
        return CreativeModeTab.builder()
                .title(Component.translatable("itemGroup.voidfactoryidle.main"))
                .icon(() -> new ItemStack(TRADE_TERMINAL))
                .displayItems((params, output) -> output.accept(TRADE_TERMINAL))
                .build();
    }
}
