// NX editor - export for an IOcore board: one route button per route instead of NX button pairs.
// The result is an IOcore board file (the IOcore Configurator opens or imports it and writes the board).
//
// Per route k (1-16):  input k   = Route, button k on a resistor ladder (1-8 on A6, 9-16 on A7) and
//                                  DCC address start + k - 1 (any direction starts it)
//                      output k  = LED on P k (single steady): on as the first step, off as the last one
//                      steps     = the turnouts and signals of the route to output 0, the Board link (TX)
(function () {
  'use strict';
  var NX = window.NX, P = NX.PROTO;

  NX.IOCORE = {
    MAX_ROUTES: 16,
    MAX_STEPS: 16,              // per route
    POOL: 254,                  // all routes together, board setting "own wait time per step" off
    PINS: [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 17, 18, 19],   // P1-P16 = D3-D12, A0-A5
    TX: 1,
    // 8 buttons per ladder, 1 kOhm steps with a 4k7 pull-up: 1023 k / (k + 4.7), in steps of 8
    LADDER: [176, 304, 400, 472, 528, 576, 616, 648]
  };
  var I = NX.IOCORE;

  function out(type, pin, name, data) {
    return { type: type, pinA: pin, pinB: null, pinC: null, pinD: null, relayA: null, relayB: null, relayC: null,
             state: 0, data: data || [0, 0, 0, 0], name: name };
  }
  function unused(type) {
    return type === 'out'
      ? { type: 'notInUse', pinA: null, pinB: null, pinC: null, pinD: null, relayA: null, relayB: null, relayC: null, state: 0, data: [0, 0, 0, 0] }
      : { type: 'notInUse', address: null, pin: null, output: 0, route: [] };
  }
  function routeLabel(r) { return r.k2 === P.NA ? 'knop ' + r.k1 : r.k1 + ' → ' + r.k2; }

  // routes: the chosen routes in order (max 16); opts: {start (DCC address of route 1), name, boardType}
  // Returns {file, warnings, errors}; with errors there is no file.
  NX.iocoreExport = function (routes, opts) {
    opts = opts || {};
    var start = opts.start == null ? 201 : opts.start, errors = [], warnings = [], steps = 0;
    if (!routes.length) errors.push('Kies eerst de routes voor IOcore (de IO-knop bij een route)');
    if (routes.length > I.MAX_ROUTES) errors.push('Maximaal ' + I.MAX_ROUTES + ' routes per IOcore-board; je koos er ' + routes.length);
    if (!(start >= 1 && start + Math.min(routes.length, I.MAX_ROUTES) - 1 <= 2044)) errors.push('Ongeldig startadres ' + start);
    var used = {};
    routes.forEach(function (r) {
      (r.warnings || []).forEach(function (w) { errors.push('Route ' + routeLabel(r) + ': ' + w); });
      if (r.entries.length + 2 > I.MAX_STEPS) {
        errors.push('Route ' + routeLabel(r) + ': ' + r.entries.length + ' wissels en seinen; op IOcore passen er ' + (I.MAX_STEPS - 2) + ' (plus de LED aan en uit)');
      }
      steps += r.entries.length + 2;
      r.entries.forEach(function (e) { used[e.addr] = true; });
    });
    if (steps > I.POOL) errors.push('Alle routes samen hebben ' + steps + ' stappen; een IOcore-board heeft er ' + I.POOL);
    for (var a = start; a < start + routes.length; a++) {
      if (used[a]) warnings.push('DCC-adres ' + a + ' start een route, maar is ook een wissel of sein: kies een ander startadres');
    }
    if (errors.length) return { file: null, warnings: warnings, errors: errors };

    var outputs = [out('boardLink', I.TX, 'Board link (TX)')];
    var inputs = [];
    routes.forEach(function (r, i) {
      var led = i + 1, ladder = i < 8 ? 6 : 7, button = i % 8;
      outputs.push(out('singleSteady', I.PINS[i], 'LED route ' + routeLabel(r)));
      var route = [{ output: led, value: 1, raw: false, delay: 3 }];
      r.entries.forEach(function (e) {
        // turnouts: the editor's 0 = straight is DCC direction 1; signals: the aspect as DCC extended
        route.push(e.signal ? { output: 0, value: e.value, raw: true, delay: 3, address: e.addr }
                            : { output: 0, value: e.value ? 0 : 1, raw: false, delay: 3, address: e.addr });
      });
      route.push({ output: led, value: 0, raw: false, delay: 3 });
      inputs.push({ type: 'route', address: start + i, pin: null, output: 0, route: route,
                    analog: { mode: 'at', channel: ladder, threshold: I.LADDER[button] },
                    name: 'Route ' + routeLabel(r) + ' (A' + ladder + ' knop ' + (button + 1) + ', DCC ' + (start + i) + ')' });
    });
    while (outputs.length < 16) outputs.push(unused('out'));
    while (inputs.length < 16) inputs.push(unused('in'));
    outputs.forEach(function (o, i) { o.index = i; });
    inputs.forEach(function (x, i) { x.index = i; });
    return {
      warnings: warnings, errors: [],
      file: {
        format: 'IOcore-config', version: 2,
        about: 'IOcore board file made by the NX editor: route buttons on resistor ladders (A6 / A7), ' +
               'one LED per route on P1-P16, the turnouts and signals over the board link (TX).',
        board: { name: (opts.name || 'NX routes').slice(0, 16), type: opts.boardType || 'nano', timing: false,
                 interlock: 'on', delay: 3, blockSignalBlinkHz: 1.0 },
        outputs: outputs, inputs: inputs
      }
    };
  };
})();
