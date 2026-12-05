# IOcore: what is still open

Status 2026-12-01. The software is complete and tested in the simulator (74 firmware and 52 program tests). The
hardware is being redesigned: the prototype board is split into **IO-Core-Basic** and **IO-Core-Power**.

## Hardware

### IO-Core-Basic (`hardware/IO-Core`)

Status 2026-12-05: the layout is finished except for the GND vias.

- [ ] Place GND stitching vias between the GND zones on F.Cu and B.Cu, then refill the zones and run DRC.

The items below date from 2026-12-01 and have not been checked against the finished layout:

- [ ] Redesign from the prototype: remove the 16 amplified outputs (NPN + MOSFET stages, OUT / VCC (+) terminals,
      flyback diodes, VCC bulk capacitor if no longer needed).
- [ ] Pin headers (TTL, 5V, GND) as they are now, plus loose screw terminals.
- [ ] Next revision of the headers: one 1×18 strip per row instead of 4 + 4 + 4 + 4 + 2; move J2901–J2903 0.051 mm
      to the right so the whole row is on 2.54 mm pitch.
- [ ] R2105 / R2106 (A6 / A7 pull-ups) back to 10k: they became 47k together with the base resistors.
- [ ] Mounting holes: if the board must fit the dccNext enclosures, use their hole pattern (72.5 × 68 mm,
      13.5 / 3.8 mm from the top-left corner) and keep the terminals out of the way.
- [ ] Screw terminal part numbers: C880572 (on J301, J1101, J2501) is a pluggable header, not a screw terminal;
      J3007 / J3101 have no part number. Candidate: DORABO DB125-3.5-2P (C466970).

### IO-Core-Power (`hardware/IO-Core-Power`)

- [ ] Drop the NPN inverters: pin → series resistor → MOSFET gate, with a pull-down on the gate (about 100k) so
      every OUT is off while the board starts. The 4k7 pull-up on the port pin must go then.
- [ ] Same items as Basic: R2105 / R2106, headers, terminal part numbers, mounting holes.
- [ ] Open the project and decide what to do with the unsaved changes in `_autosave-IO-Core-Power.kicad_pcb`
      (also in Basic): KiCad offers to restore them.

### Both boards (from the [hardware action list](HARDWARE_TODO_IOcore.md))

- [ ] Input voltage: the buck takes 21 V; 16 V AC from a model railway transformer is too much. Consider a buck
      for 28–36 V, or keep "12–18 V DC / 10–14 V AC" in the documentation.
- [ ] Advice items still open: LDO temperature (measure on the first board), C902 DNP, AREF 100 nF, current-limited
      5V outputs, USB-C.
- [ ] Test the first boards: power, DCC input, board link, USB and Bluetooth, DFPlayer, servos, outputs.

### Add-on boards

- [ ] **Block signal board** (`hardware/blockPcb`): occupancy detector, an L293 per signal (common anode and common
      cathode), the relay for the stop section. Decide how a common-anode signal gets the right polarity (jumper
      with an XOR / inverter on the board, or something else).
- [ ] **Motor driver board** with a DRV8871 (analog trains, motors).
- [x] **Button ladder board** (`hardware/IO-Core Button Addon`): finished 2026-12-05.
- [ ] Set the ladder values in the examples after R2105 / R2106 are decided.
- [ ] **NX-Controller connector board** (`hardware/Nx-Controller`): the connectors are final; reroute the board and
      finish the silkscreen texts.
- [x] **Core Power Shield** (`hardware/Core_Power_Shield`): finished 2026-12-05.
- [ ] Optional: a small ULN2803 board for coil turnouts on IO-Core-Basic.

## Firmware

- [ ] **Level crossing** feature (designed, not built): per track two detectors with direction memory, a close
      route and an open route that aborts the close route, a second train closes at once and restarts the sound,
      servos driven by the crossing do not store their position in EEPROM.
- [ ] Parked ideas: thunder effect, trip option.

## Program (GUI)

- [ ] Help texts (`software/IOcore-Configurator/i18n/info/en/*.html`) still describe the Nano: `output.link` (TX →
      RX with a common GND), `input.pin` (A6 without a pull-up), `output.pins` (D names), `app.start`,
      `board.config` (button on D2), `board.bluetooth` (Nano wiring only). Add the IOcore board everywhere.
- [ ] Idea: board types *IOcore Basic* and *IOcore Power*, so the program can warn when a coil or a strip is set up
      on a Basic board.
- [ ] Translations: later (English only for now).

## Documentation

- [ ] Wiring diagrams of the block signal examples, when the block signal board is ready.
- [ ] Board picture and wiring diagrams of IO-Core-Basic, when it is designed (the library and the diagrams now
      show IO-Core-Power).
- [ ] An example file and a diagram for the analog shuttle train (recipe 21).
- [ ] `EEPROM.md`: the route pool table still says 2 / 4 bytes per step; the text says 3 / 5 bytes (layout 3).
- [ ] Rename the GitHub repository GPIOcore → IOcore, then update the links.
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
