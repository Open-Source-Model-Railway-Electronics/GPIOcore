# IOcore: what is still open

Status 2026-12-05. The software is complete and tested in the simulator. The boards are designed: **IO-Core
Basic** (servos, LEDs, sound, IDC headers for satellite boards) and **Power-Core** (16 MOSFET outputs), plus the Core
Power Shield, the Button Addon, the Block Addon and the NX connector board. The production files (Gerbers, BOM,
CPL) are in `installer-files/hardware/`. Next: build and test the first boards.

## Hardware

### IO-Core-Basic (`hardware/IO-Core`)

Status 2026-12-05: **finished**.

- [x] GND stitching vias between the GND zones on F.Cu and B.Cu, zones refilled, DRC (2026-12-05).

- [x] Redesigned from the prototype: no amplified outputs, one 1×18 strip per header row, 3 IDC headers.

Still open from 2026-12-01:

- [ ] R2105 / R2106 (A6 / A7 pull-ups) back to 10k: they became 47k together with the base resistors.
- [ ] Mounting holes: if the board must fit the dccNext enclosures, use their hole pattern (72.5 × 68 mm,
      13.5 / 3.8 mm from the top-left corner) and keep the terminals out of the way.
- [ ] Screw terminal part numbers: C880572 (on J301, J1101, J2501) is a pluggable header, not a screw terminal;
      J3007 / J3101 have no part number. Candidate: DORABO DB125-3.5-2P (C466970).

### Power-Core (`hardware/Power-Core`)

Status 2026-12-05: **finished**, with the P18 header (J2101) for a Button Addon and the current measurement on
P17 (A6).

- [x] Production files with the JLCPCB plugin: Gerbers, BOM, CPL (2026-12-05).

- [x] Firmware: over-current guard on A6 (3.5 A at once, 3 A after 75 ms, on again after 5 s; `config.h` `CURRENT_*`).
- [ ] Shunts: 4 × 0R1 in 1206 carry ~0.23 W each at 3 A (0.31 W at 3.5 A): choose ½ W or 1 W current-sense parts.
- [ ] Same open items as the Basic where they apply: terminal part numbers, input voltage.

### Both boards (from the [hardware action list](HARDWARE_TODO_IOcore.md))

- [ ] Input voltage: the buck takes 21 V; 16 V AC from a model railway transformer is too much. Consider a buck
      for 28–36 V, or keep "12–18 V DC / 10–14 V AC" in the documentation.
- [ ] Advice items still open: LDO temperature (measure on the first board), C902 DNP, AREF 100 nF, current-limited
      5V outputs, USB-C.
- [ ] Test the first boards: power, DCC input, board link, USB and Bluetooth, DFPlayer, servos, outputs.

### Add-on boards

- [x] **IO-Core Block Addon** (`hardware/IO-Core Block Addon`): finished 2026-12-05. On an IDC header of the IO-Core
      Basic: occupancy detector (EL814 + bridge), a ULN2003 for common-anode signals, a servo connector, two relays
      for the stop section.
- [ ] **Motor driver board** with a DRV8871 (analog trains, motors).
- [x] **Button ladder board** (`hardware/IO-Core Button Addon`): finished 2026-12-05. All through-hole: BOM
      and CPL are empty by design.
- [ ] Set the ladder values in the examples after R2105 / R2106 are decided. The NX-Editor export also assumes a
      4k7 pull-up; the Button Addon has 10k (plus 47k on the board).
- [x] **NX-Controller connector board** (`hardware/Nx-Controller`): finished 2026-12-05. Button *n* is the
      connector labelled BTN*n*.
- [x] **Core Power Shield** (`hardware/Core_Power_Shield`): finished 2026-12-05. All through-hole: the CPL is
      empty by design.
- [ ] Optional: a small ULN2803 board for coil turnouts on IO-Core-Basic.
- [ ] **Components check for the ordered boards** (owner, 2026-12-09): the Core Power Shield and the button ladder
      boards (Button Addon) are ordered. Make an inventory against their BOMs: do I have all the through-hole
      parts (headers, screw terminals, resistors for the ladder, buttons, DFPlayer, relays and so on), what is
      missing, and what must still be ordered? Do the same for the other boards when they are ordered.

## Firmware

- [x] **Docs: toggle input and DCC** (2026-12-07): Manual, PROTOCOL (.md + .html), GUI texts and help updated; the
      live "▶ press" button of a toggle input without a pin sends a press (SET_INPUT_STATE direction 2).

- [x] **Learn the DCC address with the config button** (2026-12-07): board option (type byte bit 7), twice a short press,
      the next accessory command is the first address of the toggle / absolute inputs that have one, consecutive in
      input order; inputs without an address are skipped; routes cannot have an address with the option on. Built
      in firmware and program. Flash is now 97 % (912 B free).
- [ ] **Parked: level crossing.** A simple version was built and tested in the simulator (commit 78a2523, taken out
      again on 2026-12-08, see the revert): one detector per track as an input type, closed while at least one is
      occupied, open after all were free for 2 s, two lists of steps (a train comes / all tracks free) on the first
      detector, a new action stops the running one, no EEPROM writes for its steps. The AHOB original (two sensors
      per track with direction memory, DCC override on one address) was not copied. Flash was 98 % (444 B free).
- [x] **Roco / Z21 address offset** (2026-12-07): board option, the received address plus 4 is the input's address.
- [ ] **Parked: Mega** (everything about an Arduino Mega board: `#ifdef` constants for outputs, inputs and servo
      objects in firmware and program, soft PWM on every pin, more than 16 DCC addresses, 65 lamps like ArSigDec).
- [ ] **Parked: thunder effect**: maybe a sequence / route can do it, try that first.
- Decided against (2026-12-07): lamps active low in software (solved in the settings / hardware), random on / off
  (needs min and max parameters), a timed step between two aspects (P-signal yellow), soft PWM, fading and a maximum
  brightness per lamp.
- [ ] Parked: trip option.

## Program (GUI)

- [x] Board types *IO-Core Basic* and *Power-Core* in the program, with what each board can do (2026-12-05).
- [ ] Help texts still partly describe the Nano: `output.link` (TX → RX with a common GND), `board.config` (button
      on D2), `board.bluetooth` (Nano wiring only).
- [ ] NX-Editor: an English interface.
- [ ] Translations: later (English only for now).

## Documentation

- [x] **Undo the "stall motor" mess** (2026-12-09, at the owner's request): it is "point motor", and the MTB MP1 has 3 wires
      and goes directly on the outputs like a coil turnout (Manual, Board guide, examples recipe 5, `mp1-decoder-8`).
      The relay diagrams `stall-motors-4` and `examples/mp1-decoder-8` are deleted; the MP1 uses the coil turnouts diagram.
- Note for the docs: `docs/Board.md` is quite good as it is (owner, 2026-12-07): keep its structure and wording.
- [ ] **Redo the examples** (`docs/examples.md`, the example files and their wiring diagrams) with the owner's
      specifications.
- [x] **Document the two new board options** (2026-12-08; Manual, `PROTOCOL.md/.html`, `EEPROM.md`): *Learn the DCC address with the config
      button* (type byte bit 7, already described) and *Roco / Z21 address offset* (type byte bit 4: the received
      address + 4 is the address of the inputs; its direction is not confirmed on a real Z21).
- [x] **Tutorial and feature overview** (2026-12-09): `Tutorial.md` (10 lessons, files in `docs/tutorial`,
      two joystick examples), `Features.md`, recipes 22–25 in `examples.md`.
- [ ] **Check the Austrian (ÖBB) signal** in lesson 8 / `docs/tutorial/lesson-08-signal-austria.json` against the official signal catalogue
      (Anlage 5 of the Austrian EisbBBV): the lamp assignment follows the Roco Z21 terminal list and is unverified (how
      many green lamps *Frei* has, how *Frei mit 40 / 60 km/h* and the distant signal are shown, whether the distant
      signal shares the mast). Then drop the "assumption" notes.
- [x] Screenshots of the tutorial lesson files (2026-12-09, `docs/images/tutorial`, bottom of `Tutorial.md`). Still wanted
      for the lesson text itself: the ladder *at a value* with a live reading, the frog relay choice, the aspect picker.
- [x] **Documents online** (2026-12-09): `docs/site/build_docs.py` renders Tutorial, Features, Manual, examples and Board guide
      as web pages on the GitHub Pages site (`.github/workflows/pages.yml`, `/docs/`). Goes live with the next push to master.
- [ ] **Naming "Action"** (2026-12-07): the program and the user documents (Manual, examples, help texts, README) say
      *Action* where they said *route*. Firmware, protocol, `EEPROM.md`, the board file keys and the NX controller
      keep *route* (the NX routes are real routes). Still to do: new screenshots and diagrams that show the word
      "Route" (`routes_explained.png` and others), and the translations (their source texts changed).
- [x] Wiring diagrams of the block signal examples on the Block Addon (2026-12-10): the three `block-signals-*` examples now
      use 3 blocks on the 3 IDC headers, the pins of the Addon (A, B, C, D, SENSOR) and have a diagram each.
- [x] Board pictures and wiring diagrams of IO-Core Basic and Power-Core (2026-12-05).
- [x] Wiring diagrams of every example and every tutorial lesson, on the IO-Core Basic and the Power-Core, with each
      turnout drawn as one group (drive, track and frog relay wired to the rails) (2026-12-09).
- [ ] An example file and a diagram for the analog shuttle train (recipe 21).
- [ ] `EEPROM.md`: the route pool table still says 2 / 4 bytes per step; the text says 3 / 5 bytes (layout 3).
- [x] Rename the GitHub repository GPIOcore → IO-Core and update the links (2026-12-11).
- [ ] Photos of the real boards.
- [ ] Screenshots: see below.

## Screenshots wanted

Take them in the light theme, at 100 % display scaling, with the window about 1400 × 900, from the newest
program. Save them in `docs/images/` with the name given.

**Check and retake** (the program has changed since they were made: P names on the IOcore board, levels, new
options):

| File | What it shows | Used in |
|---|---|---|
| `gui-elements.png` | the whole window with the parts labelled | Manual 2 |
| `File.png`, `Board.png`, `view.png` | the three menus | Manual 2 |
| `board-settings.png` | Board settings with board type *IOcore board* | Manual 2 |
| `outputs_explained_1.png` | an output with its pins (P names) | Manual 3 |
| `flashTime.png` | the switch time of a pulse output | Manual 3 |
| `outputs_explained_frogs.png` | frog relays with *Relays switch on LOW* | Manual 3 |
| `servo-explained.png` | servo output with Live, speed, bounce | Manual 3 |
| `PWM.png` | PWM output with fade time and H-bridge pair | Manual 3 |
| `inputs_explained.png`, `inputs_explained_2.png` | input function and direct control | Manual 4 |
| `analogInputs.png` | analog input with Live reading and *Use this value* | Manual 4 |
| `routes_explained.png` | a route with steps, wait times and *Repeat* | Manual 5 |
| `servo-output.png` | the program with a servo output | README |

**New:**

| File | What it shows |
|---|---|
| `connect.png` | the Port list with a CH340 board and the *Connected* state |
| `open-example.png` | the *Open example* dialog |
| `presets.png` | the Preset list with *Apply* |
| `levels.png` | View menu with Beginner / Advanced / Expert |
| `pin-in-use.png` | a pin list with a red pin ("in use: Out 3") |
| `custom-values.png` | Custom values of an input: servo angles, and a sound track |
| `route-starts-on.png` | *Route starts on: straight only / curved only* |
| `interlocking.png` | Board settings: route interlocking |
| `sound-output.png` | a sound effect output, and "♪ 3" in Live test |
| `export-import.png` | the Export and Import dialogs |
| `bluetooth-setup.png` | *Set up Bluetooth (HC-05)* |
| `simulate-joystick.png` | Simulate with the follow slider of the joystick example |
| `light-effect.png` | the list of light effects |
| `block-signal.png` | a block signal output with own / next block and the three aspects (Expert) |

**Photos (when the boards are there):** IO-Core-Basic and IO-Core-Power (top view), a servo on the header, a relay
module on the header, an LED on a TTL pin (Basic), a coil turnout on OUT and VCC (+) (Power), the block signal
board, the motor driver board, the button ladder board.

**Not used any more** (can be deleted, or used again after a retake): `dark-mode.png`, `outputs_explained_2.png`,
`pin-map.png` (the pin map is gone from the program), `route-input.png`, `signal-export-mode.png`,
`signal-output.png`, `switch_time.png`.
