// NX editor - board link: Web Serial port, in-browser test board and protocol client.
(function () {
  'use strict';
  var NX = window.NX, P = NX.PROTO;

  // FIFO of received bytes with timed reads (one reader at a time).
  function ByteQueue() { this.buf = []; this.waiter = null; }
  ByteQueue.prototype.push = function (bytes) {
    for (var i = 0; i < bytes.length; i++) this.buf.push(bytes[i]);
    if (this.waiter && this.buf.length) { var w = this.waiter; this.waiter = null; w(); }
  };
  ByteQueue.prototype.clear = function () { this.buf.length = 0; };
  ByteQueue.prototype.readByte = function (timeoutMs) {
    var self = this;
    if (self.buf.length) return Promise.resolve(self.buf.shift());
    return new Promise(function (resolve, reject) {
      var timer = setTimeout(function () { self.waiter = null; reject(new Error('Geen antwoord (timeout)')); }, timeoutMs);
      self.waiter = function () { clearTimeout(timer); resolve(self.buf.shift()); };
    });
  };

  // Real USB serial port via the Web Serial API (Chrome / Edge).
  function SerialLink() { this.q = new ByteQueue(); this.port = null; this.reader = null; this.name = 'USB'; }
  SerialLink.supported = function () { return 'serial' in navigator; };
  SerialLink.prototype.open = async function () {
    this.port = await navigator.serial.requestPort();
    await this.port.open({ baudRate: P.BAUD });
    this.closing = false;
    this._readLoop();
  };
  SerialLink.prototype._readLoop = async function () {
    while (this.port && this.port.readable && !this.closing) {
      this.reader = this.port.readable.getReader();
      try {
        for (;;) {
          var r = await this.reader.read();
          if (r.done) break;
          if (r.value) this.q.push(r.value);
        }
      } catch (e) {
        // Non-fatal read errors give a new readable stream; fatal ones end the loop.
      } finally {
        try { this.reader.releaseLock(); } catch (e2) { /* already released */ }
        this.reader = null;
      }
    }
  };
  SerialLink.prototype.write = async function (bytes) {
    var w = this.port.writable.getWriter();
    try { await w.write(bytes); } finally { w.releaseLock(); }
  };
  SerialLink.prototype.close = async function () {
    this.closing = true;
    try { if (this.reader) await this.reader.cancel(); } catch (e) { /* ignore */ }
    try { if (this.port) await this.port.close(); } catch (e) { /* ignore */ }
    this.port = null;
  };

  // Fake NX-Controller that follows software/NX-Controller/PROTOCOL.md (and its firmware), for testing
  // without hardware. storeError = 1-3 plays a board whose route EEPROM / I2C bus is not OK.
  function MockLink() {
    this.q = new ByteQueue(); this.name = 'Test-board'; this.rx = [];
    this.pages = []; this.count = 0; this.capacity = P.MAX_ROUTES;
    this.failNext = 0; this.storeError = 0; this.notNx = false;
    this.board = { type: 0, flags: 0, delay: 3, name: '' };   // 0 = Nano, as on IOcore
  }
  MockLink.prototype.open = async function () { this.rx = []; this.q.clear(); };
  MockLink.prototype.close = async function () {};
  MockLink.prototype.write = async function (bytes) {
    for (var i = 0; i < bytes.length; i++) this.rx.push(bytes[i]);
    this._parse();
  };
  MockLink.prototype._send = function (bytes) {
    var q = this.q;
    setTimeout(function () { q.push(bytes); }, 2);
  };
  MockLink.prototype._frame = function (op, payload) { this._send(Array.from(NX.encodeFrame(op, payload))); };
  MockLink.prototype._parse = function () {
    while (this.rx.length) {
      var op = this.rx[0], len = op & 0x0F;
      if (len === 0) { this.rx.shift(); this._handle(op, []); continue; }
      if (len === 0x0F) { if (this.rx.length < 2) return; len = this.rx[1]; }
      if (this.rx.length < len + 2) return;
      var f = this.rx.splice(0, len + 2);
      if (NX.xorBytes(f.slice(0, len + 1)) !== f[len + 1]) { this._send([P.NACK, 1]); continue; }
      this.nack = 0;
      this._handle(op, f.slice(1, len + 1));
      this._send(this.nack ? [P.NACK, this.nack] : [P.ACK]);   // every message with a payload: ACK or NACK
    }
  };
  MockLink.prototype._handle = function (op, p) {
    var self = this;
    function bad(reason) { self.nack = reason; if (reason === 6) self._frame(P.ERROR, [self.storeError]); }
    var cap = this.storeError === 1 || this.storeError === 2 ? 0 : this.capacity;
    switch (op) {
      case P.HELLO:
        this._frame(P.HELLO_REPLY, [1, P.MAX_ENTRIES, cap & 0xFF, cap >> 8,
          (this.notNx ? 0 : P.FLAG_NX) | 0x08 | (this.storeError ? P.FLAG_STORE_ERROR : 0)]);
        if (this.storeError) this._frame(P.ERROR, [this.storeError]);
        break;
      case P.REQ_VERSION:
        var v = Array.from('v0.0.0').map(function (c) { return c.charCodeAt(0); });
        this._send([P.REQ_VERSION | v.length].concat(v, [NX.xorBytes([P.REQ_VERSION | v.length].concat(v))]));
        break;
      case P.GET_ROUTE_COUNT:
        this._frame(P.ROUTE_COUNT, [this.count & 0xFF, this.count >> 8]);
        break;
      case P.CLEAR_ROUTES:
        this.count = 0;
        break;
      case P.SET_ROUTE:
        var len = p[0], index = p[1] | (p[2] << 8), k1 = p[3], k2 = p[4], total = p[5], first = p[6], n = (len - 7) / 3;
        if (this.failNext > 0) { this.failNext--; bad(5); return; }
        if (len < 7 || n % 1 || total > P.MAX_ENTRIES || first + n > total || !NX.validButton(k1)
            || !(NX.validButton(k2) || k2 === P.NA) || index > this.count) { bad(5); return; }
        if (cap === 0) { bad(6); return; }
        if (index >= cap) { bad(4); return; }
        if (this.storeError === 3) { bad(6); return; }
        var page = this.pages[index] || (this.pages[index] = []);
        if (first === 0) { page[0] = k1; page[1] = k2; page[2] = total; }
        for (var i = 0; i < n * 3; i++) page[3 + first * 3 + i] = p[7 + i];
        if (first === 0 && index === this.count) this.count++;
        break;
      case P.GET_ROUTE:
        var r = p[0] | (p[1] << 8), from = p[2];
        if (r >= this.count) { bad(5); return; }
        var pg = this.pages[r], cnt = Math.max(0, Math.min(P.CHUNK, pg[2] - from));
        this._frame(P.SET_ROUTE, [r & 0xFF, r >> 8, pg[0], pg[1], pg[2], from].concat(pg.slice(3 + from * 3, 3 + (from + cnt) * 3)));
        break;
      case P.GET_BOARD:
        var name = Array.from(this.board.name).map(function (c) { return c.charCodeAt(0); });
        this._frame(P.SET_BOARD, [this.board.type, this.board.flags, this.board.delay].concat(name));
        break;
      case P.SET_BOARD:
        this.board = { type: p[1], flags: p[2], delay: p[3], name: String.fromCharCode.apply(null, p.slice(4)) };
        break;
      default:
        if (p.length) bad(5);
    }
  };
  // A button pair pressed on the test board: the ROUTE_EVENT the firmware sends in a session
  MockLink.prototype.press = function (k1, k2) {
    var found = false;
    for (var i = 0; i < this.count; i++) if (this.pages[i][0] === k1 && this.pages[i][1] === k2) found = true;
    this._frame(P.ROUTE_EVENT, [k1, k2, found ? 0 : 1]);
  };

  // Talks the protocol over any link (SerialLink or MockLink).
  // onEvent(text, kind) gets the messages the board sends unasked (ROUTE_EVENT, ERROR).
  function BoardClient(link, log, onEvent) {
    this.link = link; this.log = log || function () {}; this.onEvent = onEvent || function () {};
    this.info = null; this.errors = [];
  }

  // One reply: ACK / NACK, or a frame
  BoardClient.prototype.readReply = async function (timeoutMs) {
    var q = this.link.q, op = await q.readByte(timeoutMs);
    if (op === P.ACK) return { ack: true };
    if (op === P.NACK) return { ack: false, reason: await q.readByte(timeoutMs) };
    var len = op & 0x0F, payload = [];
    if (len === 0x0F) { len = await q.readByte(timeoutMs); payload.push(len); len--; }
    for (var i = 0; i < len; i++) payload.push(await q.readByte(timeoutMs));
    if (payload.length) {
      var x = await q.readByte(timeoutMs);
      if (NX.xorBytes([op].concat(payload)) !== x) throw new Error('Checksum fout in antwoord van board');
    }
    return { op: op, payload: payload };
  };

  BoardClient.prototype._event = function (r) {
    if (r.op === P.ERROR) {
      var text = 'Board-fout: ' + (NX.ERROR_TEXT[r.payload[0]] || 'code ' + r.payload[0]);
      this.errors.push(r.payload[0]);
      this.log('← ' + NX.toHex(NX.encodeFrame(r.op, r.payload)));
      this.onEvent(text, 'err');
      return true;
    }
    if (r.op === P.ROUTE_EVENT) {
      var k2 = r.payload[1] === P.NA ? '—' : r.payload[1];
      this.onEvent('Knoppen ' + r.payload[0] + ' → ' + k2 + (r.payload[2] ? ': geen route' : ': route gesteld'), r.payload[2] ? 'err' : 'ok');
      return true;
    }
    return false;
  };

  // Sends a message and waits for the answer: the frame <want> (a function of the opcode) and/or the
  // ACK / NACK. A message without payload gets only the frame; one with payload ends with ACK / NACK.
  BoardClient.prototype.request = async function (op, payload, want, timeoutMs) {
    var frame = NX.encodeFrame(op, payload), result = { frame: null, ack: null, reason: 0 };
    this.log('→ ' + NX.toHex(frame));
    await this.link.write(frame);
    var withPayload = frame.length > 1;
    for (;;) {
      var r = await this.readReply(timeoutMs || 1000);
      if (r.op !== undefined && this._event(r)) continue;
      this.log('← ' + (r.op === undefined ? (r.ack ? 'ACK' : 'NACK ' + r.reason) : NX.toHex(NX.encodeFrame(r.op, (r.op & 0x0F) === 0x0F ? r.payload.slice(1) : r.payload))));
      if (r.op === undefined) { result.ack = r.ack; result.reason = r.reason; return result; }
      if (want && want(r.op)) { result.frame = r; if (!withPayload) return result; }
    }
  };

  function nackText(r) { return 'NACK ' + r.reason + (NX.NACK_TEXT[r.reason] ? ' (' + NX.NACK_TEXT[r.reason] + ')' : ''); }

  // Opening the port resets most Arduinos, so HELLO is retried for a few seconds.
  BoardClient.prototype.hello = async function () {
    var r = null;
    for (var i = 0; i < 8 && !r; i++) {
      this.link.q.clear();
      try { r = (await this.request(P.HELLO, [], function (op) { return op === P.HELLO_REPLY; }, 500)).frame; }
      catch (e) { /* board still booting */ }
    }
    if (!r) throw new Error('Board antwoordt niet op HELLO');
    var p = r.payload;
    if (!(p[4] & P.FLAG_NX)) throw new Error('Dit board is geen NX-Controller (een IOcore-decoder?)');
    var v = await this.request(P.REQ_VERSION, [], function (op) { return (op & 0xF0) === 0x50; });
    this.info = { protocol: p[0], maxEntries: p[1], capacity: p[2] | (p[3] << 8), storeError: !!(p[4] & P.FLAG_STORE_ERROR),
                  version: v.frame ? String.fromCharCode.apply(null, v.frame.payload) : '?' };
    return 'NX-Controller ' + this.info.version + ', ' + this.info.capacity + ' routes'
      + (this.info.storeError ? ', EEPROM-FOUT' : '');
  };

  BoardClient.prototype.count = async function () {
    var r = await this.request(P.GET_ROUTE_COUNT, [], function (op) { return op === P.ROUTE_COUNT; });
    if (!r.frame) throw new Error('Geen antwoord op GET_ROUTE_COUNT');
    return r.frame.payload[0] | (r.frame.payload[1] << 8);
  };

  // Clears the board, writes every route (each message 3 tries) and checks the count.
  BoardClient.prototype.upload = async function (routes, progress) {
    var version = await this.hello();
    if (this.info.storeError || this.info.capacity === 0) throw new Error('Het board kan geen routes opslaan: ' + (NX.ERROR_TEXT[this.errors[this.errors.length - 1]] || 'geen route-EEPROM'));
    if (routes.length > this.info.capacity) throw new Error('Te veel routes: het board heeft plaats voor ' + this.info.capacity);
    var r = await this.request(P.CLEAR_ROUTES, [0], null, 1000);
    if (!r.ack) throw new Error('Board weigert CLEAR_ROUTES: ' + nackText(r));
    for (var i = 0; i < routes.length; i++) {
      var chunks = NX.encodeRouteChunks(i, routes[i]);
      for (var c = 0; c < chunks.length; c++) {
        var last = null;
        for (var tryNo = 0; tryNo < 3 && !(last && last.ack); tryNo++) {
          try { last = await this.request(P.SET_ROUTE, chunks[c], null, 1500); } catch (e) { last = null; }
          if (last && !last.ack && last.reason === 6) break;          // the EEPROM: trying again does not help
        }
        if (!(last && last.ack)) {
          var why = last ? nackText(last) : 'geen antwoord';
          throw new Error('Route ' + routes[i].k1 + ' → ' + (routes[i].k2 == null ? '—' : routes[i].k2) + ' niet geaccepteerd: ' + why);
        }
      }
      if (progress) progress(i + 1, routes.length);
    }
    var n = await this.count();
    if (n !== routes.length) throw new Error('Controle mislukt: board meldt ' + n + ' routes');
    return version;
  };

  // Reads every route back from the board.
  BoardClient.prototype.download = async function (progress) {
    await this.hello();
    var n = await this.count(), out = [];
    for (var i = 0; i < n; i++) {
      var route = null;
      do {
        var first = route ? route.entries.length : 0;
        var r = await this.request(P.GET_ROUTE, [i & 0xFF, i >> 8, first], function (op) { return op === P.SET_ROUTE; });
        if (!r.frame || !r.ack) throw new Error('Route ' + i + ' kon niet gelezen worden' + (r.ack === false ? ': ' + nackText(r) : ''));
        var part = NX.decodeRouteChunk(r.frame.payload);
        if (!route) route = { k1: part.k1, k2: part.k2, auto: false, entries: [], path: null, warnings: [], total: part.total };
        route.entries = route.entries.concat(part.entries);
        if (!part.entries.length) break;
      } while (route.entries.length < route.total);
      delete route.total;
      out.push(route);
      if (progress) progress(i + 1, n);
    }
    return out;
  };

  NX.ByteQueue = ByteQueue;
  NX.SerialLink = SerialLink;
  NX.MockLink = MockLink;
  NX.BoardClient = BoardClient;
})();
