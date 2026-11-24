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
