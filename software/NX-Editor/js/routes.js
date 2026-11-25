// NX editor - route search between NX buttons and route helpers.
(function () {
  'use strict';
  var NX = window.NX, P = NX.PROTO;

  // True when an earlier step on this path used the same tile with other switch values.
  function conflicts(node, x, y, set) {
    for (var n = node; n; n = n.prev) {
      if (n.x !== x || n.y !== y) continue;
      for (var k in set) if (k in n.set && n.set[k] !== set[k]) return true;
    }
    return false;
  }

  function toList(node) {
    var out = [];
    for (var n = node; n; n = n.prev) out.unshift({ x: n.x, y: n.y, entry: n.entry, exit: n.exit, set: n.set });
    return out;
  }

  // Breadth-first search from a button tile to the button with number "target".
  // Other buttons stop the search, so a route never passes a button.
  // Returns the shortest path as a list of steps, or null.
  NX.findPath = function (layout, start, target) {
    var queue = [], head = 0, seen = {};
    NX.tileEnds(start).forEach(function (e) {
      queue.push({ x: start.x, y: start.y, entry: -1, exit: e, set: {}, prev: null });
    });
    while (head < queue.length) {
      var node = queue[head++];
      var x = node.x + NX.DX[node.exit], y = node.y + NX.DY[node.exit];
      if (x < 0 || y < 0 || x >= layout.w || y >= layout.h) continue;
      var tile = NX.getTile(layout, x, y), entry = NX.opp(node.exit);
      if (!tile || NX.tileEnds(tile).indexOf(entry) < 0) continue;
      if (tile.type === 'button') {
        if (tile.button === target) return toList({ x: x, y: y, entry: entry, exit: -1, set: {}, prev: node });
        continue;
      }
      var paths = NX.tilePaths(tile);
      for (var i = 0; i < paths.length; i++) {
        var p = paths[i];
        var exit = p.a === entry ? p.b : (p.b === entry ? p.a : -1);
        if (exit < 0) continue;
        var k = x + ',' + y + ',' + entry + ',' + exit;
        if (seen[k] || conflicts(node, x, y, p.set)) continue;
        seen[k] = true;
        queue.push({ x: x, y: y, entry: entry, exit: exit, set: p.set, prev: node });
      }
    }
    return null;
  };

  // Turns a found path into a route: one entry per switch address, and the signals on the way:
  // a signal in the direction of the route shows its aspect (sent last, when the turnouts are set),
  // a signal facing the other way goes to stop (sent first). Flank signals are added by generateRoutes().
  NX.routeFromPath = function (layout, k1, k2, steps) {
    var entries = [], signals = [], stops = [], byAddr = {}, warnings = [];
    steps.forEach(function (s) {
      var tile = NX.getTile(layout, s.x, s.y);
      if (NX.isSignal(tile)) {
        if (!NX.validAddr(tile.addr1)) { warnings.push('Sein op vak ' + s.x + ',' + s.y + ' heeft geen geldig adres'); return; }
        if (s.exit === NX.signalTravelDir(tile)) signals.push({ addr: tile.addr1, value: tile.aspect, signal: true });
        else stops.push({ addr: tile.addr1, value: NX.STOP_ASPECT, signal: true, stop: 'tegen' });
        return;
      }
      ['s1', 's2'].forEach(function (key) {
        if (!(key in s.set)) return;
        var addr = key === 's1' ? tile.addr1 : tile.addr2;
        if (!NX.validAddr(addr)) {
          warnings.push('Wissel op vak ' + s.x + ',' + s.y + ' heeft geen geldig adres');
          return;
        }
        if (addr in byAddr) {
          if (byAddr[addr] !== s.set[key]) warnings.push('Adres ' + addr + ' is in deze route in twee standen nodig');
          return;
        }
        byAddr[addr] = s.set[key];
        entries.push({ addr: addr, value: s.set[key], signal: false });
      });
    });
    entries = stops.concat(entries, signals);
    return {
      k1: k1, k2: k2, auto: true, entries: entries, warnings: warnings,
      path: steps.map(function (s) { return { x: s.x, y: s.y, entry: s.entry, exit: s.exit }; })
    };
  };

  NX.routeKey = function (k1, k2) { return k1 + '>' + k2; };

  // A click on a tile while making a route by hand: a switch goes not in route -> 0 -> 1 -> out
  // (a double slip through its four positions), a signal in (with its aspect) / out.
  // Returns the new list, or an error text when the tile has no valid address.
  NX.toggleEntry = function (entries, t) {
    function find(a, sig) {
      for (var i = 0; i < entries.length; i++) if (!!entries[i].signal === sig && entries[i].addr === a) return entries[i];
      return null;
    }
    if (NX.isSignal(t)) {
      if (!NX.validAddr(t.addr1)) return 'Dit sein heeft nog geen geldig adres';
      var s = find(t.addr1, true);
      return s ? entries.filter(function (e) { return e !== s; }) : entries.concat([{ addr: t.addr1, value: t.aspect, signal: true }]);
    }
    if (!NX.isSwitch(t)) return entries;
    if (!NX.validAddr(t.addr1) || (t.type === 'dslip' && !NX.validAddr(t.addr2))) return 'Deze wissel heeft nog geen geldig adres';
    if (t.type === 'dslip') {
      var seq = [null, [0, 0], [0, 1], [1, 0], [1, 1]], e1 = find(t.addr1, false), e2 = find(t.addr2, false), idx = 0;
      if (e1 && e2) for (var k = 1; k < seq.length; k++) if (seq[k][0] === e1.value && seq[k][1] === e2.value) idx = k;
      var next = seq[(idx + 1) % seq.length];
      var out = entries.filter(function (e) { return e !== e1 && e !== e2; });
      if (next) out = out.concat([{ addr: t.addr1, value: next[0], signal: false }, { addr: t.addr2, value: next[1], signal: false }]);
      return out;
    }
    var e = find(t.addr1, false);
    if (!e) return entries.concat([{ addr: t.addr1, value: 0, signal: false }]);
    if (e.value === 0) return entries.map(function (x) { return x === e ? { addr: x.addr, value: 1, signal: false } : x; });
    return entries.filter(function (x) { return x !== e; });
  };

  // Turnouts first, then signals (as in the computed routes)
  NX.orderEntries = function (entries) {
    return entries.filter(function (e) { return !e.signal; }).concat(entries.filter(function (e) { return e.signal; }));
  };

  NX.sortRoutes = function (list) {
    return list.sort(function (a, b) { return a.k1 - b.k1 || a.k2 - b.k2; });
  };

  // Recomputes all automatic routes. Manual routes are kept and win over automatic
  // ones with the same buttons; "suppressed" holds keys of hidden automatic routes.
  // "aspects" holds the signal aspects edited in automatic routes: {"k1>k2": {addr: aspect}}.
  // They are put back after every recomputation, so changing the plan never loses them.
  NX.generateRoutes = function (layout, oldRoutes, suppressed, aspects) {
    var manual = (oldRoutes || []).filter(function (r) { return !r.auto; });
    var skip = {}, out = manual.slice(), notes = [], count = {};
    manual.forEach(function (r) { skip[NX.routeKey(r.k1, r.k2)] = true; });
    (suppressed || []).forEach(function (k) { skip[k] = true; });

    var buttons = NX.buttonTiles(layout);
    buttons.forEach(function (t) { count[t.button] = (count[t.button] || 0) + 1; });
    Object.keys(count).forEach(function (n) {
      if (count[n] > 1) notes.push('Knopnummer ' + n + ' komt ' + count[n] + 'x voor in het plan');
    });

    buttons.forEach(function (a) {
      buttons.forEach(function (b) {
        if (a.button === b.button) return;
        var key = NX.routeKey(a.button, b.button);
        if (skip[key]) return;
        var steps = NX.findPath(layout, a, b.button);
        if (!steps) return;
        skip[key] = true;
        out.push(NX.routeFromPath(layout, a.button, b.button, steps));
      });
    });

    // Flank signals: a signal that is not on this route, but whose own routes need one of this route's
    // turnouts the other way, goes to stop. (Its routes: the routes in which it shows a proceed aspect.)
    var proceed = {};                                     // signal address -> routes in which it clears
    out.forEach(function (r) {
      r.entries.forEach(function (e) {
        if (e.signal && !e.stop) (proceed[e.addr] = proceed[e.addr] || []).push(r);
      });
    });
    out.forEach(function (r) {
      if (!r.auto) return;
      var turn = {}, has = {};
      r.entries.forEach(function (e) { if (e.signal) has[e.addr] = true; else turn[e.addr] = e.value; });
      var flank = [];
      Object.keys(proceed).forEach(function (s) {
        if (has[s]) return;
        var clash = proceed[s].some(function (q) {
          return q.entries.some(function (e) { return !e.signal && e.addr in turn && turn[e.addr] !== e.value; });
        });
        if (clash) flank.push({ addr: +s, value: NX.STOP_ASPECT, signal: true, stop: 'flank' });
      });
      var n = r.entries.filter(function (e) { return e.stop; }).length;
      r.entries = r.entries.slice(0, n).concat(flank, r.entries.slice(n));
    });

    // The user's own aspects (and removed signals) of automatic routes come back after every recomputation
    out.forEach(function (r) {
      if (!r.auto) return;
      var own = aspects && aspects[NX.routeKey(r.k1, r.k2)];
      r.removed = [];
      if (!own) return;
      r.entries = r.entries.filter(function (e) {
        if (!e.signal || own[e.addr] == null) return true;
        if (own[e.addr] < 0) { r.removed.push(e); return false; }
        e.value = own[e.addr]; e.edited = true;
        return true;
      });
    });

    out.forEach(function (r) {
      if (!r.auto) r.warnings = [];
      if (r.entries.length > P.MAX_ENTRIES) r.warnings.push('Meer dan ' + P.MAX_ENTRIES + ' wissels en seinen; plaats een tussenknop');
    });
    if (out.length > P.MAX_ROUTES) notes.push('Meer dan ' + P.MAX_ROUTES + ' routes; de EEPROM is te klein');
    return { routes: NX.sortRoutes(out), notes: notes };
  };

  NX.findRoute = function (routes, k1, k2) {
    for (var i = 0; i < routes.length; i++) {
      if (routes[i].k1 === k1 && routes[i].k2 === k2) return routes[i];
    }
    return null;
  };

  NX.sameEntries = function (a, b) {
    function sig(r) {
      return r.entries.map(function (e) { return (e.signal ? 's' : 'w') + e.addr + '=' + e.value; }).sort().join(',');
    }
    return sig(a) === sig(b);
  };

  // Manual route from a saved plan.
  NX.routeFromJSON = function (r) {
    var k1 = NX.toInt(r.k1), k2 = r.k2 == null ? P.NA : NX.toInt(r.k2);
    if (!NX.validButton(k1) || !(k2 === P.NA || NX.validButton(k2))) throw new Error('Ongeldige route in bestand');
    var entries = (r.entries || []).map(function (e) {
      return { addr: NX.toInt(e.addr), value: NX.toInt(e.value), signal: !!e.signal };
    }).filter(function (e) {
      return NX.validAddr(e.addr) && e.value >= 0 && e.value <= 255;
    });
    return { k1: k1, k2: k2, auto: false, entries: entries, path: null, warnings: [] };
  };

  NX.routeToJSON = function (r) {
    return {
      k1: r.k1, k2: r.k2, auto: !!r.auto,
      entries: r.entries.map(function (e) { return { addr: e.addr, value: e.value, signal: !!e.signal }; })
    };
  };
})();
