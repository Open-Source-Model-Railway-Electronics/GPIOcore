// NX editor - user interface: drawing, simulation, route editing, files and board link.
(function () {
  'use strict';
  var NX = window.NX, P = NX.PROTO, C = NX.COLORS;
  var STORE_KEY = 'nx-editor-autosave-v1';

  var st = {
    layout: NX.newLayout(24, 14),
    routes: [], notes: [], suppressed: [],
    mode: 'edit',            // 'edit' = drawing, 'sim' = simulation
    tool: 'select',          // 'select', 'erase' or a tile type
    toolRot: 0,
    selected: null, hover: null, cs: 36,
    painting: false, paintChanged: false, lastPaint: null,
    addrState: {},           // simulated switch positions by address
    held: null,              // button number held in the simulation
    flash: null,             // {path, until} route shown after it was set
    preview: null,           // path shown while hovering a route in the list
    edit: null,              // route being edited: {orig, k1, k2, entries}
    link: null, client: null, mock: null, busy: false
  };
  var canvas;

  function $(id) { return document.getElementById(id); }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function sameCell(a, b) { return !!a && !!b && a.x === b.x && a.y === b.y; }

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

  function log(msg, cls) {
    var box = $('log'), t = new Date();
    var line = el('div', cls, pad(t.getHours()) + ':' + pad(t.getMinutes()) + ':' + pad(t.getSeconds()) + '  ' + msg);
    box.appendChild(line);
    while (box.childNodes.length > 300) box.removeChild(box.firstChild);
    box.scrollTop = box.scrollHeight;
  }

  function status(msg, cls) {
    var s = $('status');
    s.textContent = msg || '';
    s.className = cls || '';
  }

  function routeName(r) { return r.k2 === P.NA ? r.k1 + ' (alleen)' : r.k1 + ' → ' + r.k2; }
  function entriesText(r) {
    if (!r.entries.length) return '(geen wissels)';
    return r.entries.map(function (e) { return (e.signal ? 'S' : 'W') + e.addr + '=' + e.value; }).join('  ');
  }

  // ---------- drawing ----------

  function render() {
    var addrState = st.addrState, record = null;
    if (st.edit) {
      addrState = {}; record = {};
      st.edit.entries.forEach(function (e) { addrState[e.addr] = e.value; record[e.addr] = true; });
    }
    var drawing = st.mode === 'edit' && !st.edit;
    var highlight = null;
    if (st.preview) highlight = { path: st.preview, color: C.preview };
    else if (st.flash && st.flash.until > Date.now()) highlight = { path: st.flash.path, color: C.route };
    NX.render(canvas, {
      layout: st.layout, cs: st.cs, mode: st.mode, addrState: addrState, recordAddrs: record,
      held: st.held, highlight: highlight,
      selected: drawing ? st.selected : null,
      hover: drawing ? st.hover : null,
      ghost: drawing && NX.TILE_TYPES[st.tool] ? { type: st.tool, rot: st.toolRot } : null
    });
  }

  // Call after every change of the plan: recomputes routes, saves and redraws.
  function layoutChanged() {
    var res = NX.generateRoutes(st.layout, st.routes, st.suppressed);
    st.routes = res.routes; st.notes = res.notes;
    autosave();
    renderProps(); renderRoutes(); render();
  }

  // ---------- palette ----------

  function renderPalette() {
    var box = $('palette');
    box.innerHTML = '';
    var tools = [{ id: 'select', label: 'Selecteer', glyph: '↖' }, { id: 'erase', label: 'Gum', glyph: '⌫' }]
      .concat(NX.TILE_ORDER.map(function (t) { return { id: t, label: NX.TILE_TYPES[t].label }; }));
    tools.forEach(function (tool) {
      var b = button('', function () { setTool(tool.id); }, 'tool' + (st.tool === tool.id ? ' on' : ''), tool.label);
      if (tool.glyph) b.appendChild(el('span', 'glyph', tool.glyph));
      else { var c = document.createElement('canvas'); NX.drawIcon(c, tool.id, st.toolRot); b.appendChild(c); }
      b.appendChild(el('span', null, tool.label));
      box.appendChild(b);
    });
    $('toolRot').textContent = (st.toolRot * 45) + '°';
  }

  function setTool(id) {
    st.tool = id;
    if (st.mode !== 'edit') setMode('edit');
    renderPalette(); render();
  }

  function rotateTool(step) {
    st.toolRot = (st.toolRot + step + 8) % 8;
    renderPalette(); render();
  }

  // ---------- modes ----------

  function setMode(m) {
    st.mode = m; st.held = null; st.painting = false;
    document.body.classList.toggle('sim', m === 'sim');
    $('modeEdit').classList.toggle('on', m === 'edit');
    $('modeSim').classList.toggle('on', m === 'sim');
    renderProps(); render();
  }

  // ---------- canvas input ----------

  function cellAt(ev) {
    var r = canvas.getBoundingClientRect();
    var x = Math.floor((ev.clientX - r.left) / st.cs), y = Math.floor((ev.clientY - r.top) / st.cs);
    if (x < 0 || y < 0 || x >= st.layout.w || y >= st.layout.h) return null;
    return { x: x, y: y };
  }

  function onMouseDown(ev) {
    var c = cellAt(ev);
    if (!c) return;
    if (ev.button === 2) { onRightClick(c); return; }
    if (ev.button !== 0) return;
    if (st.edit) { recordClick(c); return; }
    if (st.mode === 'sim') { simClick(c); return; }
    st.painting = true; st.paintChanged = false;
    editAt(c, true);
  }

  function onMouseMove(ev) {
    var c = cellAt(ev), changed = !sameCell(c, st.hover) && !(c === null && st.hover === null);
    st.hover = c;
    if (st.painting && c && st.tool !== 'select' && !sameCell(c, st.lastPaint)) editAt(c, false);
    else if (changed) render();
  }

  function onMouseUp() {
    if (!st.painting) return;
    st.painting = false;
    if (st.paintChanged) { st.paintChanged = false; layoutChanged(); }
  }

  function editAt(c, first) {
    st.lastPaint = c;
    var t = NX.getTile(st.layout, c.x, c.y);
    if (st.tool === 'select') {
      st.selected = t ? c : null;
      renderProps(); render();
      return;
    }
    if (st.tool === 'erase') {
      if (t) {
        NX.removeTile(st.layout, c.x, c.y);
        if (sameCell(st.selected, c)) st.selected = null;
        st.paintChanged = true; render();
      }
      return;
    }
    if (first && t && t.type === st.tool && t.rot === st.toolRot) {
      st.selected = c; renderProps(); render();
      return;
    }
    NX.placeTile(st.layout, c.x, c.y, st.tool, st.toolRot);
    st.selected = c; st.paintChanged = true;
    renderProps(); render();
  }

  function onRightClick(c) {
    if (st.mode !== 'edit' || st.edit) return;
    var t = NX.getTile(st.layout, c.x, c.y);
    if (t) { t.rot = (t.rot + 1) % 8; st.selected = c; layoutChanged(); }
    else rotateTool(1);
  }

  function rotateSelected(step) {
    var t = st.selected && NX.getTile(st.layout, st.selected.x, st.selected.y);
    if (!t) return false;
    t.rot = (t.rot + step + 8) % 8;
    layoutChanged();
    return true;
  }

  function deleteSelected() {
    if (!st.selected || !NX.getTile(st.layout, st.selected.x, st.selected.y)) return;
    NX.removeTile(st.layout, st.selected.x, st.selected.y);
    st.selected = null;
    layoutChanged();
  }

  function onKey(ev) {
    var tag = (ev.target && ev.target.tagName) || '';
    if (tag === 'INPUT' || tag === 'SELECT' || tag === 'TEXTAREA') return;
    if (ev.key === 'Escape') {
      if (st.edit) { cancelEdit(); return; }
      if (st.held != null) { st.held = null; log('Knop losgelaten'); render(); return; }
      st.selected = null; setTool('select'); renderProps();
      return;
    }
    if (st.mode !== 'edit' || st.edit) return;
    if (ev.key === 'r' || ev.key === 'R') {
      var step = ev.shiftKey ? -1 : 1;
      if (!rotateSelected(step)) rotateTool(step);
      ev.preventDefault();
    } else if (ev.key === 'Delete' || ev.key === 'Backspace') {
      deleteSelected(); ev.preventDefault();
    }
  }

  // ---------- simulation ----------

  function val(addr) { return st.addrState[addr] || 0; }

  function simClick(c) {
    var t = NX.getTile(st.layout, c.x, c.y);
    if (!t) return;
    if (t.type === 'button') { if (t.button != null) pressButton(t.button); return; }
    if (NX.isSwitch(t)) { toggleSwitch(t); render(); }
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
    r.entries.forEach(function (e) { if (!e.signal) st.addrState[e.addr] = e.value; });
    st.flash = { path: r.path, until: Date.now() + 1800 };
    log((source ? source + ': ' : '') + 'route ' + routeName(r) + ' gesteld · ' + entriesText(r), 'ok');
    status('Route ' + routeName(r) + ' gesteld', 'ok');
    render();
    setTimeout(render, 1850);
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

  function renderProps() {
    var box = $('props');
    box.innerHTML = '';
    if (st.mode === 'sim') {
      box.appendChild(el('div', 'hint', 'Simulatie: klik een knop (die blijft vastgehouden) en daarna een tweede knop om de route te stellen. ' +
        'Klik dezelfde knop nog eens voor een enkele-knop-route. Klik op een wissel om hem met de hand om te zetten. Esc laat een knop los.'));
      return;
    }
    var t = st.selected && NX.getTile(st.layout, st.selected.x, st.selected.y);
    if (!t) {
      box.appendChild(el('div', 'hint', 'Kies links een onderdeel en klik of sleep in het raster. ' +
        'Rechtermuisknop of R draait 45° (Shift+R terug). Delete verwijdert. Met Selecteer kies je een vak om adressen of knopnummers te wijzigen.'));
      return;
    }
    var def = NX.tileDef(t);
    var title = el('div', 'prop-title', def.label + ' ');
    title.appendChild(el('span', 'muted', '(vak ' + t.x + ',' + t.y + ')'));
    box.appendChild(title);

    var rot = el('div', 'row');
    rot.appendChild(el('label', null, 'Draaiing'));
    rot.appendChild(button('⟲', function () { rotateSelected(-1); }, 'icon', 'Draai 45° terug'));
    rot.appendChild(el('span', null, (t.rot * 45) + '°'));
    rot.appendChild(button('⟳', function () { rotateSelected(1); }, 'icon', 'Draai 45°'));
    box.appendChild(rot);

    if (def.addrs >= 1) box.appendChild(numRow(def.addrs === 2 ? 'Adres A' : 'Adres', 'pAddr1', t.addr1, P.MIN_ADDR, P.MAX_ADDR));
    if (def.addrs >= 2) box.appendChild(numRow('Adres B', 'pAddr2', t.addr2, P.MIN_ADDR, P.MAX_ADDR));
    if (def.button) box.appendChild(numRow('Knopnummer', 'pBtn', t.button, P.MIN_BUTTON, P.MAX_BUTTON));
    if (t.type === 'dslip') {
      box.appendChild(el('div', 'hint', 'In de basisstand: adres A = linkerkant (0 = W-been, 1 = ZW-been), ' +
        'adres B = rechterkant (0 = O-been, 1 = NO-been).'));
    }
    if (def.addrs) box.appendChild(el('div', 'hint', 'Stand 0 = rechtdoor, 1 = afbuigend.'));

    var del = el('div', 'row');
    del.appendChild(button('Verwijderen', deleteSelected, 'danger'));
    box.appendChild(del);

    bindNumber('pAddr1', function (v) { t.addr1 = v; }, NX.validAddr, 'Adres moet tussen ' + P.MIN_ADDR + ' en ' + P.MAX_ADDR + ' liggen');
    bindNumber('pAddr2', function (v) { t.addr2 = v; }, NX.validAddr, 'Adres moet tussen ' + P.MIN_ADDR + ' en ' + P.MAX_ADDR + ' liggen');
    bindNumber('pBtn', function (v) { t.button = v; }, NX.validButton, 'Knopnummer moet tussen ' + P.MIN_BUTTON + ' en ' + P.MAX_BUTTON + ' liggen (8 x 8 knoppen)');
  }

  function bindNumber(id, apply, valid, errText) {
    var inp = $(id);
    if (!inp) return;
    inp.addEventListener('change', function () {
      var v = NX.toInt(inp.value);
      if (!valid(v)) { status(errText, 'err'); renderProps(); return; }
      apply(v); status('');
      layoutChanged();
    });
  }

  // ---------- routes panel ----------

  function renderRoutes() {
    var box = $('routes');
    box.innerHTML = '';
    if (st.edit) { renderRouteEditor(box); return; }

    var head = el('div', 'routes-head');
    head.appendChild(el('b', null, st.routes.length + (st.routes.length === 1 ? ' route' : ' routes')));
    head.appendChild(button('+ Nieuwe route', startNewRoute, null, 'Handmatige route, ook voor één knop'));
    box.appendChild(head);
    st.notes.forEach(function (n) { box.appendChild(el('div', 'warn', '⚠ ' + n)); });
    if (st.suppressed.length) {
      var s = el('div', 'muted small', st.suppressed.length + ' verborgen automatische route(s) ');
      s.appendChild(button('herstellen', function () { st.suppressed = []; layoutChanged(); }, 'link'));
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
      top.appendChild(button('▶', function () { applyRoute(r, 'Test'); }, 'icon', 'Stel deze route in'));
      top.appendChild(button('✎', function () { startEditRoute(r); }, 'icon', 'Route bewerken'));
      top.appendChild(button('✕', function () { deleteRoute(r); }, 'icon', r.auto ? 'Automatische route verbergen' : 'Route verwijderen'));
      row.appendChild(top);
      row.appendChild(el('div', 'route-entries', entriesText(r)));
      (r.warnings || []).forEach(function (w) { row.appendChild(el('div', 'warn', '⚠ ' + w)); });
      row.addEventListener('mouseenter', function () { if (r.path) { st.preview = r.path; render(); } });
      row.addEventListener('mouseleave', function () { if (st.preview) { st.preview = null; render(); } });
      box.appendChild(row);
    });
  }

  function deleteRoute(r) {
    if (r.auto) {
      st.suppressed.push(NX.routeKey(r.k1, r.k2));
      log('Automatische route ' + routeName(r) + ' verborgen');
    } else {
      st.routes = st.routes.filter(function (x) { return x !== r; });
      log('Route ' + routeName(r) + ' verwijderd');
    }
    st.preview = null;
    layoutChanged();
  }

  function buttonNumbers() {
    var seen = {}, out = [];
    NX.buttonTiles(st.layout).forEach(function (t) { if (!seen[t.button]) { seen[t.button] = true; out.push(t.button); } });
    return out;
  }

  function startNewRoute() {
    var nums = buttonNumbers();
    st.edit = { orig: null, k1: nums.length ? nums[0] : 1, k2: P.NA, entries: [] };
    st.preview = null;
    renderRoutes(); render();
  }

  function startEditRoute(r) {
    st.edit = {
      orig: r, k1: r.k1, k2: r.k2,
      entries: r.entries.map(function (e) { return { addr: e.addr, value: e.value, signal: !!e.signal }; })
    };
    st.preview = null;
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

    box.appendChild(el('div', 'hint', 'Klik in het plan op een wissel om hem toe te voegen en om te zetten (0 → 1 → weg). ' +
      'Oranje wissels horen bij deze route.'));

    var table = el('table', 'entries');
    var hr = el('tr');
    ['Adres', 'Stand', ''].forEach(function (h) { hr.appendChild(el('th', null, h)); });
    table.appendChild(hr);
    E.entries.forEach(function (e, i) {
      var tr = el('tr');
      var a = document.createElement('input'); a.type = 'number'; a.min = P.MIN_ADDR; a.max = P.MAX_ADDR; a.value = e.addr;
      a.addEventListener('change', function () { e.addr = NX.toInt(a.value); render(); });
      var v = document.createElement('input'); v.type = 'number'; v.min = 0; v.max = 255; v.value = e.value;
      v.addEventListener('change', function () { e.value = NX.toInt(v.value); render(); });
      var td1 = el('td'), td2 = el('td'), td3 = el('td');
      td1.appendChild(a); td2.appendChild(v);
      td3.appendChild(button('✕', function () { E.entries.splice(i, 1); renderRoutes(); render(); }, 'icon', 'Weghalen'));
      tr.appendChild(td1); tr.appendChild(td2); tr.appendChild(td3);
      table.appendChild(tr);
    });
    box.appendChild(table);
    box.appendChild(el('div', 'muted small', E.entries.length + ' / ' + P.MAX_ENTRIES + ' wissels'));

    var acts = el('div', 'row');
    acts.appendChild(button('+ Adres', function () { E.entries.push({ addr: 0, value: 0, signal: false }); renderRoutes(); }, null, 'Wissel toevoegen die niet in het plan staat'));
    acts.appendChild(button('Opslaan', saveEdit, 'primary'));
    acts.appendChild(button('Annuleren', cancelEdit));
    box.appendChild(acts);
  }

  // Click on a switch while editing a route: not in route -> 0 -> 1 -> removed.
  function recordClick(c) {
    var t = NX.getTile(st.layout, c.x, c.y);
    if (!t || !NX.isSwitch(t)) return;
    var E = st.edit;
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
    else if (E.entries.length > P.MAX_ENTRIES) err = 'Maximaal ' + P.MAX_ENTRIES + ' wissels per route';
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
    st.routes = st.routes.filter(function (r) { return r !== E.orig && !(r.k1 === E.k1 && r.k2 === E.k2); });
    var route = { k1: E.k1, k2: E.k2, auto: false, entries: E.entries, path: keepPath, warnings: [] };
    st.routes.push(route);
    var key = NX.routeKey(E.k1, E.k2);
    st.suppressed = st.suppressed.filter(function (k) { return k !== key; });
    st.edit = null;
    log('Route ' + routeName(route) + ' opgeslagen (hand)');
    status('Route ' + routeName(route) + ' opgeslagen', 'ok');
    layoutChanged();
  }

  // ---------- files ----------

  function serializePlan() {
    var lay = NX.layoutToJSON(st.layout);
    return {
      format: 'nx-editor', version: NX.FILE_VERSION,
      grid: lay.grid, tiles: lay.tiles,
      routes: st.routes.map(NX.routeToJSON),
      suppressed: st.suppressed.slice()
    };
  }

  // Loads a plan; only manual routes are taken over, automatic ones are recomputed.
  function loadPlan(obj) {
    var layout = NX.layoutFromJSON(obj), routes = [];
    (obj.routes || []).forEach(function (r) {
      if (r && r.auto === false) routes.push(NX.routeFromJSON(r));
    });
    st.layout = layout; st.routes = routes;
    st.suppressed = Array.isArray(obj.suppressed) ? obj.suppressed.filter(function (s) { return typeof s === 'string'; }) : [];
    st.selected = null; st.held = null; st.addrState = {}; st.edit = null; st.preview = null; st.flash = null;
    $('gridW').value = layout.w; $('gridH').value = layout.h;
    layoutChanged();
  }

  function autosave() {
    try { localStorage.setItem(STORE_KEY, JSON.stringify(serializePlan())); } catch (e) { /* storage unavailable */ }
  }

  function saveFile() {
    var blob = new Blob([JSON.stringify(serializePlan(), null, 2)], { type: 'application/json' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = 'railplan.json';
    document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
    log('Plan opgeslagen als railplan.json');
  }

  function openFile(file) {
    var reader = new FileReader();
    reader.onload = function () {
      try {
        loadPlan(JSON.parse(reader.result));
        log('Plan geopend: ' + file.name, 'ok'); status('Plan geopend: ' + file.name, 'ok');
      } catch (e) {
        log('Openen mislukt: ' + e.message, 'err'); status('Openen mislukt: ' + e.message, 'err');
      }
    };
    reader.readAsText(file);
  }

  function newPlan() {
    if (NX.allTiles(st.layout).length && !confirm('Huidig plan wissen?')) return;
    loadPlan({ format: 'nx-editor', version: 1, grid: { w: 24, h: 14 }, tiles: [], routes: [] });
    log('Nieuw plan');
  }

  function loadExample() {
    if (NX.allTiles(st.layout).length && !confirm('Huidig plan vervangen door het voorbeeld?')) return;
    loadPlan(NX.EXAMPLE);
    log('Voorbeeldplan geladen');
  }

  function applyGrid() {
    var w = NX.toInt($('gridW').value), h = NX.toInt($('gridH').value);
    if (!(w >= 4 && w <= 120 && h >= 4 && h <= 120)) { status('Raster moet tussen 4 en 120 vakken liggen', 'err'); return; }
    var outside = NX.allTiles(st.layout).filter(function (t) { return t.x >= w || t.y >= h; }).length;
    if (outside && !confirm(outside + ' onderdelen vallen buiten het nieuwe raster en worden verwijderd. Doorgaan?')) return;
    NX.resizeLayout(st.layout, w, h);
    if (st.selected && (st.selected.x >= w || st.selected.y >= h)) st.selected = null;
    layoutChanged();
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

  // Routes read back that equal a computed route stay automatic; others become manual.
  async function downloadFromBoard() {
    if (!st.client || st.busy) return;
    setBusy(true);
    try {
      var routes = await st.client.download(function (i, n) { status('Lezen… ' + i + ' / ' + n); });
      if (!confirm(routes.length + ' routes gelezen. Huidige routes vervangen door die van het board?')) {
        status('Lezen afgebroken');
        return;
      }
      var gen = NX.generateRoutes(st.layout, [], []).routes, manual = [], suppressed = [];
      routes.forEach(function (r) {
        var g = NX.findRoute(gen, r.k1, r.k2);
        if (!(g && NX.sameEntries(g, r))) manual.push(r);
      });
      gen.forEach(function (g) {
        if (!NX.findRoute(routes, g.k1, g.k2)) suppressed.push(NX.routeKey(g.k1, g.k2));
      });
      st.routes = manual; st.suppressed = suppressed;
      layoutChanged();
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
    canvas.addEventListener('mousedown', onMouseDown);
    canvas.addEventListener('mousemove', onMouseMove);
    canvas.addEventListener('mouseleave', function () { if (st.hover) { st.hover = null; render(); } });
    canvas.addEventListener('contextmenu', function (ev) { ev.preventDefault(); });
    window.addEventListener('mouseup', onMouseUp);
    window.addEventListener('keydown', onKey);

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
    $('btnZoomIn').addEventListener('click', function () { zoom(6); });
    $('btnZoomOut').addEventListener('click', function () { zoom(-6); });
    $('btnRotL').addEventListener('click', function () { rotateTool(-1); });
    $('btnRotR').addEventListener('click', function () { rotateTool(1); });
    $('btnGrid').addEventListener('click', applyGrid);
    $('btnUsb').addEventListener('click', function () { connect(false); });
    $('btnMock').addEventListener('click', function () { connect(true); });
    $('btnDisconnect').addEventListener('click', disconnect);
    $('btnWrite').addEventListener('click', upload);
    $('btnRead').addEventListener('click', downloadFromBoard);
    $('btnClearLog').addEventListener('click', function () { $('log').innerHTML = ''; });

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
    pressButton: pressButton, setMode: setMode, setTool: setTool, connect: connect, disconnect: disconnect,
    upload: upload, downloadFromBoard: downloadFromBoard, startEditRoute: startEditRoute, saveEdit: saveEdit
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
