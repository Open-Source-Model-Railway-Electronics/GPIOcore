// NX editor - automatic tests for model, routes, protocol and the test board.
(function () {
  'use strict';
  var NX = window.NX, P = NX.PROTO, results = [];

  function eq(actual, expected, what) {
    var a = JSON.stringify(actual), e = JSON.stringify(expected);
    if (a !== e) throw new Error((what ? what + ': ' : '') + 'verwacht ' + e + ', kreeg ' + a);
  }
  function ok(cond, what) { if (!cond) throw new Error(what || 'voorwaarde niet waar'); }

  async function test(name, fn) {
    try { await fn(); results.push({ name: name, pass: true }); }
    catch (e) { results.push({ name: name, pass: false, msg: e.message }); }
  }

  function exampleRoutes() {
    var layout = NX.layoutFromJSON(NX.EXAMPLE);
    var manual = NX.EXAMPLE.routes.filter(function (r) { return r.auto === false; }).map(NX.routeFromJSON);
    return { layout: layout, res: NX.generateRoutes(layout, manual, []) };
  }
  function entriesOf(routes, k1, k2) {
    var r = NX.findRoute(routes, k1, k2);
    return r ? r.entries.map(function (e) { return [e.addr, e.value]; }) : null;
  }

  async function run() {
    await test('Rotatie van aansluitpunten', function () {
      eq(NX.tileEnds({ type: 'straight', rot: 2 }).sort(), [0, 4], 'recht 90°');
      eq(NX.tileEnds({ type: 'straight', rot: 1 }).sort(), [3, 7], 'recht 45°');
      eq(NX.tileEnds({ type: 'turnoutL', rot: 4 }).sort(), [2, 5, 6], 'wissel links 180°');
      eq(NX.tileEnds({ type: 'end', rot: 4 }), [2], 'stootjuk 180°');
      eq(NX.tileEnds({ type: 'dslip', rot: 0 }).sort(), [1, 2, 5, 6], 'Engelse wissel');
    });

    await test('Voorbeeld: alle verwachte routes en wisselstanden', function () {
      var routes = exampleRoutes().res.routes;
      var expect = {
        '1>3': [[1, 0]], '3>1': [[1, 0]], '1>4': [[1, 1]], '4>1': [[1, 1]],
        '3>2': [[2, 0]], '2>3': [[2, 0]], '4>2': [[2, 1]], '2>4': [[2, 1]],
        '5>6': [[3, 0], [4, 0]], '6>5': [[3, 0], [4, 0]],
        '5>8': [[3, 0], [4, 1]], '8>5': [[3, 0], [4, 1]],
        '7>6': [[3, 1], [4, 0]], '6>7': [[3, 1], [4, 0]],
        '7>8': [[3, 1], [4, 1]], '8>7': [[3, 1], [4, 1]],
        '3>255': [[1, 0], [2, 0]]
      };
      Object.keys(expect).forEach(function (k) {
        var p = k.split('>').map(Number);
        eq(entriesOf(routes, p[0], p[1]), expect[k], 'route ' + k);
      });
      eq(routes.length, Object.keys(expect).length, 'aantal routes');
    });

    await test('Routes gaan niet door een andere knop', function () {
      var routes = exampleRoutes().res.routes;
      ok(!NX.findRoute(routes, 1, 2), '1 → 2 mag niet bestaan (knop 3/4 ertussen)');
      ok(!NX.findRoute(routes, 3, 4), '3 → 4 mag niet bestaan');
      ok(!NX.findRoute(routes, 5, 7), '5 → 7 mag niet bestaan (andere kant van de Engelse wissel)');
    });

    await test('Automatische route heeft een pad van knop tot knop', function () {
      var r = NX.findRoute(exampleRoutes().res.routes, 1, 4);
      ok(r.auto, 'auto');
      eq([r.path[0].x, r.path[0].y], [1, 3], 'begin');
      eq([r.path[r.path.length - 1].x, r.path[r.path.length - 1].y], [8, 4], 'einde');
    });

    await test('Handmatige route wint en verborgen route blijft weg', function () {
      var layout = NX.layoutFromJSON(NX.EXAMPLE);
      var manual = [{ k1: 1, k2: 3, auto: false, entries: [{ addr: 1, value: 1, signal: false }], path: null }];
      var res = NX.generateRoutes(layout, manual, ['3>1']);
      eq(entriesOf(res.routes, 1, 3), [[1, 1]], 'handmatig 1>3');
      ok(!NX.findRoute(res.routes, 3, 1), '3>1 verborgen');
    });

    await test('Bij twee mogelijke wegen wordt er één gekozen', function () {
      // Two equally long tracks between knop 1 and 2; the search takes the first (straight) one.
      var L = NX.newLayout(12, 6);
      NX.placeTile(L, 0, 1, 'button', 0).button = 1;
      NX.placeTile(L, 1, 1, 'turnoutR', 0).addr1 = 10;
      for (var x = 2; x <= 5; x++) NX.placeTile(L, x, 1, 'straight', 0);
      NX.placeTile(L, 6, 1, 'turnoutL', 4).addr1 = 11;  // common E, through W, diverge SW
      NX.placeTile(L, 7, 1, 'button', 0).button = 2;
      NX.placeTile(L, 2, 2, 'curve', 1);
      for (x = 3; x <= 4; x++) NX.placeTile(L, x, 2, 'straight', 0);
      NX.placeTile(L, 5, 2, 'curve', 0);
      var res = NX.generateRoutes(L, [], []);
      eq(entriesOf(res.routes, 1, 2), [[10, 0], [11, 0]], 'rechtdoor gekozen');
    });

    await test('Wissel zonder adres geeft een waarschuwing', function () {
      var L = NX.newLayout(6, 3);
      NX.placeTile(L, 0, 1, 'button', 0).button = 1;
      NX.placeTile(L, 1, 1, 'turnoutR', 0).addr1 = null;
      NX.placeTile(L, 2, 1, 'button', 0).button = 2;
      var r = NX.findRoute(NX.generateRoutes(L, [], []).routes, 1, 2);
      ok(r && r.warnings.length === 1, 'één waarschuwing');
    });

    await test('Frames zoals op IOcore (voorbeelden uit PROTOCOL.md)', function () {
      eq(NX.toHex(NX.encodeFrame(P.HELLO, [])), '90', 'HELLO zonder payload en zonder check');
      eq(NX.toHex(NX.encodeFrame(P.CLEAR_ROUTES, [0])), '81 00 81', 'CLEAR_ROUTES');
      var chunks = NX.encodeRouteChunks(0, { k1: 1, k2: 3, entries: [{ addr: 1, value: 0 }, { addr: 200, value: 1 }] });
      eq(chunks.length, 1, 'één bericht');
      // turnout 1 curved (editor 1 -> link 0), turnout 200 straight (editor 0 -> link 1)
      chunks = NX.encodeRouteChunks(0, { k1: 1, k2: 3, entries: [{ addr: 1, value: 1 }, { addr: 200, value: 0 }] });
      eq(NX.toHex(NX.encodeFrame(P.SET_ROUTE, chunks[0])), '8F 0D 00 00 01 03 02 00 00 01 00 00 C8 01 4A', 'SET_ROUTE');
    });

    await test('Route in stukken van 8 en terug', function () {
      var entries = [];
      for (var i = 0; i < 20; i++) entries.push({ addr: 1 + i * 12, value: i % 2, signal: i === 19 });
      entries[19].value = 200;                                       // a signal aspect
      var route = { k1: 64, k2: P.NA, entries: entries };
      var chunks = NX.encodeRouteChunks(5, route);
      eq(chunks.map(function (c) { return c[5]; }), [0, 8, 16], 'first = 0, 8, 16');
      var back = [];
      chunks.forEach(function (c) {
        var d = NX.decodeRouteChunk([c.length + 1].concat(c));
        eq([d.index, d.k1, d.k2, d.total], [5, 64, 255, 20], 'kop');
        back = back.concat(d.entries);
      });
      eq(back, entries, 'alle entries');
    });

    await test('Ongeldige routes worden geweigerd', function () {
      function throws(r, what) { var t = false; try { NX.encodeRouteChunks(0, r); } catch (e) { t = true; } ok(t, what); }
      var many = []; for (var i = 0; i < 21; i++) many.push({ addr: i + 1, value: 0 });
      throws({ k1: 1, k2: 2, entries: many }, '21 wissels');
      throws({ k1: 255, k2: 2, entries: [] }, 'startknop 255');
      throws({ k1: 65, k2: 2, entries: [] }, 'knop 65 (de matrix heeft er 64)');
      throws({ k1: 1, k2: 2, entries: [{ addr: 256, value: 0 }] }, 'adres 256');
      throws({ k1: 1, k2: 2, entries: [{ addr: 0, value: 0 }] }, 'adres 0');
      eq(NX.buttonPosition(10), { row: 1, col: 1 }, 'knop 10 = rij 1, kolom 1');
    });

    await test('Test-board: schrijven en teruglezen', async function () {
      var routes = exampleRoutes().res.routes, link = new NX.MockLink();
      routes.push({ k1: 9, k2: 10, entries: [], auto: false });            // a route without entries
      var long = { k1: 11, k2: 12, entries: [], auto: false };
      for (var i = 0; i < 20; i++) long.entries.push({ addr: 100 + i, value: i % 2, signal: false });
      routes.push(long);
      await link.open();
      var client = new NX.BoardClient(link);
      ok((await client.hello()).indexOf('NX-Controller v0.0.0') === 0, 'hello');
      eq(client.info.capacity, 496, 'capaciteit');
      await client.upload(routes);
      eq(link.count, routes.length, 'aantal routes');
      var back = await client.download();
      eq(back.map(function (r) { return [r.k1, r.k2, r.entries]; }),
        routes.map(function (r) { return [r.k1, r.k2 == null ? P.NA : r.k2, r.entries.map(function (e) { return { addr: e.addr, value: e.value, signal: !!e.signal }; })]; }),
        'teruggelezen routes');
    });

    await test('Test-board: NACK wordt opnieuw geprobeerd', async function () {
      var link = new NX.MockLink();
      await link.open();
      link.failNext = 2;
      await new NX.BoardClient(link).upload([{ k1: 1, k2: 2, entries: [] }]);
      eq(link.count, 1, 'na twee NACKs toch geschreven');
    });

    await test('Test-board: foute checksum geeft NACK 1', async function () {
      var link = new NX.MockLink();
      await link.open();
      await link.write(new Uint8Array([P.CLEAR_ROUTES, 0, 0x00]));
      eq([await link.q.readByte(200), await link.q.readByte(200)], [P.NACK, 1], 'NACK 1');
    });

    await test('Test-board: EEPROM-fout wordt gemeld', async function () {
      var link = new NX.MockLink(), events = [];
      link.storeError = 1;
      await link.open();
      var client = new NX.BoardClient(link, null, function (text) { events.push(text); });
      ok((await client.hello()).indexOf('EEPROM-FOUT') > 0, 'hello meldt de fout');
      ok(events.length === 1 && events[0].indexOf('0x50') > 0, 'ERROR-bericht: ' + events.join(' | '));
      var failed = false;
      try { await client.upload([{ k1: 1, k2: 2, entries: [] }]); } catch (e) { failed = e.message.indexOf('kan geen routes opslaan') >= 0; }
      ok(failed, 'schrijven wordt geweigerd');
    });

    await test('Test-board: een IOcore-decoder wordt herkend', async function () {
      var link = new NX.MockLink();
      link.notNx = true;
      await link.open();
      var msg = '';
      try { await new NX.BoardClient(link).hello(); } catch (e) { msg = e.message; }
      ok(msg.indexOf('geen NX-Controller') >= 0, msg);
    });

    await test('Test-board: knoppen indrukken geeft een melding', async function () {
      var link = new NX.MockLink(), events = [];
      await link.open();
      var client = new NX.BoardClient(link, null, function (text) { events.push(text); });
      await client.upload([{ k1: 1, k2: 3, entries: [{ addr: 1, value: 0 }] }]);
      link.press(1, 3);
      link.press(1, 4);
      await client.count();                                            // reads the events on the way
      eq(events, ['Knoppen 1 → 3: route gesteld', 'Knoppen 1 → 4: geen route'], 'meldingen');
    });

    // ---------- drawing helpers ----------

    function line(w, y, x0, x1) { var L = NX.newLayout(w, 6); for (var x = x0; x <= x1; x++) NX.placeTile(L, x, y, 'straight', 0); return L; }

    await test('Kopiëren en plakken geeft nieuwe nummers', function () {
      var L = NX.newLayout(20, 6);
      NX.placeTile(L, 1, 1, 'button', 0);                               // knop 1
      NX.placeTile(L, 2, 1, 'turnoutR', 0);                             // wissel 1
      NX.placeTile(L, 3, 1, 'signal', 0);                               // sein 2
      var clip = NX.copyTiles(L, ['1,1', '2,1', '3,1']);
      eq(clip.map(function (c) { return [c.dx, c.dy, c.type]; }), [[0, 0, 'button'], [1, 0, 'turnoutR'], [2, 0, 'signal']], 'klembord');
      ok(NX.canPlace(L, clip, 5, 3) && !NX.canPlace(L, clip, 0, 1) && !NX.canPlace(L, clip, 18, 1), 'past / past niet');
      var keys = NX.pasteTiles(L, clip, 5, 3);
      eq(keys, ['5,3', '6,3', '7,3'], 'plek');
      eq([NX.getTile(L, 5, 3).button, NX.getTile(L, 6, 3).addr1, NX.getTile(L, 7, 3).addr1], [2, 3, 4], 'nieuwe knop en adressen');
      eq(NX.lampCount(NX.getTile(L, 7, 3)), 3, 'sein met zijn lampen');
    });

    await test('Verplaatsen, ook over zichzelf, en niet op een bezet vak', function () {
      var L = line(10, 2, 1, 3);
      var keys = NX.moveTiles(L, ['1,2', '2,2', '3,2'], 1, 0);
      eq(keys, ['2,2', '3,2', '4,2'], 'een vak naar rechts (over zichzelf heen)');
      NX.placeTile(L, 6, 2, 'straight', 0);
      eq(NX.moveTiles(L, ['2,2', '3,2', '4,2'], 2, 0), null, 'op een bezet vak: niet');
      ok(NX.getTile(L, 2, 2) && !NX.getTile(L, 1, 2), 'niets veranderd');
    });

    await test('Selectie vullen en een lijn trekken', function () {
      var L = NX.newLayout(10, 6);
      NX.placeTile(L, 2, 1, 'turnoutL', 0);
      eq(NX.fillRect(L, { x0: 1, y0: 1, x1: 4, y1: 2 }, 'straight', 0, false), 7, '7 lege vakken');
      eq(NX.getTile(L, 2, 1).type, 'turnoutL', 'wissel blijft staan');
      eq(NX.fillRect(L, { x0: 2, y0: 1, x1: 2, y1: 1 }, 'straight', 0, true), 1, 'overschrijven');
      eq(NX.lineCells({ x: 1, y: 1 }, { x: 4, y: 4 }), { cells: [{ x: 2, y: 2 }, { x: 3, y: 3 }, { x: 4, y: 4 }], rot: 1 }, 'schuin');
      eq(NX.lineCells({ x: 1, y: 4 }, { x: 3, y: 2 }).rot, 3, 'schuin omhoog');
      eq(NX.lineCells({ x: 1, y: 1 }, { x: 1, y: 3 }).rot, 2, 'verticaal');
      eq(NX.lineCells({ x: 1, y: 1 }, { x: 3, y: 2 }), null, 'niet op één lijn');
    });

    await test('Losse spooreinden', function () {
      var L = line(10, 2, 2, 4);
      eq(NX.openEnds(L).map(function (e) { return [e.x, e.d]; }), [[2, 6], [4, 2]], 'twee open einden');
      NX.placeTile(L, 1, 2, 'end', 4); NX.placeTile(L, 5, 2, 'end', 0);
      eq(NX.openEnds(L).length, 0, 'met stootjukken: geen');
    });

    // ---------- signals ----------

    function signalPlan(rot) {
      var L = NX.newLayout(10, 4);
      NX.placeTile(L, 0, 1, 'button', 0).button = 1;
      NX.placeTile(L, 1, 1, 'turnoutR', 0).addr1 = 1;
      NX.placeTile(L, 2, 1, 'straight', 0);
      var s = NX.placeTile(L, 3, 1, 'signal', rot);
      s.addr1 = 20;
      NX.placeTile(L, 4, 1, 'button', 0).button = 2;
      return L;
    }

    await test('Sein in de rijrichting: beeld na de wissels; tegensein: rood vooraan', function () {
      var routes = NX.generateRoutes(signalPlan(0), [], []).routes;
      eq(NX.findRoute(routes, 1, 2).entries, [{ addr: 1, value: 0, signal: false }, { addr: 20, value: 1, signal: true }], '1 → 2: wissel, dan sein groen (lamp A)');
      eq(NX.findRoute(routes, 2, 1).entries, [{ addr: 20, value: 8, signal: true, stop: 'tegen' }, { addr: 1, value: 0, signal: false }], '2 → 1: het sein kijkt de andere kant op: rood (lamp D)');
      routes = NX.generateRoutes(signalPlan(4), [], []).routes;
      eq(NX.findRoute(routes, 2, 1).entries[1], { addr: 20, value: 1, signal: true }, 'omgedraaid: nu groen in 2 → 1');
    });

    // The plan of the screenshot: 1 -- S20 (east) -- turnout 1 -- S21 (west) -- 2, and via the curve S22 (west) -- 4
    function junction() {
      var L = NX.newLayout(10, 4);
      NX.placeTile(L, 0, 1, 'button', 0).button = 1;
      NX.placeTile(L, 1, 1, 'signal', 0).addr1 = 20;
      NX.placeTile(L, 2, 1, 'turnoutR', 0).addr1 = 1;
      NX.placeTile(L, 3, 1, 'signal', 4).addr1 = 21;
      NX.placeTile(L, 4, 1, 'button', 0).button = 2;
      NX.placeTile(L, 3, 2, 'curve', 1);
      NX.placeTile(L, 4, 2, 'signal', 4).addr1 = 22;
      NX.placeTile(L, 5, 2, 'button', 0).button = 4;
      return L;
    }

    await test('Flankseinen: wie naar een omgelegde wissel kijkt, gaat op rood', function () {
      var r = NX.findRoute(NX.generateRoutes(junction(), [], []).routes, 4, 1);
      eq(r.entries, [
        { addr: 20, value: 8, signal: true, stop: 'tegen' },        // op de rijweg, de andere kant op
        { addr: 21, value: 8, signal: true, stop: 'flank' },        // bij 2: zijn route 2 → 1 wil wissel 1 recht
        { addr: 1, value: 1, signal: false },
        { addr: 22, value: 1, signal: true }                        // het eigen sein: groen
      ], '4 → 1');
      r = NX.findRoute(NX.generateRoutes(junction(), [], []).routes, 1, 2);
      eq(r.entries.filter(function (e) { return e.stop; }).map(function (e) { return [e.addr, e.stop]; }),
        [[21, 'tegen'], [22, 'flank']], '1 → 2: tegensein 21, flank 22');
    });

    await test('Stopsein per route weghalen en terugzetten', function () {
      var r = NX.findRoute(NX.generateRoutes(junction(), [], [], { '4>1': { 21: -1 } }).routes, 4, 1);
      eq(r.entries.map(function (e) { return e.addr; }), [20, 1, 22], 'flank 21 weggehaald');
      eq(r.removed.map(function (e) { return e.addr; }), [21], 'onthouden als weggehaald');
      r = NX.findRoute(NX.generateRoutes(junction(), [], [], { '4>1': { 20: 0x18 } }).routes, 4, 1);
      eq([r.entries[0].value, r.entries[0].edited], [0x18, true], 'eigen beeld voor een stopsein');
    });

    await test('Aangepast seinbeeld blijft na het verder tekenen', function () {
      var L = signalPlan(0), aspects = { '1>2': { 20: 0x11 } };
      var r = NX.findRoute(NX.generateRoutes(L, [], [], aspects).routes, 1, 2);
      eq([r.entries[1].value, !!r.entries[1].edited], [0x11, true], 'eigen beeld');
      NX.placeTile(L, 6, 3, 'straight', 0);                             // het plan verandert
      NX.getTile(L, 3, 1).aspect = 2;                                   // ook het standaardbeeld
      r = NX.findRoute(NX.generateRoutes(L, [], [], aspects).routes, 1, 2);
      eq(r.entries[1].value, 0x11, 'nog steeds het eigen beeld');
      r = NX.findRoute(NX.generateRoutes(L, [], [], {}).routes, 1, 2);
      eq(r.entries[1].value, 2, 'zonder eigen beeld: dat van het sein');
    });

    await test('Seinbeeld: lampen aan, uit en knipperend; D is rood en knippert niet', function () {
      var t = { colors: ['green', 'yellow', null, 'red'] };
      eq(NX.signalDefaults(2).colors, ['green', null, null, 'red'], '2-lichts: A groen, D rood');
      eq([NX.lampState(0x14, 2), NX.lampState(0x14, 0), NX.lampState(0x14, 1)], [1, 2, 0], 'C aan, A knipper');
      eq(NX.setLampState(0x14, 0, 0), 0x04, 'A uit');
      eq(NX.setLampState(0, 3, 2), 0, 'D knippert niet');
      eq(NX.aspectText(t, NX.STOP_ASPECT), 'rood', 'stopbeeld = D');
      eq(NX.aspectText(t, 0x20), 'geel knipper', 'tekst'); eq(NX.aspectText(t, 0x12), 'groen knipper + geel', 'tekst 2');
    });

    await test('Sein in het bestand heen en terug', function () {
      var L = signalPlan(2), t = NX.getTile(L, 3, 1);
      t.colors = ['green', 'blue', null, 'red']; t.aspect = 0x28;
      var back = NX.layoutFromJSON(Object.assign({ format: 'nx-editor', version: 1 }, NX.layoutToJSON(L)));
      var b = NX.getTile(back, 3, 1);
      eq([b.type, b.rot, b.addr1, b.colors, b.aspect], ['signal', 2, 20, ['green', 'blue', null, 'red'], 0x28], 'gelijk');
      var old = NX.layoutFromJSON({ grid: { w: 4, h: 2 }, tiles: [{ x: 0, y: 0, type: 'signal', rot: 0, addr1: 5, lamps: 2, colors: ['red', 'green'], aspect: 2 }] });
      eq([NX.getTile(old, 0, 0).colors, NX.getTile(old, 0, 0).aspect], [['green', null, null, 'red'], 1], 'oud bestand: nieuwe lampindeling');
    });

    // ---------- IOcore export ----------

    await test('IOcore-export: routeknoppen, LED per route, board link', function () {
      var routes = NX.generateRoutes(signalPlan(0), [], []).routes;
      var res = NX.iocoreExport([NX.findRoute(routes, 1, 2), NX.findRoute(routes, 2, 1)], { start: 201, name: 'Test' });
      eq(res.errors, [], 'geen fouten');
      var f = res.file;
      eq([f.format, f.board.interlock, f.board.timing, f.outputs.length, f.inputs.length], ['IOcore-config', 'on', false, 16, 16], 'bestand');
      eq([f.outputs[0].type, f.outputs[0].pinA, f.outputs[1].type, f.outputs[1].pinA, f.outputs[2].pinA], ['boardLink', 1, 'singleSteady', 3, 4], 'uitgangen');
      var in0 = f.inputs[0];
      eq([in0.type, in0.address, in0.analog], ['route', 201, { mode: 'at', channel: 6, threshold: 176 }], 'ingang 1: A6 knop 1, DCC 201');
      eq(in0.route, [
        { output: 1, value: 1, raw: false, delay: 3 },                        // LED aan
        { output: 0, value: 1, raw: false, delay: 3, address: 1 },            // wissel 1 rechtdoor = DCC-richting 1
        { output: 0, value: 1, raw: true, delay: 3, address: 20 },            // sein: het beeld (groen = A) als DCC extended
        { output: 1, value: 0, raw: false, delay: 3 }                         // LED uit
      ], 'stappen');
      eq(f.inputs[1].address, 202, 'route 2: DCC 202');
    });

    await test('IOcore-export: grenzen', function () {
      var r = { k1: 1, k2: 2, entries: [], warnings: [] }, many = [];
      for (var i = 0; i < 17; i++) many.push(r);
      ok(NX.iocoreExport(many, {}).errors.length > 0, '17 routes');
      var long = { k1: 1, k2: 2, warnings: [], entries: [] };
      for (i = 0; i < 15; i++) long.entries.push({ addr: i + 1, value: 0, signal: false });
      ok(NX.iocoreExport([long], {}).errors.join().indexOf('14') >= 0, '15 wissels: max 14');
      var clash = NX.iocoreExport([{ k1: 1, k2: 2, warnings: [], entries: [{ addr: 201, value: 0 }] }], { start: 201 });
      ok(clash.file && clash.warnings.length === 1, 'adres van de route is ook een wissel: waarschuwing');
      var b = { k1: 1, k2: 2, warnings: [], entries: [{ addr: 50, value: 0, signal: false }] }, list = [];
      for (i = 0; i < 9; i++) list.push(b);
      eq(NX.iocoreExport(list, {}).file.inputs[8].analog, { mode: 'at', channel: 7, threshold: 176 }, 'route 9: A7 knop 1');
    });

    // ---------- route buttons (IOcore) ----------

    await test('Rijwegknop: nummers, niet op het spoor, kopiëren, bestand', function () {
      var L = line(10, 1, 1, 4);
      var r1 = NX.placeTile(L, 2, 0, 'routebtn', 0), r2 = NX.placeTile(L, 5, 1, 'routebtn', 0);
      eq([r1.rnum, r2.rnum, r1.entries], [1, 2, []], 'R1, R2, leeg');
      eq(NX.openEnds(L).length, 2, 'een rijwegknop naast het spoor sluit nergens op aan en heeft geen losse einden');
      r1.entries = [{ addr: 7, value: 1, signal: false }];
      var keys = NX.pasteTiles(L, NX.copyTiles(L, ['2,0']), 7, 3);
      var copy = NX.getTile(L, 7, 3);
      eq([copy.rnum, copy.entries], [3, [{ addr: 7, value: 1, signal: false }]], 'kopie: R3, zelfde rijweg');
      var back = NX.layoutFromJSON(Object.assign({ format: 'nx-editor', version: 1 }, NX.layoutToJSON(L)));
      eq([NX.getTile(back, 2, 0).rnum, NX.getTile(back, 2, 0).entries], [1, [{ addr: 7, value: 1, signal: false }]], 'bestand heen en terug');
      for (var i = 0; i < 13; i++) NX.placeTile(L, i % 10, 5 + Math.floor(i / 10), 'routebtn', 0);
      eq(NX.placeTile(L, 9, 2, 'routebtn', 0).rnum, null, 'na R16 geen nummer meer');
      void keys;
    });

    await test('Inleren: klikken zet wissels 0 → 1 → eruit, seinen erin / eruit', function () {
      var w = { type: 'turnoutR', addr1: 5 }, s = { type: 'signal', addr1: 30, aspect: 1, colors: ['green', null, null, 'red'] };
      var e = NX.toggleEntry([], w);
      eq(e, [{ addr: 5, value: 0, signal: false }], 'eerste klik: recht');
      e = NX.toggleEntry(e, w); eq(e, [{ addr: 5, value: 1, signal: false }], 'tweede klik: afbuigend');
      e = NX.toggleEntry(NX.toggleEntry(e, s), w);
      eq(e, [{ addr: 30, value: 1, signal: true }], 'derde klik: wissel eruit; sein erin met zijn beeld');
      eq(NX.toggleEntry(e, s), [], 'sein nog eens: eruit');
      eq(NX.toggleEntry([], { type: 'turnoutL', addr1: null }), 'Deze wissel heeft nog geen geldig adres', 'zonder adres');
      var ds = { type: 'dslip', addr1: 1, addr2: 2 }, d = [], seen = [];
      for (var i = 0; i < 5; i++) { d = NX.toggleEntry(d, ds); seen.push(d.map(function (x) { return x.value; }).join('')); }
      eq(seen, ['00', '01', '10', '11', ''], 'Engelse wissel: vier standen en eruit');
      eq(NX.orderEntries([{ addr: 30, value: 1, signal: true }, { addr: 5, value: 1, signal: false }]).map(function (x) { return x.addr; }), [5, 30], 'wissels eerst');
    });

    await test('IOcore-export: vaste plekken, lege plekken, route 16 zonder LED', function () {
      var w = function (a) { return { label: 'R', entries: [{ addr: a, value: 0, signal: false }], warnings: [] }; };
      var slots = [w(1), null, w(3)];
      var f = NX.iocoreExport(slots, {}).file;
      eq([f.inputs[0].type, f.inputs[1].type, f.inputs[2].type, f.inputs[2].address, f.inputs[2].analog.threshold],
        ['route', 'notInUse', 'route', 203, 400], 'R3 blijft route 3 (DCC 203, ladderknop 3)');
      eq([f.outputs[1].type, f.outputs[2].type, f.outputs[3].type, f.outputs[3].pinA], ['singleSteady', 'notInUse', 'singleSteady', 5], 'LED van route 3 op P3 (D5)');
      var sixteen = [];
      for (var i = 0; i < 16; i++) sixteen.push(w(100 + i));
      var res = NX.iocoreExport(sixteen, {});
      eq([res.file.outputs.length, res.file.inputs[15].route.length, res.warnings.length], [16, 1, 1], '16 uitgangen; route 16: alleen de wissel, met een waarschuwing');
      ok(NX.iocoreExport([{ label: 'R1', entries: [], warnings: [] }], {}).errors[0].indexOf('leeg') > 0, 'lege rijwegknop: fout');
    });

    await test('Groep draaien: 90 graden, onderling blijft alles passen', function () {
      var L = NX.newLayout(10, 10);
      NX.placeTile(L, 2, 2, 'straight', 2); NX.placeTile(L, 3, 2, 'turnoutR', 2); NX.placeTile(L, 4, 2, 'straight', 2);
      NX.placeTile(L, 4, 3, 'curve90', 0);
      var keys = Object.keys(L.tiles), ends = NX.openEnds(L).length;
      var turned = NX.rotateTiles(L, keys, 1);
      ok(turned && turned.length === 4, 'gedraaid');
      eq(['3,2', '3,3', '3,4', '2,4'].map(function (k) { var p = k.split(','); var t = NX.getTile(L, +p[0], +p[1]); return t && (t.type + t.rot); }),
        ['straight4', 'turnoutR4', 'straight4', 'curve902'], 'rij van 3 staat nu verticaal, elk deel 90 graden verder; linkerboven blijft');
      eq(NX.openEnds(L).length, ends, 'evenveel open einden: de delen sluiten nog op elkaar aan');
      eq(NX.rotateTiles(L, turned, -1).length, 4, 'en terug');
      eq(NX.getTile(L, 3, 2).type, 'turnoutR', 'terug op de oude plek');
      NX.placeTile(L, 2, 4, 'straight', 0);
      var before = JSON.stringify(NX.layoutToJSON(L));
      eq(NX.rotateTiles(L, keys.filter(function (k) { return k !== '2,4'; }), 1), null, 'bezet vak: niet draaien');
      eq(JSON.stringify(NX.layoutToJSON(L)), before, 'en niets veranderd');
      var moved = NX.turnTiles(L, ['3,2', '4,2'], 1, 3, 2, 7, 7);
      eq(moved, ['7,7', '7,8'], 'slepen + draaien: om het vastgepakte vak, neergezet op 7,7');
      var clip = NX.rotateClip([{ dx: 0, dy: 0, type: 'straight', rot: 2 }, { dx: 1, dy: 0, type: 'straight', rot: 2 }], 1);
      eq(clip.map(function (c) { return [c.dx, c.dy, c.rot]; }), [[0, 0, 4], [0, 1, 4]], 'klembord als groep gedraaid');
      eq(NX.rotateClip([{ dx: 0, dy: 0, type: 'curve', rot: 7 }], 1)[0].rot, 0, 'één deel: 45 graden');
    });

    await test('Plan naar JSON en terug', function () {
      var layout = NX.layoutFromJSON(NX.EXAMPLE);
      var again = NX.layoutFromJSON(Object.assign({ format: 'nx-editor', version: 1 }, NX.layoutToJSON(layout)));
      eq(NX.layoutToJSON(again), NX.layoutToJSON(layout), 'zelfde plan');
    });

    var box = document.getElementById('results'), passed = 0;
    results.forEach(function (r) {
      if (r.pass) passed++;
      var li = document.createElement('li');
      li.className = r.pass ? 'pass' : 'fail';
      li.textContent = (r.pass ? '✔ ' : '✘ ') + r.name + (r.msg ? ' — ' + r.msg : '');
      box.appendChild(li);
    });
    document.getElementById('summary').textContent = passed + ' / ' + results.length + ' tests geslaagd';
    document.getElementById('summary').className = passed === results.length ? 'pass' : 'fail';
    window.NX_TEST_RESULTS = results;
  }

  run();
})();
