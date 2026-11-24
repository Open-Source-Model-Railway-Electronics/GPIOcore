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
    curve: { label: 'Bocht 45°', paths: [{ a: 6, b: 1, set: {} }] },
    curve90: { label: 'Bocht 90°', paths: [{ a: 6, b: 0, set: {} }] },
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
    }
  };
  NX.TILE_ORDER = ['straight', 'curve', 'curve90', 'end', 'button',
    'turnoutL', 'turnoutR', 'cross45', 'cross90', 'dslip'];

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
  NX.isSwitch = function (tile) { return !!(tile && NX.TILE_TYPES[tile.type].addrs); };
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
    layout.tiles[NX.key(x, y)] = t;
    return t;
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
      layout.tiles[NX.key(x, y)] = t;
    });
    return layout;
  };
})();
