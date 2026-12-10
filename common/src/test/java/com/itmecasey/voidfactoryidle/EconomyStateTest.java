package com.itmecasey.voidfactoryidle;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.itmecasey.voidfactoryidle.core.EconomyState;
import com.itmecasey.voidfactoryidle.core.ShopCatalog;
import com.itmecasey.voidfactoryidle.script.ModJsBridge;
import com.itmecasey.voidfactoryidle.script.VoidFactoryApi;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;

class EconomyStateTest {
    @Test
    void coinsAddAndSpend() {
        EconomyState s = new EconomyState();
        s.addCoins(50);
        assertTrue(s.trySpend(20));
        assertEquals(30, s.coins());
        assertFalse(s.trySpend(31));
        assertEquals(30, s.coins());
    }

    @Test
    void coinsSaturateAndIgnoreNonPositive() {
        EconomyState s = new EconomyState(Long.MAX_VALUE - 1, 0, java.util.Map.of(), java.util.Map.of());
        s.addCoins(10);
        assertEquals(Long.MAX_VALUE, s.coins());
        s.addCoins(-5);
        s.addCoins(0);
        assertEquals(Long.MAX_VALUE, s.coins());
    }

    @Test
    void monumentSectionsNeedTheirPrerequisite() {
        EconomyState s = new EconomyState();
        s.addCoins(1_000_000);
        assertFalse(s.buy(ShopCatalog.byId("monument_pillars")));
        assertTrue(s.buy(ShopCatalog.byId("monument_foundation")));
        assertFalse(s.buy(ShopCatalog.byId("monument_foundation")));
        assertTrue(s.buy(ShopCatalog.byId("monument_pillars")));
        assertEquals(1_000_000 - 500 - 5_000, s.coins());
    }

    @Test
    void platformTilesAreRepeatable() {
        EconomyState s = new EconomyState();
        s.addCoins(250);
        assertTrue(s.buy(ShopCatalog.byId("platform_tile")));
        assertTrue(s.buy(ShopCatalog.byId("platform_tile")));
        assertFalse(s.buy(ShopCatalog.byId("platform_tile")));
        assertEquals(2, s.purchases("platform_tile"));
        assertEquals(1, ShopCatalog.purchasedMask(s));
    }

    @Test
    void collapseKeepsOnlyShards() {
        EconomyState s = new EconomyState();
        s.addCoins(600);
        s.buy(ShopCatalog.byId("monument_foundation"));
        s.addMonumentProgress("foundation", 40);
        s.collapse(7);
        assertEquals(0, s.coins());
        assertEquals(7, s.astralShards());
        assertTrue(s.purchases().isEmpty());
        assertTrue(s.monumentProgress().isEmpty());
    }

    @Test
    void everyChangeNotifies() {
        EconomyState s = new EconomyState();
        AtomicInteger changes = new AtomicInteger();
        s.setOnChange(changes::incrementAndGet);
        s.addCoins(10);
        s.trySpend(5);
        s.addAstralShards(1);
        s.addMonumentProgress("foundation", 3);
        assertEquals(4, changes.get());
    }

    @Test
    void apiAnswersBeforeAWorldExists() {
        VoidFactoryApi.connect(() -> null, id -> 0L);
        VoidFactoryApi api = new VoidFactoryApi();
        assertEquals(0, api.coins());
        assertEquals(0, api.purchases("platform_tile"));
        assertEquals(ShopCatalog.ENTRIES.size(), api.shopEntries().size());
    }

    @Test
    void modJsBridgeDoesNothingWithoutModJs() {
        assertFalse(ModJsBridge.install("VoidFactory", new VoidFactoryApi()));
    }
}
