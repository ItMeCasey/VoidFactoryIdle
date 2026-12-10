package com.itmecasey.voidfactoryidle.block;

import com.itmecasey.voidfactoryidle.core.EconomyState;
import com.itmecasey.voidfactoryidle.data.SellValues;
import net.neoforged.neoforge.transfer.ResourceHandler;
import net.neoforged.neoforge.transfer.item.ItemResource;
import net.neoforged.neoforge.transfer.transaction.SnapshotJournal;
import net.neoforged.neoforge.transfer.transaction.TransactionContext;

/**
 * The Trade Terminal as NeoForge's item handler, which conveyors, hoppers and pipes use. It has one slot that holds nothing:
 * every item put in is sold at once for its Coin value and an item without a value is refused. A transaction that is rolled back
 * takes its Coins back.
 */
public final class TerminalSellHandler extends SnapshotJournal<long[]> implements ResourceHandler<ItemResource> {
    private final TradeTerminalBlockEntity terminal;

    public TerminalSellHandler(TradeTerminalBlockEntity terminal) {
        this.terminal = terminal;
    }

    @Override
    protected long[] createSnapshot() {
        EconomyState state = terminal.economy();
        return state == null ? new long[2] : new long[] {state.coins(), state.totalEarned()};
    }

    @Override
    protected void revertToSnapshot(long[] snapshot) {
        EconomyState state = terminal.economy();
        if (state != null) {
            state.restoreCoins(snapshot[0]);
            state.restoreTotalEarned(snapshot[1]);
        }
    }

    @Override
    protected void onRootCommit(long[] original) {
        EconomyState state = terminal.economy();
        if (state != null) {
            state.changed();
        }
    }

    @Override
    public int size() {
        return 1;
    }

    @Override
    public ItemResource getResource(int index) {
        return ItemResource.EMPTY;
    }

    @Override
    public long getAmountAsLong(int index) {
        return 0L;
    }

    @Override
    public long getCapacityAsLong(int index, ItemResource resource) {
        return resource.isEmpty() || SellValues.valueOf(resource.getItem()) <= 0 ? 0L : Integer.MAX_VALUE;
    }

    @Override
    public boolean isValid(int index, ItemResource resource) {
        return !resource.isEmpty() && SellValues.valueOf(resource.getItem()) > 0;
    }

    @Override
    public int insert(int index, ItemResource resource, int amount, TransactionContext transaction) {
        EconomyState state = terminal.economy();
        if (state == null || resource.isEmpty() || amount <= 0) {
            return 0;
        }
        long each = SellValues.valueOf(resource.getItem());
        if (each <= 0) {
            return 0;
        }
        updateSnapshots(transaction);
        long total = each > Long.MAX_VALUE / amount ? Long.MAX_VALUE : each * amount;
        state.sell(total);
        return amount;
    }

    @Override
    public int extract(int index, ItemResource resource, int amount, TransactionContext transaction) {
        return 0;
    }
}
