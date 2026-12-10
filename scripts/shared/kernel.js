// The run state, as the scripts use it. Everything takes a `kernel` argument so tests can pass a fake; by default it is the VoidFactory
// global (Coins, Astral Shards, purchases and progress live in Java, as exact numbers passed as text).
// A module (lib/): loaded with require('lib/kernel').
exports.real = function () { return VoidFactory; };
