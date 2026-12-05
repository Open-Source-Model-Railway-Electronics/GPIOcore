// NX editor - core model: directions, tile definitions and layout helpers.
(function () {
  'use strict';
  var NX = window.NX = window.NX || {};

  NX.FILE_VERSION = 1;

  // Direction indices: 0=N 1=NE 2=E 3=SE 4=S 5=SW 6=W 7=NW (screen y grows downward).
  NX.DIR_NAMES = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'];
  NX.DX = [0, 1, 1, 1, 0, -1, -1, -1];
  NX.DY = [-1, -1, 0, 1, 1, 1, 0, -1];
  NX.opp = function (d) { return (d + 4) % 8; };

  // Tile definitions in rotation 0. A path links two edge points (direction indices).
  // "set" holds the switch values a path needs: s1 = addr1, s2 = addr2.
  NX.TILE_TYPES = {
    straight: { label: 'Recht', paths: [{ a: 6, b: 2, set: {} }] },
    curve: { label: 'Grote bocht', paths: [{ a: 6, b: 1, set: {} }] },        // 45 degrees
    curve90: { label: 'Kleine bocht', paths: [{ a: 6, b: 0, set: {} }] },     // 90 degrees, drawn as a straight chord
    end: { label: 'Stootjuk', paths: [], ends: [6] },
    button: { label: 'Knop', button: true, paths: [{ a: 6, b: 2, set: {} }] },
    turnoutL: {
      label: 'Wissel links', addrs: 1,
      paths: [{ a: 6, b: 2, set: { s1: 0 } }, { a: 6, b: 1, set: { s1: 1 } }]
    },
    turnoutR: {
      label: 'Wissel rechts', addrs: 1,
      paths: [{ a: 6, b: 2, set: { s1: 0 } }, { a: 6, b: 3, set: { s1: 1 } }]
    },
    cross45: { label: 'Kruising 45°', paths: [{ a: 6, b: 2, set: {} }, { a: 5, b: 1, set: {} }] },
    cross90: { label: 'Kruising 90°', paths: [{ a: 6, b: 2, set: {} }, { a: 4, b: 0, set: {} }] },
    // Double slip: s1 = left end (W leg 0, SW leg 1), s2 = right end (E leg 0, NE leg 1).
    dslip: {
      label: 'Engelse wissel', addrs: 2,
      paths: [
        { a: 6, b: 2, set: { s1: 0, s2: 0 } },
        { a: 5, b: 1, set: { s1: 1, s2: 1 } },
        { a: 6, b: 1, set: { s1: 0, s2: 1 } },
        { a: 5, b: 2, set: { s1: 1, s2: 0 } }
      ]
    },
    // Signal on a straight piece of track. addr1 = its DCC address; it applies to trains running
    // towards E (rotated with the tile). lamps / colors / aspect: see NX.signalDefaults().
    signal: { label: 'Sein', addrs: 1, signal: true, paths: [{ a: 6, b: 2, set: {} }] },
    // IOcore route button R1-R16: a push button on the panel, not on the track. It holds its own route
    // (entries, taught by clicking turnouts and signals); its number is the IOcore route number.
    routebtn: { label: 'Rijwegknop', routeButton: true, paths: [] }
  };
  NX.TILE_ORDER = ['straight', 'curve', 'curve90', 'end', 'button',
    'turnoutL', 'turnoutR', 'cross45', 'cross90', 'dslip', 'signal', 'routebtn'];
  NX.MAX_ROUTE_BUTTONS = 16;

  NX.isRouteButton = function (tile) { return !!(tile && tile.type === 'routebtn'); };
  NX.routeButtons = function (layout) {
    return NX.allTiles(layout).filter(NX.isRouteButton).sort(function (a, b) { return (a.rnum || 99) - (b.rnum || 99); });
  };
  NX.nextFreeRouteButton = function (layout) {
    var used = {};
    NX.routeButtons(layout).forEach(function (t) { if (t.rnum != null) used[t.rnum] = true; });
    for (var n = 1; n <= NX.MAX_ROUTE_BUTTONS; n++) if (!used[n]) return n;
    return null;
  };
  NX.validRouteButton = function (n) { return Number.isInteger(n) && n >= 1 && n <= NX.MAX_ROUTE_BUTTONS; };

  // -- Signals --------------------------------------------------------------
  // Aspect value (DCC extended, as on IOcore): bit k = lamp k on, bit 4+k = lamp k flashing.
  // Lamps A-D; colors[k] = null: lamp k is not there. Lamp D is always red (stop): on the Block Addon it also
  // switches the relay that cuts the track in front of the signal, so it never flashes.
  NX.LAMP_COLORS = { red: '#ef4444', yellow: '#facc15', green: '#22c55e', white: '#f8fafc', blue: '#1e88e5' };
  NX.LAMP_NAMES = { red: 'rood', yellow: 'geel', green: 'groen', white: 'wit', blue: 'blauw' };
  NX.STOP_ASPECT = 0x08;                                   // lamp D (red) only
  var DEFAULT_COLORS = { 2: ['green', null, null, 'red'], 3: ['green', 'yellow', null, 'red'], 4: ['green', 'yellow', 'white', 'red'] };
  NX.signalDefaults = function (lamps) {
    var colors = DEFAULT_COLORS[lamps] || DEFAULT_COLORS[3];
    return { lamps: lamps in DEFAULT_COLORS ? lamps : 3, colors: colors.slice(), aspect: 0x01 };   // green = lamp A
  };
  NX.lampCount = function (t) { return t.colors.filter(Boolean).length; };
  NX.signalTravelDir = function (t) { return (2 + (t.rot || 0)) % 8; };   // trains running this way see it
  NX.lampState = function (aspect, k) { return (aspect >> (4 + k)) & 1 ? 2 : (aspect >> k) & 1; };  // 0 off, 1 on, 2 flash
  NX.setLampState = function (aspect, k, s) {
    if (k === 3 && s === 2) s = 0;                        // lamp D (red, relay) does not flash
    aspect &= ~((1 << k) | (1 << (4 + k)));
    return aspect | (s === 1 ? 1 << k : 0) | (s === 2 ? 1 << (4 + k) : 0);
  };
  NX.aspectText = function (t, aspect) {
    var parts = [];
    for (var k = 0; k < 4; k++) {
      var s = t.colors[k] ? NX.lampState(aspect, k) : 0;
      if (s) parts.push(NX.LAMP_NAMES[t.colors[k]] + (s === 2 ? ' knipper' : ''));
    }
    return parts.length ? parts.join(' + ') : 'alles uit';
  };
  NX.signalTile = function (layout, addr) {
    var all = NX.allTiles(layout);
    for (var i = 0; i < all.length; i++) if (all[i].type === 'signal' && all[i].addr1 === addr) return all[i];
    return null;
  };

  NX.toInt = function (v) {
    if (v === null || v === undefined || v === '') return NaN;
    var n = Number(v);
    return Number.isInteger(n) ? n : NaN;
  };

  NX.key = function (x, y) { return x + ',' + y; };
  NX.newLayout = function (w, h) { return { w: w, h: h, tiles: {} }; };
  NX.getTile = function (layout, x, y) { return layout.tiles[NX.key(x, y)] || null; };
  NX.removeTile = function (layout, x, y) { delete layout.tiles[NX.key(x, y)]; };
  NX.allTiles = function (layout) {
    return Object.keys(layout.tiles).map(function (k) { return layout.tiles[k]; });
  };
  NX.tileDef = function (tile) { return NX.TILE_TYPES[tile.type]; };
  NX.isSwitch = function (tile) { return !!(tile && NX.TILE_TYPES[tile.type].addrs && !NX.TILE_TYPES[tile.type].signal); };
  NX.isSignal = function (tile) { return !!(tile && tile.type === 'signal'); };
  NX.isButton = function (tile) { return !!(tile && tile.type === 'button'); };

  // Paths of a tile with its rotation applied (new objects on every call).
  NX.tilePaths = function (tile) {
    var r = tile.rot || 0;
    return NX.tileDef(tile).paths.map(function (p) {
      return { a: (p.a + r) % 8, b: (p.b + r) % 8, set: p.set };
    });
  };

  // All edge points where a tile connects to its neighbours.
  NX.tileEnds = function (tile) {
    var def = NX.tileDef(tile), r = tile.rot || 0, ends = [];
    function add(d) { d = (d + r) % 8; if (ends.indexOf(d) < 0) ends.push(d); }
    def.paths.forEach(function (p) { add(p.a); add(p.b); });
    (def.ends || []).forEach(add);
    return ends;
  };

  // True when the switch addresses of the tile are in the position this path needs.
  NX.pathActive = function (tile, path, state) {
    for (var k in path.set) {
      var addr = k === 's1' ? tile.addr1 : tile.addr2;
      if (((state && state[addr]) || 0) !== path.set[k]) return false;
    }
    return true;
  };

  NX.usedAddresses = function (layout) {
    var used = {};
    NX.allTiles(layout).forEach(function (t) {
      if (t.addr1 != null) used[t.addr1] = true;
      if (t.addr2 != null) used[t.addr2] = true;
    });
    return used;
  };

  NX.nextFreeAddress = function (layout, extra) {
    var used = NX.usedAddresses(layout);
    (extra || []).forEach(function (a) { used[a] = true; });
    for (var a = NX.PROTO.MIN_ADDR; a <= NX.PROTO.MAX_ADDR; a++) if (!used[a]) return a;
    return null;
  };

  NX.nextFreeButton = function (layout) {
    var used = {};
    NX.allTiles(layout).forEach(function (t) { if (t.button != null) used[t.button] = true; });
    for (var b = NX.PROTO.MIN_BUTTON; b <= NX.PROTO.MAX_BUTTON; b++) if (!used[b]) return b;
    return null;
  };

  // Places a tile; a replaced switch or button keeps its address or number.
  NX.placeTile = function (layout, x, y, type, rot) {
    var def = NX.TILE_TYPES[type], old = NX.getTile(layout, x, y);
    var t = { x: x, y: y, type: type, rot: ((rot || 0) % 8 + 8) % 8 };
    NX.removeTile(layout, x, y);
    if (def.addrs >= 1) t.addr1 = (old && old.addr1 != null) ? old.addr1 : NX.nextFreeAddress(layout);
    if (def.addrs >= 2) t.addr2 = (old && old.addr2 != null) ? old.addr2 : NX.nextFreeAddress(layout, [t.addr1]);
    if (def.button) t.button = (old && old.button != null) ? old.button : NX.nextFreeButton(layout);
    if (def.signal) {
      var d = old && old.type === 'signal' ? old : NX.signalDefaults(3);
      t.colors = d.colors.slice(); t.aspect = d.aspect;
    }
    if (def.routeButton) {
      t.rnum = old && old.type === 'routebtn' ? old.rnum : NX.nextFreeRouteButton(layout);
      t.entries = old && old.type === 'routebtn' ? old.entries : [];
    }
    layout.tiles[NX.key(x, y)] = t;
    return t;
  };

  NX.copyTile = function (t) { return JSON.parse(JSON.stringify(t)); };

  // -- Block operations (selection, clipboard, fill, line) -------------------
  // Tiles of the cells "keys" (x,y) as a clipboard: positions relative to the top-left one.
  NX.copyTiles = function (layout, keys) {
    var tiles = keys.map(function (k) { return layout.tiles[k]; }).filter(Boolean);
    if (!tiles.length) return null;
    var x0 = Math.min.apply(null, tiles.map(function (t) { return t.x; }));
    var y0 = Math.min.apply(null, tiles.map(function (t) { return t.y; }));
    return tiles.map(function (t) { var c = NX.copyTile(t); c.dx = t.x - x0; c.dy = t.y - y0; delete c.x; delete c.y; return c; });
  };

  // Can a clipboard land with its top-left at (x, y)? Inside the grid and on free cells
  // (cells in "ignore" count as free: the tiles that are being moved).
  NX.canPlace = function (layout, clip, x, y, ignore) {
    return clip.every(function (c) {
      var nx = x + c.dx, ny = y + c.dy;
      if (nx < 0 || ny < 0 || nx >= layout.w || ny >= layout.h) return false;
      var k = NX.key(nx, ny);
      return !layout.tiles[k] || !!(ignore && ignore[k]);
    });
  };

  // Pastes a clipboard with its top-left at (x, y). Switches, signals and buttons get new free numbers
  // (the same old number gets the same new one), so the copy never clashes. Returns the new keys.
  NX.pasteTiles = function (layout, clip, x, y) {
    var addrMap = {}, keys = [], extra = [];
    function newAddr(a) {
      if (a == null) return null;
      if (!(a in addrMap)) { addrMap[a] = NX.nextFreeAddress(layout, extra); extra.push(addrMap[a]); }
      return addrMap[a];
    }
    clip.forEach(function (c) {
      var t = NX.copyTile(c);
      delete t.dx; delete t.dy;
      t.x = x + c.dx; t.y = y + c.dy;
      if ('addr1' in t) t.addr1 = newAddr(c.addr1);
      if ('addr2' in t) t.addr2 = newAddr(c.addr2);
      if (t.type === 'button') t.button = null;
      if (t.type === 'routebtn') t.rnum = null;           // a copy of a route button keeps its route
      layout.tiles[NX.key(t.x, t.y)] = t;
      keys.push(NX.key(t.x, t.y));
    });
    keys.forEach(function (k) {                          // buttons: the next free numbers
      var t = layout.tiles[k];
      if (t.type === 'button') t.button = NX.nextFreeButton(layout);
      if (t.type === 'routebtn') t.rnum = NX.nextFreeRouteButton(layout);
    });
    return keys;
  };

  // Moves tiles (keys) by dx, dy; they keep their numbers. Returns the new keys, or null if a cell is taken.
  NX.moveTiles = function (layout, keys, dx, dy) {
    var ignore = {}; keys.forEach(function (k) { ignore[k] = true; });
    var tiles = keys.map(function (k) { return layout.tiles[k]; }).filter(Boolean);
    var clip = tiles.map(function (t) { return { dx: t.x, dy: t.y }; });
    if (!NX.canPlace(layout, clip, dx, dy, ignore)) return null;
    tiles.forEach(function (t) { delete layout.tiles[NX.key(t.x, t.y)]; });
    tiles.forEach(function (t) { t.x += dx; t.y += dy; layout.tiles[NX.key(t.x, t.y)] = t; });
    return tiles.map(function (t) { return NX.key(t.x, t.y); });
  };

  // Positions [{dx, dy}] turned around (0, 0) by quarter turns: 1 = clockwise, -1 / 3 = anticlockwise
  NX.turnCells = function (cells, turns) {
    var n = ((turns % 4) + 4) % 4;
    return cells.map(function (c) {
      var x = c.dx, y = c.dy;
      for (var i = 0; i < n; i++) { var t = x; x = -y; y = t; }
      return { dx: x, dy: y };
    });
  };

  // Turns the tiles (keys) as one group by quarter turns around the cell (px, py) and puts that cell
  // at (tx, ty). Every tile also turns, so turnouts, signals and track keep fitting together.
  // Returns the new keys, or null when a cell is taken or outside the grid (nothing changed then).
  NX.turnTiles = function (layout, keys, turns, px, py, tx, ty) {
    var tiles = keys.map(function (k) { return layout.tiles[k]; }).filter(Boolean);
    if (!tiles.length) return null;
    var to = NX.turnCells(tiles.map(function (t) { return { dx: t.x - px, dy: t.y - py }; }), turns);
    var ignore = {}; keys.forEach(function (k) { ignore[k] = true; });
    if (!NX.canPlace(layout, to, tx, ty, ignore)) return null;
    tiles.forEach(function (t) { delete layout.tiles[NX.key(t.x, t.y)]; });
    tiles.forEach(function (t, i) {
      t.x = tx + to[i].dx; t.y = ty + to[i].dy; t.rot = (t.rot + 2 * turns + 64) % 8;
      layout.tiles[NX.key(t.x, t.y)] = t;
    });
    return tiles.map(function (t) { return NX.key(t.x, t.y); });
  };

  // A selection turned in place by a quarter (dir 1 / -1): the group keeps its top-left corner.
  NX.rotateTiles = function (layout, keys, dir) {
    var tiles = keys.map(function (k) { return layout.tiles[k]; }).filter(Boolean);
    if (!tiles.length) return null;
    var x0 = Math.min.apply(null, tiles.map(function (t) { return t.x; }));
    var y0 = Math.min.apply(null, tiles.map(function (t) { return t.y; }));
    var to = NX.turnCells(tiles.map(function (t) { return { dx: t.x - x0, dy: t.y - y0 }; }), dir);
    var mx = Math.min.apply(null, to.map(function (c) { return c.dx; }));
    var my = Math.min.apply(null, to.map(function (c) { return c.dy; }));
    return NX.turnTiles(layout, keys, dir, x0, y0, x0 - mx, y0 - my);
  };

  // The clipboard turned: one tile by 45 degrees, a group by 90 degrees.
  NX.rotateClip = function (clip, dir) {
    if (clip.length === 1) {
      var one = NX.copyTile(clip[0]); one.rot = (one.rot + dir + 8) % 8;
      return [one];
    }
    var to = NX.turnCells(clip, dir);
    var mx = Math.min.apply(null, to.map(function (c) { return c.dx; }));
    var my = Math.min.apply(null, to.map(function (c) { return c.dy; }));
    to = to.map(function (c) { return { dx: c.dx - mx, dy: c.dy - my }; });
    return clip.map(function (c, i) {
      var t = NX.copyTile(c); t.dx = to[i].dx; t.dy = to[i].dy; t.rot = (t.rot + 2 * dir + 8) % 8;
      return t;
    });
  };

  // Fills a rectangle {x0,y0,x1,y1} with a tile type: empty cells only, or every cell with "overwrite".
  NX.fillRect = function (layout, r, type, rot, overwrite) {
    var n = 0;
    for (var y = r.y0; y <= r.y1; y++) for (var x = r.x0; x <= r.x1; x++) {
      if (!overwrite && NX.getTile(layout, x, y)) continue;
      NX.placeTile(layout, x, y, type, rot); n++;
    }
    return n;
  };

  // Straight track from cell a (not included) to cell b: horizontal, vertical or at 45 degrees.
  // Returns {cells, rot}, or null when b is not in line with a.
  NX.lineCells = function (a, b) {
    var dx = b.x - a.x, dy = b.y - a.y, n = Math.max(Math.abs(dx), Math.abs(dy)), rot;
    if (!n) return null;
    if (dy === 0) rot = 0;
    else if (dx === 0) rot = 2;
    else if (Math.abs(dx) === Math.abs(dy)) rot = (dx > 0) === (dy > 0) ? 1 : 3;
    else return null;
    var cells = [], sx = Math.sign(dx), sy = Math.sign(dy);
    for (var i = 1; i <= n; i++) cells.push({ x: a.x + sx * i, y: a.y + sy * i });
    return { cells: cells, rot: rot };
  };

  // Track ends that connect to nothing: [{x, y, d}]
  NX.openEnds = function (layout) {
    var out = [];
    NX.allTiles(layout).forEach(function (t) {
      NX.tileEnds(t).forEach(function (d) {
        var n = NX.getTile(layout, t.x + NX.DX[d], t.y + NX.DY[d]);
        if (!n || NX.tileEnds(n).indexOf(NX.opp(d)) < 0) out.push({ x: t.x, y: t.y, d: d });
      });
    });
    return out;
  };

  // Button tiles with a valid number, sorted by number.
  NX.buttonTiles = function (layout) {
    return NX.allTiles(layout)
      .filter(function (t) { return t.type === 'button' && NX.validButton(t.button); })
      .sort(function (a, b) { return a.button - b.button; });
  };

  // Changes the grid size; returns the number of tiles that fell outside.
  NX.resizeLayout = function (layout, w, h) {
    var removed = 0;
    NX.allTiles(layout).forEach(function (t) {
      if (t.x >= w || t.y >= h) { NX.removeTile(layout, t.x, t.y); removed++; }
    });
    layout.w = w; layout.h = h;
    return removed;
  };

  NX.layoutToJSON = function (layout) {
    return {
      grid: { w: layout.w, h: layout.h },
      tiles: NX.allTiles(layout)
        .sort(function (a, b) { return a.y - b.y || a.x - b.x; })
        .map(function (t) {
          var o = { x: t.x, y: t.y, type: t.type, rot: t.rot || 0 };
          if (t.addr1 !== undefined) o.addr1 = t.addr1;
          if (t.addr2 !== undefined) o.addr2 = t.addr2;
          if (t.button !== undefined) o.button = t.button;
          if (t.type === 'signal') { o.colors = t.colors.slice(); o.aspect = t.aspect; }
          if (t.type === 'routebtn') {
            o.rnum = t.rnum;
            o.entries = t.entries.map(function (e) { return { addr: e.addr, value: e.value, signal: !!e.signal }; });
          }
          return o;
        })
    };
  };

  // Builds a layout from a saved plan; unknown or out-of-range tiles are dropped.
  NX.layoutFromJSON = function (obj) {
    if (!obj || typeof obj !== 'object') throw new Error('Geen geldig bestand');
    if (obj.format && obj.format !== 'nx-editor') throw new Error('Onbekend formaat: ' + obj.format);
    if (obj.version > NX.FILE_VERSION) throw new Error('Bestand is van een nieuwere versie (' + obj.version + ')');
    var g = obj.grid || {}, w = NX.toInt(g.w), h = NX.toInt(g.h);
    if (!(w >= 2 && w <= 200 && h >= 2 && h <= 200)) throw new Error('Ongeldige rastergrootte');
    var layout = NX.newLayout(w, h);
    (obj.tiles || []).forEach(function (s) {
      var x = NX.toInt(s.x), y = NX.toInt(s.y), def = NX.TILE_TYPES[s.type];
      if (!def || !(x >= 0 && y >= 0 && x < w && y < h)) return;
      var t = { x: x, y: y, type: s.type, rot: (((NX.toInt(s.rot) || 0) % 8) + 8) % 8 };
      if (def.addrs >= 1) t.addr1 = NX.validAddr(NX.toInt(s.addr1)) ? NX.toInt(s.addr1) : null;
      if (def.addrs >= 2) t.addr2 = NX.validAddr(NX.toInt(s.addr2)) ? NX.toInt(s.addr2) : null;
      if (def.button) t.button = NX.validButton(NX.toInt(s.button)) ? NX.toInt(s.button) : null;
      if (def.signal) {                                   // lamps A-D with D red; older files get the defaults
        var ok = Array.isArray(s.colors) && s.colors.length === 4 && s.colors[3] === 'red' &&
          s.colors.every(function (c) { return c === null || c in NX.LAMP_COLORS; });
        var d = NX.signalDefaults(NX.toInt(s.lamps) || 3), aspect = NX.toInt(s.aspect);
        t.colors = ok ? s.colors.slice() : d.colors;
        t.aspect = ok && aspect >= 0 && aspect <= 255 ? aspect : d.aspect;
      }
      if (def.routeButton) {
        t.rnum = NX.validRouteButton(NX.toInt(s.rnum)) ? NX.toInt(s.rnum) : null;
        t.entries = (Array.isArray(s.entries) ? s.entries : []).map(function (e) {
          return { addr: NX.toInt(e.addr), value: NX.toInt(e.value), signal: !!e.signal };
        }).filter(function (e) { return NX.validAddr(e.addr) && e.value >= 0 && e.value <= 255; });
      }
      layout.tiles[NX.key(x, y)] = t;
    });
    return layout;
  };
})();
