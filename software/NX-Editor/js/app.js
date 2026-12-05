// NX editor - user interface: drawing, simulation, route editing, files and board link.
//
// Drawing works without "loaded tools": drag a part from the list onto the grid (or click it to carry it),
// click a part to select it, drag it to move it, drag over empty grid to select a block.
// Every change can be undone (Ctrl+Z).
(function () {
  'use strict';
  var NX = window.NX, P = NX.PROTO, C = NX.COLORS;
  var STORE_KEY = 'nx-editor-autosave-v1';
  var UNDO_MAX = 100, DRAG_PX = 4;

  var st = {
    layout: NX.newLayout(24, 14),
    routes: [], notes: [], suppressed: [],
    aspects: {},             // signal aspects edited in automatic routes: {"k1>k2": {addr: aspect}}
    target: 'nx',            // 'nx' = NX-Controller, 'iocore' = export for an IOcore board
    iocore: { routes: [], start: 201, name: 'NX routes', boardType: 'iocore-basic' },
    mode: 'edit',            // 'edit' = drawing, 'sim' = simulation
    ioMessages: [],          // what the last IOcore export had to say
    sel: {},                 // selected tiles: {"x,y": true}
    selRect: null,           // the selected rectangle {x0,y0,x1,y1} (for filling)
    anchor: null,            // start of a Shift+click line: the last placed or clicked cell
    drag: null,              // what the mouse is doing (see the pointer handlers)
    clip: null,              // clipboard: tiles relative to their top-left
    undo: [], redo: [],
    hover: null, cs: 36,
    addrState: {},           // simulated switch positions and signal aspects by address
    held: null,              // button number held in the simulation
    flash: null,             // {path, until} route shown after it was set
    preview: null,           // path shown while hovering a route in the list
    edit: null,              // route being edited: {orig, k1, k2, entries}
    teach: null,             // route button being taught: {key, entries}
    litRoute: null,          // simulation: the route button that was pressed last
    link: null, client: null, mock: null, busy: false
  };
  var canvas;

  function $(id) { return document.getElementById(id); }
  function key(c) { return NX.key(c.x, c.y); }
  function cellOf(k) { var p = k.split(','); return { x: +p[0], y: +p[1] }; }
  function selKeys() { return Object.keys(st.sel).filter(function (k) { return st.layout.tiles[k]; }); }

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function button(label, fn, cls, title) {
    var b = el('button', cls, label);
    if (title) b.title = title;
    b.addEventListener('click', fn);
    return b;
  }

  // No log panel: messages go to the browser console (F12), errors also to the status bar.
  function log(msg, cls) {
    if (cls === 'raw') { console.debug(msg); return; }
    console.log(msg);
    if (cls === 'err') status(msg, 'err');
  }

  function status(msg, cls) {
    var s = $('status');
    s.textContent = msg || '';
    s.className = cls || '';
  }

  function routeName(r) { return r.k2 === P.NA ? r.k1 + ' (alleen)' : r.k1 + ' → ' + r.k2; }
  function entriesText(r) {
    var w = r.entries.filter(function (e) { return !e.signal; });
    if (!w.length) return '(geen wissels)';
    return w.map(function (e) { return 'W' + e.addr + '=' + e.value; }).join('  ');
  }

  // ---------- undo / redo ----------

  function snapshot() { return JSON.stringify(serializePlan()); }
  function pushUndo() {
    st.undo.push(snapshot());
    if (st.undo.length > UNDO_MAX) st.undo.shift();
    st.redo = [];
  }
  function restore(json) {
    applyPlan(JSON.parse(json));
    st.sel = {}; st.selRect = null; st.drag = null; st.teach = null;
    layoutChanged(true);
  }
  function undo() {
    if (st.teach) st.teach = null;
    if (!st.undo.length) { status('Niets om ongedaan te maken'); return; }
    st.redo.push(snapshot());
    restore(st.undo.pop());
    status('Ongedaan gemaakt (Ctrl+Y = opnieuw)');
  }
  function redo() {
    if (!st.redo.length) { status('Niets om opnieuw te doen'); return; }
    st.undo.push(snapshot());
    restore(st.redo.pop());
    status('Opnieuw gedaan');
  }
  // A change of the plan: remembered for undo, then routes recomputed and everything redrawn.
  function change(fn) {
    pushUndo();
    var ok = fn();
    if (ok === false) { st.undo.pop(); return false; }
    layoutChanged();
    return true;
  }

  // ---------- drawing ----------

  function ghostTiles() {
    var d = st.drag, h = st.hover;
    if (!d || !h) return null;
    if (d.kind === 'new') {
      var g = { x: h.x, y: h.y, type: d.type, rot: d.rot, button: null };
      if (d.type === 'signal') { var s = NX.signalDefaults(3); g.colors = s.colors; g.aspect = s.aspect; }
      return { tiles: [g], ok: true };
    }
    if (d.kind === 'move') {                            // turned around the grabbed cell by d.turns quarters
      var ignore = {}, src = d.keys.map(function (k) { return st.layout.tiles[k]; });
      d.keys.forEach(function (k) { ignore[k] = true; });
      var rel = NX.turnCells(src.map(function (t) { return { dx: t.x - d.startCell.x, dy: t.y - d.startCell.y }; }), d.turns || 0);
      var tiles = src.map(function (s, i) {
        var t = NX.copyTile(s); t.x = h.x + rel[i].dx; t.y = h.y + rel[i].dy; t.rot = (t.rot + 2 * (d.turns || 0) + 64) % 8; return t;
      });
      return { tiles: tiles, ok: NX.canPlace(st.layout, rel, h.x, h.y, ignore) };
    }
    if (d.kind === 'paste') {
      return {
        tiles: d.clip.map(function (c) { var t = NX.copyTile(c); t.x = h.x + c.dx; t.y = h.y + c.dy; return t; }),
        ok: NX.canPlace(st.layout, d.clip, h.x, h.y)
      };
    }
    return null;
  }

  function rubberRect() {
    var d = st.drag;
    if (!d || d.kind !== 'rubber' || !d.moved) return null;
    var h = st.hover || d.startCell;
    return { x0: Math.min(d.startCell.x, h.x), y0: Math.min(d.startCell.y, h.y),
             x1: Math.max(d.startCell.x, h.x), y1: Math.max(d.startCell.y, h.y) };
  }

  function render() {
    var addrState = st.addrState, record = null, recording = st.edit || (st.teach && teachTile());
    if (recording) {
      addrState = {}; record = {};
      recording.entries.forEach(function (e) { addrState[e.addr] = e.value; record[e.addr] = true; });
    }
    var drawing = st.mode === 'edit' && !recording;
    var highlight = null;
    if (st.preview) highlight = { path: st.preview, color: C.preview };
    else if (st.flash && st.flash.until > Date.now()) highlight = { path: st.flash.path, color: C.route };
    var sel = [];
    if (drawing) selKeys().forEach(function (k) { sel.push(cellOf(k)); });
    if (drawing && st.selRect && !sel.length) {
      var r = st.selRect;
      for (var y = r.y0; y <= r.y1; y++) for (var x = r.x0; x <= r.x1; x++) sel.push({ x: x, y: y });
    }
    NX.render(canvas, {
      layout: st.layout, cs: st.cs, mode: st.mode, addrState: addrState, recordAddrs: record,
      held: st.held, highlight: highlight,
      selection: sel, rubber: drawing ? rubberRect() : null,
      hover: drawing || st.mode === 'sim' ? st.hover : null,
      ghosts: drawing ? ghostTiles() : null,
      openEnds: drawing ? NX.openEnds(st.layout) : null,
      teach: st.teach ? cellOf(st.teach.key) : null,
      litRoute: st.mode === 'sim' ? st.litRoute : null
    });
    updateHint();
  }

  function updateHint() {
    var h = '', d = st.drag;
    if (st.mode === 'sim') h = 'Simulatie: klik een knop en daarna een tweede knop. Dezelfde knop twee keer = enkele-knop-route. Klik een wissel om hem om te zetten. Esc laat los.';
    else if (st.teach) h = 'Inleren ' + teachName() + ': klik wissels (1× recht, 2× afbuigend, 3× eruit) en seinen (erin / eruit), meteen bewaard  ·  Enter of een lege plek = klaar  ·  Esc = terugzetten  ·  een andere rijwegknop = verder met die';
    else if (st.edit) h = 'Route bewerken: klik op wissels (0 → 1 → weg) en seinen (erin / eruit). Enter = opslaan, Esc = annuleren.';
    else if (d && d.kind === 'new') h = (d.sticky ? 'Klik = neerzetten, Shift+klik = nog een' : 'Loslaten = neerzetten') +
      '  ·  ← → of R draait (of het muiswiel)  ·  Esc annuleert';
    else if (d && d.kind === 'move') h = 'Loslaten = verplaatsen  ·  groen = vrij, rood = bezet';
    else if (d && d.kind === 'paste') h = 'Klik = plakken (wissels, seinen en knoppen krijgen nieuwe nummers)  ·  Esc annuleert';
    else if (d && d.kind === 'rubber') h = 'Slepen = blok selecteren';
    else if (st.selRect && !selKeys().length) h = 'Klik links een onderdeel om de lege vakken van de selectie te vullen (Shift+klik: alles overschrijven)  ·  Esc = selectie weg';
    else if (selKeys().length) h = 'Slepen = verplaatsen  ·  pijltjes = 1 vak  ·  R draait  ·  Delete  ·  Ctrl+C / X / V  ·  klik links een onderdeel = selectie vullen';
    else h = 'Sleep een onderdeel van links naar het raster (of klik het om het mee te nemen)  ·  klik = selecteren  ·  sleep over leeg raster = blok  ·  Shift+klik = recht spoor trekken  ·  rood stipje = los spooreinde';
    $('hint').textContent = h;
  }

  // Call after every change of the plan: recomputes routes, saves and redraws.
  function layoutChanged(fromUndo) {
    var res = NX.generateRoutes(st.layout, st.routes, st.suppressed, st.aspects);
    st.routes = res.routes; st.notes = res.notes;
    Object.keys(st.sel).forEach(function (k) { if (!st.layout.tiles[k]) delete st.sel[k]; });
    autosave();
    renderProps(); renderRoutes(); renderIocore(); render();
    $('btnUndo').disabled = !st.undo.length; $('btnRedo').disabled = !st.redo.length;
    void fromUndo;
  }

  // ---------- palette ----------

  function renderPalette() {
    var box = $('palette');
    box.innerHTML = '';
    NX.TILE_ORDER.forEach(function (type) {
      if (type === 'routebtn' && st.target !== 'iocore') return;   // route buttons are for IOcore
      var b = el('button', 'tool', null);
      b.title = NX.TILE_TYPES[type].label + ': slepen naar het raster, of klikken (met een selectie: vullen)';
      var c = document.createElement('canvas'); NX.drawIcon(c, type, 0); b.appendChild(c);
      b.appendChild(el('span', null, NX.TILE_TYPES[type].label));
      b.addEventListener('pointerdown', function (ev) { if (ev.button === 0) startNewDrag(type, ev); });
      box.appendChild(b);
    });
  }

  // Turns what the mouse carries: a new part (45 degrees) or the clipboard (a group 90 degrees)
  function rotateTool(step) {
    var d = st.drag;
    if (d && d.kind === 'new') d.rot = (d.rot + step + 8) % 8;
    else if (d && d.kind === 'paste') d.clip = NX.rotateClip(d.clip, step > 0 ? 1 : -1);
    render();
  }

  // A click in the grid or the list takes the keyboard away from a field or menu, so R and the
  // arrows work again (they did nothing while e.g. the "IOcore (export)" menu still had the focus)
  function releaseFocus() {
    var a = document.activeElement;
    if (a && a !== document.body && a.blur) a.blur();
  }

  function startNewDrag(type, ev) {
    if (st.mode !== 'edit') setMode('edit');
    if (st.edit) return;
    ev.preventDefault();
    releaseFocus();
    st.drag = { kind: 'new', type: type, rot: 0, sticky: false, startX: ev.clientX, startY: ev.clientY,
                moved: false, fromPalette: true };
    render();
  }

  // ---------- modes ----------

  function setMode(m) {
    st.mode = m; st.held = null; st.drag = null; st.teach = null; st.litRoute = null;
    document.body.classList.toggle('sim', m === 'sim');
    $('modeEdit').classList.toggle('on', m === 'edit');
    $('modeSim').classList.toggle('on', m === 'sim');
    renderProps(); render();
  }

  function setTarget(t) {
    st.target = t === 'iocore' ? 'iocore' : 'nx';
    document.body.classList.toggle('iocore', st.target === 'iocore');
    $('target').value = st.target;
    autosave(); renderPalette(); renderRoutes(); renderIocore();
  }

  // ---------- canvas input ----------

  function cellAt(clientX, clientY) {
    var r = canvas.getBoundingClientRect();
    var x = Math.floor((clientX - r.left) / st.cs), y = Math.floor((clientY - r.top) / st.cs);
    if (x < 0 || y < 0 || x >= st.layout.w || y >= st.layout.h) return null;
    return { x: x, y: y };
  }

  function onCanvasDown(ev) {
    var c = cellAt(ev.clientX, ev.clientY);
    if (!c) return;
    releaseFocus();
    if (st.teach) { if (ev.button === 0) teachClick(c); ev.preventDefault(); return; }
    if (st.edit) { if (ev.button === 0) recordClick(c); return; }
    if (st.mode === 'sim') { if (ev.button === 0) simClick(c); return; }
    ev.preventDefault();
    if (ev.button === 2) {                              // right button: rotate
      if (st.drag && (st.drag.kind === 'new' || st.drag.kind === 'paste')) { rotateTool(1); return; }
      var t = NX.getTile(st.layout, c.x, c.y);
      if (!t) return;
      if (!st.sel[key(c)]) { st.sel = {}; st.sel[key(c)] = true; st.selRect = null; }
      rotateSelection(1);                                // one part 45 degrees, a selection 90 degrees
      return;
    }
    if (ev.button !== 0) return;
    if (st.drag && st.drag.sticky) { dropCarried(c, ev.shiftKey); return; }
    if (ev.shiftKey && st.anchor) { drawLine(c); return; }

    var tile = NX.getTile(st.layout, c.x, c.y), k = key(c);
    if (tile) {
      if (ev.ctrlKey || ev.metaKey) {                   // Ctrl+click: add to / remove from the selection
        if (st.sel[k]) delete st.sel[k]; else st.sel[k] = true;
        st.selRect = null; renderProps(); render();
        return;
      }
      if (!st.sel[k]) { st.sel = {}; st.sel[k] = true; }
      st.selRect = null; st.anchor = c;
      st.drag = { kind: 'press', startCell: c, startX: ev.clientX, startY: ev.clientY, keys: selKeys() };
    } else {
      if (!(ev.ctrlKey || ev.metaKey)) { st.sel = {}; st.selRect = null; }
      st.drag = { kind: 'rubber', startCell: c, startX: ev.clientX, startY: ev.clientY, moved: false, add: ev.ctrlKey || ev.metaKey };
    }
    renderProps(); render();
  }

  function onPointerMove(ev) {
    var c = cellAt(ev.clientX, ev.clientY);
    var changed = !(c && st.hover && c.x === st.hover.x && c.y === st.hover.y) && !(c === null && st.hover === null);
    st.hover = c;
    var d = st.drag;
    if (d && !d.moved && Math.abs(ev.clientX - d.startX) + Math.abs(ev.clientY - d.startY) > DRAG_PX) {
      d.moved = true;
      if (d.kind === 'press') d.kind = 'move';
    }
    if (changed || (d && d.moved)) render();
  }

  function onPointerUp(ev) {
    var d = st.drag, c = cellAt(ev.clientX, ev.clientY);    // where the button is released, not the last hover
    if (!d) return;
    st.hover = c;
    if (d.kind === 'new' && !d.sticky) {
      if (c) { dropCarried(c, false); return; }
      if (!d.moved) {                                   // a click on the list: fill the selection, or carry it
        if (st.selRect && !selKeys().length) { fillSelection(d.type, d.rot, ev.shiftKey); st.drag = null; render(); return; }
        if (selKeys().length > 1) { fillSelection(d.type, d.rot, ev.shiftKey); st.drag = null; render(); return; }
        d.sticky = true; render();
        return;
      }
      st.drag = null; render();                         // dropped outside the grid
      return;
    }
    if (d.kind === 'move') {
      st.drag = null;
      if (c) {
        var dx = c.x - d.startCell.x, dy = c.y - d.startCell.y, moved = null, turns = d.turns || 0;
        if (dx || dy || turns) {
          change(function () { moved = NX.turnTiles(st.layout, d.keys, turns, d.startCell.x, d.startCell.y, c.x, c.y); return !!moved; });
          if (moved) { st.sel = {}; moved.forEach(function (k) { st.sel[k] = true; }); st.anchor = c; }
          else status('Daar is geen plaats: een vak is bezet of valt buiten het raster', 'err');
        }
      }
      renderProps(); render();
      return;
    }
    if (d.kind === 'press') {
      st.drag = null;
      var pressed = NX.getTile(st.layout, d.startCell.x, d.startCell.y);
      if (NX.isRouteButton(pressed) && selKeys().length === 1 && !ev.ctrlKey) { startTeach(pressed); return; }
      renderProps(); render();
      return;
    }
    if (d.kind === 'rubber') {
      st.drag = null;
      if (!d.moved) { render(); return; }
      var h = c || d.startCell;
      var r = { x0: Math.min(d.startCell.x, h.x), y0: Math.min(d.startCell.y, h.y),
                x1: Math.max(d.startCell.x, h.x), y1: Math.max(d.startCell.y, h.y) };
      for (var y = r.y0; y <= r.y1; y++) for (var x = r.x0; x <= r.x1; x++) {
        if (NX.getTile(st.layout, x, y)) st.sel[NX.key(x, y)] = true;
      }
      st.selRect = r;
      renderProps(); render();
    }
  }

  // Puts down what the mouse carries: a new part (keep = Shift: carry on) or the clipboard.
  function dropCarried(c, keep) {
    var d = st.drag;
    if (d.kind === 'new') {
      change(function () { NX.placeTile(st.layout, c.x, c.y, d.type, d.rot); });
      st.sel = {}; st.sel[key(c)] = true; st.selRect = null; st.anchor = c;
      if (!(keep && d.sticky)) st.drag = null;
      renderProps(); render();
      return;
    }
    if (d.kind === 'paste') {
      if (!NX.canPlace(st.layout, d.clip, c.x, c.y)) { status('Daar is geen plaats om te plakken', 'err'); return; }
      var keys = null;
      change(function () { keys = NX.pasteTiles(st.layout, d.clip, c.x, c.y); });
      st.sel = {}; keys.forEach(function (k) { st.sel[k] = true; });
      st.drag = null; st.selRect = null;
      log(keys.length + ' onderdelen geplakt');
      renderProps(); render();
    }
  }

  function fillSelection(type, rot, overwrite) {
    var r = st.selRect;
    if (!r) {                                           // a selection of tiles: the rectangle around them
      var cells = selKeys().map(cellOf);
      r = { x0: Math.min.apply(null, cells.map(function (c) { return c.x; })), y0: Math.min.apply(null, cells.map(function (c) { return c.y; })),
            x1: Math.max.apply(null, cells.map(function (c) { return c.x; })), y1: Math.max.apply(null, cells.map(function (c) { return c.y; })) };
    }
    var n = 0;
    change(function () { n = NX.fillRect(st.layout, r, type, rot, overwrite); return n > 0; });
    status(n ? n + ' vakken gevuld met ' + NX.TILE_TYPES[type].label.toLowerCase() : 'Geen lege vakken in de selectie (Shift+klik overschrijft)', n ? 'ok' : '');
    st.sel = {}; st.selRect = null;
    renderProps(); render();
  }

  // Shift+click: straight track from the anchor to this cell (horizontal, vertical or 45 degrees)
  function drawLine(c) {
    var line = NX.lineCells(st.anchor, c);
    if (!line) { status('Shift+klik: het vak moet recht, of precies schuin (45°), van het vorige stuk liggen', 'err'); return; }
    var n = 0;
    change(function () {
      line.cells.forEach(function (p) {
        if (!NX.getTile(st.layout, p.x, p.y)) { NX.placeTile(st.layout, p.x, p.y, 'straight', line.rot); n++; }
      });
      return n > 0;
    });
    st.anchor = c; st.sel = {}; st.sel[key(c)] = !!NX.getTile(st.layout, c.x, c.y);
    if (!st.sel[key(c)]) st.sel = {};
    renderProps(); render();
  }

  // One part: 45 degrees. More parts: the whole group a quarter turn, the parts keep fitting together.
  function rotateSelection(step) {
    var keys = selKeys(), d = st.drag;
    if (!keys.length) return false;
    if (d && d.kind === 'move' && d.keys.length > 1) { d.turns = ((d.turns || 0) + (step > 0 ? 1 : 3)) % 4; render(); return true; }
    if (keys.length === 1) {
      change(function () { var t = st.layout.tiles[keys[0]]; t.rot = (t.rot + step + 8) % 8; });
      return true;
    }
    var turned = null;
    change(function () { turned = NX.rotateTiles(st.layout, keys, step > 0 ? 1 : -1); return !!turned; });
    if (!turned) { status('Draaien kan hier niet: de gedraaide groep komt op een bezet vak of buiten het raster', 'err'); return true; }
    st.sel = {}; turned.forEach(function (k) { st.sel[k] = true; });
    st.selRect = null;
    if (d && d.kind === 'press') d.keys = turned;      // pressed but not moved yet
    renderProps(); render();
    return true;
  }

  function deleteSelection() {
    var keys = selKeys();
    if (!keys.length) return;
    change(function () { keys.forEach(function (k) { delete st.layout.tiles[k]; }); });
    st.sel = {}; st.selRect = null;
    log(keys.length === 1 ? 'Onderdeel verwijderd' : keys.length + ' onderdelen verwijderd');
  }

  function moveSelection(dx, dy) {
    var keys = selKeys(), moved = null;
    if (!keys.length) return;
    change(function () { moved = NX.moveTiles(st.layout, keys, dx, dy); return !!moved; });
    if (moved) { st.sel = {}; moved.forEach(function (k) { st.sel[k] = true; }); }
    render();
  }

  function copySelection(cut) {
    var keys = selKeys();
    if (!keys.length) { status('Selecteer eerst iets (klik, of sleep over leeg raster)'); return; }
    st.clip = NX.copyTiles(st.layout, keys);
    if (cut) deleteSelection();
    status(keys.length + ' onderdelen ' + (cut ? 'geknipt' : 'gekopieerd') + ' (Ctrl+V = plakken)', 'ok');
  }

  function startPaste() {
    if (!st.clip) { status('Het klembord is leeg (Ctrl+C kopieert de selectie)'); return; }
    st.drag = { kind: 'paste', clip: st.clip, sticky: true, moved: true };
    render();
  }

  function onWheel(ev) {
    var d = st.drag, step = ev.deltaY > 0 ? 1 : -1;
    if (d && (d.kind === 'new' || d.kind === 'paste')) { ev.preventDefault(); rotateTool(step); }
    else if (d && d.kind === 'move') { ev.preventDefault(); rotateSelection(step); }
  }

  function onKey(ev) {
    var tag = (ev.target && ev.target.tagName) || '';
    var ctrl = ev.ctrlKey || ev.metaKey, k = ev.key;
    if (st.teach && (k === 'Enter' || k === 'Escape') && tag !== 'INPUT' && tag !== 'TEXTAREA') {
      ev.preventDefault();
      if (k === 'Enter') finishTeach(); else cancelTeach();
      return;
    }
    if (tag === 'INPUT' || tag === 'SELECT' || tag === 'TEXTAREA') return;
    if (k === 'Enter' && st.edit) { ev.preventDefault(); saveEdit(); return; }
    if (k === 'Escape') {
      if (st.drag) { st.drag = null; render(); return; }
      if (st.edit) { cancelEdit(); return; }
      if (st.held != null) { st.held = null; log('Knop losgelaten'); render(); return; }
      st.sel = {}; st.selRect = null; renderProps(); render();
      return;
    }
    if (ctrl && (k === 'z' || k === 'Z')) { ev.preventDefault(); if (ev.shiftKey) redo(); else undo(); return; }
    if (ctrl && (k === 'y' || k === 'Y')) { ev.preventDefault(); redo(); return; }
    if (st.mode !== 'edit' || st.edit || st.teach) return;
    // Turning: R / Shift+R always; ← → while something is carried or dragged (otherwise they move the selection)
    var d = st.drag, carrying = d && (d.kind === 'new' || d.kind === 'paste'), moving = d && (d.kind === 'move' || d.kind === 'press');
    var turn = (k === 'r' || k === 'R') ? (ev.shiftKey ? -1 : 1)
             : (k === 'ArrowLeft' || k === 'ArrowRight') && (carrying || moving) ? (k === 'ArrowRight' ? 1 : -1) : 0;
    if (turn) {
      ev.preventDefault();
      if (carrying) rotateTool(turn); else rotateSelection(turn);
      return;
    }
    if (ctrl && (k === 'c' || k === 'C')) { ev.preventDefault(); copySelection(false); return; }
    if (ctrl && (k === 'x' || k === 'X')) { ev.preventDefault(); copySelection(true); return; }
    if (ctrl && (k === 'v' || k === 'V')) { ev.preventDefault(); startPaste(); return; }
    if (ctrl && (k === 'a' || k === 'A')) {
      ev.preventDefault(); st.sel = {};
      Object.keys(st.layout.tiles).forEach(function (x) { st.sel[x] = true; });
      st.selRect = null; renderProps(); render();
      return;
    }
    if (k === 'Delete' || k === 'Backspace') { ev.preventDefault(); deleteSelection(); return; }
    var arrows = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
    if (arrows[k] && selKeys().length && !st.drag) { ev.preventDefault(); moveSelection(arrows[k][0], arrows[k][1]); }
  }

  // ---------- simulation ----------

  function val(addr) { return st.addrState[addr] || 0; }

  function simClick(c) {
    var t = NX.getTile(st.layout, c.x, c.y);
    if (!t) return;
    if (t.type === 'button') { if (t.button != null) pressButton(t.button); return; }
    if (NX.isRouteButton(t)) { pressRouteButton(t); return; }
    if (NX.isSwitch(t)) { toggleSwitch(t); render(); }
  }

  function pressRouteButton(t) {
    if (!t.entries.length) { status('Rijwegknop ' + teachName(t) + ' is nog leeg', 'err'); return; }
    t.entries.forEach(function (e) { st.addrState[e.addr] = e.value; });
    st.litRoute = t.rnum;
    var r = { k1: 0, k2: 0, entries: t.entries };
    log('Rijwegknop ' + teachName(t) + ' gesteld · ' + entriesText(r) + signalsText(r), 'ok');
    status('Rijwegknop ' + teachName(t) + ' gesteld', 'ok');
    render();
    setTimeout(function () { if (st.litRoute === t.rnum) { st.litRoute = null; render(); } }, 1800);
  }

  // ---------- teaching a route button (IOcore) ----------

  function teachName(t) {
    t = t || (st.teach && st.layout.tiles[st.teach.key]);
    return t && t.rnum != null ? 'R' + t.rnum : 'R?';
  }

  // Teaching works on the route button itself: every click is stored at once (and saved with the plan),
  // so nothing is lost by saving the plan, switching mode or closing the page. Esc puts back what the
  // button had when teaching started; one Ctrl+Z undoes the whole teaching session.
  function copyEntries(list) { return list.map(function (e) { return { addr: e.addr, value: e.value, signal: !!e.signal }; }); }

  function teachTile() { return st.teach && st.layout.tiles[st.teach.key]; }

  function startTeach(t) {
    if (st.teach) finishTeach();
    st.teach = { key: NX.key(t.x, t.y), orig: copyEntries(t.entries), undone: false };
    st.edit = null; st.drag = null; st.preview = null;
    st.sel = {}; st.sel[st.teach.key] = true;
    renderProps(); renderRoutes(); render();
  }

  // A change while teaching: straight into the button, remembered for Ctrl+Z (once per session), saved.
  function teachSet(entries) {
    var t = teachTile();
    if (!t) return;
    if (!st.teach.undone) { pushUndo(); st.teach.undone = true; }
    t.entries = NX.orderEntries(copyEntries(entries));
    autosave();
    $('btnUndo').disabled = !st.undo.length;
    renderProps(); renderRoutes(); render();
  }

  function teachClick(c) {
    var t = NX.getTile(st.layout, c.x, c.y);
    if (!t) { finishTeach(); return; }                   // a click on empty grid: done
    if (NX.isRouteButton(t)) {
      if (NX.key(t.x, t.y) !== st.teach.key) startTeach(t);   // another route button: go on with that one
      return;
    }
    var res = NX.toggleEntry(teachTile().entries, t);
    if (typeof res === 'string') { status(res, 'err'); return; }
    teachSet(res);
  }

  function finishTeach() {
    var t = teachTile();
    st.teach = null;
    if (t) {
      log('Rijwegknop ' + teachName(t) + ': ' + t.entries.length + ' wissels en seinen', 'ok');
      status('Rijwegknop ' + teachName(t) + ' klaar (' + t.entries.length + ')', 'ok');
    }
    layoutChanged();
  }
  var saveTeach = finishTeach;

  function cancelTeach() {
    var T = st.teach, t = teachTile();
    st.teach = null;
    if (t && T.undone) { t.entries = T.orig; st.undo.pop(); }   // back to what it had; the undo step is not needed
    status('Inleren teruggezet');
    layoutChanged();
  }

  function renderTeachEditor(box) {
    var t = teachTile(), entries = t.entries;
    box.appendChild(el('div', 'prop-title', 'Rijwegknop ' + teachName(t) + ' inleren'));
    box.appendChild(el('div', 'hint', 'Klik in het plan de wissels (1× recht, 2× afbuigend, 3× eruit) en de seinen ' +
      '(erin / eruit). Oranje = hoort bij deze rijweg. Alles wordt meteen bewaard. ' +
      'Klaar: Enter, of klik op een lege plek. Esc zet terug wat de knop eerst had.'));
    var r0 = el('div', 'row'), pick = document.createElement('select');
    r0.appendChild(el('label', null, 'Begin met'));
    pick.appendChild(new Option('— een berekende route…', ''));
    st.routes.forEach(function (r, i) { pick.appendChild(new Option(routeName(r) + ' (' + r.entries.length + ')', String(i))); });
    pick.addEventListener('change', function () {
      var r = st.routes[NX.toInt(pick.value)];
      if (!r) return;
      teachSet(r.entries);
      pick.blur();
      status('Route ' + routeName(r) + ' overgenomen: vul aan of haal weg');
    });
    r0.appendChild(pick); box.appendChild(r0);

    var table = el('table', 'entries');
    var hr = el('tr');
    ['', 'Adres', 'Stand / beeld', ''].forEach(function (h) { hr.appendChild(el('th', null, h)); });
    table.appendChild(hr);
    entries.forEach(function (e, i) {
      var tr = el('tr'), td2 = el('td');
      function setValue(v) { var list = copyEntries(entries); list[i].value = v; teachSet(list); }
      if (e.signal) {
        var sig = NX.signalTile(st.layout, e.addr);
        if (sig) td2.appendChild(lampPicker(sig, e.value, setValue));
        else td2.appendChild(el('span', 'muted', String(e.value)));
      } else {
        td2.appendChild(button(e.value ? 'afbuigend' : 'recht', function () { setValue(e.value ? 0 : 1); }, null, 'Klik om om te zetten'));
      }
      var td3 = el('td');
      td3.appendChild(button('✕', function () { teachSet(entries.filter(function (x, j) { return j !== i; })); }, 'icon', 'Weghalen'));
      tr.appendChild(el('td', 'mono', e.signal ? 'S' : 'W')); tr.appendChild(el('td', 'mono', String(e.addr)));
      tr.appendChild(td2); tr.appendChild(td3);
      table.appendChild(tr);
    });
    box.appendChild(table);
    var n = entries.length, max = NX.IOCORE.MAX_STEPS - 2;
    box.appendChild(el('div', n > max ? 'warn' : 'muted small', n + ' / ' + max + ' wissels en seinen (IOcore: 16 stappen, 2 voor de LED)'));
    var acts = el('div', 'row');
    acts.appendChild(button('Klaar', finishTeach, 'primary', 'Enter'));
    acts.appendChild(button('Terugzetten', cancelTeach, null, 'Esc: terug naar wat de knop eerst had'));
    acts.appendChild(button('Leegmaken', function () { teachSet([]); }, 'danger'));
    box.appendChild(acts);
  }

  function toggleSwitch(t) {
    if (t.type === 'dslip') {
      var combos = [[0, 0], [0, 1], [1, 0], [1, 1]], cur = [val(t.addr1), val(t.addr2)], i = 0;
      for (var k = 0; k < 4; k++) if (combos[k][0] === cur[0] && combos[k][1] === cur[1]) i = k;
      var n = combos[(i + 1) % 4];
      st.addrState[t.addr1] = n[0]; st.addrState[t.addr2] = n[1];
      log('Engelse wissel ' + t.addr1 + '/' + t.addr2 + ' met de hand → ' + n.join('/'));
    } else {
      st.addrState[t.addr1] = val(t.addr1) ? 0 : 1;
      log('Wissel ' + t.addr1 + ' met de hand → ' + st.addrState[t.addr1]);
    }
  }

  // First click holds a button; a second button sets the route between them.
  // Clicking the held button again releases it and sets its single-button route.
  function pressButton(n) {
    if (st.held === null) {
      st.held = n; log('Knop ' + n + ' ingedrukt (vastgehouden)');
      status('Knop ' + n + ' vast. Klik de tweede knop, of dezelfde knop voor een enkele-knop-route.');
      render();
      return;
    }
    var first = st.held, r;
    st.held = null;
    if (first === n) {
      r = NX.findRoute(st.routes, n, P.NA);
      if (r) applyRoute(r, 'Knop');
      else { log('Knop ' + n + ' losgelaten, geen enkele-knop-route'); status(''); render(); }
      return;
    }
    r = NX.findRoute(st.routes, first, n);
    if (r) applyRoute(r, 'Knoppen');
    else {
      log('Geen route van ' + first + ' naar ' + n, 'err');
      status('Geen route van ' + first + ' naar ' + n, 'err');
      render();
    }
  }

  function applyRoute(r, source) {
    r.entries.forEach(function (e) { st.addrState[e.addr] = e.value; });
    st.flash = { path: r.path, until: Date.now() + 1800 };
    log((source ? source + ': ' : '') + 'route ' + routeName(r) + ' gesteld · ' + entriesText(r) + signalsText(r), 'ok');
    status('Route ' + routeName(r) + ' gesteld', 'ok');
    render();
    setTimeout(render, 1850);
  }

  function signalsText(r) {
    var s = r.entries.filter(function (e) { return e.signal; });
    return s.length ? '  ·  ' + s.map(function (e) {
      var t = NX.signalTile(st.layout, e.addr);
      return 'S' + e.addr + ' ' + (t ? NX.aspectText(t, e.value) : e.value);
    }).join(', ') : '';
  }

  // ---------- properties panel ----------

  function numRow(label, id, value, min, max) {
    var row = el('div', 'row'), lab = el('label', null, label), inp = document.createElement('input');
    lab.htmlFor = id;
    inp.type = 'number'; inp.id = id; inp.min = min; inp.max = max;
    inp.value = value == null ? '' : value;
    row.appendChild(lab); row.appendChild(inp);
    return row;
  }

  // Lamps of a signal as round buttons: click = off -> on -> flashing -> off (lamp D, red: off <-> on)
  function lampPicker(t, value, onChange) {
    var box = el('span', 'lamps');
    for (var k = 0; k < 4; k++) {
      if (!t.colors[k]) continue;
      (function (k) {
        var s = NX.lampState(value, k), b = el('button', 'lamp s' + s), next = k === 3 ? (s ? 0 : 1) : (s + 1) % 3;
        b.style.setProperty('--c', NX.LAMP_COLORS[t.colors[k]]);
        b.title = 'Lamp ' + 'ABCD'[k] + ', ' + NX.LAMP_NAMES[t.colors[k]] + ': ' + ['uit', 'aan', 'knipper'][s] + ' (klik om te wisselen)';
        b.addEventListener('click', function (ev) { ev.stopPropagation(); onChange(NX.setLampState(value, k, next)); });
        box.appendChild(b);
      })(k);
    }
    box.appendChild(el('span', 'muted small', ' ' + NX.aspectText(t, value) + ' (' + value + ')'));
    return box;
  }

  function renderProps() {
    var box = $('props');
    box.innerHTML = '';
    if (st.mode === 'sim') {
      box.appendChild(el('div', 'hint', 'Simulatie: klik een knop (die blijft vastgehouden) en daarna een tweede knop om de route te stellen. ' +
        'Klik dezelfde knop nog eens voor een enkele-knop-route. Klik op een wissel om hem met de hand om te zetten. Esc laat een knop los.'));
      return;
    }
    var keys = selKeys();
    if (keys.length > 1 || (!keys.length && st.selRect)) {
      box.appendChild(el('div', 'prop-title', keys.length ? keys.length + ' onderdelen geselecteerd' : 'Leeg blok geselecteerd'));
      var acts = el('div', 'row');
      if (keys.length) {
        acts.appendChild(button('Kopiëren', function () { copySelection(false); }, null, 'Ctrl+C'));
        acts.appendChild(button('Knippen', function () { copySelection(true); }, null, 'Ctrl+X'));
        acts.appendChild(button('Verwijderen', deleteSelection, 'danger', 'Delete'));
      }
      box.appendChild(acts);
      box.appendChild(el('div', 'hint', 'Klik links een onderdeel om de lege vakken te vullen (Shift+klik: alles overschrijven). ' +
        'Slepen verplaatst, de pijltjes verschuiven één vak, R draait elk onderdeel.'));
      return;
    }
    var t = keys.length === 1 ? st.layout.tiles[keys[0]] : null;
    if (!t) {
      box.appendChild(el('div', 'hint', 'Sleep een onderdeel van links naar het raster, of klik het om het mee te nemen. ' +
        'Klik een onderdeel om het te kiezen, sleep het om het te verplaatsen. Sleep over leeg raster om een blok te kiezen. ' +
        'Shift+klik trekt recht spoor vanaf het vorige stuk. Ctrl+Z maakt alles ongedaan.'));
      return;
    }
    var def = NX.tileDef(t);
    var title = el('div', 'prop-title', def.label + ' ');
    title.appendChild(el('span', 'muted', '(vak ' + t.x + ',' + t.y + ')'));
    box.appendChild(title);

    var rot = el('div', 'row');
    rot.appendChild(el('label', null, 'Draaiing'));
    rot.appendChild(button('⟲', function () { rotateSelection(-1); }, 'icon', 'Draai 45° terug'));
    rot.appendChild(el('span', null, (t.rot * 45) + '°'));
    rot.appendChild(button('⟳', function () { rotateSelection(1); }, 'icon', 'Draai 45°'));
    box.appendChild(rot);

    if (def.addrs >= 1) box.appendChild(numRow(def.signal ? 'Adres sein' : def.addrs === 2 ? 'Adres A' : 'Adres', 'pAddr1', t.addr1, P.MIN_ADDR, P.MAX_ADDR));
    if (def.addrs >= 2) box.appendChild(numRow('Adres B', 'pAddr2', t.addr2, P.MIN_ADDR, P.MAX_ADDR));
    if (def.button) box.appendChild(numRow('Knopnummer', 'pBtn', t.button, P.MIN_BUTTON, P.MAX_BUTTON));
    if (t.type === 'dslip') {
      box.appendChild(el('div', 'hint', 'In de basisstand: adres A = linkerkant (0 = W-been, 1 = ZW-been), ' +
        'adres B = rechterkant (0 = O-been, 1 = NO-been).'));
    }
    if (NX.isSwitch(t)) box.appendChild(el('div', 'hint', 'Stand 0 = rechtdoor, 1 = afbuigend.'));
    if (def.signal) renderSignalProps(box, t);
    if (def.routeButton) {
      box.appendChild(numRow('Nummer (R)', 'pRnum', t.rnum, 1, NX.MAX_ROUTE_BUTTONS));
      var dup = NX.routeButtons(st.layout).filter(function (x) { return x !== t && x.rnum === t.rnum; }).length;
      if (dup) box.appendChild(el('div', 'warn', '⚠ R' + t.rnum + ' staat er ' + (dup + 1) + ' keer in'));
      box.appendChild(el('div', null, t.entries.length + ' wissels en seinen'));
      var tr = el('div', 'row');
      tr.appendChild(button('Inleren', function () { startTeach(t); }, 'primary', 'Of klik de knop in het plan'));
      box.appendChild(tr);
      box.appendChild(el('div', 'hint', 'Rijwegknop voor IOcore: R1-R8 = knop 1-8 op de ladder op A6, R9-R16 = 1-8 op A7, ' +
        'LED op P1-P15, DCC-adres = eerste adres + nummer - 1. Klik de knop in het plan om de rijweg in te leren; slepen verplaatst hem.'));
    }

    var del = el('div', 'row');
    del.appendChild(button('Verwijderen', deleteSelection, 'danger'));
    box.appendChild(del);

    bindNumber('pAddr1', function (v) { t.addr1 = v; }, NX.validAddr, 'Adres moet tussen ' + P.MIN_ADDR + ' en ' + P.MAX_ADDR + ' liggen');
    bindNumber('pAddr2', function (v) { t.addr2 = v; }, NX.validAddr, 'Adres moet tussen ' + P.MIN_ADDR + ' en ' + P.MAX_ADDR + ' liggen');
    bindNumber('pBtn', function (v) { t.button = v; }, NX.validButton, 'Knopnummer moet tussen ' + P.MIN_BUTTON + ' en ' + P.MAX_BUTTON + ' liggen (8 x 8 knoppen)');
    bindNumber('pRnum', function (v) { t.rnum = v; }, NX.validRouteButton, 'Een rijwegknop heeft een nummer van 1 tot ' + NX.MAX_ROUTE_BUTTONS);
  }

  function renderSignalProps(box, t) {
    var lr = el('div', 'row'), sel = document.createElement('select');
    lr.appendChild(el('label', null, 'Lampen'));
    [2, 3, 4].forEach(function (n) { sel.appendChild(new Option(n + ' lampen', String(n))); });
    sel.value = String(NX.lampCount(t));
    sel.addEventListener('change', function () {
      var d = NX.signalDefaults(NX.toInt(sel.value));
      change(function () { t.colors = d.colors; t.aspect = d.aspect; });
    });
    lr.appendChild(sel); box.appendChild(lr);
    for (var k = 0; k < 3; k++) {
      if (!t.colors[k]) continue;
      (function (k) {
        var row = el('div', 'row'), cs = document.createElement('select');
        row.appendChild(el('label', null, 'Lamp ' + 'ABC'[k]));
        Object.keys(NX.LAMP_COLORS).forEach(function (c) { if (c !== 'red') cs.appendChild(new Option(NX.LAMP_NAMES[c], c)); });
        cs.value = t.colors[k];
        cs.addEventListener('change', function () { change(function () { t.colors[k] = cs.value; }); });
        row.appendChild(cs); box.appendChild(row);
      })(k);
    }
    var dr = el('div', 'row');
    dr.appendChild(el('label', null, 'Lamp D'));
    dr.appendChild(el('span', null, 'rood = stop (ook het relais)'));
    box.appendChild(dr);
    var ar = el('div', 'row');
    ar.appendChild(el('label', null, 'Beeld in route'));
    ar.appendChild(lampPicker(t, t.aspect, function (v) { change(function () { t.aspect = v; }); }));
    box.appendChild(ar);
    box.appendChild(el('div', 'hint', 'Het pijltje op het spoor wijst de rijrichting aan waarvoor het sein geldt (R draait het om). ' +
      'Een route in die richting zet dit sein op dit beeld; een route de andere kant op, of een route die een wissel ' +
      'verlegt waar dit sein naartoe kijkt, zet het op rood. Per route pas je het beeld rechts in de routelijst aan, of haal je ' +
      'het sein eruit; dat blijft bewaard als je het plan verder tekent. Gebruik voor seinen andere adressen dan voor wissels.'));
  }

  function bindNumber(id, apply, valid, errText) {
    var inp = $(id);
    if (!inp) return;
    inp.addEventListener('change', function () {
      var v = NX.toInt(inp.value);
      if (!valid(v)) { status(errText, 'err'); renderProps(); return; }
      status('');
      change(function () { apply(v); });
    });
  }

  // ---------- routes panel ----------

  // The 16 IOcore routes: a route button on its own number (R3 = route 3), the routes chosen with IO in
  // the free numbers, in the order they were chosen. Returns {slots (null = free), keys, missing, overflow}.
  function ioSlots() {
    var slots = [], keys = [], missing = 0, overflow = 0, i;
    for (i = 0; i < NX.IOCORE.MAX_ROUTES; i++) { slots.push(null); keys.push(null); }
    NX.routeButtons(st.layout).forEach(function (t) {
      if (!t.entries.length) return;                      // not taught yet: its number stays free
      if (!NX.validRouteButton(t.rnum) || slots[t.rnum - 1]) { overflow++; return; }
      slots[t.rnum - 1] = { label: 'R' + t.rnum, entries: t.entries,
        warnings: t.entries.length > P.MAX_ENTRIES ? ['Meer dan ' + P.MAX_ENTRIES + ' wissels en seinen'] : [] };
    });
    st.iocore.routes.forEach(function (k) {
      var p = k.split('>'), r = NX.findRoute(st.routes, NX.toInt(p[0]), NX.toInt(p[1]));
      if (!r) { missing++; return; }
      var free = slots.indexOf(null);
      if (free < 0) { overflow++; return; }
      slots[free] = r; keys[free] = k;
    });
    return { slots: slots, keys: keys, missing: missing, overflow: overflow };
  }

  function ioIndex(r) { return ioSlots().keys.indexOf(NX.routeKey(r.k1, r.k2)); }

  function toggleIo(r) {
    var k = NX.routeKey(r.k1, r.k2), i = st.iocore.routes.indexOf(k);
    if (i < 0 && ioSlots().slots.indexOf(null) < 0) { status('Alle ' + NX.IOCORE.MAX_ROUTES + ' IOcore-routes zijn bezet', 'err'); return; }
    change(function () { if (i >= 0) st.iocore.routes.splice(i, 1); else st.iocore.routes.push(k); });
  }

  function setAspect(r, e, v) {
    change(function () {
      if (r.auto) {
        var k = NX.routeKey(r.k1, r.k2);
        st.aspects[k] = st.aspects[k] || {};
        st.aspects[k][e.addr] = v;
      } else {
        e.value = v;
      }
    });
  }

  function removeSignal(r, e) {
    change(function () {
      if (r.auto) {
        var k = NX.routeKey(r.k1, r.k2);
        st.aspects[k] = st.aspects[k] || {};
        st.aspects[k][e.addr] = -1;                      // left out of this route; ↺ brings it back
      } else {
        r.entries = r.entries.filter(function (x) { return x !== e; });
      }
    });
  }

  function resetAspect(r, e) {
    change(function () {
      var k = NX.routeKey(r.k1, r.k2);
      if (st.aspects[k]) { delete st.aspects[k][e.addr]; if (!Object.keys(st.aspects[k]).length) delete st.aspects[k]; }
    });
  }

  function renderRoutes() {
    var box = $('routes');
    box.innerHTML = '';
    if (st.teach) { renderTeachEditor(box); return; }
    if (st.edit) { renderRouteEditor(box); return; }

    var head = el('div', 'routes-head');
    head.appendChild(el('b', null, st.routes.length + (st.routes.length === 1 ? ' route' : ' routes')));
    head.appendChild(button('+ Nieuwe route', startNewRoute, null, 'Handmatige route, ook voor één knop'));
    box.appendChild(head);
    st.notes.forEach(function (n) { box.appendChild(el('div', 'warn', '⚠ ' + n)); });
    if (st.suppressed.length) {
      var s = el('div', 'muted small', st.suppressed.length + ' verborgen automatische route(s) ');
      s.appendChild(button('herstellen', function () { change(function () { st.suppressed = []; }); }, 'link'));
      box.appendChild(s);
    }
    if (!st.routes.length) {
      box.appendChild(el('div', 'hint', 'Nog geen routes. Teken sporen met minstens twee knoppen; routes worden automatisch berekend.'));
    }
    st.routes.forEach(function (r) {
      var row = el('div', 'route' + (r.warnings && r.warnings.length ? ' has-warn' : ''));
      var top = el('div', 'route-top');
      top.appendChild(el('span', 'route-name', routeName(r)));
      top.appendChild(el('span', 'badge ' + (r.auto ? 'auto' : 'hand'), r.auto ? 'auto' : 'hand'));
      if (st.target === 'iocore') {
        var i = ioIndex(r);
        top.appendChild(button(i >= 0 ? 'IO ' + (i + 1) : 'IO', function () { toggleIo(r); }, 'icon io' + (i >= 0 ? ' on' : ''),
          i >= 0 ? 'Route ' + (i + 1) + ' op het IOcore-board (klik = eruit)' : 'Neem op in de IOcore-export'));
      }
      top.appendChild(button('▶', function () { applyRoute(r, 'Test'); }, 'icon', 'Stel deze route in'));
      top.appendChild(button('✎', function () { startEditRoute(r); }, 'icon', 'Route bewerken'));
      top.appendChild(button('✕', function () { deleteRoute(r); }, 'icon', r.auto ? 'Automatische route verbergen' : 'Route verwijderen'));
      row.appendChild(top);
      row.appendChild(el('div', 'route-entries', entriesText(r)));
      r.entries.forEach(function (e) {
        if (!e.signal) return;
        var line = el('div', 'route-signal'), t = NX.signalTile(st.layout, e.addr);
        line.appendChild(el('span', 'mono', 'S' + e.addr + ' '));
        if (t) line.appendChild(lampPicker(t, e.value, function (v) { setAspect(r, e, v); }));
        else line.appendChild(el('span', 'muted', 'beeld ' + e.value + ' (sein niet in het plan)'));
        if (e.stop) line.appendChild(el('span', 'tag', e.stop === 'tegen' ? 'tegensein' : 'flank'));
        if (r.auto && e.edited) {
          line.appendChild(button('↺', function () { resetAspect(r, e); }, 'icon', 'Terug naar het berekende beeld'));
        }
        line.appendChild(button('✕', function () { removeSignal(r, e); }, 'icon', 'Dit sein niet in deze route'));
        row.appendChild(line);
      });
      (r.removed || []).forEach(function (e) {
        var line = el('div', 'route-signal removed');
        line.appendChild(el('span', 'mono', 'S' + e.addr + ' weggehaald '));
        line.appendChild(button('↺', function () { resetAspect(r, e); }, 'icon', 'Weer in deze route'));
        row.appendChild(line);
      });
      (r.warnings || []).forEach(function (w) { row.appendChild(el('div', 'warn', '⚠ ' + w)); });
      row.addEventListener('mouseenter', function () { if (r.path) { st.preview = r.path; render(); } });
      row.addEventListener('mouseleave', function () { if (st.preview) { st.preview = null; render(); } });
      box.appendChild(row);
    });
  }

  function deleteRoute(r) {
    change(function () {
      if (r.auto) st.suppressed.push(NX.routeKey(r.k1, r.k2));
      else st.routes = st.routes.filter(function (x) { return x !== r; });
    });
    log(r.auto ? 'Automatische route ' + routeName(r) + ' verborgen' : 'Route ' + routeName(r) + ' verwijderd');
    st.preview = null;
  }

  function buttonNumbers() {
    var seen = {}, out = [];
    NX.buttonTiles(st.layout).forEach(function (t) { if (!seen[t.button]) { seen[t.button] = true; out.push(t.button); } });
    return out;
  }

  function startNewRoute() {
    var nums = buttonNumbers();
    st.edit = { orig: null, k1: nums.length ? nums[0] : 1, k2: P.NA, entries: [] };
    st.preview = null; st.drag = null;
    renderRoutes(); render();
  }

  function startEditRoute(r) {
    st.edit = {
      orig: r, k1: r.k1, k2: r.k2,
      entries: r.entries.map(function (e) { return { addr: e.addr, value: e.value, signal: !!e.signal }; })
    };
    st.preview = null; st.drag = null;
    renderRoutes(); render();
  }

  function cancelEdit() {
    st.edit = null;
    renderRoutes(); render();
  }

  function buttonSelect(value, allowNA, onChange) {
    var sel = document.createElement('select'), nums = buttonNumbers();
    if (allowNA) sel.appendChild(new Option('— geen (enkele knop)', String(P.NA)));
    if (value !== P.NA && nums.indexOf(value) < 0) nums.push(value);
    nums.forEach(function (n) { sel.appendChild(new Option('Knop ' + n, String(n))); });
    sel.value = String(value);
    sel.addEventListener('change', function () { onChange(NX.toInt(sel.value)); });
    return sel;
  }

  function renderRouteEditor(box) {
    var E = st.edit;
    box.appendChild(el('div', 'prop-title', E.orig ? 'Route bewerken' : 'Nieuwe route'));

    var r1 = el('div', 'row');
    r1.appendChild(el('label', null, 'Startknop'));
    r1.appendChild(buttonSelect(E.k1, false, function (v) { E.k1 = v; }));
    box.appendChild(r1);
    var r2 = el('div', 'row');
    r2.appendChild(el('label', null, 'Stopknop'));
    r2.appendChild(buttonSelect(E.k2, true, function (v) { E.k2 = v; }));
    box.appendChild(r2);

    box.appendChild(el('div', 'hint', 'Klik in het plan op een wissel om hem toe te voegen en om te zetten (0 → 1 → weg), ' +
      'of op een sein om het erin of eruit te halen. Oranje wissels horen bij deze route.'));

    var table = el('table', 'entries');
    var hr = el('tr');
    ['', 'Adres', 'Stand / beeld', ''].forEach(function (h) { hr.appendChild(el('th', null, h)); });
    table.appendChild(hr);
    E.entries.forEach(function (e, i) {
      var tr = el('tr');
      var a = document.createElement('input'); a.type = 'number'; a.min = P.MIN_ADDR; a.max = P.MAX_ADDR; a.value = e.addr;
      a.addEventListener('change', function () { e.addr = NX.toInt(a.value); render(); });
      var td0 = el('td', 'mono', e.signal ? 'S' : 'W'), td1 = el('td'), td2 = el('td'), td3 = el('td');
      var t = e.signal && NX.signalTile(st.layout, e.addr);
      if (t) td2.appendChild(lampPicker(t, e.value, function (v) { e.value = v; renderRoutes(); }));
      else {
        var v = document.createElement('input'); v.type = 'number'; v.min = 0; v.max = 255; v.value = e.value;
        v.addEventListener('change', function () { e.value = NX.toInt(v.value); render(); });
        td2.appendChild(v);
      }
      td1.appendChild(a);
      td3.appendChild(button('✕', function () { E.entries.splice(i, 1); renderRoutes(); render(); }, 'icon', 'Weghalen'));
      tr.appendChild(td0); tr.appendChild(td1); tr.appendChild(td2); tr.appendChild(td3);
      table.appendChild(tr);
    });
    box.appendChild(table);
    box.appendChild(el('div', 'muted small', E.entries.length + ' / ' + P.MAX_ENTRIES + ' wissels en seinen'));

    var acts = el('div', 'row');
    acts.appendChild(button('+ Adres', function () { E.entries.push({ addr: P.MIN_ADDR, value: 0, signal: false }); renderRoutes(); }, null, 'Wissel toevoegen die niet in het plan staat'));
    acts.appendChild(button('Opslaan', saveEdit, 'primary'));
    acts.appendChild(button('Annuleren', cancelEdit));
    box.appendChild(acts);
  }

  // Click while editing a route: a switch goes not in route -> 0 -> 1 -> removed; a signal in / out.
  function recordClick(c) {
    var t = NX.getTile(st.layout, c.x, c.y), E = st.edit;
    if (!t) return;
    if (NX.isSignal(t)) {
      if (!NX.validAddr(t.addr1)) { status('Dit sein heeft nog geen geldig adres', 'err'); return; }
      var has = E.entries.filter(function (e) { return e.signal && e.addr === t.addr1; });
      if (has.length) E.entries = E.entries.filter(function (e) { return has.indexOf(e) < 0; });
      else E.entries.push({ addr: t.addr1, value: t.aspect, signal: true });
      renderRoutes(); render();
      return;
    }
    if (!NX.isSwitch(t)) return;
    if (!NX.validAddr(t.addr1) || (t.type === 'dslip' && !NX.validAddr(t.addr2))) {
      status('Deze wissel heeft nog geen geldig adres', 'err');
      return;
    }
    function find(a) {
      for (var i = 0; i < E.entries.length; i++) if (!E.entries[i].signal && E.entries[i].addr === a) return E.entries[i];
      return null;
    }
    if (t.type === 'dslip') {
      var seq = [null, [0, 0], [0, 1], [1, 0], [1, 1]], e1 = find(t.addr1), e2 = find(t.addr2), idx = 0;
      if (e1 && e2) for (var k = 1; k < seq.length; k++) if (seq[k][0] === e1.value && seq[k][1] === e2.value) idx = k;
      var next = seq[(idx + 1) % seq.length];
      E.entries = E.entries.filter(function (e) { return e !== e1 && e !== e2; });
      if (next) {
        E.entries.push({ addr: t.addr1, value: next[0], signal: false });
        E.entries.push({ addr: t.addr2, value: next[1], signal: false });
      }
    } else {
      var e = find(t.addr1);
      if (!e) E.entries.push({ addr: t.addr1, value: 0, signal: false });
      else if (e.value === 0) e.value = 1;
      else E.entries = E.entries.filter(function (x) { return x !== e; });
    }
    renderRoutes(); render();
  }

  function saveEdit() {
    var E = st.edit, err = null, seen = {};
    if (!NX.validButton(E.k1)) err = 'Kies een geldige startknop';
    else if (E.k2 !== P.NA && !NX.validButton(E.k2)) err = 'Kies een geldige stopknop';
    else if (E.k1 === E.k2) err = 'Start- en stopknop mogen niet dezelfde zijn';
    else if (E.entries.length > P.MAX_ENTRIES) err = 'Maximaal ' + P.MAX_ENTRIES + ' wissels en seinen per route';
    E.entries.forEach(function (e) {
      if (err) return;
      if (!NX.validAddr(e.addr)) err = 'Ongeldig adres: ' + e.addr;
      else if (!(Number.isInteger(e.value) && e.value >= 0 && e.value <= 255)) err = 'Ongeldige stand bij adres ' + e.addr;
      else if (seen[e.addr]) err = 'Adres ' + e.addr + ' staat er twee keer in';
      seen[e.addr] = true;
    });
    if (err) { status(err, 'err'); return; }

    var other = st.routes.filter(function (r) { return r !== E.orig && !r.auto && r.k1 === E.k1 && r.k2 === E.k2; });
    if (other.length && !confirm('Er is al een handmatige route ' + routeName(E) + '. Overschrijven?')) return;

    var keepPath = E.orig && E.orig.k1 === E.k1 && E.orig.k2 === E.k2 ? E.orig.path : null;
    var route = { k1: E.k1, k2: E.k2, auto: false, entries: E.entries, path: keepPath, warnings: [] };
    var k = NX.routeKey(E.k1, E.k2);
    st.edit = null;
    change(function () {
      st.routes = st.routes.filter(function (r) { return r !== E.orig && !(r.k1 === E.k1 && r.k2 === E.k2); });
      st.routes.push(route);
      st.suppressed = st.suppressed.filter(function (x) { return x !== k; });
    });
    log('Route ' + routeName(route) + ' opgeslagen (hand)');
    status('Route ' + routeName(route) + ' opgeslagen', 'ok');
  }

  // ---------- IOcore export ----------

  function renderIocore() {
    var box = $('iocorePanel');
    if (!box) return;
    box.innerHTML = '';
    var io = ioSlots(), used = io.slots.filter(Boolean).length;
    var buttons = NX.routeButtons(st.layout).length, chosen = used - Math.min(buttons, used);
    box.appendChild(el('div', 'hint', 'Eén knop per rijweg: zet rijwegknoppen (R1-R16) in het plan en leer ze in, ' +
      'en/of kies berekende routes met de IO-knop in de routelijst. Knop 1-8 op A6, 9-16 op A7 (weerstandsladder), ' +
      'LED op P1-P15 (route 16 heeft geen LED: één uitgang is de board link), wissels en seinen via de board link (TX).'));
    box.appendChild(el('div', null, 'Routes: ' + used + ' / ' + NX.IOCORE.MAX_ROUTES + ' (rijwegknoppen ' + buttons + ', IO ' + chosen + ')' +
      (io.missing ? ' · ' + io.missing + ' IO-route(s) bestaan niet meer' : '') + (io.overflow ? ' · ' + io.overflow + ' passen niet' : '')));
    var r1 = numRow('Eerste DCC-adres', 'ioStart', st.iocore.start, 1, 2044);
    box.appendChild(r1);
    var r2 = el('div', 'row'), name = document.createElement('input');
    r2.appendChild(el('label', null, 'Boardnaam')); name.value = st.iocore.name; name.maxLength = 16; r2.appendChild(name);
    box.appendChild(r2);
    var r3 = el('div', 'row'), type = document.createElement('select');
    r3.appendChild(el('label', null, 'Board'));
    type.appendChild(new Option('IO-Core Basic', 'iocore-basic')); type.appendChild(new Option('Arduino Nano', 'nano'));
    type.value = st.iocore.boardType; r3.appendChild(type);
    box.appendChild(r3);
    (st.ioMessages || []).forEach(function (m) { box.appendChild(el('div', 'warn', '⚠ ' + m)); });
    var r4 = el('div', 'row');
    r4.appendChild(button('Exporteer IOcore-bestand', exportIocore, 'primary', 'Het bestand voor de IOcore Configurator (openen of importeren daar). Plan opslaan is iets anders: dat is voor deze editor.'));
    box.appendChild(r4);
    $('ioStart').addEventListener('change', function () {
      var v = NX.toInt($('ioStart').value);
      if (!(v >= 1 && v <= 2044)) { status('Adres 1-2044', 'err'); renderIocore(); return; }
      change(function () { st.iocore.start = v; });
    });
    name.addEventListener('change', function () { change(function () { st.iocore.name = name.value.slice(0, 16); }); });
    type.addEventListener('change', function () { change(function () { st.iocore.boardType = type.value; }); });
  }

  function exportIocore() {
    var slots = ioSlots().slots, last = -1, skipped = [];
    slots.forEach(function (r, i) { if (r) last = i; });
    NX.routeButtons(st.layout).forEach(function (t) {
      if (!t.entries.length) skipped.push('Rijwegknop ' + teachName(t) + ' is nog leeg en is overgeslagen (klik hem om in te leren)');
    });
    var routes = slots.slice(0, last + 1);
    var res = NX.iocoreExport(routes, st.iocore);
    st.ioMessages = res.errors.concat(res.warnings, skipped);
    renderIocore();
    if (!res.file) { status('Exporteren lukt niet: ' + res.errors[0], 'err'); return; }
    download((st.iocore.name || 'nx-routes').replace(/[^\w-]+/g, '-') + '-iocore.json', res.file);
    var fname = (st.iocore.name || 'nx-routes').replace(/[^\w-]+/g, '-') + '-iocore.json';
    log(routes.filter(Boolean).length + ' routes geëxporteerd naar ' + fname + ': open of importeer dat bestand in de IOcore Configurator', 'ok');
    status('IOcore-bestand gemaakt: ' + fname + ' (in je Downloads)', 'ok');
  }

  // ---------- files ----------

  function serializePlan() {
    var lay = NX.layoutToJSON(st.layout);
    return {
      format: 'nx-editor', version: NX.FILE_VERSION,
      grid: lay.grid, tiles: lay.tiles,
      routes: st.routes.map(NX.routeToJSON),
      suppressed: st.suppressed.slice(),
      aspects: JSON.parse(JSON.stringify(st.aspects)),
      target: st.target,
      iocore: JSON.parse(JSON.stringify(st.iocore))
    };
  }

  // Takes over a plan; only manual routes are kept, automatic ones are recomputed.
  function applyPlan(obj) {
    var layout = NX.layoutFromJSON(obj), routes = [];
    (obj.routes || []).forEach(function (r) {
      if (r && r.auto === false) routes.push(NX.routeFromJSON(r));
    });
    st.layout = layout; st.routes = routes;
    st.suppressed = Array.isArray(obj.suppressed) ? obj.suppressed.filter(function (s) { return typeof s === 'string'; }) : [];
    st.aspects = obj.aspects && typeof obj.aspects === 'object' ? obj.aspects : {};
    var io = obj.iocore || {};
    st.iocore = { routes: Array.isArray(io.routes) ? io.routes.slice(0, NX.IOCORE.MAX_ROUTES) : [],
                  start: NX.toInt(io.start) >= 1 ? NX.toInt(io.start) : 201,
                  name: typeof io.name === 'string' ? io.name.slice(0, 16) : 'NX routes',
                  boardType: io.boardType === 'nano' ? 'nano' : 'iocore-basic' };
    setTarget(obj.target);
    $('gridW').value = layout.w; $('gridH').value = layout.h;
  }

  function loadPlan(obj) {
    applyPlan(obj);
    st.sel = {}; st.selRect = null; st.anchor = null; st.drag = null; st.teach = null;
    st.held = null; st.addrState = {}; st.edit = null; st.preview = null; st.flash = null;
    st.undo = []; st.redo = [];
    layoutChanged();
  }

  function autosave() {
    try { localStorage.setItem(STORE_KEY, JSON.stringify(serializePlan())); } catch (e) { /* storage unavailable */ }
  }

  function download(name, obj) {
    var blob = new Blob([JSON.stringify(obj, null, 2)], { type: 'application/json' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  }

  function saveFile() {
    download('railplan.json', serializePlan());
    log('Plan opgeslagen als railplan.json');
  }

  function openFile(file) {
    var reader = new FileReader();
    reader.onload = function () {
      try {
        var obj = JSON.parse(reader.result);
        pushUndo();
        applyPlan(obj);
        st.sel = {}; st.selRect = null; st.addrState = {}; st.edit = null;
        layoutChanged();
        log('Plan geopend: ' + file.name + ' (Ctrl+Z = terug)', 'ok'); status('Plan geopend: ' + file.name, 'ok');
      } catch (e) {
        log('Openen mislukt: ' + e.message, 'err'); status('Openen mislukt: ' + e.message, 'err');
      }
    };
    reader.readAsText(file);
  }

  function replacePlan(obj, what) {
    pushUndo();
    applyPlan(obj);
    st.sel = {}; st.selRect = null; st.addrState = {}; st.edit = null;
    layoutChanged();
    log(what + ' (Ctrl+Z = terug)');
  }

  function newPlan() {
    replacePlan({ format: 'nx-editor', version: 1, grid: { w: 24, h: 14 }, tiles: [], routes: [] }, 'Nieuw plan');
  }

  function loadExample() {
    replacePlan(NX.EXAMPLE, 'Voorbeeldplan geladen');
  }

  function applyGrid() {
    var w = NX.toInt($('gridW').value), h = NX.toInt($('gridH').value);
    if (!(w >= 4 && w <= 120 && h >= 4 && h <= 120)) { status('Raster moet tussen 4 en 120 vakken liggen', 'err'); return; }
    var outside = NX.allTiles(st.layout).filter(function (t) { return t.x >= w || t.y >= h; }).length;
    change(function () { NX.resizeLayout(st.layout, w, h); });
    if (outside) log(outside + ' onderdelen vielen buiten het raster (Ctrl+Z = terug)');
  }

  function zoom(step) {
    st.cs = Math.max(20, Math.min(72, st.cs + step));
    render();
  }

  // ---------- board link ----------

  function setBusy(b) { st.busy = b; updateLinkUi(); }

  function updateLinkUi() {
    var connected = !!st.client;
    $('btnUsb').disabled = st.busy;
    $('btnMock').disabled = st.busy;
    $('btnDisconnect').disabled = st.busy || !connected;
    $('btnWrite').disabled = st.busy || !connected;
    $('btnRead').disabled = st.busy || !connected;
    $('linkState').textContent = connected ? 'Verbonden: ' + st.link.name : 'Niet verbonden';
    $('linkState').className = connected ? 'ok' : 'muted';
  }

  async function connect(mock) {
    if (st.busy) return;
    if (st.link) await disconnect();
    var link;
    if (mock) {
      st.mock = st.mock || new NX.MockLink();
      link = st.mock;
    } else {
      if (!NX.SerialLink.supported()) {
        status('Deze browser kan geen USB-poorten openen. Gebruik Chrome of Edge.', 'err');
        return;
      }
      link = new NX.SerialLink();
    }
    setBusy(true); status('Verbinden…');
    try {
      await link.open();
      st.link = link;
      st.client = new NX.BoardClient(link, function (s) { log(s, 'raw'); }, function (s, kind) { log(s, kind); if (kind === 'err') status(s, 'err'); });
      var version = await st.client.hello();
      status('Verbonden met ' + link.name + ' (' + version + ')', 'ok');
      log('Verbonden met ' + link.name + ': ' + version, 'ok');
    } catch (e) {
      status('Verbinden mislukt: ' + e.message, 'err');
      log('Verbinden mislukt: ' + e.message, 'err');
      try { await link.close(); } catch (x) { /* ignore */ }
      st.link = null; st.client = null;
    } finally {
      setBusy(false);
    }
  }

  async function disconnect() {
    if (!st.link) return;
    try { await st.link.close(); } catch (e) { /* ignore */ }
    log('Verbinding verbroken');
    st.link = null; st.client = null;
    updateLinkUi(); status('');
  }

  async function upload() {
    if (!st.client || st.busy) return;
    var skipped = st.routes.filter(function (r) { return (r.warnings && r.warnings.length) || r.entries.length > P.MAX_ENTRIES; });
    if (skipped.length && !confirm(skipped.length + ' route(s) hebben waarschuwingen en worden overgeslagen. Doorgaan?')) return;
    var list = st.routes.filter(function (r) { return skipped.indexOf(r) < 0; });
    if (list.length > P.MAX_ROUTES) { status('Te veel routes (max ' + P.MAX_ROUTES + ')', 'err'); return; }
    setBusy(true);
    try {
      await st.client.upload(list, function (i, n) { status('Schrijven… ' + i + ' / ' + n); });
      status(list.length + ' routes geschreven en gecontroleerd', 'ok');
      log(list.length + ' routes naar het board geschreven', 'ok');
    } catch (e) {
      status('Schrijven mislukt: ' + e.message, 'err');
      log('Schrijven mislukt: ' + e.message, 'err');
    } finally {
      setBusy(false);
    }
  }

  // Routes read back that equal a computed route stay automatic (signal aspects that differ become
  // edited aspects); others become manual.
  async function downloadFromBoard() {
    if (!st.client || st.busy) return;
    setBusy(true);
    try {
      var routes = await st.client.download(function (i, n) { status('Lezen… ' + i + ' / ' + n); });
      if (!confirm(routes.length + ' routes gelezen. Huidige routes vervangen door die van het board?')) {
        status('Lezen afgebroken');
        return;
      }
      var gen = NX.generateRoutes(st.layout, [], []).routes, manual = [], suppressed = [], aspects = {};
      routes.forEach(function (r) {
        var g = NX.findRoute(gen, r.k1, r.k2);
        function turnouts(x) { return { entries: x.entries.filter(function (e) { return !e.signal; }) }; }
        var sameSignals = g && g.entries.filter(function (e) { return e.signal; }).map(function (e) { return e.addr; }).join() ===
          r.entries.filter(function (e) { return e.signal; }).map(function (e) { return e.addr; }).join();
        if (g && NX.sameEntries(turnouts(g), turnouts(r)) && sameSignals) {
          r.entries.forEach(function (e) {
            var ge = g.entries.filter(function (x) { return x.signal && x.addr === e.addr; })[0];
            if (e.signal && ge && ge.value !== e.value) {
              var k = NX.routeKey(r.k1, r.k2);
              aspects[k] = aspects[k] || {}; aspects[k][e.addr] = e.value;
            }
          });
        } else manual.push(r);
      });
      gen.forEach(function (g) {
        if (!NX.findRoute(routes, g.k1, g.k2)) suppressed.push(NX.routeKey(g.k1, g.k2));
      });
      change(function () { st.routes = manual; st.suppressed = suppressed; st.aspects = aspects; });
      status(routes.length + ' routes van het board gelezen', 'ok');
      log(routes.length + ' routes gelezen (' + manual.length + ' wijken af van het plan en zijn nu handmatig)', 'ok');
    } catch (e) {
      status('Lezen mislukt: ' + e.message, 'err');
      log('Lezen mislukt: ' + e.message, 'err');
    } finally {
      setBusy(false);
    }
  }

  // ---------- start ----------

  function init() {
    canvas = $('plan');
    canvas.addEventListener('pointerdown', onCanvasDown);
    canvas.addEventListener('wheel', onWheel, { passive: false });
    canvas.addEventListener('contextmenu', function (ev) { ev.preventDefault(); });
    window.addEventListener('pointermove', onPointerMove);
    window.addEventListener('pointerup', onPointerUp);
    window.addEventListener('keydown', onKey);
    setInterval(function () { if (st.mode === 'sim') render(); }, 500);   // flashing signal lamps

    $('modeEdit').addEventListener('click', function () { setMode('edit'); });
    $('modeSim').addEventListener('click', function () { setMode('sim'); });
    $('btnNew').addEventListener('click', newPlan);
    $('btnOpen').addEventListener('click', function () { $('fileInput').click(); });
    $('fileInput').addEventListener('change', function () {
      if (this.files[0]) openFile(this.files[0]);
      this.value = '';
    });
    $('btnSave').addEventListener('click', saveFile);
    $('btnExample').addEventListener('click', loadExample);
    $('btnUndo').addEventListener('click', undo);
    $('btnRedo').addEventListener('click', redo);
    $('btnZoomIn').addEventListener('click', function () { zoom(6); });
    $('btnZoomOut').addEventListener('click', function () { zoom(-6); });
    $('btnGrid').addEventListener('click', applyGrid);
    $('btnUsb').addEventListener('click', function () { connect(false); });
    $('btnMock').addEventListener('click', function () { connect(true); });
    $('btnDisconnect').addEventListener('click', disconnect);
    $('btnWrite').addEventListener('click', upload);
    $('btnRead').addEventListener('click', downloadFromBoard);
    $('target').addEventListener('change', function () { setTarget($('target').value); });
    $('btnExportIo').addEventListener('click', exportIocore);

    var loaded = false;
    try {
      var saved = localStorage.getItem(STORE_KEY);
      if (saved) { loadPlan(JSON.parse(saved)); loaded = true; }
    } catch (e) { /* ignore broken autosave */ }
    if (!loaded) loadPlan(NX.EXAMPLE);

    renderPalette(); setMode('edit'); updateLinkUi();
    log('NX-editor gestart' + (loaded ? ' (laatste plan hersteld)' : ' met voorbeeldplan'));
  }

  // Exposed for tests and for debugging from the console.
  window.NXApp = {
    st: st, render: render, layoutChanged: layoutChanged, loadPlan: loadPlan, serializePlan: serializePlan,
    pressButton: pressButton, setMode: setMode, setTarget: setTarget, connect: connect, disconnect: disconnect,
    upload: upload, downloadFromBoard: downloadFromBoard, startEditRoute: startEditRoute, saveEdit: saveEdit,
    undo: undo, redo: redo, change: change, copySelection: copySelection, startPaste: startPaste,
    fillSelection: fillSelection, setAspect: setAspect, exportIocore: exportIocore, toggleIo: toggleIo,
    startTeach: startTeach, teachClick: teachClick, saveTeach: saveTeach, cancelTeach: cancelTeach, ioSlots: ioSlots
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
