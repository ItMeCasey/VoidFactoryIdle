package com.itmecasey.voidfactoryidle.neoforge.client;

import java.math.BigInteger;
import java.util.HashSet;
import java.util.Set;

/**
 * What the client knows about the run, sent by the server once a second through the HUD script ({@code VoidFactoryClient.setState}):
 * the balances, which shop entries and research are owned or locked, and the current platform tile price. The terminal and lab screens
 * use it to show a button as owned, locked or too expensive.
 */
final class ClientState {
    private static volatile String coins = "0";
    private static volatile String shards = "0";
    private static volatile String research = "0";
    private static volatile String tilePrice = "";
    private static volatile Set<String> owned = Set.of();
    private static volatile Set<String> locked = Set.of();

    private ClientState() {}

    static void set(String coinsText, String shardsText, String researchText, String ownedCsv, String lockedCsv, String tile) {
        coins = coinsText;
        shards = shardsText;
        research = researchText;
        tilePrice = tile == null ? "" : tile;
        owned = csv(ownedCsv);
        locked = csv(lockedCsv);
    }

    private static Set<String> csv(String text) {
        Set<String> out = new HashSet<>();
        if (text != null && !text.isEmpty()) {
            for (String part : text.split(",")) {
                out.add(part);
            }
        }
        return out;
    }

    static boolean owned(String id) {
        return owned.contains(id);
    }

    static boolean locked(String id) {
        return locked.contains(id);
    }

    static String tilePrice() {
        return tilePrice;
    }

    /** The balance of a currency: 0 Coins, 1 Astral Shards, 2 Research Points. */
    static String balance(int currency) {
        return currency == 1 ? shards : currency == 2 ? research : coins;
    }

    /** Whether the balance covers a price (both are whole numbers as text); unknown text counts as affordable. */
    static boolean canAfford(int currency, String price) {
        try {
            return new BigInteger(balance(currency)).compareTo(new BigInteger(price)) >= 0;
        } catch (NumberFormatException e) {
            return true;
        }
    }

    /** 12345678 as 12,345,678. */
    static String grouped(String digits) {
        try {
            return String.format("%,d", new BigInteger(digits));
        } catch (NumberFormatException e) {
            return digits;
        }
    }
}
