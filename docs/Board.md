# The IOcore board

The IOcore board is an Arduino Nano made for the model railway. Everything is on one board: the
microcontroller, USB, a DCC input, a power supply, 16 amplified outputs, an MP3 player and a link to the next
board. You only add the things you want to control.

> **Status:** the first boards are being made. The values on this page come from the design and the datasheets;
> they are checked again when the boards are tested.

![IOcore board: what goes where](images/iocore-board.svg)

## Contents

- [What you connect where](#what-you-connect-where)
- [Power](#power)
- [The two kinds of outputs](#the-two-kinds-of-outputs)
- [Pin headers: servos, buttons, sensors, relay modules](#pin-headers-servos-buttons-sensors-relay-modules)
- [Amplified outputs: lamps, coils, signals, LED strips](#amplified-outputs-lamps-coils-signals-led-strips)
- [DCC](#dcc)
- [Sound](#sound)
- [Board link: more boards together](#board-link-more-boards-together)
- [USB, Bluetooth and the buttons](#usb-bluetooth-and-the-buttons)
- [Solder jumpers JP201 / JP202](#solder-jumpers-jp201--jp202)
- [Pin list](#pin-list)
- [Safety rules](#safety-rules)

## What you connect where

| Terminal or header | What goes there |
|---|---|
| **POW** | Your power supply, 12–18 V DC or 10–14 V AC. Either way round. |
| **DCC** | The track or your command station. Leave it empty without DCC. |
| **SPK** | A small speaker for the sound outputs. |
| **LINK IN / LINK OUT** | Two wires to the previous and the next IOcore board. |
| **Pin headers** (3 rows: TTL, 5V, GND) | Servos, push buttons, switches, track sensors, relay modules, a joystick. |
| **OUT + VCC (+)** terminals | Lamps, LEDs with a resistor, signals, turnout coils, LED strips. |
| **USB** | Your PC, to set up the board. |

Every example has a full wiring diagram: see [examples](examples.md).

## Power

- **POW** takes **12–18 V DC** or **10–14 V AC** from a transformer. A bridge rectifier is on the board, so the
  polarity does not matter.
- **Do not use the 16 V AC output of a model railway transformer.** Without load it gives up to about 22 V peak,
  and that is more than the power supply on the board (21 V) can take. Use a 12–15 V DC adapter, or a 12 V AC
  output.
- The voltage on POW is also the voltage on every **VCC (+)** terminal. A coil or an LED strip therefore gets
  the voltage of your power supply. Choose the supply for your coils and strips (most are 12 V or 16 V).
- From POW the board makes two 5 V supplies:
  - **5V on the pin headers** (for servos and modules), from a switching regulator.
  - **5 V for the microcontroller**, from its own small regulator. A short circuit on the headers does not
    reset the board.
- **USB alone** also powers the microcontroller, so you can set up a board on your desk without a power supply.
  Servos, outputs and sound need POW.

## The two kinds of outputs

Every port **P1–P16** has two connections. You choose per port which one you use.

| | Pin header **TTL** | Terminal **OUT** |
|---|---|---|
| What it is | the signal itself, 0 V or 5 V | a switch to GND, for the voltage on POW |
| Current | a few mA | up to about 1 A |
| Use it for | servos, relay modules, other boards and modules | lamps, coils, signals, LED strips, plain relays |

Both are always active: when P3 is on, the TTL pin of P3 is high **and** OUT P3 is switched on. Use one of the
two per port, not both.

**P17 and P18** (A6 and A7) are inputs only: they have a TTL pin but no OUT terminal.

## Pin headers: servos, buttons, sensors, relay modules

The headers have three rows, one column per port:

| Row | What it is |
|---|---|
| **TTL** | the signal of the port (top row) |
| **5V** | 5 V for the part on that port |
| **GND** | ground |

A servo cable fits straight on a column: **orange = TTL, red = 5V, brown = GND**. Check the colours on your servo
before you plug it in.

- **Servos:** up to 16. The 5 V on the headers can feed many servos, but servos that block draw a lot. Keep the
  servo arms free.
- **Buttons and switches:** between **TTL and GND**. The board has a pull-up on every pin, so you need nothing
  else.
- **Track sensors** (occupancy detectors, light barriers, reed switches): the output of the sensor on TTL, its
  power on 5V and GND. The sensor must pull the pin to GND when a train is there.
- **Relay modules** (the common blue 5 V boards): IN1, IN2, … on the TTL pins, VCC on 5V, GND on GND. Most of
  these modules switch on when IN is LOW: tick **Relays switch on LOW** at the frog relays in the program.
- **P17 / P18:** buttons, a resistor ladder or a joystick. They have their own pull-up resistor on the board.

## Amplified outputs: lamps, coils, signals, LED strips

The OUT terminals are in four green blocks at the bottom right. Each block has two rows of three:
**OUT, VCC (+), OUT**. The two outputs next to a VCC (+) share it.

How to connect a part:

1. The **+** of the part goes to **VCC (+)**.
2. The **−** of the part goes to **OUT Pn**.
3. When the output is on, OUT connects to GND and the part gets the full voltage of POW.

- **LEDs** need a resistor (about 1 kΩ at 12 V, 1.5 kΩ at 18 V). Many signals and lamps for model railways
  already have one inside.
- **Signals:** use signals with a **common +** (common anode): the common wire to VCC (+), each lamp wire to its
  own OUT.
- **Coils** (turnout motors, uncouplers): use a *pulse* output in the program, so the coil cannot burn out.
- **No extra diodes needed:** every OUT already has a flyback diode to VCC (+) for coils, relays and motors.
- **Motors that must change direction** (stall motors like MTB MP1 or Tortoise) need both polarities. An OUT
  only switches to GND, so use two relay channels for each motor. See the `mp1-decoder-8` example.
- At power-up all outputs stay **off** until the board has started.

## DCC

- Connect **DCC A / DCC B** to the track or to the track output of your command station. Either way round.
- Up to about **19 V** on the track is fine.
- The DCC input is optically isolated: the board does not need to share a GND with the track.
- No DCC? Leave the terminal empty. Buttons and sensors work without it.

## Sound

- The **DFPlayer Mini** MP3 player is on the board. Put a micro SD card in it with a folder `MP3` and the files
  `0001.mp3`, `0002.mp3`, …
- Connect a small **4–8 Ω speaker** to **SPK**.
- In the program you add an output of type **Sound effect**. See the [manual](Manual.md#sound-effect).
- The DFPlayer listens to the same serial line as USB and the board link: sound plays only when **no PC is
  connected**, and a board with sound cannot send on the board link.

## Board link: more boards together

One board with the buttons, other boards with the turnouts: link them with two wires.

- **LINK OUT** of the first board → **LINK IN** of the second board. LINK OUT of the second → LINK IN of the
  third, and so on.
- Two wires, **either way round**. There is an optocoupler on LINK IN, so the boards do not need a common GND.
- Keep the wires short: the boards should be close to each other.
- While a Bluetooth module sits in its socket, LINK IN does not work. Take the module out when the layout runs.
- How to set it up in the program: [manual, board link](Manual.md#tx-link-let-boards-work-together).

## USB, Bluetooth and the buttons

- **USB (mini-B):** to the PC. The program sets up the board and puts new firmware on it.
- **Bluetooth socket:** for an **HC-05** module (pin order of the common ZS-040 boards: EN, VCC, GND, TXD, RXD,
  STATE). Then you can set up the board without a cable: *Board → Set up Bluetooth (HC-05)*.
- **RESET:** restarts the board.
- **CONFIG:** hold it for 2 seconds to set servos with your DCC throttle, without a PC. See the
  [manual](Manual.md#setting-servos-at-the-layout).
- **ICSP:** only to put a new bootloader on the microcontroller. You do not need it.

## Solder jumpers JP201 / JP202

There is room for an extra memory chip (EEPROM) for the **NX controller**. It connects through two solder
jumpers next to the text *EXTRA MEMORY*.

- **Leave them open** on a normal IOcore board.
- Only on a board that runs the NX controller software: close both with a blob of solder. Then P15 and P16
  belong to the memory chip: do not connect anything to them.

## Pin list

| Port | Arduino pin | PWM | Note |
|---|---|---|---|
| P1 | D3 | ✓ 122 Hz | |
| P2 | D4 | | |
| P3 | D5 | ✓ 976 Hz | |
| P4 | D6 | ✓ 976 Hz | |
| P5 | D7 | | |
| P6 | D8 | | |
| P7 | D9 | ✓ 490 Hz | no PWM while a servo is in use |
| P8 | D10 | ✓ 490 Hz | no PWM while a servo is in use |
| P9 | D11 | ✓ 122 Hz | |
| P10 | D12 | | |
| P11 | A0 | | can also be an analog input |
| P12 | A1 | | can also be an analog input |
| P13 | A2 | | can also be an analog input |
| P14 | A3 | | can also be an analog input |
| P15 | A4 | | used by the extra memory when JP201 / JP202 are closed |
| P16 | A5 | | used by the extra memory when JP201 / JP202 are closed |
| P17 | A6 | | input only, analog |
| P18 | A7 | | input only, analog |

Used by the board itself: D0 / D1 (USB, board link, DFPlayer, Bluetooth), D2 (DCC and the CONFIG button), D13
(the LED).

## Safety rules

- Switch the power off before you change wires.
- Never connect POW to the 230 V mains. Use a transformer or an adapter made for it.
- Do not connect the TTL pins to more than 5 V.
- A short circuit on an OUT terminal or between VCC (+) and GND can damage the board. Check your wiring before you
  switch on.
