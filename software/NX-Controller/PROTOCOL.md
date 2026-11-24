# NX-Controller – serial protocol (version 1)

The contract between the NX editor (`software/NX-Editor`) and the NX-Controller firmware. It is the IOcore
protocol (`docs/PROTOCOL.md`) wherever the meaning is the same: same frames, same ACK / NACK, same
`REQ_VERSION`, `HELLO`, `GET_BOARD` / `SET_BOARD`. Only the route messages are new.

## 1. Line and serial window

- USB serial, **115200 baud, 8N1**. Opening the port resets a Nano (DTR); the firmware answers about 1–2 s later.
- After a reset the editor has **5 s** to send `HELLO`. With `HELLO` the line stays the editor's until the next
  reset (a *configuration session*). Without it the line becomes the **board link** (9600 baud, TX only), as on
  IOcore: the controller sends its route commands to the IOcore decoders.
- Without a request the board sends nothing.

## 2. Frames

`<opcode> [<payload>] <check>`: the low nibble of the opcode is the payload length (0–14); `0xF` means the first
payload byte holds the length. `check` = XOR of the opcode and all payload bytes. A message without payload
(length 0) has no check byte. At most **32 payload bytes**; at most 5 ms between two bytes of a frame.

| Reply | Bytes | Meaning |
|---|---|---|
| ACK | `70` | done (after every message with a payload) |
| NACK | `71 <reason>` | 1 checksum, 2 too long, 3 timeout, 4 full, 5 invalid or unknown, 6 no route EEPROM |

A request for data (`GET_…`) gets the data frame first and then the ACK, as on IOcore.

## 3. Messages

| Opcode | Name | Payload host → board | Reply |
|---|---|---|---|
| `50` | REQ_VERSION | – | `5n` + the version text (n bytes), e.g. `v0.0.0` |
| `90` | HELLO | – | `95 <protocol> <max entries> <capacity lo> <capacity hi> <flags>` |
| `C0` | GET_BOARD | – | `CF` as below |
| `CF` | SET_BOARD | `<len> <type> <flags> <delay> <name 0–16>` | ACK |
| `80` | GET_ROUTE_COUNT | – | `82 <count lo> <count hi>` |
| `81` | CLEAR_ROUTES | `00` | ACK when all routes are gone |
| `83` | GET_ROUTE | `<route lo> <route hi> <first>` | `8F` as SET_ROUTE with up to 8 entries from `first`, then ACK; NACK 5 if the route does not exist |
| `8F` | SET_ROUTE | `<len> <route lo> <route hi> <k1> <k2> <total> <first> <entry × n>` | ACK |

**HELLO reply:** `protocol` = 1, `max entries` = 20 per route, `capacity` = how many routes fit (512 with a
24LC256, 0 without EEPROM), `flags` bit3 = board settings (as IOcore), **bit7 = NX controller** (an IOcore
decoder never sets it).

**Board settings:** `type` as on IOcore (1 Nano, 3 IOcore board), `flags` = 0, `delay` = the time between two
commands of a route × 0.1 s (default 3 = 0.3 s), `name` up to 16 characters.

## 4. Routes

```
route  = <k1> <k2> <total> <entry × total>        k1 = start button 0–254, k2 = stop button, 255 = one button
entry  = <flags> <address> <value>                 flags bit0 = 1: DCC extended (signal aspect 0–255)
                                                   flags bit0 = 0: turnout, value 0 = curved, 1 = straight
```

- Addresses **1–255**: the same as the board link and the DCC addresses of the IOcore decoders.
- At most **20 entries** per route: 3 + 20 × 3 = 63 bytes, one 64-byte EEPROM page.
- **SET_ROUTE** carries up to 8 entries (7 + 8 × 3 = 31 bytes), so a route of 20 entries takes three messages:
  `first` = 0, 8, 16. `first = 0` writes the header; the entries are written in place.
- Routes are numbered from 0. A route can be written again, or added as the next number (`route` = the
  current count). Any other number gets NACK 5, so the routes 0 … count−1 are always all valid.
- **Writing all routes:** `HELLO`, `CLEAR_ROUTES`, then per route `SET_ROUTE` (1–3 messages), then
  `GET_ROUTE_COUNT` to check. **Reading:** `GET_ROUTE_COUNT`, then `GET_ROUTE` per route and per 8 entries.

## 5. Storage

| Where | What |
|---|---|
| ATmega EEPROM 0–1 | `'N' '1'`: without it the board starts with the defaults and no routes |
| ATmega EEPROM 2–4 | board settings: type, flags, delay |
| ATmega EEPROM 5–20 | name (0-terminated if shorter) |
| ATmega EEPROM 21–22 | number of routes (uint16, little endian) |
| 24LC256 (I2C 0x50) | route *i* in page *i* (bytes *i* × 64 …): header + entries; the rest of the page is unused |

## 6. Later

- **Buttons:** an 8 × 8 matrix with a diode per button (up to 64 buttons, no ghosting with two buttons pressed).
  The first button pressed is `k1`, the second `k2`; one button alone looks for `k2` = 255.
- **Running a route:** a state machine (`src/stateMachineClass`) sends the entries one by one over the board
  link with `delay` between them: a turnout as a basic frame, a signal as an extended frame.
- **NX editor:** its `js/protocol.js` and `js/serial.js` (with `MockLink`) still speak its own first protocol
  (`A0`–`A7`): they move to this one.
