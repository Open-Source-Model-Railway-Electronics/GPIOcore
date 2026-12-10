# The IOcore boards

IOcore runs on an Arduino Nano, a DCCnext, or on a board made for it. There are two IOcore boards, a shield for a
Nano, and a few small boards you plug onto them:

| Board | What it is | For |
|---|---|---|
| [**IO-Core Basic**](#io-core-basic) | The decoder with pin headers, IDC headers and screw terminals; sound on board | servos, relay modules, LEDs, buttons, sensors, sound, satellite boards |
| [**Power-Core**](#power-core) | A decoder with **16 amplified outputs** (MOSFETs) in screw terminals | coil turnouts, bistable relays, 12–16 V lamps, LED strips, signals with bulbs |
| [**Core Power Shield**](#core-power-shield-nano) | A carrier for an Arduino Nano with power, DCC, sound and Bluetooth | an IOcore decoder from a Nano you already have |
| [**Button Addon**](#button-addon) | 8 push buttons on one analog pin (resistor ladder) | control panels |
| [**NX connector board**](#nx-connector-board) | The connector board for an NX control panel: 8 × 8 buttons and LEDs | the NX controller |
| [**IO-Core Block Addon**](#io-core-block-addon) | One block: occupancy detector, signal driver, servo connector and stop-section relays, on an IDC cable | automatic block signals |
| Motor driver board | A DRV8871 H-bridge | analog trains, motors, a turntable (being designed) |

![The NX connector board on an IO-Core Basic, an IO-Core Basic and a Power-Core](images/boards-3d.png)

*From left to right: the NX connector board on an IO-Core Basic, an IO-Core Basic, and a Power-Core.*

> **Status:** the IO-Core Basic, Power-Core, Core Power Shield, Button Addon, Block Addon and NX connector board are designed; the first boards are
> still to be built and tested. The values on this page come from the design and the datasheets. Wiring diagrams
> for every board are in [docs/wiring](wiring/README.md).

## Contents

- [Which board do I need?](#which-board-do-i-need)
- [IO-Core Basic](#io-core-basic)
- [Power-Core](#power-core)
- [What the IOcore boards share](#what-the-iocore-boards-share): [power](#power), [DCC](#dcc), [sound](#sound),
  [board link](#board-link-more-boards-together), [USB, Bluetooth and the buttons](#usb-bluetooth-and-the-buttons)
- [Core Power Shield (Nano)](#core-power-shield-nano)
- [Button Addon](#button-addon)
- [IO-Core Block Addon](#io-core-block-addon)
- [NX connector board](#nx-connector-board)
- [Add-on boards](#add-on-boards)
- [Pin list](#pin-list)
- [Safety rules](#safety-rules)

## Which board do I need?

| You want to … | IO-Core Basic | Power-Core |
|---|---|---|
| Move servo turnouts, semaphores, barriers, doors | ✓ up to 16 | – |
| Switch relay modules (frog relays, a relay decoder) | ✓ | – |
| Light LEDs | ✓ small LEDs, a resistor is on the board | ✓ with their own resistor, any number |
| Light effects, a level crossing with LEDs and a bell | ✓ | – |
| Play sounds | ✓ | – |
| Read buttons, switches, track sensors, a joystick | ✓ | Button Addon on P18 only |
| Link boards, use DCC, set up over Bluetooth | ✓ | ✓ |
| Throw **coil** turnouts (Peco, Roco, Fleischmann) | – | ✓ up to 8 |
| Switch **bistable relays** (Viessmann 5552 and the like) | – | ✓ up to 8 |
| Light **12–16 V lamps**, signals with bulbs | – | ✓ |
| Dim **LED strips** (day and night) | – | ✓ 6 ports with PWM |
| Point motors with 3 wires (MTB MP1) | – | ✓ up to 8, direct |
| Automatic block signals | ✓ with the Block Addon | – |

**Rule of thumb:** servos, LEDs, sensors and sound → **IO-Core Basic**. Coils, lamps and strips → **Power-Core**.
Most layouts use one of each, linked with two wires.

In the IOcore Configurator choose the board type that matches your board: **IO-Core Basic** or **Power-Core**.
The program then only offers what the board can do (no servos or sound on a Power-Core, for example).

## IO-Core Basic

| 3D view | Top side |
|---|---|
| ![IO-Core Basic, 3D view](images/io-core-basic-3d.png) | ![IO-Core Basic, top side](images/io-core-basic-top.png) |

| Part | What it does |
|---|---|
| **TTL / 5V / GND header** (right) | 18 ports, P1 at the bottom. Three rows: TTL (the signal, 0 or 5 V), 5V, GND. A servo cable fits straight on |
| **3 IDC headers** (2 × 5) | P1–P5, P6–P10 and P11–P15 for satellite boards (Block Addon and others) on a flat cable |
| **Screw terminals** (left) | 12V (POW), DCC IN, L IN and L OUT (board link), SPEAKER |
| ATmega328P with USB (CH340) | the decoder; set up with the IOcore Configurator over USB |
| **DFPlayer Mini** | plays MP3 files from a micro SD card on the speaker |
| Bluetooth socket | an HC-05 module, to set up the board without a cable |
| RESET and CONFIG buttons | restart; set servos with your DCC throttle |
| EXTRA MEMORY solder jumpers | for the NX controller (see below) |
| 12V OK and 5V OUT OK LEDs | the supply is on |

### The pin header

| Row | What it is |
|---|---|
| **TTL** | the signal of the port: 0 V or 5 V, through a 330 Ω resistor on the board |
| **5V** | 5 V for the part on that port |
| **GND** | ground |

A servo cable fits straight on a column: **orange = TTL, red = 5V, brown = GND**. Check the colours of your servo
before you plug it in.

- **Servos:** up to 16. The 5 V on the header can feed many servos, but a servo that blocks draws a lot. Keep the
  servo arms free.
- **LEDs** go straight from **TTL to GND** (long leg, +, on TTL). The 330 Ω resistor on the board gives an LED
  about 9 mA: no extra resistor needed.
- **Mind the total:** the microcontroller gives about **150–200 mA in total**. That is about 8 LEDs on at the
  same time. Want more? Use low-current LEDs, or a Power-Core.
- **Signals** on TTL: use signals with a **common −** (common cathode): the common wire on GND, each lamp on its
  own TTL pin. Signals with a common + go through the Block Addon.
- **Buttons and switches:** between **TTL and GND**. Every pin has a pull-up, so you need nothing else.
- **Track sensors** (occupancy detectors, light barriers, reed switches): the output of the sensor on TTL, its
  power on 5V and GND. The sensor must pull the pin to GND when a train is there.
- **Relay modules** (the common blue 5 V boards): IN1, IN2, … on TTL, VCC on 5V, GND on GND.
  - Most of these modules switch on when IN is **LOW**. For **frog relays** tick **Relays switch on LOW** in the
    program.
  - For a **plain relay decoder** (a relay per output) use modules that switch on **HIGH**. Many modules have a
    jumper **H / L**: put it on **H**.
- **P17 / P18:** inputs only: buttons, a [Button Addon](#button-addon) or a joystick. They have their own pull-up.

| Servos | Relay modules |
|---|---|
| [![16 servos](wiring/io-core-basic/servos-16.png)](wiring/io-core-basic/servos-16.png) | [![16 relays](wiring/io-core-basic/relays-16.png)](wiring/io-core-basic/relays-16.png) |
| **LEDs** | **Button Addons on P17 and P18** |
| [![8 LEDs](wiring/io-core-basic/leds-8.png)](wiring/io-core-basic/leds-8.png) | [![Button Addons](wiring/io-core-basic/button-addons.png)](wiring/io-core-basic/button-addons.png) |

*Click a diagram for the full size.*

### The IDC headers

Each 2 × 5 header carries five ports for a satellite board on a flat cable:

| Pin | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| **Signal** | GND | port 1 | port 2 | GND | port 3 | port 4 | port 5 | 5V | GND | VCC |

Port 1–5 are P1–P5, P6–P10 or P11–P15. **VCC** is the supply voltage after the bridge rectifier, for relays or
lamps on the satellite board. The ports on an IDC header are the same pins as on the pin header: a port that is
used by a satellite board is not free on the pin header.

### Solder jumpers EXTRA MEMORY

There is room for an extra memory chip (EEPROM) for the **NX controller**. It connects through two solder jumpers
next to the text *EXTRA MEMORY*.

- **Leave them open** on a normal IOcore board.
- Only on a board that runs the NX controller software: close both with a blob of solder. Then P15 and P16 belong
  to the memory chip: do not connect anything to them.

## Power-Core

![Power-Core, 3D view](images/power-core-3d.png)

| Part | What it does |
|---|---|
| **8 output terminals** (bottom right) | 16 amplified outputs P1–P16, in blocks of three: **OUT, VCC (+), OUT** |
| **P18 header** (3 pins: GND, +5V, P18) | for a [Button Addon](#button-addon): 8 buttons |
| **Screw terminals** (top) | POW, DCC IN, board link in and out |
| ATmega328P with USB (CH340) | the decoder |
| Bluetooth socket, RESET and CONFIG buttons, ICSP | as on the IO-Core Basic |
| VCC OK and 5V OK LEDs | the supply is on |

The Power-Core has **no pin header, no servos and no sound**. Light effects (blinking patterns, fire, TV, …) are
for the IO-Core Basic; the Power-Core switches, pulses and dims.

### The amplified outputs

Each output is a MOSFET that switches its **OUT** to GND. The two outputs in a block share the **VCC (+)** in the
middle.

1. The **+** of the part goes to **VCC (+)**.
2. The **−** of the part goes to **OUT**.
3. When the output is on, the part gets the full voltage of POW.

- **Current:** up to about 1 A per output.
- **Coils** (turnout motors, uncouplers, bistable relays): coil COM on VCC (+), coil A and coil B on the two OUTs
  of a block. Use a *pulse* output in the program, so the coil cannot burn out.
- **No extra diodes needed:** every OUT has a flyback diode to VCC (+).
- **LED strips:** + on VCC (+), − on OUT. Only **P1, P3, P4, P7, P8 and P9** can dim (PWM); the other ports switch a
  strip on and off.
- **LEDs** on OUT need a resistor (about 1 kΩ at 12 V, 1.5 kΩ at 18 V). Many signals and lamps for model railways
  already have one inside.
- **Signals:** use signals with a **common +** (common anode): the common wire to VCC (+), each lamp wire to its
  own OUT.
- **Point motors with 3 wires** (MTB MP1): the common wire (COM +) on VCC (+), the other two wires (poz1, poz2) on
  two OUTs of a terminal, like a coil turnout. The motor takes about 150 mA while it moves and stops itself at the end
  of its travel (see the MP1 manual for the exact data).
- At power-up all outputs stay **off** until the board has started.
- **P17** is not a free port on the Power-Core: it is the current measurement of all outputs together (A6, a
  0.1 Ω shunt). With the board type set to **Power-Core** the firmware guards it: above **3.5 A** all outputs go off
  at once, above **3 A** after 75 ms; after 5 s they come back. Three trips in a row: they stay off until you reset
  the board. The LED on D13 flickers while the outputs are off, and the program shows a message. A short circuit on
  a strong supply is faster than any firmware: fuse the supply too.
- The four 1206 shunt resistors carry about 0.23 W each at 3 A: 3 A is the most for continuous use.

| Coil turnouts | Bistable relays |
|---|---|
| [![8 coil turnouts](wiring/power-core/coil-turnouts-8.png)](wiring/power-core/coil-turnouts-8.png) | [![8 bistable relays](wiring/power-core/bistable-relays-8.png)](wiring/power-core/bistable-relays-8.png) |
| **LED strips (PWM)** | **Button Addon on P18** |
| [![LED strips](wiring/power-core/led-strips.png)](wiring/power-core/led-strips.png) | [![Button Addon](wiring/power-core/button-addon.png)](wiring/power-core/button-addon.png) |

## What the IOcore boards share

### Power

- **POW** takes **12–18 V DC** or **10–14 V AC** from a transformer. A bridge rectifier is on the board, so the
  polarity does not matter.
- **Do not use the 16 V AC output of a model railway transformer.** Without load it gives up to about 22 V peak,
  more than the power supply on the board (21 V) can take. Use a 12–15 V DC adapter, or a 12 V AC output.
- The board makes its own 5 V: one supply for the header and the modules, a small one for the microcontroller. A
  short circuit on the header does not reset the board.
- **USB alone** powers only the microcontroller, so you can set up a board on your desk without a power supply.
  Servos, outputs and sound need POW.
- **Power-Core:** the voltage on POW is also the voltage on every **VCC (+)**. Choose the supply for your coils
  and strips (most are 12 V or 16 V).

### DCC

- Connect **DCC** to the track or to the track output of your command station. Either way round.
- Up to about **19 V** on the track is fine.
- The DCC input is optically isolated: the board does not share a GND with the track.
- No DCC? Leave the terminal empty. Buttons and sensors work without it.

### Sound

IO-Core Basic and Core Power Shield.

- The **DFPlayer Mini** MP3 player is on the board. Put a micro SD card in it with a folder `MP3` and the files
  `0001.mp3`, `0002.mp3`, …
- Connect a small **4–8 Ω speaker** to **SPEAKER**.
- In the program you add an output of type **Sound effect**. See the [manual](Manual.md#sound-effect).
- The DFPlayer listens to the same serial line as USB and the board link: sound plays only when **no PC is
  connected**, and a board with sound cannot send on the board link.

### Board link: more boards together

One board with the buttons, other boards with the turnouts: link them with two wires.

- **LINK OUT** (L OUT) of the first board → **LINK IN** (L IN) of the second board. LINK OUT of the second → LINK
  IN of the third, and so on. IO-Core Basic and Power-Core can be mixed.
- Two wires, **either way round**. There is an optocoupler on LINK IN, so the boards do not need a common GND.
- Keep the wires short: the boards should be close to each other.
- While a Bluetooth module sits in its socket, LINK IN does not work. That is on purpose: Bluetooth is for
  setting up the board, not for running the layout.
- How to set it up in the program: [manual, board link](Manual.md#board-link-let-boards-work-together).

### USB, Bluetooth and the buttons

- **USB (mini-B):** to the PC. The program sets up the board and puts new firmware on it.
- **Bluetooth socket:** for an **HC-05** module (pin order of the common ZS-040 boards: EN, VCC, GND, TXD, RXD,
  STATE). Then you can set up the board without a cable: *Board → Set up Bluetooth (HC-05)*.
- **RESET:** restarts the board.
- **CONFIG:** hold it for 2 seconds to set servos with your DCC throttle, without a PC. See the
  [manual](Manual.md#setting-servos-at-the-layout).
- **ICSP:** only to put a new bootloader on the microcontroller. You do not need it.

## Core Power Shield (Nano)

![Core Power Shield, 3D view](images/core-power-shield-3d.png)

| Top | Bottom |
|---|---|
| ![Core Power Shield, top](images/core-power-shield-top.png) | ![Core Power Shield, bottom](images/core-power-shield-back.png) |

A carrier board for an **Arduino Nano**: plug the Nano in and it is an IOcore decoder with the same firmware.

| Part | What it does |
|---|---|
| **POW** terminal | 12–18 V DC or 10–14 V AC, any polarity; makes the 5 V for the Nano |
| **DCC** terminal | the track, optically isolated |
| **Speaker** terminal and DFPlayer | sound effects |
| Bluetooth socket | an HC-05 module |
| Nano socket | the Nano itself: wire the ports on the Nano's pins (P1 = D3 … P18 = A7, see the [pin list](#pin-list)) |

Choose the board type **Nano** in the program. The shield has no amplified outputs and no board link terminals.

## Button Addon

![Button Addon, 3D view](images/button-addon-3d.png)

Eight push buttons on **one** analog input. Each button connects a different point of a resistor ladder (1 kΩ
steps, 10 kΩ pull-up on the board), so the board knows from the voltage which button is pressed.

- **Header** (3 pins): **OUT** to P17 or P18, **+5V** to 5V, **GND** to GND. On the Power-Core: the P18 header.
- **Buttons:** between button 1–8 and **COM**. Screw terminals or a pin header, and a row of pads for buttons on a
  front panel.
- In the program: an analog input on P17 or P18, and a **learn** step per button (*Use this value*). See the
  [manual, analog inputs](Manual.md#analog-inputs).
- One button at a time: two buttons together give a value in between.

## IO-Core Block Addon

![IO-Core Block Addon, 3D view](images/block-addon-3d.png)

Everything for one block on a small board, on an IDC header of the IO-Core Basic (flat cable, see
[The IDC headers](#the-idc-headers)): the five ports of that header and its VCC drive it.

- **Occupancy detector:** an EL814 optocoupler with a bridge rectifier in the track feed. It reports a train in the
  block to the IO-Core Basic as a **Sensor** input.
- **Signal driver:** a ULN2003 for a signal with a **common +**: lamps A–D, V+ and V− on the screw terminals.
- **Servo connector** (Se, 5V on the terminals) for a semaphore arm.
- **Stop section:** two relays switch the track sections *Slow*, *Fast*, *Break* and *Stop*. Lamp D (red) also
  switches the relay that cuts the track in front of the signal; that is why red is always lamp D in the program.
- In the program: a **block signal** output with own block / next block, and the detector as a Sensor input. See
  the [manual, block signals](Manual.md#block-signals) and the examples `block-signals-*`.

- **Wiring:** the ten pins of the IDC header are GND, A, B, GND, C, D, SENSOR, +5V, GND and VCC (pin 1 to pin 10),
  so the five ports of a header are lamp A, B, C, D and the detector (P1–P5, P6–P10 or P11–P15). One board holds
  3 Block Addons. The complete wiring, with the signal and the track, is in the diagrams
  [3 linked blocks](wiring/examples/block-signals-3-colour.png),
  [main and distant signals](wiring/examples/block-signals-main-distant.png) and
  [semaphore arms](wiring/examples/block-signals-semaphore.png).

## NX connector board

| Top | Bottom |
|---|---|
| ![NX connector board, top](images/nx-controller-top.png) | ![NX connector board, bottom](images/nx-controller-bottom.png) |

![The NX connector board on an IO-Core Basic](images/nx-controller-on-io-core-3d.png)

The connector board of the **NX controller**: an 8 × 8 matrix of buttons and LEDs for an entrance-exit (NX)
control panel. It plugs straight onto the pin header of an IO-Core Basic with one 18-pin header: **ROW1–ROW8**
on P8–P1, **COL1–COL2** on P18 / P17 and **COL3–COL8** on P14–P9. P15 / P16 stay free: they are the route memory
(24LC256, close the EXTRA MEMORY jumpers). Button *n* is the connector labelled BTN*n*. The NX controller
software and its route editor are in `software/NX-Controller` and `software/NX-Editor`; the editor also runs
online: <https://open-source-model-railway-electronics.github.io/GPIOcore/nx-editor/>.

## Add-on boards

> This board is being designed. This section says what it is for; the wiring follows when it is ready.

| Board | Connects to | What it does |
|---|---|---|
| **Motor driver board** | Two PWM ports (for example P1 and P9), GND, and its own motor supply | A DRV8871 H-bridge: forward, reverse and speed for a DC motor or an analog track. Use two PWM outputs with **H-bridge pair**. |

## Pin list

The same on both IOcore boards and on a Nano.

| Port | Arduino pin | PWM | IO-Core Basic | Power-Core |
|---|---|---|---|---|
| P1 | D3 | ✓ 122 Hz | IDC 1 | |
| P2 | D4 | | IDC 1 | |
| P3 | D5 | ✓ 976 Hz | IDC 1 | |
| P4 | D6 | ✓ 976 Hz | IDC 1 | |
| P5 | D7 | | IDC 1 | |
| P6 | D8 | | IDC 2 | |
| P7 | D9 | ✓ 490 Hz | IDC 2; no PWM while a servo is in use | |
| P8 | D10 | ✓ 490 Hz | IDC 2; no PWM while a servo is in use | |
| P9 | D11 | ✓ 122 Hz | IDC 2 | |
| P10 | D12 | | IDC 2 | |
| P11 | A0 | | IDC 3; can also be an analog input | |
| P12 | A1 | | IDC 3; can also be an analog input | |
| P13 | A2 | | IDC 3; can also be an analog input | |
| P14 | A3 | | IDC 3; can also be an analog input | |
| P15 | A4 | | IDC 3; extra memory when the jumpers are closed | |
| P16 | A5 | | extra memory when the jumpers are closed | |
| P17 | A6 | | input only, analog | current measurement, not free |
| P18 | A7 | | input only, analog | input only: Button Addon header |

Used by the board itself: D0 / D1 (USB, board link, DFPlayer, Bluetooth), D2 (DCC and the CONFIG button), D13
(the LED).

## Safety rules

- Switch the power off before you change wires.
- Never connect POW to the 230 V mains. Use a transformer or an adapter made for it.
- Do not connect the TTL pins to more than 5 V.
- A short circuit on an OUT terminal or between VCC (+) and GND can damage the board. Check your wiring before you
  switch on.
