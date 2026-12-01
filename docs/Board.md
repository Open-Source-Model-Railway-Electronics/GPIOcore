# The IOcore boards

IOcore runs on an Arduino Nano, a DCCnext, or on a board made for it. There are two IOcore boards, plus a few
small add-on boards:

| Board | What it is | For |
|---|---|---|
| **IO-Core-Basic** | The decoder with pin headers and screw terminals, without power outputs | servos, relay modules, LEDs, buttons, sensors, sound, add-on boards |
| **IO-Core-Power** | The same decoder plus **16 amplified outputs** (MOSFETs) | everything above, plus coils, 12–16 V lamps, LED strips, signals with bulbs |
| Block signal board | An occupancy detector and a signal driver (L293) for one block | automatic block signals, common anode and common cathode signals |
| Motor driver board | A DRV8871 H-bridge | analog trains, motors, a crane, a turntable |
| Button ladder board | Up to 8 push buttons on one pin | control panels |

> **Status:** the boards are being designed. The first prototype (the picture below) became IO-Core-Power; the
> Basic board is made from it. The values on this page come from the design and the datasheets and are checked
> again when the boards are tested. Details such as the place of a terminal can still change.

![IOcore board: what goes where](images/iocore-board.svg)

*The prototype of IO-Core-Power. IO-Core-Basic has the same parts, without the amplified outputs at the bottom
right.*

## Contents

- [Which board do I need?](#which-board-do-i-need)
- [What both boards have](#what-both-boards-have)
- [Power](#power)
- [Pin headers: servos, buttons, sensors, relay modules](#pin-headers-servos-buttons-sensors-relay-modules)
- [IO-Core-Basic: LEDs and add-on boards](#io-core-basic-leds-and-add-on-boards)
- [IO-Core-Power: the amplified outputs](#io-core-power-the-amplified-outputs)
- [DCC](#dcc)
- [Sound](#sound)
- [Board link: more boards together](#board-link-more-boards-together)
- [USB, Bluetooth and the buttons](#usb-bluetooth-and-the-buttons)
- [Solder jumpers JP201 / JP202](#solder-jumpers-jp201--jp202)
- [Add-on boards](#add-on-boards)
- [Pin list](#pin-list)
- [Safety rules](#safety-rules)

## Which board do I need?

| You want to … | Basic | Power |
|---|---|---|
| Move servo turnouts, semaphores, barriers, doors | ✓ | ✓ |
| Switch frog relays (relay modules) | ✓ | ✓ |
| Light LEDs (with the resistor that is already on the board) | ✓ small LEDs, a few at a time | ✓ any number |
| Light effects, a level crossing with LEDs, a bell | ✓ | ✓ |
| Read buttons, switches, track sensors, a joystick | ✓ | ✓ |
| Play sounds, link boards, use DCC | ✓ | ✓ |
| Drive an analog train or a motor | ✓ with the motor driver board | ✓ with the motor driver board |
| Automatic block signals | ✓ with the block signal board | ✓ with the block signal board |
| Throw **coil** turnouts (Peco, Roco, Fleischmann) | – | ✓ |
| Light **12–16 V lamps**, LED strips, signals with bulbs | – | ✓ |
| Dim LED strips (day and night) | – | ✓ |

**Rule of thumb:** servos and LEDs → Basic. Coils, lamps and strips → Power.

In the IOcore program both boards are the board type **IOcore board**: the pins and their names (P1–P18) are the
same.

## What both boards have

| Part | What it does |
|---|---|
| ATmega328P with USB (CH340) | the decoder; set up with the IOcore program over USB |
| **POW** terminal, bridge rectifier, power supply | power in, any polarity; makes 5 V for the board, the servos and the modules |
| **DCC** terminal | the track or your command station (optically isolated) |
| **Pin headers** P1–P18 | three rows: TTL (signal), 5V, GND |
| **DFPlayer Mini** + **SPK** terminal | plays MP3 files from a micro SD card |
| **LINK IN / LINK OUT** terminals | two wires to the previous and the next board |
| **Bluetooth socket** | for an HC-05 module: set up the board without a cable |
| **RESET** and **CONFIG** buttons | restart; set servos with your DCC throttle |
| **ICSP** header | only to put a new bootloader on the microcontroller |
| Room for an extra memory chip | for the NX controller (solder jumpers JP201 / JP202) |

## Power

- **POW** takes **12–18 V DC** or **10–14 V AC** from a transformer. A bridge rectifier is on the board, so the
  polarity does not matter.
- **Do not use the 16 V AC output of a model railway transformer.** Without load it gives up to about 22 V peak,
  more than the power supply on the board (21 V) can take. Use a 12–15 V DC adapter, or a 12 V AC output.
- From POW the board makes two 5 V supplies:
  - **5V on the pin headers** (for servos and modules), from a switching regulator.
  - **5 V for the microcontroller**, from its own small regulator. A short circuit on the headers does not
    reset the board.
- **USB alone** powers only the microcontroller, so you can set up a board on your desk without a power
  supply. Servos, outputs and sound need POW.
- **IO-Core-Power:** the voltage on POW is also the voltage on every **VCC (+)** terminal. A coil or an LED strip
  gets the voltage of your power supply, so choose the supply for your coils and strips (most are 12 V or 16 V).

## Pin headers: servos, buttons, sensors, relay modules

The headers have three rows, one column per port:

| Row | What it is |
|---|---|
| **TTL** | the signal of the port (top row): 0 V or 5 V |
| **5V** | 5 V for the part on that port |
| **GND** | ground |

A servo cable fits straight on a column: **orange = TTL, red = 5V, brown = GND**. Check the colours on your servo
before you plug it in.

- **Servos:** up to 16. The 5 V on the headers can feed many servos, but a servo that blocks draws a lot. Keep
  the servo arms free.
- **Buttons and switches:** between **TTL and GND**. The board has a pull-up on every pin, so you need nothing
  else.
- **Track sensors** (occupancy detectors, light barriers, reed switches): the output of the sensor on TTL, its
  power on 5V and GND. The sensor must pull the pin to GND when a train is there.
- **Relay modules** (the common blue 5 V boards): IN1, IN2, … on the TTL pins, VCC on 5V, GND on GND.
  - Most of these modules switch on when IN is **LOW**. For **frog relays** tick **Relays switch on LOW** in the
    program.
  - For a **plain relay decoder** (a relay per output) use modules that switch on **HIGH**. Many modules have a
    jumper **H / L**: put it on **H**.
- **P17 / P18:** inputs only: buttons, a resistor ladder or a joystick. They have their own pull-up resistor.

## IO-Core-Basic: LEDs and add-on boards

The Basic board has no power outputs: every port is its TTL pin. That is enough for a lot:

- **LEDs** go straight from **TTL to GND** (the long leg, +, on TTL). A 220 Ω resistor is already on the board:
  an LED gets about 10–14 mA. No extra resistor needed.
- **Mind the total:** the microcontroller can give about **150–200 mA in total**. That is 6–8 LEDs that are on at
  the same time. Want more? Use low-current LEDs with a bigger resistor (about 2 mA), or IO-Core-Power.
- **Signals:** use signals with a **common −** (common cathode): the common wire on GND, each lamp on its own TTL
  pin. A signal with a common + would light the wrong way round: use the block signal board for those.
- **Level crossing:** servos for the barriers, the red LEDs and the barrier light on TTL, the bell on the
  speaker: it all fits on the Basic board.
- **Everything that needs more current** goes through an add-on board: the motor driver board for motors and
  analog trains, the block signal board for signals with a common +, a relay module for anything else.

**Not on the Basic board:** coil turnouts, 12–16 V lamps and LED strips. They need IO-Core-Power (or your own
driver, such as a ULN2803 board or a MOSFET module).

## IO-Core-Power: the amplified outputs

The Power board has **16 amplified outputs** (MOSFETs), one per port P1–P16. They are in green screw terminal
blocks at the bottom right; each block has two rows of three: **OUT, VCC (+), OUT**. The two outputs next to a
VCC (+) share it.

How to connect a part:

1. The **+** of the part goes to **VCC (+)**.
2. The **−** of the part goes to **OUT Pn**.
3. When the output is on, OUT connects to GND and the part gets the full voltage of POW.

| | Pin header **TTL** | Terminal **OUT** |
|---|---|---|
| What it is | the signal itself, 0 V or 5 V | a switch to GND, for the voltage on POW |
| Current | a few mA | up to about 1 A |
| Use it for | servos, relay modules, other boards | lamps, coils, signals, LED strips |

- Both are active at the same time: when P3 is on, the TTL pin of P3 is high **and** OUT P3 is switched on. Use
  one of the two per port.
- **LEDs** on OUT need a resistor (about 1 kΩ at 12 V, 1.5 kΩ at 18 V). Many signals and lamps for model
  railways already have one inside.
- **Signals:** use signals with a **common +** (common anode): the common wire to VCC (+), each lamp wire to its
  own OUT.
- **Coils** (turnout motors, uncouplers): use a *pulse* output in the program, so the coil cannot burn out.
- **No extra diodes needed:** every OUT has a flyback diode to VCC (+) for coils, relays and motors.
- **Motors that must change direction** (stall motors like MTB MP1 or Tortoise) need both polarities. An OUT
  only switches to GND: use two relay channels per motor, or the motor driver board.
- At power-up all outputs stay **off** until the board has started.

## DCC

- Connect **DCC A / DCC B** to the track or to the track output of your command station. Either way round.
- Up to about **19 V** on the track is fine.
- The DCC input is optically isolated: the board does not share a GND with the track.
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
- While a Bluetooth module sits in its socket, LINK IN does not work. That is on purpose: Bluetooth is for
  setting up the board, not for running the layout.
- How to set it up in the program: [manual, board link](Manual.md#board-link-let-boards-work-together).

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

## Add-on boards

> These boards are being designed. This section says what they are for; the wiring follows when they are ready.

| Board | Connects to | What it does |
|---|---|---|
| **Block signal board** | TTL pins: the lamps of one signal, and the detector back to an input | An occupancy detector for one block, and an L293 driver for the signal. It works with **common anode and common cathode** signals and gives the lamps more current than a pin can. |
| **Motor driver board** | Two PWM ports (for example P1 and P9), GND, and its own motor supply | A DRV8871 H-bridge: forward, reverse and speed for a DC motor or an analog track. Use two PWM outputs with **H-bridge pair**. |
| **Button ladder board** | P17 or P18 | Up to 8 push buttons on one pin (see [examples](examples.md#7-many-buttons-on-one-pin-resistor-ladder)). |
| **NX connector board** | The pin headers | The control panel of the NX controller: 64 buttons and LEDs. |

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
