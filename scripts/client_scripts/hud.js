// The HUD: Coins with the income per second, Astral Shards, and the progress of the monument section being built. The server sends the
// numbers once a second on the channel voidfactoryidle:state (amounts are text, because they can be bigger than JavaScript numbers hold).
(function () {
  const state = { coins: '0', shards: '0', rate: '0', sections: 0, sectionTotal: 4, section: '', sectionPct: 0, mult: 10000, rp: '0', skills: [], mastery: [], owned: '', locked: '', tile: '' };

  NetworkEvents.dataReceived('voidfactoryidle:state', event => {
    const d = event.data;
    Object.keys(state).forEach(k => { if (d[k] !== undefined && d[k] !== null) state[k] = d[k]; });
    // the screens (Java) draw owned, locked and unaffordable states from the same numbers
    VoidFactoryClient.setState(String(state.coins), String(state.shards), String(state.rp), String(state.owned), String(state.locked), String(state.tile));
  });

  // 1,234,567 -> 1.23M; amounts stay exact on the server, this is only for reading
  const UNITS = ['', 'K', 'M', 'B', 'T', 'Q'];
  function short(text) {
    const s = String(text);
    if (s.length <= 6) return s.replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    const group = Math.floor((s.length - 1) / 3);
    const head = s.slice(0, s.length - group * 3);
    const frac = s.slice(head.length, head.length + 2);
    return head + '.' + frac + (UNITS[group] || 'e' + (group * 3));
  }

  const GLASS = 0xCC181426;
  const EDGE = 0xFF2F2B45;
  const AMBER = 0xFFF2A03D;
  const VIOLET = 0xFF8A5CFF;
  const TEAL = 0xFF35B6C4;
  const TEXT = 0xFFE8ECF2;
  const MUTED = 0xFF8798A8;

  function pill(event, right, y, accent, main, sub) {
    const w = Math.max(70, 28 + main.length * 7 + (sub ? sub.length * 6 + 8 : 0));
    const x = right - w;
    event.fill(x - 1, y - 1, w + 2, 22, EDGE);
    event.fill(x, y, w, 20, GLASS);
    event.fill(x + 5, y + 5, 10, 10, accent);
    event.text(main, x + 22, y + 6, TEXT);
    if (sub) event.text(sub, x + 22 + main.length * 7 + 6, y + 6, MUTED);
  }

  // the four skills: name, level and a thin bar to the next level, under the monument box
  function skillList(event) {
    const x = 8, top = 48;
    (state.skills || []).forEach((sk, i) => {
      const y = top + i * 14;
      event.fill(x - 1, y - 1, 118, 13, EDGE);
      event.fill(x, y, 116, 11, GLASS);
      event.text(sk.name + ' ' + sk.level, x + 3, y + 1, TEXT);
      event.fill(x + 82, y + 4, 30, 3, 0xFF2A2640);
      event.fill(x + 82, y + 4, Math.floor(30 * sk.pct / 100), 3, AMBER);
    });
    // the items sold most, with their Mastery level
    (state.mastery || []).forEach((m, i) => {
      const y = top + 4 * 14 + 4 + i * 12;
      event.fill(x - 1, y - 1, 118, 12, EDGE);
      event.fill(x, y, 116, 10, GLASS);
      event.text(m.name.slice(0, 15), x + 3, y + 1, MUTED);
      event.text('M' + m.level, x + 98, y + 1, TEAL);
    });
  }

  ClientEvents.hud(event => {
    const right = event.width - 8;
    pill(event, right, 8, AMBER, short(state.coins), '+' + short(state.rate) + '/s');
    pill(event, right, 32, VIOLET, short(state.shards), '');
    if (state.rp !== '0') pill(event, right, 56, TEAL, short(state.rp), 'RP');
    skillList(event);
    // the monument section being built
    if (state.section) {
      event.fill(7, 7, 150, 34, EDGE);
      event.fill(8, 8, 148, 32, GLASS);
      event.text(state.section, 14, 13, TEXT);
      event.text(state.sectionPct + '%', 134, 13, MUTED);
      event.fill(14, 28, 136, 5, 0xFF2A2640);
      event.fill(14, 28, Math.floor(136 * state.sectionPct / 100), 5, TEAL);
    }
  });
})();
