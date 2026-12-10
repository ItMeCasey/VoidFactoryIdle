package com.itmecasey.voidfactoryidle.core;

import java.util.List;

/** The Trade Terminal's catalog. The index of an entry is its menu button id and its bit in the purchased mask the screen reads. */
public final class ShopCatalog {
    public static final List<ShopEntry> ENTRIES = List.of(
            new ShopEntry("platform_tile", "shop.voidfactoryidle.platform_tile", 100, null, true),
            new ShopEntry("monument_foundation", "shop.voidfactoryidle.monument_foundation", 500, null, false),
            new ShopEntry("monument_pillars", "shop.voidfactoryidle.monument_pillars", 5_000, "monument_foundation", false),
            new ShopEntry("monument_conduit_rings", "shop.voidfactoryidle.monument_conduit_rings", 25_000, "monument_pillars", false),
            new ShopEntry("monument_core", "shop.voidfactoryidle.monument_core", 100_000, "monument_conduit_rings", false));

    private ShopCatalog() {}

    public static ShopEntry byIndex(int index) {
        return index >= 0 && index < ENTRIES.size() ? ENTRIES.get(index) : null;
    }

    public static ShopEntry byId(String id) {
        for (ShopEntry e : ENTRIES) {
            if (e.id().equals(id)) {
                return e;
            }
        }
        return null;
    }

    /** Bit i is set when entry i has been bought at least once. */
    public static int purchasedMask(EconomyState state) {
        int mask = 0;
        for (int i = 0; i < ENTRIES.size(); i++) {
            if (state.purchases(ENTRIES.get(i).id()) > 0) {
                mask |= 1 << i;
            }
        }
        return mask;
    }
}
