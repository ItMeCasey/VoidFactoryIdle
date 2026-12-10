package com.itmecasey.voidfactoryidle.script;

import com.itmecasey.voidfactoryidle.VoidFactory;
import com.itmecasey.voidfactoryidle.core.EconomyState;
import com.itmecasey.voidfactoryidle.core.ShopCatalog;
import com.itmecasey.voidfactoryidle.core.ShopEntry;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;
import java.util.function.ToLongFunction;

/**
 * The {@code VoidFactory} global that ModJS server and startup scripts see.
 *
 * <p>Amounts of Coins and Astral Shards are 64 bit whole numbers. JavaScript numbers lose precision past 2^53, so every amount
 * crosses this API as a decimal <b>string</b> (in and out), and the arithmetic happens here: a script never adds Coins itself, it calls
 * {@code VoidFactory.addCoins("120")} and reads {@code VoidFactory.coins()} back as text for display. Small counts that are always
 * safe (purchase counts, levels, basis points) are plain numbers.
 *
 * <p>Every call is safe before a world is loaded: reads answer {@code "0"} and writes do nothing and return false.
 */
public final class VoidFactoryApi {
    private static volatile Supplier<EconomyState> state = () -> null;
    private static volatile ToLongFunction<String> sellValue = id -> 0L;

    /** Called by the loader entry point to say where the run state and the sell prices come from. */
    public static void connect(Supplier<EconomyState> stateSource, ToLongFunction<String> sellValueSource) {
        state = stateSource;
        sellValue = sellValueSource;
    }

    private static EconomyState state() {
        return state.get();
    }

    // -- reads ---------------------------------------------------------------------------------------------------------

    /** Coins, as a decimal string. */
    public String coins() {
        EconomyState s = state();
        return Long.toString(s == null ? 0L : s.coins());
    }

    /** Coins earned since the last collapse, as a decimal string. */
    public String totalEarned() {
        EconomyState s = state();
        return Long.toString(s == null ? 0L : s.totalEarned());
    }

    /** Astral Shards, as a decimal string. */
    public String astralShards() {
        EconomyState s = state();
        return Long.toString(s == null ? 0L : s.astralShards());
    }

    /** Whether there are at least this many Coins ({@code amount} is a decimal string). */
    public boolean hasCoins(String amount) {
        EconomyState s = state();
        return s != null && s.coins() >= EconomyState.parseAmount(amount);
    }

    /** How many times a shop entry (for example {@code monument_foundation}) was bought. */
    public long purchases(String id) {
        EconomyState s = state();
        return s == null ? 0L : s.purchases(id);
    }

    public String monumentProgress(String sectionId) {
        EconomyState s = state();
        return Long.toString(s == null ? 0L : s.monumentProgress(sectionId));
    }

    /** A permanent upgrade's level (0 when never bought). */
    public long upgradeLevel(String id) {
        EconomyState s = state();
        return s == null ? 0L : s.upgradeLevel(id);
    }

    /** The sell multiplier in basis points: 10000 is 1.0. */
    public long sellMultiplierBp() {
        EconomyState s = state();
        return s == null ? EconomyState.BASE_MULTIPLIER_BP : s.sellMultiplierBp();
    }

    /** The Coins one of this item sells for before the multiplier (a decimal string), or {@code "0"} when it has no sell value. {@code itemId} is like {@code voidfactoryidle:rubble}. */
    public String sellValue(String itemId) {
        try {
            return Long.toString(sellValue.applyAsLong(itemId));
        } catch (RuntimeException e) {
            return "0";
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

    public String shopCost(String id) {
        ShopEntry e = ShopCatalog.byId(id);
        return Long.toString(e == null ? 0L : e.cost());
    }

    // -- writes (server scripts) -----------------------------------------------------------------------------------------

    /** Adds Coins and counts them as earned. Returns false when there is no world yet or the amount is not a valid whole number. */
    public boolean addCoins(String amount) {
        EconomyState s = state();
        long value = lenient(amount);
        if (s == null || value < 0) {
            return false;
        }
        s.addCoins(value);
        return true;
    }

    /** Sells goods worth {@code baseValue} Coins: applies the sell multiplier and counts the result. Returns the Coins credited, as a string. */
    public String sell(String baseValue) {
        EconomyState s = state();
        long value = lenient(baseValue);
        return Long.toString(s == null || value < 0 ? 0L : s.sell(value));
    }

    /** Takes Coins if there are enough; returns whether it did. */
    public boolean trySpend(String amount) {
        EconomyState s = state();
        long value = lenient(amount);
        return s != null && value >= 0 && s.trySpend(value);
    }

    public boolean addAstralShards(String amount) {
        EconomyState s = state();
        long value = lenient(amount);
        if (s == null || value < 0) {
            return false;
        }
        s.addAstralShards(value);
        return true;
    }

    public boolean trySpendShards(String amount) {
        EconomyState s = state();
        long value = lenient(amount);
        return s != null && value >= 0 && s.trySpendShards(value);
    }

    /** Buys a catalog entry by id (prerequisite and Coins are checked). Returns whether it was bought. */
    public boolean buy(String id) {
        EconomyState s = state();
        return s != null && s.buy(ShopCatalog.byId(id));
    }

    public boolean addMonumentProgress(String sectionId, String amount) {
        EconomyState s = state();
        long value = lenient(amount);
        if (s == null || value < 0) {
            return false;
        }
        s.addMonumentProgress(sectionId, value);
        return true;
    }

    /** Sets a permanent upgrade's level; a collapse keeps it. */
    public boolean setUpgradeLevel(String id, long level) {
        EconomyState s = state();
        if (s == null) {
            return false;
        }
        s.setUpgradeLevel(id, level);
        return true;
    }

    /** Sets the sell multiplier in basis points (10000 is 1.0); a collapse keeps it. */
    public boolean setSellMultiplierBp(long bp) {
        EconomyState s = state();
        if (s == null || bp <= 0) {
            return false;
        }
        s.setSellMultiplierBp(bp);
        return true;
    }

    /** Void Collapse: resets the run and adds {@code shardsAwarded} Astral Shards. */
    public boolean collapse(String shardsAwarded) {
        EconomyState s = state();
        long value = lenient(shardsAwarded);
        if (s == null || value < 0) {
            return false;
        }
        s.collapse(value);
        return true;
    }

    /** A bad amount from a script is logged once and treated as invalid instead of throwing into the script. */
    private static long lenient(String amount) {
        try {
            return EconomyState.parseAmount(amount);
        } catch (IllegalArgumentException e) {
            VoidFactory.LOGGER.warn("VoidFactory script call ignored: {}", e.getMessage());
            return -1L;
        }
    }
}
