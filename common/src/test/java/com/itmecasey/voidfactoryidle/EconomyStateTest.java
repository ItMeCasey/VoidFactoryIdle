package com.itmecasey.voidfactoryidle;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.itmecasey.voidfactoryidle.core.EconomyState;
import com.itmecasey.voidfactoryidle.core.ShopEntry;
import com.itmecasey.voidfactoryidle.script.ModJsBridge;
import com.itmecasey.voidfactoryidle.script.VoidFactoryApi;
import java.util.Map;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;

class EconomyStateTest {
    private static final ShopEntry TILE = new ShopEntry("platform_tile", "platform_tile", 100, null, true);
    private static final ShopEntry FOUNDATION = new ShopEntry("monument_foundation", "monument_foundation", 500, null, false);
    private static final ShopEntry PILLARS = new ShopEntry("monument_pillars", "monument_pillars", 5_000, "monument_foundation", false);

    private static EconomyState with(long coins, long earned, long shards, long bp) {
        return new EconomyState(coins, earned, shards, bp, Map.of(), Map.of(), Map.of());
    }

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
    void spendingDoesNotReduceLifetimeEarnings() {
        EconomyState s = new EconomyState();
        s.addCoins(100);
        s.trySpend(60);
        assertEquals(40, s.coins());
        assertEquals(100, s.totalEarned());
    }

    @Test
    void coinsSaturateAndIgnoreNonPositive() {
        EconomyState s = with(Long.MAX_VALUE - 1, 0, 0, EconomyState.BASE_MULTIPLIER_BP);
        s.addCoins(10);
        assertEquals(Long.MAX_VALUE, s.coins());
        s.addCoins(-5);
        s.addCoins(0);
        assertEquals(Long.MAX_VALUE, s.coins());
    }

    @Test
    void sellMultiplierScalesAndRoundsDown() {
        EconomyState s = new EconomyState();
        assertEquals(7, s.scaled(7));
        s.setSellMultiplierBp(15_000);
        assertEquals(10, s.scaled(7));
        assertEquals(15, s.sell(10));
        assertEquals(15, s.coins());
        assertEquals(15, s.totalEarned());
        assertEquals(0, s.scaled(0));
        assertEquals(0, s.scaled(-4));
    }

    @Test
    void sellMultiplierSaturatesInsteadOfOverflowing() {
        EconomyState s = with(0, 0, 0, 20_000);
        assertEquals(Long.MAX_VALUE, s.scaled(Long.MAX_VALUE));
    }

    @Test
    void rejectsAMultiplierOfZeroOrLess() {
        EconomyState s = new EconomyState();
        assertThrows(IllegalArgumentException.class, () -> s.setSellMultiplierBp(0));
        assertEquals(EconomyState.BASE_MULTIPLIER_BP, s.sellMultiplierBp());
    }

    @Test
    void monumentSectionsNeedTheirPrerequisite() {
        EconomyState s = new EconomyState();
        s.addCoins(1_000_000);
        assertFalse(s.buy(PILLARS));
        assertTrue(s.buy(FOUNDATION));
        assertFalse(s.buy(FOUNDATION));
        assertTrue(s.buy(PILLARS));
        assertEquals(1_000_000 - 500 - 5_000, s.coins());
    }

    @Test
    void platformTilesAreRepeatable() {
        EconomyState s = new EconomyState();
        s.addCoins(250);
        assertTrue(s.buy(TILE));
        assertTrue(s.buy(TILE));
        assertFalse(s.buy(TILE));
        assertEquals(2, s.purchases("platform_tile"));
    }

    @Test
    void collapseKeepsShardsUpgradesAndMultiplier() {
        EconomyState s = new EconomyState();
        s.addCoins(600);
        s.buy(FOUNDATION);
        s.addMonumentProgress("foundation", 40);
        s.setUpgradeLevel("belt_speed", 3);
        s.setSellMultiplierBp(12_000);
        s.collapse(7);
        assertEquals(0, s.coins());
        assertEquals(0, s.totalEarned());
        assertEquals(7, s.astralShards());
        assertTrue(s.purchases().isEmpty());
        assertTrue(s.monumentProgress().isEmpty());
        assertEquals(3, s.upgradeLevel("belt_speed"));
        assertEquals(12_000, s.sellMultiplierBp());
    }

    @Test
    void shardsCanBeSpent() {
        EconomyState s = new EconomyState();
        s.addAstralShards(5);
        assertFalse(s.trySpendShards(6));
        assertTrue(s.trySpendShards(5));
        assertEquals(0, s.astralShards());
    }

    @Test
    void upgradeLevelZeroRemovesTheEntry() {
        EconomyState s = new EconomyState();
        s.setUpgradeLevel("x", 2);
        assertEquals(2, s.upgradeLevel("x"));
        s.setUpgradeLevel("x", 0);
        assertTrue(s.upgrades().isEmpty());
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
        s.setUpgradeLevel("a", 1);
        s.setSellMultiplierBp(11_000);
        assertEquals(6, changes.get());
    }

    @Test
    void amountsParseOnlyWholeNonNegativeNumbers() {
        assertEquals(0, EconomyState.parseAmount("0"));
        assertEquals(9_007_199_254_740_993L, EconomyState.parseAmount(" 9007199254740993 "));
        assertEquals(Long.MAX_VALUE, EconomyState.parseAmount(Long.toString(Long.MAX_VALUE)));
        for (String bad : new String[] {"-1", "1.5", "abc", "", "9223372036854775808", null}) {
            assertThrows(IllegalArgumentException.class, () -> EconomyState.parseAmount(bad), String.valueOf(bad));
        }
    }

    @Test
    void apiAnswersBeforeAWorldExists() {
        VoidFactoryApi.connect(() -> null, id -> 0L);
        VoidFactoryApi api = new VoidFactoryApi();
        assertEquals("0", api.coins());
        assertEquals("0", api.astralShards());
        assertEquals(0, api.purchases("platform_tile"));
        assertEquals(EconomyState.BASE_MULTIPLIER_BP, api.sellMultiplierBp());
        assertFalse(api.addCoins("5"));
        assertFalse(api.trySpend("1"));
        assertFalse(api.buyEntry("platform_tile", "100", "", true));
        assertEquals("0", api.sellItem("voidfactoryidle:rubble", 5));
        assertEquals("0", api.penalize(10));
    }

    @Test
    void apiKeepsEveryDigitOfLargeAmounts() {
        EconomyState state = new EconomyState();
        VoidFactoryApi.connect(() -> state, id -> 0L);
        VoidFactoryApi api = new VoidFactoryApi();
        assertTrue(api.addCoins("9007199254740993"));
        assertEquals("9007199254740993", api.coins());
        assertTrue(api.hasCoins("9007199254740993"));
        assertFalse(api.hasCoins("9007199254740994"));
        assertTrue(api.trySpend("1"));
        assertEquals("9007199254740992", api.coins());
        assertEquals("9007199254740993", api.totalEarned());
    }

    @Test
    void apiTreatsBadAmountsAsInvalidWithoutThrowing() {
        EconomyState state = new EconomyState();
        VoidFactoryApi.connect(() -> state, id -> 0L);
        VoidFactoryApi api = new VoidFactoryApi();
        assertFalse(api.addCoins("-5"));
        assertFalse(api.addCoins("1e3"));
        assertFalse(api.trySpend("x"));
        assertFalse(api.collapse("nope"));
        assertEquals("0", api.coins());
    }

    @Test
    void apiSellAppliesTheMultiplier() {
        EconomyState state = new EconomyState();
        VoidFactoryApi.connect(() -> state, id -> id.equals("voidfactoryidle:rubble") ? 3L : 0L);
        VoidFactoryApi api = new VoidFactoryApi();
        assertTrue(api.setSellMultiplierBp(20_000));
        assertEquals("6", api.sell(api.sellValue("voidfactoryidle:rubble")));
        assertEquals("6", api.coins());
        assertEquals("0", api.sellValue("voidfactoryidle:unknown"));
    }

    @Test
    void apiCollapseAwardsShardsAndKeepsUpgrades() {
        EconomyState state = new EconomyState();
        VoidFactoryApi.connect(() -> state, id -> 0L);
        VoidFactoryApi api = new VoidFactoryApi();
        api.addCoins("1000");
        api.setUpgradeLevel("belt_speed", 2);
        assertTrue(api.collapse("12"));
        assertEquals("0", api.coins());
        assertEquals("12", api.astralShards());
        assertEquals(2, api.upgradeLevel("belt_speed"));
        VoidFactoryApi.connect(() -> null, id -> 0L);
    }

    @Test
    void modJsBridgeDoesNothingWithoutModJs() {
        assertFalse(ModJsBridge.install("VoidFactory", new VoidFactoryApi()));
    }

    @Test
    void apiBuyEntryChecksPriceAndPrerequisite() {
        EconomyState state = new EconomyState();
        VoidFactoryApi.connect(() -> state, id -> 0L);
        VoidFactoryApi api = new VoidFactoryApi();
        api.addCoins("1000");
        assertFalse(api.buyEntry("monument_pillars", "5000", "monument_foundation", false), "needs the foundation and the Coins");
        assertTrue(api.buyEntry("monument_foundation", "500", "", false));
        assertFalse(api.buyEntry("monument_foundation", "500", "", false), "one time only");
        assertEquals("500", api.coins());
        assertTrue(api.buyEntry("belt", "50", "", true));
        assertTrue(api.buyEntry("belt", "50", "", true));
        assertEquals("400", api.coins());
        assertEquals(2, api.purchases("belt"));
        assertFalse(api.buyEntry("belt", "-1", "", true));
        VoidFactoryApi.connect(() -> null, id -> 0L);
    }

    @Test
    void apiSellItemMultipliesCountAndUsesTheSellMultiplier() {
        EconomyState state = new EconomyState();
        VoidFactoryApi.connect(() -> state, id -> id.equals("voidfactoryidle:iron_plate") ? 45L : 0L);
        VoidFactoryApi api = new VoidFactoryApi();
        assertEquals("225", api.sellItem("voidfactoryidle:iron_plate", 5));
        api.setSellMultiplierBp(15_000);
        assertEquals("675", api.sellItem("voidfactoryidle:iron_plate", 10));
        assertEquals("900", api.coins());
        assertEquals("0", api.sellItem("voidfactoryidle:unknown", 3));
        assertEquals("0", api.sellItem("voidfactoryidle:iron_plate", 0));
        VoidFactoryApi.connect(() -> null, id -> 0L);
    }

    @Test
    void apiPenalizeTakesAPercentageOfTheCoins() {
        EconomyState state = new EconomyState();
        VoidFactoryApi.connect(() -> state, id -> 0L);
        VoidFactoryApi api = new VoidFactoryApi();
        api.addCoins("1000");
        assertEquals("50", api.penalize(5));
        assertEquals("950", api.coins());
        assertEquals("0", api.penalize(0));
        assertEquals("950", api.penalize(100));
        assertEquals("0", api.coins());
        VoidFactoryApi.connect(() -> null, id -> 0L);
    }

    @Test
    void countersAddSpendAndSurviveACollapse() {
        EconomyState s = new EconomyState();
        s.addCounter("rp", 40);
        s.addCounter("xp_harvesting", 7);
        s.addCounter("rp", 0);
        s.addCounter("rp", -3);
        assertEquals(40, s.counter("rp"));
        assertFalse(s.trySpendCounter("rp", 41));
        assertTrue(s.trySpendCounter("rp", 15));
        assertEquals(25, s.counter("rp"));
        assertTrue(s.trySpendCounter("rp", 25));
        assertTrue(s.counters().containsKey("xp_harvesting") && !s.counters().containsKey("rp"));
        s.addCounter("rp", 9);
        s.addCoins(500);
        s.collapse(3);
        assertEquals(9, s.counter("rp"));
        assertEquals(7, s.counter("xp_harvesting"));
        assertEquals(0, s.coins());
    }

    @Test
    void countersSaturateAndNotify() {
        EconomyState s = new EconomyState();
        AtomicInteger changes = new AtomicInteger();
        s.setOnChange(changes::incrementAndGet);
        s.addCounter("xp_trading", Long.MAX_VALUE - 1);
        s.addCounter("xp_trading", 10);
        assertEquals(Long.MAX_VALUE, s.counter("xp_trading"));
        s.trySpendCounter("xp_trading", 1);
        assertEquals(3, changes.get());
        assertFalse(s.trySpendCounter("never", 1));
        assertTrue(s.trySpendCounter("never", 0));
    }

    @Test
    void apiCountersAreStrings() {
        EconomyState state = new EconomyState();
        VoidFactoryApi.connect(() -> state, id -> 0L);
        VoidFactoryApi api = new VoidFactoryApi();
        assertTrue(api.addCounter("rp", "9007199254740993"));
        assertEquals("9007199254740993", api.counter("rp"));
        assertFalse(api.addCounter("rp", "-1"));
        assertFalse(api.trySpendCounter("rp", "9007199254740994"));
        assertTrue(api.trySpendCounter("rp", "1"));
        assertEquals("9007199254740992", api.counter("rp"));
        VoidFactoryApi.connect(() -> null, id -> 0L);
        assertEquals("0", api.counter("rp"));
        assertFalse(api.addCounter("rp", "1"));
    }
}
