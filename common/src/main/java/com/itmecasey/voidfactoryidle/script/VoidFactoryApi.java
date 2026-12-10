package com.itmecasey.voidfactoryidle.script;

import com.itmecasey.voidfactoryidle.core.EconomyState;
import com.itmecasey.voidfactoryidle.core.ShopCatalog;
import com.itmecasey.voidfactoryidle.core.ShopEntry;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;
import java.util.function.ToLongFunction;

/**
 * The {@code VoidFactory} global that ModJS server and startup scripts see. Read-only: scripts can look at the run state and the
 * prices, never change them. Every call is safe before a world is loaded and returns zero or an empty answer then.
 */
public final class VoidFactoryApi {
    private static volatile Supplier<EconomyState> state = () -> null;
    private static volatile ToLongFunction<String> sellValue = id -> 0L;

    /** Called by the loader entry point to say where the run state and the sell prices come from. */
    public static void connect(Supplier<EconomyState> stateSource, ToLongFunction<String> sellValueSource) {
        state = stateSource;
        sellValue = sellValueSource;
    }

    public long coins() {
        EconomyState s = state.get();
        return s == null ? 0L : s.coins();
    }

    public long astralShards() {
        EconomyState s = state.get();
        return s == null ? 0L : s.astralShards();
    }

    /** How many times a shop entry (for example {@code monument_foundation}) was bought. */
    public long purchases(String id) {
        EconomyState s = state.get();
        return s == null ? 0L : s.purchases(id);
    }

    public long monumentProgress(String sectionId) {
        EconomyState s = state.get();
        return s == null ? 0L : s.monumentProgress(sectionId);
    }

    /** The Coins one of this item sells for, or 0 when it has no sell value. {@code itemId} is like {@code minecraft:cobblestone}. */
    public long sellValue(String itemId) {
        try {
            return sellValue.applyAsLong(itemId);
        } catch (RuntimeException e) {
            return 0L;
        }
    }

    /** The ids of every shop entry, in shop order. */
    public List<String> shopEntries() {
        List<String> ids = new ArrayList<>();
        for (ShopEntry e : ShopCatalog.ENTRIES) {
            ids.add(e.id());
        }
        return ids;
    }

    public long shopCost(String id) {
        ShopEntry e = ShopCatalog.byId(id);
        return e == null ? 0L : e.cost();
    }
}
