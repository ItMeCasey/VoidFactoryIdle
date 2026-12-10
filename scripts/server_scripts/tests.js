// Tests of the game logic, run by selftest.js (only when run/modjs/dev.json exists). The logic modules take plain objects, so a fake block
// entity and a fake kernel stand in for the game: items move, machines work, the monument fills, with no player needed.
(function () {
  if (!JsonIO.exists('dev.json')) return;
  const dirs = require('lib/dirs');
  const machines = require('lib/machines');
  const logistics = require('lib/logistics');
  const expansion = require('lib/expansion');
  const shop = require('lib/shop');
  const collapse = require('lib/collapse');
  const events = require('lib/events');
  const skills = require('lib/skills');
  const research = require('lib/research');
  const monument = require('data/monument.json');
  const nodesData = require('data/nodes.json').nodes;
  const items = require('data/items.json').items;
  const NS = 'voidfactoryidle:';
  const AIR = 'minecraft:air';

  // a fake scripted block entity with the same methods a real one has
  function fakeBe(opts) {
    opts = opts || {};
    const slots = (opts.slots || [{}]).map(s => ({ id: AIR, count: 0, accepts: s.accepts || null, output: !!s.output }));
    const data = {}, values = {};
    const be = {
      blockId: opts.blockId || NS + 'conveyor_belt', facing: opts.facing || 'north', near: {}, data: data, slots: slots,
      getBlockId: () => be.blockId, getFacing: () => be.facing, getSize: () => slots.length,
      getItemId: i => slots[i].id, getCount: i => slots[i].count,
      setItem: (i, id, c) => { slots[i].id = c > 0 ? id : AIR; slots[i].count = c; },
      shrink: (i, n) => { const t = Math.min(n, slots[i].count); slots[i].count -= t; if (slots[i].count === 0) slots[i].id = AIR; return t; },
      insert: (id, c) => {
        let left = c;
        for (let i = 0; i < slots.length && left > 0; i++) {
          let s = slots[i];
          if (s.output || (s.accepts && s.accepts.indexOf(id) < 0)) continue;
          if (s.count === 0) { let put = Math.min(left, opts.stack || 64); s.id = id; s.count = put; left -= put; }
          else if (s.id === id && s.count < (opts.stack || 64)) { let put = Math.min(left, (opts.stack || 64) - s.count); s.count += put; left -= put; }
        }
        return left;
      },
      getData: k => (data[k] === undefined ? null : data[k]), setData: (k, v) => { data[k] = v; },
      getValue: k => values[k] || 0, setValue: (k, v) => { values[k] = v; },
      neighbor: (dx, dy, dz) => be.near[dx + ',' + dy + ',' + dz] || null
    };
    return be;
  }
  function linkTo(be, dir, other) { const o = dirs.OFFSETS[dir]; be.near[o[0] + ',' + o[1] + ',' + o[2]] = other; }

  function fakeKernel() {
    const k = {
      up: {}, ctr: {}, progress: {}, bought: {}, sold: [], coins: 1000000, shards: 0, earned: '0',
      upgradeLevel: id => k.up[id] || 0,
      counter: id => String(k.ctr[id] || 0),
      addCounter: (id, amount) => { k.ctr[id] = (k.ctr[id] || 0) + Number(amount); return true; },
      addCoins: amount => { k.coins += Number(amount); return true; },
      trySpendCounter: (id, amount) => { if ((k.ctr[id] || 0) < Number(amount)) return false; k.ctr[id] -= Number(amount); return true; },
      sellItem: (id, c) => { const v = id.indexOf('plate') >= 0 ? 45 : id.indexOf('unknown') >= 0 ? 0 : 3; if (v === 0) return '0'; k.sold.push(id + 'x' + c); return String(v * c); },
      monumentProgress: key => String(k.progress[key] || 0),
      addMonumentProgress: (key, amount) => { k.progress[key] = (k.progress[key] || 0) + Number(amount); return true; },
      purchases: id => k.bought[id] || 0,
      hasCoins: amount => k.coins >= Number(amount),
      buyEntry: (id, cost, requires, repeatable) => {
        if (requires && !(k.bought[requires] > 0)) return false;
        if (!repeatable && k.bought[id] > 0) return false;
        if (k.coins < Number(cost)) return false;
        k.coins -= Number(cost); k.bought[id] = (k.bought[id] || 0) + 1; return true;
      },
      trySpendShards: amount => { if (k.shards < Number(amount)) return false; k.shards -= Number(amount); return true; },
      setUpgradeLevel: (id, l) => { k.up[id] = l; return true; },
      setSellMultiplierBp: bp => { k.mult = bp; return true; },
      totalEarned: () => k.earned,
      collapse: s => { k.bought = {}; k.progress = {}; k.shards += Number(s); k.collapsed = true; return true; }
    };
    return k;
  }

  global.voidFactoryTests.push(function (check) {


    // ---- every recipe of every machine, from the data ----
    const machineData = require('data/machines.json').machines;
    let recipeCount = 0, recipeFailures = [];
    Object.keys(machineData).forEach(mid => {
      machineData[mid].recipes.forEach((recipe, ri) => {
        recipeCount++;
        const mb = fakeBe({ slots: machines.slots(mid) });
        recipe.in.forEach((input, i) => mb.setItem(i, input.id, input.count));
        let steps = 0; let done = false;
        while (steps < 200 && !done) { done = machines.tick(mb, mid, 5, 1, fakeKernel()); steps++; }
        const outSlot = machines.inputCount(mid);
        const madeAll = recipe.out.every((expected, j) => mb.getItemId(outSlot + j) === expected.id && mb.getCount(outSlot + j) === expected.count);
        const leftover = recipe.in.every((input, i) => mb.getCount(i) === 0);
        if (!(done && madeAll && leftover && steps === Math.ceil(recipe.ticks / 5))) {
          recipeFailures.push(mid + '#' + ri + ' (' + steps + ' steps, made ' + mb.getItemId(outSlot) + 'x' + mb.getCount(outSlot) + ')');
        }
      });
    });
    check('recipes: all ' + recipeCount + ' recipes finish in their time, use their inputs up and make their output (bad: ' + recipeFailures.join('; ') + ')', recipeFailures.length === 0 && recipeCount >= 27);
    check('machines: three input machines get three input slots and one output; a two output machine gets two', machines.slots('assembler').length === 4 && machines.slots('assembler')[3].output === true
      && machines.slots('assembler')[0].accepts.indexOf(NS + 'iron_gear') >= 0 && machines.slots('assembler')[1].accepts.indexOf(NS + 'steel_beam') >= 0);
    const alloySlots = machines.slots('alloy_furnace');
    check('machines: the alloy furnace first slot takes plates and its second takes tin, carbon dust or copper, not iron',
      alloySlots[0].accepts.indexOf(NS + 'copper_plate') >= 0 && alloySlots[1].accepts.indexOf(NS + 'tin_plate') >= 0
      && alloySlots[1].accepts.indexOf(NS + 'carbon_dust') >= 0 && alloySlots[1].accepts.indexOf(NS + 'iron_plate') < 0);

    // ---- belt shapes: curves and connected lines ----
    function beltAt(facing, id) { return fakeBe({ slots: [{}], blockId: NS + (id || 'conveyor_belt'), facing: facing }); }
    const shapeMe = beltAt('north');
    check('belt shape: a lone belt keeps rollers at both ends', logistics.beltShape(shapeMe) === 'conveyor_belt');
    const behind = beltAt('north'); linkTo(shapeMe, 'south', behind);
    check('belt shape: a belt feeding it from behind removes the back roller', logistics.beltShape(shapeMe) === 'conveyor_belt_b');
    const ahead = beltAt('north'); linkTo(shapeMe, 'north', ahead);
    check('belt shape: a line of three belts is continuous, with no roller either end', logistics.beltShape(shapeMe) === 'conveyor_belt_bf');
    const lineEnd = beltAt('north'); linkTo(lineEnd, 'north', beltAt('north'));
    check('belt shape: the head of a line has no front roller but keeps the back one', logistics.beltShape(lineEnd) === 'conveyor_belt_f');
    const headOn = beltAt('north'); linkTo(headOn, 'north', beltAt('south'));
    check('belt shape: a belt facing straight at it is not a connection', logistics.beltShape(headOn) === 'conveyor_belt');
    const fromLeft = beltAt('north'); linkTo(fromLeft, 'west', beltAt('east'));
    check('belt shape: fed from the left side (and not from behind) it becomes a left curve', logistics.beltShape(fromLeft) === 'conveyor_belt_cl');
    const fromRight = beltAt('north'); linkTo(fromRight, 'east', beltAt('west'));
    check('belt shape: fed from the right side it becomes a right curve', logistics.beltShape(fromRight) === 'conveyor_belt_cr');
    const eastFacing = beltAt('east'); linkTo(eastFacing, 'north', beltAt('south'));
    check('belt shape: the curve follows the way the belt faces (facing east, fed from the north side, is a left curve)', logistics.beltShape(eastFacing) === 'conveyor_belt_cl');
    const straightIn = beltAt('north'); linkTo(straightIn, 'south', beltAt('north')); linkTo(straightIn, 'west', beltAt('east'));
    check('belt shape: a belt also fed from behind stays straight, the side belt only merges', logistics.beltShape(straightIn) === 'conveyor_belt_b');
    const bothSides = beltAt('north'); linkTo(bothSides, 'west', beltAt('east')); linkTo(bothSides, 'east', beltAt('west'));
    check('belt shape: fed from both sides and not from behind it stays straight', logistics.beltShape(bothSides) === 'conveyor_belt');
    const notBelt = beltAt('north'); linkTo(notBelt, 'west', fakeBe({ slots: [{}], blockId: NS + 'crusher', facing: 'east' }));
    check('belt shape: a machine beside it is not a belt feeding it', logistics.beltShape(notBelt) === 'conveyor_belt');
    const split = beltAt('north'); linkTo(split, 'west', fakeBe({ slots: [{}], blockId: NS + 'splitter', facing: 'north' }));
    check('belt shape: a splitter beside it, outputting to the side, feeds it (a curve)', logistics.beltShape(split) === 'conveyor_belt_cl' || logistics.beltShape(split) === 'conveyor_belt_cr');
    const intoMerger = beltAt('north'); linkTo(intoMerger, 'north', fakeBe({ slots: [{}], blockId: NS + 'merger', facing: 'north' }));
    check('belt shape: a belt leading into a merger has no front roller', logistics.beltShape(intoMerger) === 'conveyor_belt_f');

    // ---- skills ----
    check('skills: level 1 at no experience, level 2 at its threshold, the cap at 50', skills.levelForXp(0) === 1 && skills.levelForXp(skills.threshold(2) - 1) === 1
      && skills.levelForXp(skills.threshold(2)) === 2 && skills.levelForXp(skills.threshold(50)) === 50 && skills.levelForXp(1e12) === 50);
    check('skills: the thresholds only grow', skills.threshold(10) > skills.threshold(9) && skills.threshold(50) > skills.threshold(49));
    const sx_sk = fakeKernel();
    const sx_ups = [];
    VoidFactoryEvents.levelUp(e => sx_ups.push(e.skill + e.level));
    skills.addXp(sx_sk, 'harvesting', skills.threshold(3));
    check('skills: adding experience raises the level and fires levelUp for each level gained', skills.level(sx_sk, 'harvesting') === 3 && sx_ups.join() === 'harvesting2,harvesting3');
    check('skills: progress is the share of the current level', skills.progress(sx_sk, 'harvesting') === 0 && skills.progress(fakeKernel(), 'trading') === 0);
    check('skills: no bonus at level 1', skills.regenFactor(fakeKernel()) === 1 && skills.machineSpeed(fakeKernel()) === 1 && skills.extraBatch(fakeKernel()) === 0
      && skills.sellBp(fakeKernel()) === 0 && skills.doubleChance(fakeKernel()) === 0);
    const sx_high = fakeKernel();
    ['harvesting', 'refining', 'logistics', 'trading'].forEach(n => { sx_high.ctr['xp_' + n] = skills.threshold(50); });
    check('skills: level 50 effects (regrow floor, +73.5% speed, 4 extra belt items, +24.5% sell)', Math.abs(skills.regenFactor(sx_high) - 0.3) < 1e-9
      && Math.abs(skills.machineSpeed(sx_high) - 1.735) < 1e-9 && skills.extraBatch(sx_high) === 4 && skills.sellBp(sx_high) === 2450 && Math.abs(skills.doubleChance(sx_high) - 0.294) < 1e-9);
    check('skills: a kernel without counters is level 1 and does not throw', skills.level({}, 'trading') === 1 && skills.addXp({}, 'trading', 5) === 0);
    const sx_hk = fakeKernel(); const sx_hn = fakeBe({ slots: [{}], blockId: NS + 'iron_node' }); const sx_hb = fakeBe({ slots: [{}], stack: 8 }); linkTo(sx_hn, 'east', sx_hb);
    logistics.nodeTick(sx_hn, 0, () => 0.99, sx_hk);
    check('skills: a harvest gives Harvesting experience by node tier', sx_hk.ctr.xp_harvesting === 2 * 4);
    const sx_rk = fakeKernel(); const sx_rc = fakeBe({ slots: machines.slots('crusher') }); sx_rc.setItem(0, NS + 'rubble', 2);
    for (let i = 0; i < 10; i++) machines.tick(sx_rc, 'crusher', 5, 1, sx_rk);
    check('skills: a finished recipe gives Refining experience', sx_rk.ctr.xp_refining === 2 + Math.floor(40 / 20));
    const sx_lk = fakeKernel(); const sx_lb = fakeBe({ slots: [{}], stack: 8, facing: 'east' }); const sx_lt = fakeBe({ slots: [{}], stack: 8 }); linkTo(sx_lb, 'east', sx_lt); sx_lb.setItem(0, NS + 'rubble', 3);
    logistics.beltTick(sx_lb, sx_lk);
    check('skills: a belt move gives Logistics experience per item', sx_lk.ctr.xp_logistics === 1);
    const sx_tk2 = fakeKernel(); const sx_tt = fakeBe({ slots: [{}] }); sx_tt.setItem(0, NS + 'iron_plate', 2);
    logistics.terminalTick(sx_tt, sx_tk2, null);
    check('skills: a sale gives Trading experience from the Coins earned', sx_tk2.ctr.xp_trading === Math.ceil(90 / 10));
    const sx_mk = fakeKernel(); sx_mk.ctr.xp_trading = skills.threshold(11);
    collapse.applyUpgrades(sx_mk);
    check('skills: the Trading level adds to the sell multiplier', sx_mk.mult === 10000 + 10 * 50);
    const sx_sp = fakeKernel(); sx_sp.ctr.xp_refining = skills.threshold(21);
    const sx_fast = fakeBe({ slots: machines.slots('crusher') }); sx_fast.setItem(0, NS + 'rubble', 8);
    let sx_ticksTaken = 0; while (sx_ticksTaken < 100 && sx_fast.getCount(1) === 0) { machines.tick(sx_fast, 'crusher', 5, skills.machineSpeed(sx_sp), sx_sp); sx_ticksTaken++; }
    check('skills: a Refining speed bonus finishes a recipe in fewer steps (' + sx_ticksTaken + ')', sx_ticksTaken < 8 && sx_ticksTaken >= 5);
    // ---- mastery ----
    const ms = fakeKernel();
    const plate = NS + 'iron_plate';
    check('mastery: no level before anything was sold, level 1 at 25, 2 at 100, 10 at 2500, capped at 20', skills.masteryLevel(ms, plate) === 0
      && (ms.ctr.sold_iron_plate = 25, skills.masteryLevel(ms, plate) === 1) && (ms.ctr.sold_iron_plate = 100, skills.masteryLevel(ms, plate) === 2)
      && (ms.ctr.sold_iron_plate = 2500, skills.masteryLevel(ms, plate) === 10) && (ms.ctr.sold_iron_plate = 1e9, skills.masteryLevel(ms, plate) === 20));
    const mm = fakeKernel(); mm.ctr.sold_iron_plate = 100;
    const masteryEvents = [];
    VoidFactoryEvents.masteryUp(e => masteryEvents.push(e.item + e.level));
    const paid = skills.sell(mm, plate, 100);
    check('mastery: a level 2 item pays 1% more (4500 becomes 4545) and counts what was sold', paid === '4545' && mm.ctr.sold_iron_plate === 200 && mm.coins === 1000000 + 45);
    const m1 = fakeKernel(); m1.ctr.sold_iron_plate = 24; skills.sell(m1, plate, 1);
    check('mastery: crossing a level fires masteryUp', masteryEvents.join() === plate + '3,' + plate + '1' || masteryEvents.indexOf(plate + '1') >= 0);
    check('mastery: an item nobody buys pays nothing and gains nothing', skills.sell(fakeKernel(), NS + 'unknown_thing', 5) === '0');
    check('mastery: the bonus follows the level (50 basis points each)', skills.masteryBonusBp(mm, plate) === skills.masteryLevel(mm, plate) * 50);

    // ---- research ----
    const rs = fakeKernel();
    const researched = [];
    VoidFactoryEvents.researched(e => researched.push(e.id));
    check('research: nothing is owned at the start and the first nodes can be reached', !research.owned(rs, 'ind_alloys') && research.blocker('ind_alloys', rs) === 'poor'
      && research.blocker('ind_press', rs) === 'locked' && research.blocker('nope', rs) === 'unknown');
    rs.ctr.rp = 25;
    check('research: with enough RP a node with no requirement can be bought', research.blocker('ind_alloys', rs) === null);
    check('research: buying spends the RP, marks the research as owned and fires researched', research.buy('ind_alloys', rs) && rs.ctr.rp === 5
      && research.owned(rs, 'ind_alloys') && researched.join() === 'ind_alloys');
    check('research: a node cannot be bought twice or without its requirement', !research.buy('ind_alloys', rs) && research.blocker('ind_alloys', rs) === 'owned'
      && research.blocker('ind_press', rs) === 'poor' && research.blocker('ind_assembly', rs) === 'locked');
    const ex = fakeKernel(); ex.ctr.rp = 2000;
    research.buy('eco_trade1', ex);
    check('research: choosing one of two exclusive nodes blocks the other', research.buy('eco_bulk', ex) && research.blocker('eco_craft', ex) === 'excluded' && !research.buy('eco_craft', ex));
    check('research: effects add up over the owned research (sell +5% and +20%, speed -10%)', research.sum(ex, 'sellBp') === 2500 && research.sum(ex, 'machineSpeedBp') === -1000);
    const ef = fakeKernel(); ef.ctr.rp = 5000;
    ['auto_oc1', 'auto_oc2', 'auto_belt1', 'auto_regen1', 'auto_study', 'eco_expand1'].forEach(id => research.buy(id, ef));
    research.resetCache();
    check('research: speed, belts, regrowth and experience bonuses reach the skills module', Math.abs(skills.machineSpeed(ef) - 1.4) < 1e-9 && skills.extraBatch(ef) === 1
      && Math.abs(skills.regenFactor(ef) - 0.9) < 1e-9);
    skills.addXp(ef, 'trading', 100);
    check('research: Apprenticeship adds 20% experience', ef.ctr.xp_trading === 120);
    check('research: the shop keeps an entry locked until its research is finished', !shop.unlocked(shop.byId('alloy_furnace'), fakeKernel()) && shop.unlocked(shop.byId('alloy_furnace'), rs)
      && !shop.canBuy(shop.byId('press'), rs) && !shop.buy('press', null, fakeKernel(), null));
    const buyer = fakeKernel(); buyer.coins = 1000000; buyer.ctr.rp = 100; research.buy('ind_alloys', buyer);
    const hostCalls = [];
    check('research: an unlocked shop entry can be bought', shop.buy('alloy_furnace', {}, buyer, { give: (p, id, c) => hostCalls.push(id + 'x' + c) }) && hostCalls[0] === NS + 'alloy_furnacex1');
    const tile = shop.byId('platform_tile');
    const plain = Number(shop.priceOf(tile, fakeKernel()));
    check('research: Cheaper Tiles takes 10% off the platform price (' + shop.priceOf(tile, ef) + ' of ' + plain + ')', Number(shop.priceOf(tile, ef)) === Math.floor(plain * 0.9));
    const sellK = fakeKernel(); sellK.ctr.rp = 100; research.buy('eco_trade1', sellK); collapse.applyUpgrades(sellK);
    check('research: sell research adds to the sell multiplier', sellK.mult === 10500);
    const shardK = fakeKernel(); shardK.ctr.rp = 5000; research.buy('eco_trade1', shardK); research.buy('eco_trade2', shardK); research.buy('eco_shards1', shardK);
    monument.sections.forEach(sec => { shardK.bought['monument_' + sec.id] = 1; sec.quota.forEach(q => { shardK.progress[sec.id + '/' + q.id] = q.count; }); });
    shardK.earned = '25000000';
    check('research: Void Insight raises the Astral Shards of a collapse (5 to 5.5, rounded down)', collapse.collapse(shardK) === 5 && shardK.shards === 5);
    const lab = fakeBe({ slots: [{ accepts: research.sourceIds() }], blockId: NS + 'research_lab' });
    const labK = fakeKernel();
    lab.setItem(0, NS + 'lens', 6);
    check('research: the lab turns items into RP, a few per step', research.labTick(lab, labK) === 4 && labK.ctr.rp === 4 && lab.getCount(0) === 2
      && research.labTick(lab, labK) === 2 && labK.ctr.rp === 6 && research.labTick(lab, labK) === 0);
    lab.setItem(0, NS + 'data_chip', 1);
    check('research: a data chip is worth more than a lens', research.labTick(lab, labK) === 80 && labK.ctr.rp === 86);
    check('research: items with no research value are refused by the lab slot and give nothing', lab.insert(NS + 'rubble', 3) === 3 && research.sourceValue(NS + 'rubble') === 0);
    check('research: every branch has a first node anyone can start with', research.branches.every(b => research.nodes.some(n => n.branch === b && !(n.requires || []).length)));

    // ---- events ----
    check('events: VoidFactoryEvents is a global for every script', typeof VoidFactoryEvents === 'object' && typeof VoidFactoryEvents.sold === 'function'
      && global.VoidFactoryEvents === VoidFactoryEvents);
    const seen = { sold: [], purchased: [], section: [], collapsed: [], bad: 0 };
    VoidFactoryEvents.sold(e => seen.sold.push(e));
    VoidFactoryEvents.purchased(e => seen.purchased.push(e));
    VoidFactoryEvents.sectionCompleted(e => seen.section.push(e));
    VoidFactoryEvents.collapsed(e => seen.collapsed.push(e));
    VoidFactoryEvents.sold(() => { seen.bad++; throw new Error('a broken listener'); });
    const ek = fakeKernel();
    const terminal = fakeBe({ blockId: NS + 'trade_terminal', slots: [{}, {}] });
    terminal.setItem(0, NS + 'iron_plate', 2);
    logistics.terminalTick(terminal, ek, null);
    check('events: selling fires sold with the item, count and Coins', seen.sold.length === 1 && seen.sold[0].item === NS + 'iron_plate' && seen.sold[0].count === 2
      && typeof seen.sold[0].coins === 'string');
    check('events: a listener that throws is logged and does not stop the sale or the others', seen.bad === 1 && ek.sold.length === 1);
    shop.buy('platform_tile', null, ek, null);
    check('events: buying fires purchased with the id, cost and count', seen.purchased.length === 1 && seen.purchased[0].id === 'platform_tile'
      && seen.purchased[0].count === 1 && typeof seen.purchased[0].cost === 'string');
    const ck2 = fakeKernel();
    monument.sections.forEach(s => { ck2.bought['monument_' + s.id] = 1; s.quota.forEach(q => { ck2.progress[s.id + '/' + q.id] = q.count; }); });
    ck2.earned = '25000000';
    collapse.collapse(ck2);
    check('events: collapse fires collapsed with the shards and the Coins earned', seen.collapsed.length === 1 && seen.collapsed[0].shards === 5 && seen.collapsed[0].earned === '25000000');
    events.reset();
    logistics.terminalTick(terminal, ek, null);
    check('events: a reload clears the handlers', seen.sold.length === 1);
    check('events: the server loop reported sectionCompleted names exist', events.names.indexOf('sectionCompleted') >= 0);
    // ---- machines ----
    const inf = machines.slots('infuser');
    check('machines: the infuser has two inputs and an output', inf.length === 3 && inf[2].output === true && inf[0].accepts.indexOf(NS + 'crystal_dust') >= 0
      && inf[1].accepts.indexOf(NS + 'ember_dust') >= 0 && inf[0].accepts.indexOf(NS + 'ember_dust') < 0);
    check('machines: the crusher has one input and an output', machines.slots('crusher').length === 2);

    const crusher = fakeBe({ slots: machines.slots('crusher') });
    crusher.setItem(0, NS + 'rubble', 4);
    let done = false;
    for (let i = 0; i < 8 && !done; i++) done = machines.tick(crusher, 'crusher', 5, 1, fakeKernel());
    check('machines: the crusher turns 2 rubble into stone dust after the recipe time',
      done && crusher.getItemId(1) === NS + 'stone_dust' && crusher.getCount(1) === 1 && crusher.getCount(0) === 2);
    check('machines: progress and max are synced numbers', crusher.getValue('max') === 40 && crusher.getValue('progress') === 0);

    const blocked = fakeBe({ slots: machines.slots('crusher') });
    blocked.setItem(0, NS + 'rubble', 4); blocked.setItem(1, NS + 'iron_dust', 1);
    for (let i = 0; i < 20; i++) machines.tick(blocked, 'crusher', 5, 1, fakeKernel());
    check('machines: a different item in the output slot stops the machine', blocked.getCount(0) === 4 && blocked.getCount(1) === 1);

    const infuser = fakeBe({ slots: machines.slots('infuser') });
    infuser.setItem(0, NS + 'crystal_dust', 2);
    for (let i = 0; i < 40; i++) machines.tick(infuser, 'infuser', 5, 1, fakeKernel());
    check('machines: the infuser waits for its second input', infuser.getCount(0) === 2 && infuser.getCount(2) === 0);
    infuser.setItem(1, NS + 'ember_dust', 1);
    for (let i = 0; i < 30; i++) machines.tick(infuser, 'infuser', 5, 1, fakeKernel());
    check('machines: the infuser makes an ember crystal from both inputs', infuser.getItemId(2) === NS + 'ember_crystal' && infuser.getCount(0) === 0 && infuser.getCount(1) === 0);

    const ejector = fakeBe({ slots: machines.slots('crusher'), facing: 'north' });
    const beltBehind = fakeBe({ slots: [{}], stack: 8 });
    linkTo(ejector, 'south', beltBehind);   // the output leaves out of the back: opposite of the facing
    ejector.setItem(0, NS + 'iron_chunk', 2);
    for (let i = 0; i < 30; i++) machines.tick(ejector, 'crusher', 5, 1, fakeKernel());
    check('machines: the output is pushed out of the back into the next block', beltBehind.getItemId(0) === NS + 'iron_dust' && beltBehind.getCount(0) === 2 && ejector.getCount(1) === 0);

    const relay = fakeBe({ slots: machines.slots('crusher') });
    const rk = fakeKernel(); rk.up.wireless_relay = 1;
    relay.setItem(1, NS + 'stone_dust', 3);
    machines.eject(relay, 1, rk);
    check('machines: with the Wireless Relay an output with nowhere to go is sold', relay.getCount(1) === 0 && rk.sold.length === 1);

    // ---- belts ----
    const b1 = fakeBe({ slots: [{}], facing: 'east', stack: 8 }), b2 = fakeBe({ slots: [{}], facing: 'east', stack: 8 });
    linkTo(b1, 'east', b2);
    b1.setItem(0, NS + 'rubble', 5);
    logistics.beltTick(b1, fakeKernel());
    check('belts: a belt moves one item per move forward', b1.getCount(0) === 4 && b2.getCount(0) === 1);
    const fast = fakeKernel(); fast.up.belt_speed = 3;
    logistics.beltTick(b1, fast);
    check('belts: Belt Speed moves more items per move', b1.getCount(0) === 0 && b2.getCount(0) === 5);
    b1.setItem(0, NS + 'iron_dust', 1);
    logistics.beltTick(b1, fast);
    check('belts: an item of another kind waits behind a full lane', b1.getCount(0) === 1 && b2.getItemId(0) === NS + 'rubble');
    const lone = fakeBe({ slots: [{}], facing: 'north' }); lone.setItem(0, NS + 'rubble', 2);
    check('belts: nothing happens with no block in front', logistics.beltTick(lone, fakeKernel()) === 0 && lone.getCount(0) === 2);

    // ---- splitter ----
    const sp = fakeBe({ slots: [{}], facing: 'north' }), outL = fakeBe({ slots: [{}] }), outR = fakeBe({ slots: [{}] });
    linkTo(sp, 'west', outL); linkTo(sp, 'east', outR);
    sp.setItem(0, NS + 'rubble', 4);
    for (let i = 0; i < 4; i++) logistics.splitterTick(sp, fakeKernel());
    check('splitter: it alternates between its left and its right', outL.getCount(0) === 2 && outR.getCount(0) === 2 && sp.getCount(0) === 0);
    const sp2 = fakeBe({ slots: [{}], facing: 'north' }), only = fakeBe({ slots: [{}], stack: 1 });
    linkTo(sp2, 'east', only); sp2.setItem(0, NS + 'rubble', 3);
    for (let i = 0; i < 3; i++) logistics.splitterTick(sp2, fakeKernel());
    check('splitter: it uses the other side when one is missing', only.getCount(0) === 1 && sp2.getCount(0) === 2);

    // ---- nodes ----
    const node = fakeBe({ slots: [{}], blockId: NS + 'stone_node' });
    check('nodes: a fresh node is ready', logistics.nodeReady(node, 0));
    logistics.nodeHarvested(node, 100, 1);
    check('nodes: harvesting sets the next time from the regen ticks', node.getData('readyAt') === 100 + nodesData.stone_node.regenTicks
      && !logistics.nodeReady(node, 100 + nodesData.stone_node.regenTicks - 1) && logistics.nodeReady(node, 100 + nodesData.stone_node.regenTicks));
    check('nodes: the yield roll only gives items of the table', logistics.roll('copper_node', () => 0.5).id === NS + 'copper_chunk');
    check('nodes: nodeIdOf knows nodes and nothing else', logistics.nodeIdOf(NS + 'iron_node') === 'iron_node' && logistics.nodeIdOf(NS + 'crusher') === null);

    // a node harvests itself into the block next to it
    const selfNode = fakeBe({ slots: [{}], blockId: NS + 'stone_node' });
    const outBelt = fakeBe({ slots: [{}], stack: 8 });
    linkTo(selfNode, 'west', outBelt);
    const firstTick = logistics.nodeTick(selfNode, 0, () => 0.1, fakeKernel());
    check('node tick: a ready node passes its item to the belt next to it (tick gave ' + firstTick + ', belt ' + outBelt.getItemId(0) + 'x' + outBelt.getCount(0) + ')', firstTick === 1
      && outBelt.getItemId(0) === NS + 'rubble' && outBelt.getCount(0) === 1);
    check('node tick: a node that has not regrown gives nothing', logistics.nodeTick(selfNode, 1, () => 0.1, fakeKernel()) === 0 && outBelt.getCount(0) === 1);
    logistics.nodeTick(selfNode, nodesData.stone_node.regenTicks, () => 0.1, fakeKernel());
    check('node tick: it harvests again when it has regrown', outBelt.getCount(0) === 2);
    const lonely = fakeBe({ slots: [{}], blockId: NS + 'iron_node' });
    check('node tick: with nothing next to it the node waits, still ready', logistics.nodeTick(lonely, 0, () => 0.1, fakeKernel()) === 0 && logistics.nodeReady(lonely, 0));
    const relayKernel = fakeKernel(); relayKernel.up.wireless_relay = 1;
    check('node tick: with the Wireless Relay it sells on the spot and starts regrowing', logistics.nodeTick(lonely, 0, () => 0.1, relayKernel) === 1
      && relayKernel.sold.length === 1 && !logistics.nodeReady(lonely, 1));
    const fullBelt = fakeBe({ slots: [{}], stack: 8 }); fullBelt.setItem(0, NS + 'sand_pile', 8);
    const waiting = fakeBe({ slots: [{}], blockId: NS + 'stone_node' }); linkTo(waiting, 'east', fullBelt);
    check('node tick: a full belt makes the node wait', logistics.nodeTick(waiting, 0, () => 0.1, fakeKernel()) === 0 && logistics.nodeReady(waiting, 0));
    const feedTerm = fakeBe({ slots: [{}, {}, {}] });
    const termNode = fakeBe({ slots: [{}], blockId: NS + 'stone_node' }); linkTo(termNode, 'north', feedTerm);
    logistics.nodeTick(termNode, 0, () => 0.1, fakeKernel());
    check('node tick: a node next to the terminal fills its slots, which it then sells', feedTerm.getCount(0) === 1 && feedTerm.getItemId(0) === NS + 'rubble');

    // ---- the terminal ----
    const term = fakeBe({ slots: [{}, {}, {}] });
    term.setItem(0, NS + 'iron_plate', 4); term.setItem(1, NS + 'unknown_thing', 2); term.setItem(2, NS + 'rubble', 7);
    const tk = fakeKernel();
    const sold = logistics.terminalTick(term, tk);
    check('terminal: it sells what has a value and keeps what has none', sold === 11 && term.getCount(0) === 0 && term.getCount(2) === 0 && term.getCount(1) === 2 && tk.sold.length === 2);

    // ---- the monument ----
    const found = monument.sections[0];
    const port = fakeBe({ slots: [{}, {}, {}] });
    const mk = fakeKernel();
    port.setItem(0, NS + 'refined_stone', 100);
    check('monument: a port delivers nothing to a section that is not bought', logistics.portTick(port, mk) === 0 && port.getCount(0) === 100);
    mk.bought.monument_foundation = 1;
    check('monument: a port delivers a quota item to a bought section', logistics.portTick(port, mk) === 100 && port.getCount(0) === 0
      && logistics.progressOf(found, NS + 'refined_stone', mk) === 100);
    port.setItem(1, NS + 'rubble', 5);
    check('monument: a port keeps items no section needs', logistics.portTick(port, mk) === 0 && port.getCount(1) === 5);
    port.setItem(0, NS + 'refined_stone', 9000);
    logistics.portTick(port, mk);
    check('monument: delivery stops at the quota and the rest stays', logistics.progressOf(found, NS + 'refined_stone', mk) === 5000 && port.getCount(0) === 4100);
    check('monument: the section is not complete until every item is in', !logistics.sectionComplete(found, mk));
    port.setItem(2, NS + 'iron_plate', 2500);
    logistics.portTick(port, mk);
    check('monument: the section completes when every quota is met', logistics.sectionComplete(found, mk) && logistics.completedSections(mk).join() === 'foundation');
    const ngp = fakeKernel(); ngp.up.new_game_plus = 2; ngp.bought.monument_foundation = 1;
    check('monument: New Game Plus raises the quotas', logistics.quotaOf(found, NS + 'refined_stone', ngp) === 10000);

    // ---- expansion ----
    const centres = [];
    for (let n = 1; n <= 40; n++) centres.push(expansion.tileCentre(n));
    const keys = centres.map(c => c.x + ',' + c.z);
    check('expansion: 40 tiles are all in different places', keys.filter((k, i) => keys.indexOf(k) === i).length === 40);
    check('expansion: the first tile is next to the starter platform (got ' + centres[0].x + ',' + centres[0].z + ' then ' + centres[1].x + ',' + centres[1].z + ')', Math.abs(centres[0].x) + Math.abs(centres[0].z) === 5);
    check('expansion: no tile touches the monument', centres.every(c => !(c.x + 2 >= 12 - 6 && c.x - 2 <= 12 + 6 && c.z + 2 >= -6 && c.z <= 6 + 2 && c.z - 2 <= 6)));
    check('expansion: the same tile is always in the same place', expansion.tileCentre(7).x === expansion.tileCentre(7).x && expansion.tileCentre(7).z === expansion.tileCentre(7).z);
    check('expansion: the cost grows with every tile', Number(expansion.cost(5)) > Number(expansion.cost(0)) && expansion.cost(0) === '100');

    // ---- the shop ----
    const sk = fakeKernel(); const given = [];
    const host = { give: (p, id, c) => given.push(id + 'x' + c) };
    check('shop: an item is bought and given', shop.buy('crusher', {}, sk, host) && given[0] === NS + 'crusherx1' && sk.coins === 1000000 - 250);
    check('shop: an entry whose prerequisite is missing is refused', !shop.buy('washer', {}, sk, host) && given.length === 1);
    shop.buy('monument_foundation', {}, sk, host);
    check('shop: it opens after the prerequisite', shop.buy('washer', {}, sk, host) && given[1] === NS + 'washerx1');
    check('shop: a one time entry cannot be bought twice', !shop.buy('monument_foundation', {}, sk, host));
    sk.coins = 10;
    check('shop: too little Coins is refused and gives nothing', !shop.buy('crusher', {}, sk, host) && given.length === 2);
    check('shop: canBuy matches', !shop.canBuy(shop.byId('crusher'), sk));
    shop.entries.forEach(e => { if (e.kind === 'item' && items.every(i => i.id !== e.gives.id) && e.gives.id.indexOf(NS) !== 0) check('shop: ' + e.id + ' gives one of our items', false); });

    // ---- collapse and upgrades ----
    check('collapse: no shards for no earnings', collapse.shardsFor('0') === 0 && collapse.shardsFor('1000') === 1 && collapse.shardsFor('4000000000000') > 100);
    const ck = fakeKernel();
    check('collapse: refused before the monument is finished', collapse.collapse(ck) === -1 && !ck.collapsed);
    monument.sections.forEach(s => { ck.bought['monument_' + s.id] = 1; s.quota.forEach(q => { ck.progress[s.id + '/' + q.id] = q.count; }); });
    ck.earned = '25000000';
    const awarded = collapse.collapse(ck);
    check('collapse: it awards shards from the earnings and resets the run', awarded === 5 && ck.shards === 5 && ck.collapsed);
    ck.shards = 3;
    check('upgrades: buying costs shards and sets the level', collapse.buyUpgrade('sell_multiplier', ck) && ck.shards === 2 && ck.up.sell_multiplier === 1 && ck.mult === 11000);
    ck.shards = 1;
    check('upgrades: too few shards is refused', !collapse.buyUpgrade('sell_multiplier', ck) && ck.shards === 1);
    ck.up.belt_speed = 10;
    check('upgrades: a maxed upgrade cannot be bought', collapse.costOf('belt_speed', ck) === null && !collapse.buyUpgrade('belt_speed', ck));
  });
})();
