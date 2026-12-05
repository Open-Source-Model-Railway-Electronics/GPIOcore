# NX-Controller – serial protocol and design (version 1)

The NX-Controller reads an NX panel (start and stop button pressed together) and sets the route: it sends
the turnout and signal commands over the **board link** to IOcore decoders. The routes are made in the
NX editor (`software/NX-Editor`), which computes them from a drawn track plan and writes them over USB.

The serial protocol is the IOcore protocol (`docs/PROTOCOL.md`) wherever the meaning is the same: same
frames, same ACK / NACK, same `REQ_VERSION`, `HELLO`, `GET_BOARD` / `SET_BOARD`. Only the route messages
and two unasked messages are new.

## 1. Hardware

| Nano pin | IOcore board | Use |
|---|---|---|
| D0 / D1 | – | USB to the editor; without the editor TX is the board link (9600 baud) |
| D2 | – | DCC input (not used yet) |
| D10 … D3 | P8 … P1 | matrix rows ROW1–ROW8, driven LOW one at a time |
| D11, D12, A0 … A3 | P9 … P14 | matrix columns COL8–COL3, internal pull-up |
| A6, A7 | P17, P18 | matrix columns COL2–COL1: analog inputs only, **10 kΩ pull-up to 5 V** each |
| A4 / A5 | P15 / P16 | I2C: SDA / SCL to the 24LC256 (A0–A2 to GND = address 0x50), 4k7 pull-ups |
| D13 | – | LED: on = setting a route, fast blink (4 Hz) = route EEPROM / I2C error |

**Buttons:** button *b* (1–64) is the connector with the silkscreen label BTN*b* on the NX connector board: ROW
(*b* − 1) / 8 + 1, COL 8 − (*b* − 1) % 8 (the labels run against the column nets: BTN1 is at COL8). In the KiCad
design the footprint references still follow the nets (footprint BTN1 = COL1); only the label texts were moved. Every button has a diode in series, cathode towards the row:
any number of buttons can be held without ghosting.

**Scanning:** one row per millisecond (`buttonMatrix.cpp`): read the columns of the row that was driven
LOW at the previous call, release it, drive the next one. All 64 buttons every 8 ms; a row must read the
same 3 scans in a row (about 24 ms) before a press counts.

## 2. The NX flow (`nxStateMachine.cpp`)

```
getFirstButton ──press──▶ getSecondButton ──press──▶ findIndex ──found──▶ settingRoutes ─┐
      ▲                        │ start button released                │ no route          │
      │                        │ and 2 s without a stop button        │                   │
      └────────────────────────┴──────────────────────────────────────┴───────────────────┘
```

- **getFirstButton:** the first press is the start button `k1`.
- **getSecondButton:** the next press is the stop button `k2`, while `k1` is held or within 2 s. The same
  button again = a route with one button (`k2` = 255), as in the editor's simulation.
- **findIndex:** looks the pair up in the route index (section 5).
- **settingRoutes:** reads the route from the EEPROM and sends its entries over the board link, with the
  board setting *delay* between them: a turnout as a basic frame, a signal as an extended frame.

## 3. Line and frames

- USB serial, **115200 baud, 8N1**. Opening the port resets a Nano (DTR); the firmware answers 1–2 s later.
- After a reset the editor has **5 s** to send `HELLO`. With `HELLO` the line stays the editor's until the next
  reset (a *session*). Without it the line becomes the board link (9600 baud) until the next reset.
- Frame: `<opcode> [<payload>] <check>`. The low nibble of the opcode is the payload length (0–14); `0xF` means
  the first payload byte holds the length, counting itself. `check` = XOR of the opcode and the payload. A
  message without payload has no check byte. At most **32 payload bytes**, at most 5 ms between two bytes.

| Reply | Bytes | Meaning |
|---|---|---|
| ACK | `70` | done (after every message with a payload) |
| NACK | `71 <reason>` | 1 checksum, 2 too long, 3 timeout, 4 full, 5 invalid or unknown, 6 route EEPROM not OK |

A request for data gets the data frame first and then the ACK (a request without payload: only the frame).

## 4. Messages

| Opcode | Name | Payload host → board | Reply |
|---|---|---|---|
| `50` | REQ_VERSION | – | `5n` + the version text (n bytes), e.g. `v0.0.0` |
| `90` | HELLO | – | `95 <protocol> <max entries> <capacity lo> <capacity hi> <flags>` |
| `C0` | GET_BOARD | – | `CF` as below |
| `CF` | SET_BOARD | `<len> <type> <flags> <delay> <name 0–16>` | ACK |
| `80` | GET_ROUTE_COUNT | – | `82 <count lo> <count hi>` |
| `81` | CLEAR_ROUTES | `00` | ACK when all routes are gone |
| `83` | GET_ROUTE | `<route lo> <route hi> <first>` | `8F` as SET_ROUTE with up to 8 entries from `first`, ACK; NACK 5 if there is no such route |
| `8F` | SET_ROUTE | `<len> <route lo> <route hi> <k1> <k2> <total> <first> <entry × n>` | ACK |

**Unasked, only in a session:**

| Opcode | Name | Payload | When |
|---|---|---|---|
| `B3` | ROUTE_EVENT | `<k1> <k2> <result>` | a button pair was pressed: result 0 = route set, 1 = no such route |
| `E1` | ERROR | `<error>` | right after the HELLO reply, and when a route message fails: 1 no EEPROM answers on 0x50, 2 the I2C bus hangs (SDA / SCL low), 3 the EEPROM does not read back what was written |

**HELLO reply:** `protocol` = 1, `max entries` = 20, `capacity` = how many routes fit (496, or 0 when the
EEPROM is not OK), `flags`: bit3 = board settings (as IOcore), bit6 = route EEPROM error (an ERROR
follows), **bit7 = NX controller** (an IOcore decoder never sets it).

**Board settings:** `type` as on IOcore (0 Nano, 2 IO-Core Basic), `flags` = 0, `delay` = the time between two
commands of a route × 0.1 s (default 3), `name` up to 16 characters.

**Routes:**

```
route = <k1> <k2> <total> <entry × total>    k1 = start button 1–64, k2 = stop button 1–64, or 255 (one button)
entry = <flags> <address> <value>            flags bit0 = 1: DCC extended (signal aspect 0–255)
                                             flags bit0 = 0: turnout, value 0 = curved, 1 = straight
```

- Addresses **1–255**: the board link addresses, the same as the DCC addresses of the IOcore decoders.
- At most 20 entries per route: 3 + 20 × 3 = 63 bytes, one EEPROM page.
- SET_ROUTE carries up to 8 entries (7 + 8 × 3 = 31 bytes): a route of 20 entries takes three messages,
  `first` = 0, 8, 16. `first = 0` writes the header and the index entry; the entries are written in place.
- A route can be written again, or added as the next number (`route` = the current count). Any other number
  gets NACK 5, so routes 0 … count−1 are always all valid.
- **Writing:** `HELLO`, `CLEAR_ROUTES`, per route 1–3 × `SET_ROUTE`, then `GET_ROUTE_COUNT` to check.
  **Reading:** `GET_ROUTE_COUNT`, then `GET_ROUTE` per route and per 8 entries.

Example: route 0, button 1 → button 3, turnout 1 curved, turnout 200 straight:

```
8F 0D 00 00 01 03 02 00 00 01 00 00 C8 01 4A
```

## 5. Storage

| Where | What |
|---|---|
| ATmega EEPROM 0–1 | `'N' '1'`: without it the board starts with the defaults and no routes |
| ATmega EEPROM 2–4 | board settings: type, flags, delay |
| ATmega EEPROM 5–20 | name (0-terminated if shorter) |
| ATmega EEPROM 21–22 | number of routes (uint16, little endian) |
| ATmega EEPROM 32–1023 | **route index**: `<k1> <k2>` of route *i* at 32 + 2*i* (496 routes) |
| 24LC256 (I2C 0x50) | route *i* in page *i* (bytes *i* × 64 …): header + entries |

**Why the index is in the ATmega:** a button pair is looked up by its position: the position *i* in the index
is the page *i* in the I2C EEPROM, like memory-mapped data. Searching 496 pairs in the ATmega's own EEPROM
takes well under a millisecond and needs no I2C at all; only the route that is found is read over I2C. The
cost: 496 instead of 512 routes. A direct table (every pair → route number) would need 64 × 65 × 2 = 8.3 KB:
too big for the ATmega, and in the I2C EEPROM it would take a quarter of the routes.

Writes to the I2C EEPROM are read back and compared; the bus has a timeout so a hanging bus cannot block
the board.

## 6. Later

- Panel LEDs: no pins are left on the Nano. Plan: show the route on an IOcore board (outputs) via the board
  link, or put MCP23017s on the I2C bus.
- DCC input: start a route from the command station, or follow turnout positions.
- Route locking and release (conflicting routes, release by detectors).
