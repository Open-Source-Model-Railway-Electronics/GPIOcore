// NX editor - canvas drawing of the track plan.
(function () {
  'use strict';
  var NX = window.NX;

  var C = NX.COLORS = {
    bg: '#14181d', grid: '#232a33', gridSim: '#181d23', track: '#e6e9ee', dim: '#4b535e',
    route: '#35d07f', preview: '#5fa8ff', held: '#ffd23f', button: '#2f6fd6',
    select: '#ff9f1c', hover: '#3a4552', label: '#8fa3b8', record: '#ff9f1c',
    open: '#ff5a5a', ok: '#35d07f', bad: '#ff5a5a', rubber: '#5fa8ff', routebtn: '#7c3aed', teach: '#ffd23f'
  };

  // Pixel position of an edge point (d = 0..7) or of the cell centre (d < 0).
  function pt(x, y, d, cs) {
    if (d < 0) return [(x + 0.5) * cs, (y + 0.5) * cs];
    return [(x + 0.5 + NX.DX[d] * 0.5) * cs, (y + 0.5 + NX.DY[d] * 0.5) * cs];
  }

  // Track piece from edge point a via the cell centre to edge point b.
  // Two ends a quarter turn apart (the small bend) are joined straight, not via the centre.
  function seg(ctx, x, y, a, b, cs) {
    var p = pt(x, y, a, cs), c = pt(x, y, -1, cs), q = pt(x, y, b, cs), turn = (a - b + 8) % 8;
    ctx.beginPath();
    ctx.moveTo(p[0], p[1]);
    if (turn !== 2 && turn !== 6) ctx.lineTo(c[0], c[1]);
    ctx.lineTo(q[0], q[1]);
    ctx.stroke();
  }

  function trackWidth(cs) { return Math.max(2, cs * 0.13); }

  // Rails of one tile; a switch shows its active path bright and the others dim.
  NX.drawTileTrack = function (ctx, t, cs, o) {
    var paths = NX.tilePaths(t), lw = trackWidth(cs);
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    if (NX.isSwitch(t)) {
      var state = (o && o.addrState) || {};
      var active = paths.filter(function (p) { return NX.pathActive(t, p, state); });
      ctx.strokeStyle = C.dim; ctx.lineWidth = lw * 0.75;
      paths.forEach(function (p) { if (active.indexOf(p) < 0) seg(ctx, t.x, t.y, p.a, p.b, cs); });
      var inRecord = o && o.record && (o.record[t.addr1] || (t.addr2 != null && o.record[t.addr2]));
      ctx.strokeStyle = inRecord ? C.record : C.track; ctx.lineWidth = lw;
      active.forEach(function (p) { seg(ctx, t.x, t.y, p.a, p.b, cs); });
    } else {
      ctx.strokeStyle = C.track; ctx.lineWidth = lw;
      paths.forEach(function (p) { seg(ctx, t.x, t.y, p.a, p.b, cs); });
    }
    if (t.type === 'end') {
      var e = (6 + (t.rot || 0)) % 8, a = pt(t.x, t.y, e, cs), c = pt(t.x, t.y, -1, cs);
      ctx.strokeStyle = C.track; ctx.lineWidth = lw;
      ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(c[0], c[1]); ctx.stroke();
    }
  };

  // Things drawn on top of the rails: buffer bars, button circles, address labels.
  NX.drawTileDeco = function (ctx, t, cs, o) {
    if (t.type === 'end') {
      var e = (6 + (t.rot || 0)) % 8, c = pt(t.x, t.y, -1, cs), q = (e + 2) % 8;
      var px = NX.DX[q], py = NX.DY[q], len = Math.sqrt(px * px + py * py), r = cs * 0.28;
      ctx.strokeStyle = C.track; ctx.lineWidth = trackWidth(cs) * 1.2; ctx.lineCap = 'butt';
      ctx.beginPath();
      ctx.moveTo(c[0] - px / len * r, c[1] - py / len * r);
      ctx.lineTo(c[0] + px / len * r, c[1] + py / len * r);
      ctx.stroke();
      ctx.lineCap = 'round';
    }
    if (t.type === 'button') {
      var m = pt(t.x, t.y, -1, cs), held = o && o.held != null && o.held === t.button;
      var label = t.button == null ? '?' : String(t.button);
      ctx.beginPath(); ctx.arc(m[0], m[1], cs * 0.31, 0, Math.PI * 2);
      ctx.fillStyle = held ? C.held : C.button; ctx.fill();
      ctx.lineWidth = Math.max(1.5, cs * 0.05); ctx.strokeStyle = C.track; ctx.stroke();
      ctx.fillStyle = held ? '#14181d' : '#ffffff';
      ctx.font = 'bold ' + Math.round(cs * (label.length > 2 ? 0.25 : 0.32)) + 'px system-ui, sans-serif';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(label, m[0], m[1] + 0.5);
    }
    if (t.type === 'signal') drawSignal(ctx, t, cs, o);
    if (t.type === 'routebtn') {                         // panel push button R1-R16 (IOcore), not on the track
      var q = cs * 0.14, w = cs - 2 * q, teaching = o && o.teach && o.teach.x === t.x && o.teach.y === t.y;
      var lit = o && o.litRoute != null && o.litRoute === t.rnum;
      ctx.fillStyle = teaching || lit ? C.teach : C.routebtn;
      ctx.strokeStyle = C.track; ctx.lineWidth = Math.max(1.5, cs * 0.05);
      ctx.beginPath();
      if (ctx.roundRect) ctx.roundRect(t.x * cs + q, t.y * cs + q, w, w, cs * 0.12); else ctx.rect(t.x * cs + q, t.y * cs + q, w, w);
      ctx.fill(); ctx.stroke();
      var txt = t.rnum == null ? 'R?' : 'R' + t.rnum, c2 = pt(t.x, t.y, -1, cs);
      ctx.fillStyle = teaching || lit ? '#14181d' : '#ffffff';
      ctx.font = 'bold ' + Math.round(cs * (txt.length > 2 ? 0.27 : 0.32)) + 'px system-ui, sans-serif';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(txt, c2[0], c2[1] + 0.5);
    }
    if (o && o.labels && t.type === 'signal') {
      ctx.font = Math.round(cs * 0.25) + 'px system-ui, sans-serif';
      ctx.textAlign = 'left'; ctx.textBaseline = 'top'; ctx.fillStyle = C.label;
      ctx.fillText('S' + (t.addr1 == null ? '?' : t.addr1), t.x * cs + 2, t.y * cs + 1);
    }
    if (o && o.labels && NX.isSwitch(t)) {
      var txt = (t.addr1 == null ? '?' : t.addr1) +
        (t.type === 'dslip' ? '/' + (t.addr2 == null ? '?' : t.addr2) : '');
      ctx.font = Math.round(cs * 0.25) + 'px system-ui, sans-serif';
      ctx.textAlign = 'left'; ctx.textBaseline = 'top'; ctx.fillStyle = C.label;
      ctx.fillText(txt, t.x * cs + 2, t.y * cs + 1);
    }
  };

  // A signal: a small arrow on the track for the direction it applies to, and the signal head on the
  // right-hand side of that direction. In the simulation the lamps show the aspect (default: lamp A).
  function drawSignal(ctx, t, cs, o) {
    var d = NX.signalTravelDir(t), side = (d + 2) % 8, m = pt(t.x, t.y, -1, cs);
    var ux = NX.DX[d], uy = NX.DY[d], ul = Math.sqrt(ux * ux + uy * uy); ux /= ul; uy /= ul;
    var sx = NX.DX[side], sy = NX.DY[side], sl = Math.sqrt(sx * sx + sy * sy); sx /= sl; sy /= sl;
    var a = cs * 0.13;                                   // arrow on the track
    ctx.fillStyle = C.track;
    ctx.beginPath();
    ctx.moveTo(m[0] + ux * a * 1.3, m[1] + uy * a * 1.3);
    ctx.lineTo(m[0] - ux * a + sx * a, m[1] - uy * a + sy * a);
    ctx.lineTo(m[0] - ux * a - sx * a, m[1] - uy * a - sy * a);
    ctx.closePath(); ctx.fill();
    var colors = t.colors || NX.signalDefaults(3).colors, r = cs * 0.075, present = [];
    for (var i = 0; i < 4; i++) if (colors[i]) present.push(i);
    var hx = m[0] + sx * cs * 0.3, hy = m[1] + sy * cs * 0.3;   // head, lamps along the travel direction
    var len = (present.length - 1) * r * 2.3;
    ctx.strokeStyle = C.track; ctx.lineWidth = Math.max(1, cs * 0.035);
    ctx.beginPath(); ctx.moveTo(m[0] + sx * cs * 0.12, m[1] + sy * cs * 0.12); ctx.lineTo(hx, hy); ctx.stroke();
    // in the simulation a signal that was never set shows stop (lamp D, red)
    var aspect = o && o.addrState && o.addrState[t.addr1] != null ? o.addrState[t.addr1] : (o && o.sim ? NX.STOP_ASPECT : null);
    var blinkOn = Math.floor(Date.now() / 500) % 2 === 0;
    for (var j = 0; j < present.length; j++) {
      var k = present[j], off = -len / 2 + j * r * 2.3, lx = hx - ux * off, ly = hy - uy * off;
      var state = aspect == null ? 1 : NX.lampState(aspect, k);
      ctx.beginPath(); ctx.arc(lx, ly, r, 0, Math.PI * 2);
      ctx.fillStyle = '#05070a'; ctx.fill();
      var lit = aspect == null ? 0.45 : (state === 1 || (state === 2 && blinkOn)) ? 1 : 0.12;
      ctx.globalAlpha = lit; ctx.fillStyle = NX.LAMP_COLORS[colors[k]] || '#888';
      ctx.beginPath(); ctx.arc(lx, ly, r * 0.8, 0, Math.PI * 2); ctx.fill();
      ctx.globalAlpha = 1;
    }
  }

  NX.drawTile = function (ctx, t, cs, o) {
    NX.drawTileTrack(ctx, t, cs, o);
    NX.drawTileDeco(ctx, t, cs, o);
  };

  function drawHighlight(ctx, layout, path, cs, color) {
    ctx.strokeStyle = color; ctx.lineWidth = trackWidth(cs) * 1.15;
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    path.forEach(function (n) {
      var t = NX.getTile(layout, n.x, n.y);
      if (!t) return;
      if (n.entry < 0 || n.exit < 0) {
        NX.tilePaths(t).forEach(function (p) { seg(ctx, t.x, t.y, p.a, p.b, cs); });
      } else {
        seg(ctx, n.x, n.y, n.entry, n.exit, cs);
      }
    });
  }

  function cellRect(ctx, c, cs, color, w) {
    ctx.strokeStyle = color; ctx.lineWidth = w;
    ctx.strokeRect(c.x * cs + w / 2 + 0.5, c.y * cs + w / 2 + 0.5, cs - w - 1, cs - w - 1);
  }

  // Draws the whole plan. o: layout, cs, mode, addrState, recordAddrs, held,
  // highlight {path, color}, ghost {type, rot}, hover {x,y}, selected {x,y}.
  NX.render = function (canvas, o) {
    var L = o.layout, cs = o.cs, dpr = window.devicePixelRatio || 1;
    var W = L.w * cs, H = L.h * cs;
    if (canvas.width !== Math.round(W * dpr) || canvas.height !== Math.round(H * dpr)) {
      canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
      canvas.style.width = W + 'px'; canvas.style.height = H + 'px';
    }
    var ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = C.bg; ctx.fillRect(0, 0, W, H);

    ctx.strokeStyle = o.mode === 'edit' ? C.grid : C.gridSim; ctx.lineWidth = 1;
    ctx.beginPath();
    for (var x = 0; x <= L.w; x++) { ctx.moveTo(x * cs + 0.5, 0); ctx.lineTo(x * cs + 0.5, H); }
    for (var y = 0; y <= L.h; y++) { ctx.moveTo(0, y * cs + 0.5); ctx.lineTo(W, y * cs + 0.5); }
    ctx.stroke();

    var tiles = NX.allTiles(L);
    var opt = { addrState: o.addrState, record: o.recordAddrs, held: o.held, labels: o.mode === 'edit', sim: o.mode === 'sim',
                teach: o.teach, litRoute: o.litRoute };
    tiles.forEach(function (t) { NX.drawTileTrack(ctx, t, cs, opt); });
    if (o.highlight && o.highlight.path) drawHighlight(ctx, L, o.highlight.path, cs, o.highlight.color);
    tiles.forEach(function (t) { NX.drawTileDeco(ctx, t, cs, opt); });

    if (o.openEnds) {                                    // track ends that connect to nothing
      ctx.fillStyle = C.open;
      o.openEnds.forEach(function (e) {
        var p = pt(e.x, e.y, e.d, cs);
        ctx.beginPath(); ctx.arc(p[0], p[1], Math.max(2.5, cs * 0.08), 0, Math.PI * 2); ctx.fill();
      });
    }
    (o.selection || []).forEach(function (c) { cellRect(ctx, c, cs, C.select, 2); });
    if (o.rubber) {
      var r = o.rubber;
      ctx.strokeStyle = C.rubber; ctx.lineWidth = 1.5; ctx.setLineDash([5, 4]);
      ctx.strokeRect(r.x0 * cs + 1, r.y0 * cs + 1, (r.x1 - r.x0 + 1) * cs - 2, (r.y1 - r.y0 + 1) * cs - 2);
      ctx.setLineDash([]);
    }
    if (o.ghosts && o.ghosts.tiles.length) {             // what is being dragged or pasted
      ctx.save(); ctx.globalAlpha = 0.55;
      o.ghosts.tiles.forEach(function (g) { NX.drawTile(ctx, g, cs, { addrState: {}, labels: false }); });
      ctx.restore();
      o.ghosts.tiles.forEach(function (g) { cellRect(ctx, g, cs, o.ghosts.ok ? C.ok : C.bad, 2); });
    }
    if (o.hover && !(o.ghosts && o.ghosts.tiles.length)) cellRect(ctx, o.hover, cs, C.hover, 1);
  };

  // Small preview of a tile type for the palette.
  NX.drawIcon = function (canvas, type, rot) {
    var s = 34, dpr = window.devicePixelRatio || 1;
    canvas.width = s * dpr; canvas.height = s * dpr;
    canvas.style.width = s + 'px'; canvas.style.height = s + 'px';
    var ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = C.bg; ctx.fillRect(0, 0, s, s);
    NX.drawTile(ctx, { x: 0, y: 0, type: type, rot: rot || 0, button: 1 }, s, { addrState: {} });
  };
})();
