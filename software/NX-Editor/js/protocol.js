// NX editor - serial protocol of the NX-Controller: frames and route encoding
// (see software/NX-Controller/PROTOCOL.md; the frames are the IOcore ones).
(function () {
  'use strict';
  var NX = window.NX;

  NX.PROTO = {
    REQ_VERSION: 0x50,      // reply 0x5n + n bytes of text
    HELLO: 0x90,
    HELLO_REPLY: 0x95,      // <protocol> <max entries> <capacity lo> <capacity hi> <flags>
    GET_BOARD: 0xC0,
    SET_BOARD: 0xCF,
    GET_ROUTE_COUNT: 0x80,
    CLEAR_ROUTES: 0x81,
    ROUTE_COUNT: 0x82,
    GET_ROUTE: 0x83,
    SET_ROUTE: 0x8F,
    ROUTE_EVENT: 0xB3,      // unasked: <k1> <k2> <result>
    ERROR: 0xE1,            // unasked: <error>
    ACK: 0x70,
    NACK: 0x71,             // + <reason>
    FLAG_STORE_ERROR: 0x40,
    FLAG_NX: 0x80,
    NA: 255,                // stop button of a route with one button
    MAX_ENTRIES: 20,
    CHUNK: 8,               // entries per SET_ROUTE message
    MAX_PAYLOAD: 32,
    MAX_ROUTES: 496,        // the board says how many fit in its HELLO reply
    MIN_ADDR: 1,
    MAX_ADDR: 255,          // the addresses of the board link
    MIN_BUTTON: 1,
    MAX_BUTTON: 64,         // 8 x 8 matrix: button = row x 8 + column + 1
    BAUD: 115200
  };
  var P = NX.PROTO;

  NX.NACK_TEXT = { 1: 'checksum', 2: 'te lang', 3: 'timeout', 4: 'geheugen vol', 5: 'ongeldig', 6: 'geen route-EEPROM' };
  NX.ERROR_TEXT = {
    1: 'de route-EEPROM antwoordt niet (I2C-adres 0x50)',
    2: 'de I2C-bus hangt (SDA of SCL laag: pull-ups of kortsluiting?)',
    3: 'de route-EEPROM leest niet terug wat er geschreven is'
  };

  NX.validAddr = function (a) { return Number.isInteger(a) && a >= P.MIN_ADDR && a <= P.MAX_ADDR; };
  NX.validButton = function (b) { return Number.isInteger(b) && b >= P.MIN_BUTTON && b <= P.MAX_BUTTON; };
  NX.buttonPosition = function (b) { return { row: Math.floor((b - 1) / 8), col: (b - 1) % 8 }; };

  NX.xorBytes = function (bytes) {
    var x = 0;
    for (var i = 0; i < bytes.length; i++) x ^= bytes[i];
    return x & 0xFF;
  };

  // Frame: <opcode> <payload> <xor>. The low nibble of the opcode is the payload length; 0xF means the
  // first payload byte holds the length (counting itself). A frame without payload has no xor byte.
  NX.encodeFrame = function (op, payload) {
    payload = Array.from(payload || []);
    if ((op & 0x0F) === 0x0F) payload = [payload.length + 1].concat(payload);
    else if ((op & 0x0F) !== payload.length) throw new Error('Opcode ' + op.toString(16) + ' past niet bij ' + payload.length + ' bytes');
    if (payload.length > P.MAX_PAYLOAD) throw new Error('Bericht te lang');
    if (payload.length === 0) return new Uint8Array([op]);
    var f = [op].concat(payload);
    f.push(NX.xorBytes(f));
    return new Uint8Array(f);
  };

  function checkRoute(route) {
    var k2 = route.k2 == null ? P.NA : route.k2;
    if (!NX.validButton(route.k1)) throw new Error('Ongeldige startknop ' + route.k1 + ' (1-' + P.MAX_BUTTON + ')');
    if (k2 !== P.NA && !NX.validButton(k2)) throw new Error('Ongeldige stopknop ' + k2 + ' (1-' + P.MAX_BUTTON + ')');
    if (route.entries.length > P.MAX_ENTRIES) throw new Error('Meer dan ' + P.MAX_ENTRIES + ' wissels');
    route.entries.forEach(function (e) {
      if (!e.signal && e.value !== 0 && e.value !== 1) throw new Error('Wissel ' + e.addr + ': stand moet 0 of 1 zijn');
      if (!NX.validAddr(e.addr)) throw new Error('Ongeldig adres ' + e.addr + ' (1-' + P.MAX_ADDR + ')');
      if (!(Number.isInteger(e.value) && e.value >= 0 && e.value <= 255)) throw new Error('Ongeldige waarde ' + e.value);
    });
    return k2;
  }

  // Turnouts: the editor uses 0 = straight, 1 = curved; the board link (DCC, IOcore) 1 = straight, 0 = curved.
  function toLink(e) { return e.signal ? e.value : (e.value ? 0 : 1); }
  function fromLink(flags, value) { return flags & 1 ? value : (value ? 0 : 1); }

  // The SET_ROUTE payloads (without the length byte) for route number <index>:
  // <index lo> <index hi> <k1> <k2> <total> <first> <entry x up to 8>, entry = <flags> <address> <value>
  NX.encodeRouteChunks = function (index, route) {
    var k2 = checkRoute(route), n = route.entries.length, out = [];
    for (var first = 0; first === 0 || first < n; first += P.CHUNK) {
      var p = [index & 0xFF, index >> 8, route.k1, k2, n, first];
      route.entries.slice(first, first + P.CHUNK).forEach(function (e) {
        p.push(e.signal ? 1 : 0, e.addr, toLink(e));
      });
      out.push(p);
    }
    return out;
  };

  // A SET_ROUTE payload as the board sends it (with the length byte) -> its part of a route
  NX.decodeRouteChunk = function (p) {
    if (p.length < 7 || p[0] !== p.length || (p.length - 7) % 3) throw new Error('Route-bericht klopt niet');
    var entries = [];
    for (var i = 7; i < p.length; i += 3) entries.push({ addr: p[i + 1], value: fromLink(p[i], p[i + 2]), signal: !!(p[i] & 1) });
    return { index: p[1] | (p[2] << 8), k1: p[3], k2: p[4], total: p[5], first: p[6], entries: entries };
  };

  NX.toHex = function (bytes) {
    return Array.from(bytes).map(function (b) {
      return (b < 16 ? '0' : '') + b.toString(16).toUpperCase();
    }).join(' ');
  };
})();
