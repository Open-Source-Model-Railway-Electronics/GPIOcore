# IO-Core

**The ultimate DCC decoder software and configuration tool.**

If you need something to **move**, **show lights** or **make sound** on your model railway layout you are going to want IO-Core

IO-Core can drive up to **16 things** on your layout (servos, turnouts, lights, signals, sounds) and listens to
up to **16 things** (push buttons, switches, track sensors, your DCC command station). You set it all up with a
program on your Windows PC, try out your configurations in the built-in simulator, and write the settings to the board.


**Documentation online: <https://open-source-model-railway-electronics.github.io/IO-Core/>** (tutorial, manual, examples, NX-Editor)

Part of [Open-Source-Model-Railway-Electronics](https://github.com/Open-Source-Model-Railway-Electronics).

![The IO-Core program: inputs on the left, outputs on the right, lines show what drives what](docs/images/servo-output.png)

## What can it do?

- **Turnouts:** servos with adjustable speed, coil turnouts, point motors, and frog relays.
- **Lights:** on/off, blinking, level crossing lights, fireplace, TL tube, welder, photographer's flash,
  rotating beacons, police lights, and slow fading for day and night cycles.
- **Signals:** up to four lamps, any aspect, set by DCC or an action. Automatic **block signals** that set themselves. Signals can be combined if more lamps are needed.
  from track occupancy.
- **Actions:** one button or one DCC command does up to 16 things one after another. A station entry, a level
  crossing, a crane. An action can also repeat by itself: a day that runs on its own.
- **Sound:** plays MP3 files (bell, announcement, whistle) with a DFPlayer Mini. 15 free sounds included.
- **Sensors:** light sensors, reed switches, or many buttons on one analog pin.
- **Knobs and joysticks:** a potentiometer drives a motor (through an H-bridge), a lamp or a servo in
  proportion.
- **Coils and strips:** the Power-Core switches coil turnouts, bistable relays, 12–16 V lamps and dims LED strips.
- **Boards can work together:** one board with the buttons, more boards with the turnouts, linked with two wires.
- **With or without DCC:** works with a DCC command station, or with only buttons and sensors.
- **NX control panel** possibilties with an online route editor

## Get started

1. **Download** `IOcore-v…-setup.exe` from the *Assets* of the newest
   [release](https://github.com/Open-Source-Model-Railway-Electronics/IO-Core/releases) (Windows) and run it. It is
   one file with everything in it: do not unzip anything, and ignore the *Source code* files.
2. **Plug in** your IO-Core board or Arduino Nano with a USB cable.
3. **Board → Flash firmware…** puts the IOcore firmware on it.
4. **File → Open example…** and pick one, for example a level crossing. Do you want a decoder? **File → Import…** the outputs of a decoder example (servos, coils, relays) and then the `dcc-inputs-8-sequential` or `dcc-inputs-16-sequential` inputs.
5. Click **Simulate** and press the buttons on the inputs. Happy? **Connect** and **Write all**.
6. Wire it up: [Examples](docs/examples.md) says which wiring diagrams an example needs.

No board yet? Everything works offline and in the simulator.

## Documentation

| | |
|---|---|
| **[IO-Core boards](docs/Board.md)** | IO-Core Basic, Power-Core, Core Power Shield, Button Addon, NX board: which one you need, what to connect where, power, safety |
| **[Online documentation](https://open-source-model-railway-electronics.github.io/IO-Core/)** | The same documents as web pages, with pictures: start with the tutorial |
| **[Manual](docs/Manual.md)** | The program, all outputs and inputs, actions, board link, block signals |
| **[Examples](docs/examples.md)** | 23 ready-made examples for the IO-Core Basic and the Power-Core, and step-by-step recipes |
| **[Wiring diagrams](docs/wiring/README.md)** | Wiring diagrams for every board, and the draw.io library to draw your own |
| **[NX-Editor](https://open-source-model-railway-electronics.github.io/IO-Core/nx-editor/)** | Draw an NX control panel and its routes, online, and write them to the board over USB |
| **[Protocol](docs/PROTOCOL.md)** · **[EEPROM](docs/EEPROM.md)** | For developers: the serial protocol and the memory map |

![The NX connector board on an IO-Core Basic, an IO-Core Basic and a Power-Core](docs/images/boards-3d.png)

| IO-Core Basic | Power-Core |
|---|---|
| ![IO-Core Basic](docs/images/io-core-basic-3d.png) | ![Power-Core](docs/images/power-core-3d.png) |
| servos, relay modules, LEDs, buttons, sensors, sound | 16 amplified outputs: coils, bistable relays, lamps, LED strips |

## What you need

| Part | Why |
|---|---|
| An **IO-Core board** (IO-Core Basic or Power-Core), or an **Arduino Nano** (a cheap clone with a CH340 USB chip is fine), on its own or on the Core Power Shield | the decoder itself |
| A **Windows PC** and a USB cable | to set it up; not needed while the layout runs |
| A **power supply**: 12–18 V DC for the IO-Core board | for the board, its servos, lamps and coils |
| **IO-Core Basic** or **Power-Core**? | Basic for servos, relay modules, LEDs and sound; Power-Core for coils, bistable relays, 12–16 V lamps and LED strips. See [which board](docs/Board.md#which-board-do-i-need). |
| Optional: relay modules, servos, signals, a speaker, ... | depending on what you build |

**With a bare Arduino Nano** you add the rest yourself: a 5 V supply for the servos, a DCC input (optocoupler)
on **D2**, drivers for coils and lamps (for example a ULN2803) and a DFPlayer Mini for sound.


## For developers

| Folder | Contents |
|---|---|
| `software/IOcore/` | Arduino firmware |
| `software/IOcore-Configurator/` | Qt 6 configuration program, simulator and tests (`CMakeLists.txt`) |
| `hardware/` | KiCad 8 projects of every board |
| `software/NX-Controller/`, `software/NX-Editor/` | NX control panel firmware and its route editor (web page) |
| `docs/` | board guide, manual, examples, protocol, EEPROM map, images |
| `docs/wiring/` | draw.io library and the scripts that draw the wiring diagrams |
| `docs/site/` | the GitHub Pages landing page (the NX-Editor is published next to it) |
| `scripts/` | build, release and presentation scripts |

| Command (from the repository root) | What it does |
|---|---|
| `python scripts/build.py` | runs the five scripts below, one after the other: everything into `installer-files/`, then the installer into `release/` |
| `python software/IOcore/src/build.py` | the IOcore firmware, to `installer-files/IOcore.hex` (+ `installer-files/bootloader/`) |
| `python software/NX-Controller/src/build.py` | the NX-Controller firmware, to `installer-files/NX-Controller.hex` |
| `python software/IOcore-Configurator/build.py` | the program (Qt), its files in `installer-files/` |
| `python scripts/releaseBoardsFiles.py [board ...]` | Gerbers, BOM and CPL per board to `installer-files/hardware/`; removes the KiCad cache |
| `python scripts/build_installer.py` | the installer `IOcore-v<version>-setup.exe`, from `installer-files/`, into `release/` |
| `python scripts/release.py` | sets the version, builds, tags and publishes the setup as a GitHub release (`--dry-run` to try) |
| `python software/IOcore/src/upload.py [COM9]` | puts `installer-files/IOcore.hex` on a Nano |

Two folders, both outside git: **`installer-files/`** is everything that goes into the installer (program, firmware,
examples, sounds, Gerbers); each script replaces only its own part of it and nothing empties it. **`release/`**
holds what is published on GitHub: only the setup, which contains all the rest. The repository holds no hex files.

## License

CC0 1.0: you may copy, change and use it, also commercially, without asking.
