package com.itmecasey.voidfactoryidle.core;

import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * The shared run state: Coins, Astral Shards, what has been bought in the shop and Monument progress. Plain Java with no Minecraft
 * types, so it is unit tested directly; the world's saved data wraps it and is told about every change through {@link #setOnChange}.
 */
public final class EconomyState {
    private long coins;
    private long astralShards;
    private final Map<String, Long> purchases = new LinkedHashMap<>();
    private final Map<String, Long> monumentProgress = new LinkedHashMap<>();
    private Runnable onChange = () -> { };

    public EconomyState() {}

    public EconomyState(long coins, long astralShards, Map<String, Long> purchases, Map<String, Long> monumentProgress) {
        this.coins = Math.max(0, coins);
        this.astralShards = Math.max(0, astralShards);
        this.purchases.putAll(purchases);
        this.monumentProgress.putAll(monumentProgress);
    }

    public void setOnChange(Runnable onChange) {
        this.onChange = onChange == null ? () -> { } : onChange;
    }

    public long coins() {
        return coins;
    }

    /** Sets the Coins directly. Only for rolling back a transaction; it does not notify. */
    public void restoreCoins(long value) {
        this.coins = Math.max(0, value);
    }

    /** Tells the world's saved data to write itself, after a committed change that went around the methods here. */
    public void changed() {
        onChange.run();
    }

    public long astralShards() {
        return astralShards;
    }

    public Map<String, Long> purchases() {
        return Collections.unmodifiableMap(purchases);
    }

    public Map<String, Long> monumentProgress() {
        return Collections.unmodifiableMap(monumentProgress);
    }

    public long purchases(String id) {
        return purchases.getOrDefault(id, 0L);
    }

    public boolean isUnlocked(String id) {
        return purchases(id) > 0;
    }

    /** Adds Coins, saturating at Long.MAX_VALUE; amounts of zero or less change nothing. */
    public void addCoins(long amount) {
        if (amount <= 0) {
            return;
        }
        coins = coins > Long.MAX_VALUE - amount ? Long.MAX_VALUE : coins + amount;
        onChange.run();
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
        astralShards = astralShards > Long.MAX_VALUE - amount ? Long.MAX_VALUE : astralShards + amount;
        onChange.run();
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
        monumentProgress.merge(sectionId, amount, (a, b) -> a > Long.MAX_VALUE - b ? Long.MAX_VALUE : a + b);
        onChange.run();
    }

    /** Void Collapse: Coins, purchases and Monument progress go back to the start, Astral Shards stay. */
    public void collapse(long shardsAwarded) {
        coins = 0;
        purchases.clear();
        monumentProgress.clear();
        if (shardsAwarded > 0) {
            astralShards = astralShards > Long.MAX_VALUE - shardsAwarded ? Long.MAX_VALUE : astralShards + shardsAwarded;
        }
        onChange.run();
    }
}
