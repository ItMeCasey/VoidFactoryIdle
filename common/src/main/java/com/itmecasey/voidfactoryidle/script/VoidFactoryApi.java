package com.itmecasey.voidfactoryidle.script;

import com.itmecasey.voidfactoryidle.VoidFactory;
import com.itmecasey.voidfactoryidle.core.EconomyState;
import com.itmecasey.voidfactoryidle.core.ShopEntry;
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

    /** A permanent counter (Research Points {@code rp}, skill experience {@code xp_<skill>}) as a decimal string; a collapse keeps it. */
    public String counter(String id) {
        EconomyState s = state();
        return Long.toString(s == null ? 0L : s.counter(id));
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

    /**
     * Buys one shop entry. The catalog lives in the game's scripts (data/shop.json); this checks the rules and takes the Coins:
     * {@code requires} is an entry id that must have been bought (empty for none), and a one-time entry cannot be bought twice.
     * Returns whether it was bought.
     */
    public boolean buyEntry(String id, String cost, String requires, boolean repeatable) {
        EconomyState s = state();
        long price = lenient(cost);
        if (s == null || price < 0 || id == null || id.isEmpty()) {
            return false;
        }
        String need = requires == null || requires.isEmpty() ? null : requires;
        return s.buy(new com.itmecasey.voidfactoryidle.core.ShopEntry(id, id, price, need, repeatable));
    }

    /** Sells {@code count} of an item at its sell value times the sell multiplier. Returns the Coins credited, as a string; "0" when the item has no value. */
    public String sellItem(String itemId, int count) {
        EconomyState s = state();
        if (s == null || count <= 0) {
            return "0";
        }
        long each;
        try {
            each = sellValue.applyAsLong(itemId);
        } catch (RuntimeException e) {
            each = 0L;
        }
        if (each <= 0) {
            return "0";
        }
        long total = each > Long.MAX_VALUE / count ? Long.MAX_VALUE : each * count;
        return Long.toString(s.sell(total));
    }

    /** Takes a percentage (0 to 100) of the current Coins, for the fall penalty. Returns the Coins taken, as a string. */
    public String penalize(int percent) {
        EconomyState s = state();
        if (s == null || percent <= 0) {
            return "0";
        }
        long coins = s.coins();
        long take = java.math.BigInteger.valueOf(coins).multiply(java.math.BigInteger.valueOf(Math.min(100, percent))).divide(java.math.BigInteger.valueOf(100)).longValue();
        return s.trySpend(take) ? Long.toString(take) : "0";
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

    public boolean addCounter(String id, String amount) {
        EconomyState s = state();
        long value = lenient(amount);
        if (s == null || value < 0 || id == null || id.isEmpty()) {
            return false;
        }
        s.addCounter(id, value);
        return true;
    }

    public boolean trySpendCounter(String id, String amount) {
        EconomyState s = state();
        long value = lenient(amount);
        return s != null && value >= 0 && id != null && !id.isEmpty() && s.trySpendCounter(id, value);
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
