package com.itmecasey.voidfactoryidle.menu;

import com.itmecasey.voidfactoryidle.ModContent;
import com.itmecasey.voidfactoryidle.core.EconomyState;
import com.itmecasey.voidfactoryidle.core.ShopCatalog;
import com.itmecasey.voidfactoryidle.core.ShopEntry;
import com.itmecasey.voidfactoryidle.data.SellValues;
import com.itmecasey.voidfactoryidle.save.VoidFactorySavedData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.inventory.SimpleContainerData;
import net.minecraft.world.item.ItemStack;
import org.jetbrains.annotations.Nullable;

/**
 * The Trade Terminal menu: a row of sell slots, the shop list and the player's inventory. Coins, Astral Shards and the bought mask
 * reach the client as 16 bit pieces, because the menu data channel carries shorts.
 */
public class TradeTerminalMenu extends AbstractContainerMenu {
    /** Button id that sells everything in the sell slots; ids 0 and up buy the catalog entry with that index. */
    public static final int BUTTON_SELL_ALL = 100;
    public static final int SELL_SLOTS = 9;
    private static final int DATA_COINS = 0;
    private static final int DATA_SHARDS = 4;
    private static final int DATA_MASK = 8;
    private static final int DATA_COUNT = 9;

    private final SimpleContainer sellSlots = new SimpleContainer(SELL_SLOTS);
    private final ContainerData data;
    @Nullable
    private final EconomyState state;
    private final Player player;

    public TradeTerminalMenu(int containerId, Inventory playerInv) {
        super(ModContent.TRADE_TERMINAL_MENU, containerId);
        this.player = playerInv.player;
        this.state = player.level() instanceof ServerLevel sl ? VoidFactorySavedData.of(sl.getServer()).state() : null;
        this.data = state == null ? new SimpleContainerData(DATA_COUNT) : new ServerData(state);
        addDataSlots(data);

        for (int i = 0; i < SELL_SLOTS; i++) {
            addSlot(new Slot(sellSlots, i, 8 + i * 18, 126) {
                @Override
                public boolean mayPlace(ItemStack stack) {
                    return SellValues.valueOf(stack) > 0;
                }
            });
        }
        for (int row = 0; row < 3; row++) {
            for (int col = 0; col < 9; col++) {
                addSlot(new Slot(playerInv, col + row * 9 + 9, 8 + col * 18, 152 + row * 18));
            }
        }
        for (int col = 0; col < 9; col++) {
            addSlot(new Slot(playerInv, col, 8 + col * 18, 210));
        }
    }

    public long coins() {
        return read(DATA_COINS);
    }

    public long astralShards() {
        return read(DATA_SHARDS);
    }

    public boolean bought(int index) {
        return (data.get(DATA_MASK) & (1 << index)) != 0;
    }

    private long read(int base) {
        long v = 0;
        for (int k = 0; k < 4; k++) {
            v |= ((long) (data.get(base + k) & 0xFFFF)) << (16 * k);
        }
        return v;
    }

    @Override
    public boolean clickMenuButton(Player player, int id) {
        if (state == null) {
            return false;
        }
        if (id == BUTTON_SELL_ALL) {
            for (int i = 0; i < SELL_SLOTS; i++) {
                sell(sellSlots.getItem(i));
            }
            sellSlots.setChanged();
            return true;
        }
        ShopEntry entry = ShopCatalog.byIndex(id);
        return entry != null && state.buy(entry);
    }

    /** Sells a whole stack: adds its value to the Coins and empties the stack. Stacks without a value stay as they are. */
    private void sell(ItemStack stack) {
        long value = SellValues.valueOf(stack);
        if (state != null && value > 0) {
            state.addCoins(value);
            stack.setCount(0);
        }
    }

    @Override
    public ItemStack quickMoveStack(Player player, int index) {
        Slot slot = slots.get(index);
        if (!slot.hasItem()) {
            return ItemStack.EMPTY;
        }
        ItemStack stack = slot.getItem();
        ItemStack before = stack.copy();
        if (index < SELL_SLOTS) {
            if (!moveItemStackTo(stack, SELL_SLOTS, slots.size(), true)) {
                return ItemStack.EMPTY;
            }
        } else if (state != null && SellValues.valueOf(stack) > 0) {
            sell(stack);
        } else {
            return ItemStack.EMPTY;
        }
        if (stack.isEmpty()) {
            slot.set(ItemStack.EMPTY);
        } else {
            slot.setChanged();
        }
        return before;
    }

    @Override
    public void removed(Player player) {
        super.removed(player);
        clearContainer(player, sellSlots);
    }

    @Override
    public boolean stillValid(Player player) {
        return true;
    }

    /** Server side data: reads the live run state, so a purchase or a sale shows on the next sync. */
    private static final class ServerData implements ContainerData {
        private final EconomyState state;

        ServerData(EconomyState state) {
            this.state = state;
        }

        @Override
        public int get(int index) {
            if (index == DATA_MASK) {
                return ShopCatalog.purchasedMask(state);
            }
            long value = index < DATA_SHARDS ? state.coins() : state.astralShards();
            int piece = index < DATA_SHARDS ? index - DATA_COINS : index - DATA_SHARDS;
            return (int) ((value >>> (16 * piece)) & 0xFFFF);
        }

        @Override
        public void set(int index, int value) {
        }

        @Override
        public int getCount() {
            return DATA_COUNT;
        }
    }
}
