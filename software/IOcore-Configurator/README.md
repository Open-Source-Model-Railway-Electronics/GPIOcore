# IOcore Configurator (Qt)

A desktop program to configure an IOcore decoder (IO-Core Basic, Power-Core, Arduino Nano or an ArCoMoRa DCCnext) for a model
railway: outputs, inputs, actions, board settings, with a canvas to link inputs to outputs, pin
conflict checking, a simulator that runs the real firmware, a live test on the real board and a phone remote
for servos. The program is in English for now (the translations stay in `i18n/` for later).

## Opening and building

**Qt Creator**: *File → Open File or Project* → `CMakeLists.txt` → kit *Desktop Qt 6.10.1 MinGW 64-bit* → Run.

**Command line** (Git Bash):

```bash
export PATH="/c/Qt/Tools/mingw1310_64/bin:/c/Qt/Tools/CMake_64/bin:/c/Qt/Tools/Ninja:/c/Qt/6.10.1/mingw_64/bin:$PATH"
cmake -S . -B build -G Ninja -DCMAKE_PREFIX_PATH=C:/Qt/6.10.1/mingw_64 && cmake --build build && (cd build && ctest)
```

Required Qt modules: Widgets, SerialPort, Network, Test (LinguistTools for the translations). The build also
makes `iocore_fw_host`: the firmware in `../IOcore` compiled for the PC (with a small Arduino shim in
`fwhost/`). The simulator runs it, so *Simulate* and the tests use the real firmware.

`build.py` makes the program for end users in `<repo>/installer-files/`: it builds and deploys in a temporary folder, then
swaps only its own files in `installer-files/` (listed in `installer-files/.gui-files.txt`). `scripts/build.py` also builds the
firmware, the board files and the installer.

## The window

The program opens straight into the workspace, offline in *Configure*, with an empty board: one input (absolute,
DCC address 1) that drives one output (single steady on D3), the *Empty* preset.

- The input settings on the left, the canvas in the middle (inputs | wires | outputs), the
  output settings on the right; drag the splitter handles to resize. **+ Add input / + Add output** take the
  next free one; **Remove** in a panel sets it to *not in use*. Unused blocks are hidden unless
  *View → Show unused inputs and outputs* is on.
- **Drag an output onto an input** to link them. *Direct control* (toggle or absolute) drives one output; a
  *Action* gets a step per dragged output (up to 16 per action, within the board's step pool), each with a value
  (curved / straight, aspect, servo angle, PWM value, sound track) and, when the board setting is on, its own
  wait time. Every input has its own wire colour; an output takes the colour of the input that drives it.
- Every **(i)** button explains the thing next to it; *Help → Getting started* (F1) is a guide for beginners.

### Three modes (toolbar)

- **● Configure** (red frame when connected): change things, offline or on a connected board. Every change
  goes to the board by itself after 0.35 s and is read back. *Read board* loads the board, *Write all* puts
  the screen on it; connecting changes nothing on screen.
- **● Simulate** (yellow frame): your configuration on a simulated board (the real firmware). Press the
  buttons on the inputs and watch the outputs. An input with a digital pin is pressed on that pin (a push
  button goes low and high again, a switch holds ◀ low / ▶ high), so detectors that read the pin (block
  signals, semaphore arms) react too; inputs without a pin imitate a DCC command. Sensor inputs get an
  occupied / free button, analog inputs a voltage.
- **● Live test** (green frame): the same buttons on the real board. Connects by itself.

### User levels (View menu)

*Beginner* (servos, steady / pulse outputs, buttons, DCC addresses, simple actions), *Advanced* (+ light effects,
4-aspect signal, PWM, sound, frog relays, analog inputs, custom values, action start choice, D0 / D1, wait time
per step) and *Expert* (+ block signals, sensor inputs, semaphore arms). Features above the level are not shown.
Opening a file or an example, importing or reading a board that needs a higher level raises the level (with a
message); the level is never lowered by itself and never changes the configuration.

### Board types

*Arduino Nano / Core Power Shield* (A6 / A7 as analog inputs), *DCCnext*, *IO-Core Basic* and *Power-Core*
(board file keys `nano`, `dccnext`, `iocore-basic`, `power-core`). On a DCCnext and the IO-Core boards the program
uses the board's own port names **P1–P16** everywhere (pin lists show "P1 (D3)") and only offers those ports; the
IO-Core boards add **P17 / P18** = A6 / A7. D2 (DCC) and D13 (config LED) are never offered; the config button (A7)
only exists on the Nano. A **Power-Core** offers no servos, sound, light effects or block signals, P1–P16 only as outputs, P17 not
at all (current measurement) and P18 for buttons only. On an **IO-Core Basic**, coil and PWM outputs get a note
that they need a power stage. A file with something the board cannot do keeps it, with a warning that lists every
problem.

## Files (File menu)

- **Board files**: every board has a name (stored on the board); its file is
  `Documents/IOcore/boards/<name>.json` (readable JSON, explained in its `about` field). *Save* always asks
  for the file name; the previous version goes to `boards/backup/`. *Read board* takes the names of inputs and
  outputs from the board's file, the board wins for the settings.
- **New board (offline)…**: a name and a preset to start with (default *Empty: 1 input, 1 output*).
- **Open example…**: the files in `examples/` (next to the exe, or in the source tree for a development build)
  with a short description. An example opens without a file name, so *Save* asks for a new one.
- **Export…**: the in-use outputs, inputs and / or board settings in a board file of their own (other slots
  *not in use*), e.g. to make your own example. **Import…**: adds the in-use items of the ticked parts of a board
  file, either at the **same numbers** (the items replaced are listed first) or **into free slots** (links between
  the imported items — input → output, action steps, custom values, block signal and semaphore arm detectors — are
  renumbered). A pin already in use goes to the imported item; your own item keeps its function, loses the pin,
  and is listed afterwards. The import is one edit: written live when connected, the file becomes unsaved.

## Presets

The toolbar's **Preset** list (and *File → New board*) shows the board files in `presets/`: next to the exe, or
in the source tree (`software/IOcore-Configurator/presets/`) for a development build; `build.py` copies them to `installer-files/`.
They are sorted by name; the name is the file's `presetName` field (otherwise the file name). *Apply* asks first
(optionally clearing the names), then replaces all outputs and inputs; when connected they are written live. A
preset that needs a higher user level raises it, as when opening a file. A preset only sets the board type when
its `board` section has a `type`; the shipped presets have none, so they fit every board.

The presets belong to the program: the GUI only reads them. To change one, edit its JSON file, or make the
configuration in the GUI, save it (*Save as…* or *Export…*), add a `presetName` and replace the file by hand.
A preset is a normal board file, so *File → Open* reads it too.

## Board menu and more

*Connect / Disconnect*, *Read board*, *Write changes*, *Revert*, *Board settings…* (name, board type, wait time
per step, action interlocking), *Apply a preset…*, *Flash firmware…* (avrdude in `tools/avrdude`, default
`installer-files/IOcore.hex`) and *Phone remote…* (a web page with a QR code to adjust servos from a phone on the same
Wi-Fi). *View → Theme* (automatic, light, dark).

Start options (handy for tests and documentation):

```text
IOcoreGUI --demo                      start in Simulate
IOcoreGUI --port COM5                 connect at start
IOcoreGUI --open examples/routes-demo.json --demo
IOcoreGUI --demo --preset 16-servos --screenshot out.png --tab outputs --select 1   (tab: outputs, inputs)
IOcoreGUI --size 1680x900 --theme dark --lang nl     (--lang: a translation for this run, e.g. screenshots)
IOcoreGUI --open examples/joystick-motor-servo.json --screenshot in.png --part inputs --tab inputs --crop 0,0,500,500
IOcoreGUI --screenshot file.png --part menu:File      (--part: window, inputs, outputs, view, toolbar, menu:<title>)
IOcoreGUI --screenshot bs.png --part dialog --action "Board settings"   (the dialog of a menu action)
```

With `--screenshot` the program uses fresh settings of its own (`--level beginner|advanced|expert`), so your
settings stay as they are; without `--demo` / `--port` it takes the picture offline, in Configure mode.
`--preset` also takes a board file. `python scripts/make_screenshots.py <IOcoreGUI.exe>` remakes the pictures in
`docs/images`.

**Inputs and pins:** the pins are `INPUT_PULLUP`, a button or contact goes to GND (pressed = low).
*Toggle* switches when pressed (DCC sets it: straight = on, curved = off), *Absolute* follows the level, an *Action* starts when pressed or on a DCC
command (any, or straight / curved only).

## Structure

| File                         | Role                                                                                 |
|------------------------------|--------------------------------------------------------------------------------------|
| `src/protocol.*`             | framing (opcode / length nibble, checksum, ACK / NACK)                               |
| `src/gpioconfig.*`           | output / input / board model, bitfield widths, JSON, pins and pin names per board    |
| `src/connections.*`          | linking logic input → output(s): direct / action, steps                               |
| `src/boardtools.*`           | partial export / import (renumbering)                                                |
| `src/devicelink.*`           | request / response queue, timeouts, retries, live writing                            |
| `src/simulateddevice.*`      | the simulator: starts `iocore_fw_host` (the real firmware) and talks to it          |
| `fwhost/`                    | Arduino shim and host program for the firmware on the PC                             |
| `src/mainwindow.*`           | main window, modes, files, presets, dirty tracking, warnings                         |
| `src/connectionview.*`       | the canvas: blocks, wires, dragging, live buttons                                    |
| `src/outputeditor.*`, `src/inputeditor.*` | the output and input editors                                        |
| `src/uihelpers.*`            | style, theme, user levels, pin lists, aspect picker                                  |
| `src/infotexts.*`, `i18n/info/` | help texts behind the (i) buttons and the Help menu (English: `i18n/info/en/`)  |
| `presets/`                   | the presets: board files with a `presetName`                                         |
| `src/flasher.*`, `src/webremote.*`, `src/qrcode.*` | firmware flashing, phone remote                            |
| `tests/`                     | unit tests (protocol, model, link ↔ simulator) and GUI tests                          |
