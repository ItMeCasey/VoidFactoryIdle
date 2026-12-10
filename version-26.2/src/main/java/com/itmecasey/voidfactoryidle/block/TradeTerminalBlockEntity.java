package com.itmecasey.voidfactoryidle.block;

import com.itmecasey.voidfactoryidle.ModContent;
import com.itmecasey.voidfactoryidle.core.EconomyState;
import com.itmecasey.voidfactoryidle.menu.TradeTerminalMenu;
import com.itmecasey.voidfactoryidle.save.VoidFactorySavedData;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.MenuProvider;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import org.jetbrains.annotations.Nullable;

/** Holds nothing itself: the Coins live in the world's saved data. It opens the menu and exposes the selling item handler. */
public class TradeTerminalBlockEntity extends BlockEntity implements MenuProvider {
    public TradeTerminalBlockEntity(BlockPos pos, BlockState state) {
        super(ModContent.TRADE_TERMINAL_BE, pos, state);
    }

    /** The shared run state, or null on the client. */
    @Nullable
    public EconomyState economy() {
        return level instanceof ServerLevel sl ? VoidFactorySavedData.of(sl.getServer()).state() : null;
    }

    @Override
    public Component getDisplayName() {
        return Component.translatable("block.voidfactoryidle.trade_terminal");
    }

    @Nullable
    @Override
    public AbstractContainerMenu createMenu(int containerId, Inventory inventory, Player player) {
        return new TradeTerminalMenu(containerId, inventory);
    }
}
