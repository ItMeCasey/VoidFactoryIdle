package com.itmecasey.voidfactoryidle.core;

import org.jetbrains.annotations.Nullable;

/**
 * One thing the Trade Terminal sells: a Coin cost, an optional entry that must be bought first, and whether it can be bought again
 * (a Platform Tile can; a Monument section cannot).
 */
public record ShopEntry(String id, String nameKey, long cost, @Nullable String requires, boolean repeatable) {}
