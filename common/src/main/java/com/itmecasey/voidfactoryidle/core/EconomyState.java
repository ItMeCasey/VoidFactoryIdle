package com.itmecasey.voidfactoryidle.core;

import java.math.BigInteger;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * The shared run state: Coins, Astral Shards, what has been bought in the shop, Monument progress, lifetime earnings, permanent
 * upgrades and the sell multiplier. Plain Java with no Minecraft types, so it is unit tested directly; the world's saved data wraps it
 * and is told about every change through {@link #setOnChange}.
 *
 * <p>Everything a Void Collapse resets (Coins, purchases, Monument progress, lifetime earnings) is separate from what it keeps (Astral
 * Shards, permanent upgrades, the sell multiplier those upgrades set).
 */
public final class EconomyState {
    /** Basis points: 10,000 is a multiplier of 1.0. */
    public static final long BASE_MULTIPLIER_BP = 10_000L;

    private long coins;
    private long totalEarned;
    private long astralShards;
    private long sellMultiplierBp = BASE_MULTIPLIER_BP;
    private final Map<String, Long> purchases = new LinkedHashMap<>();
    private final Map<String, Long> monumentProgress = new LinkedHashMap<>();
    private final Map<String, Long> upgrades = new LinkedHashMap<>();
    private final Map<String, Long> counters = new LinkedHashMap<>();
    private Runnable onChange = () -> { };

    public EconomyState() {}

    public EconomyState(long coins, long totalEarned, long astralShards, long sellMultiplierBp, Map<String, Long> purchases,
            Map<String, Long> monumentProgress, Map<String, Long> upgrades) {
        this(coins, totalEarned, astralShards, sellMultiplierBp, purchases, monumentProgress, upgrades, Map.of());
    }

    public EconomyState(long coins, long totalEarned, long astralShards, long sellMultiplierBp, Map<String, Long> purchases,
            Map<String, Long> monumentProgress, Map<String, Long> upgrades, Map<String, Long> counters) {
        this.coins = Math.max(0, coins);
        this.totalEarned = Math.max(0, totalEarned);
        this.astralShards = Math.max(0, astralShards);
        this.sellMultiplierBp = sellMultiplierBp <= 0 ? BASE_MULTIPLIER_BP : sellMultiplierBp;
        this.purchases.putAll(purchases);
        this.monumentProgress.putAll(monumentProgress);
        this.upgrades.putAll(upgrades);
        this.counters.putAll(counters);
    }

    public void setOnChange(Runnable onChange) {
        this.onChange = onChange == null ? () -> { } : onChange;
    }

    /** Parses an amount that scripts pass as text, because JavaScript numbers lose precision past 2^53. Throws for anything but a whole number of zero or more that fits. */
    public static long parseAmount(String text) {
        if (text == null) {
            throw new IllegalArgumentException("amount is missing");
        }
        try {
            long value = Long.parseLong(text.strip());
            if (value < 0) {
                throw new IllegalArgumentException("amount must not be negative: " + text);
            }
            return value;
        } catch (NumberFormatException e) {
            throw new IllegalArgumentException("amount must be a whole number that fits in 64 bits: " + text);
        }
    }

    public long coins() {
        return coins;
    }

    /** Coins earned since the last collapse, for the Astral Shard formula. */
    public long totalEarned() {
        return totalEarned;
    }

    /** Sets the Coins directly. Only for rolling back a transaction; it does not notify. */
    public void restoreCoins(long value) {
        this.coins = Math.max(0, value);
    }

    /** Sets lifetime earnings directly. Only for rolling back a transaction; it does not notify. */
    public void restoreTotalEarned(long value) {
        this.totalEarned = Math.max(0, value);
    }

    /** Tells the world's saved data to write itself, after a committed change that went around the methods here. */
    public void changed() {
        onChange.run();
    }

    public long astralShards() {
        return astralShards;
    }

    public long sellMultiplierBp() {
        return sellMultiplierBp;
    }

    /** Sets the sell multiplier in basis points (10,000 is 1.0, 15,000 is 1.5). Permanent: a collapse keeps it. */
    public void setSellMultiplierBp(long bp) {
        if (bp <= 0) {
            throw new IllegalArgumentException("multiplier must be above zero");
        }
        if (bp != sellMultiplierBp) {
            sellMultiplierBp = bp;
            onChange.run();
        }
    }

    public Map<String, Long> purchases() {
        return Collections.unmodifiableMap(purchases);
    }

    public Map<String, Long> monumentProgress() {
        return Collections.unmodifiableMap(monumentProgress);
    }

    public Map<String, Long> upgrades() {
        return Collections.unmodifiableMap(upgrades);
    }

    public long purchases(String id) {
        return purchases.getOrDefault(id, 0L);
    }

    public boolean isUnlocked(String id) {
        return purchases(id) > 0;
    }

    /**
     * Named permanent counters, such as Research Points ({@code rp}) and skill experience ({@code xp_harvesting}). A Void Collapse keeps
     * all of them. Like every amount they cross the script API as decimal strings.
     */
    public Map<String, Long> counters() {
        return Collections.unmodifiableMap(counters);
    }

    public long counter(String id) {
        return counters.getOrDefault(id, 0L);
    }

    public void addCounter(String id, long amount) {
        if (amount <= 0) {
            return;
        }
        counters.put(id, add(counter(id), amount));
        onChange.run();
    }

    /** Takes {@code amount} from a counter if it holds that much. */
    public boolean trySpendCounter(String id, long amount) {
        if (amount < 0 || counter(id) < amount) {
            return false;
        }
        if (amount > 0) {
            long left = counter(id) - amount;
            if (left == 0) {
                counters.remove(id);
            } else {
                counters.put(id, left);
            }
            onChange.run();
        }
        return true;
    }

    public long upgradeLevel(String id) {
        return upgrades.getOrDefault(id, 0L);
    }

    /** Sets a permanent upgrade's level (0 removes it). */
    public void setUpgradeLevel(String id, long level) {
        long clean = Math.max(0, level);
        long before = upgradeLevel(id);
        if (clean == before) {
            return;
        }
        if (clean == 0) {
            upgrades.remove(id);
        } else {
            upgrades.put(id, clean);
        }
        onChange.run();
    }

    /** What a sale of this base value credits: the value times the sell multiplier, rounded down, saturating at Long.MAX_VALUE. */
    public long scaled(long baseValue) {
        if (baseValue <= 0) {
            return 0;
        }
        if (sellMultiplierBp == BASE_MULTIPLIER_BP) {
            return baseValue;
        }
        BigInteger scaled = BigInteger.valueOf(baseValue).multiply(BigInteger.valueOf(sellMultiplierBp)).divide(BigInteger.valueOf(BASE_MULTIPLIER_BP));
        return scaled.bitLength() > 63 ? Long.MAX_VALUE : scaled.longValue();
    }

    /** Sells goods worth {@code baseValue}: credits the multiplied value as Coins and as earnings. Returns the Coins credited. */
    public long sell(long baseValue) {
        long credited = scaled(baseValue);
        addCoins(credited);
        return credited;
    }

    /** Adds Coins and counts them as earned, saturating at Long.MAX_VALUE; amounts of zero or less change nothing. */
    public void addCoins(long amount) {
        if (amount <= 0) {
            return;
        }
        coins = add(coins, amount);
        totalEarned = add(totalEarned, amount);
        onChange.run();
    }

    private static long add(long a, long b) {
        return a > Long.MAX_VALUE - b ? Long.MAX_VALUE : a + b;
    }

    /** Takes Coins if there are enough; returns whether it did. */
    public boolean trySpend(long amount) {
        if (amount < 0 || coins < amount) {
            return false;
        }
        if (amount > 0) {
            coins -= amount;
            onChange.run();
        }
        return true;
    }

    public void addAstralShards(long amount) {
        if (amount <= 0) {
            return;
        }
        astralShards = add(astralShards, amount);
        onChange.run();
    }

    /** Takes Astral Shards if there are enough; returns whether it did. */
    public boolean trySpendShards(long amount) {
        if (amount < 0 || astralShards < amount) {
            return false;
        }
        if (amount > 0) {
            astralShards -= amount;
            onChange.run();
        }
        return true;
    }

    /** Buys one catalog entry: needs its prerequisite bought and enough Coins, and a one-time entry cannot be bought twice. */
    public boolean buy(ShopEntry entry) {
        if (entry == null || (!entry.repeatable() && isUnlocked(entry.id()))) {
            return false;
        }
        if (entry.requires() != null && !isUnlocked(entry.requires())) {
            return false;
        }
        if (!trySpend(entry.cost())) {
            return false;
        }
        purchases.merge(entry.id(), 1L, Long::sum);
        onChange.run();
        return true;
    }

    public long monumentProgress(String sectionId) {
        return monumentProgress.getOrDefault(sectionId, 0L);
    }

    /** Counts delivered items towards a Monument section. */
    public void addMonumentProgress(String sectionId, long amount) {
        if (amount <= 0) {
            return;
        }
        monumentProgress.merge(sectionId, amount, EconomyState::add);
        onChange.run();
    }

    /**
     * Void Collapse: Coins, lifetime earnings, purchases and Monument progress go back to the start; Astral Shards, permanent upgrades
     * and the sell multiplier stay, and {@code shardsAwarded} more Astral Shards are added.
     */
    public void collapse(long shardsAwarded) {
        coins = 0;
        totalEarned = 0;
        purchases.clear();
        monumentProgress.clear();
        if (shardsAwarded > 0) {
            astralShards = add(astralShards, shardsAwarded);
        }
        onChange.run();
    }
}
