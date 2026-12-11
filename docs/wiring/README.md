# Wiring diagrams

A draw.io (diagrams.net) shape library for IOcore wiring diagrams: the boards as pictures with a connection
point on every wiring pad, and the parts you connect to them (servo, relay modules, turnouts, signals, DFPlayer, motor driver, ...).

Boards in the library: **IO-Core Basic**, **Power-Core**, **Core Power Shield (Nano)**, **IO-Core Button Addon**,
**NX connector board**, and the old prototype **IOcore board** (its PCB is gone; the old example diagrams below
use it, so it stays in the library from its last generated files).

| File | What it is |
|---|---|
| `iocore-library.xml` | the draw.io library (boards + components) |
| `boards/<board>.svg` | KiCad export of the board (input) |
| `boards/<board>-clean.svg` | board picture: green board, white silkscreen, gold pads |
| `boards/<board>-pins.csv` | every wiring point: name, position in mm from the top-left corner, and as a 0..1 fraction |
| `test-servo.drawio` | small test: a servo wired to P1 of the IO-Core Basic |
| `make_library.py` | regenerates everything above from the KiCad files |
| `io-core-basic/<diagram>.drawio.svg` | wiring diagrams of the IO-Core Basic (servos, relays, LEDs, Button Addons) |
| `make_basic_wiring.py` | regenerates the IO-Core Basic diagrams |
| `power-core/<diagram>.drawio.svg` | wiring diagrams of the Power-Core (coils, bistable relays, LED strips, Button Addon) |
| `make_power_wiring.py` | regenerates the Power-Core diagrams |

## Load the library in VS Code

Install the **Draw.io Integration** extension (`hediet.vscode-drawio`), then either:

- **Every diagram, automatically:** add this to your (workspace) `settings.json`. `${workspaceFolder}` is the
  folder you opened in VS Code; adjust the path if that is not the repository folder.

  ```json
  "hediet.vscode-drawio.customLibraries": [
    {
      "entryId": "iocore",
      "libName": "IOcore wiring",
      "file": "${workspaceFolder}/docs/wiring/iocore-library.xml"
    }
  ]
  ```

  Reopen the diagram. If the library is not in the shape panel, click **+ More Shapes** and tick **iocore**
  under *Custom Libraries*.
- **Once:** in the draw.io editor, **File → Open Library** (or **Open Library from → Device...**) and choose
  `iocore-library.xml`.

## Drawing

- Drop a board and the parts, then drag a wire from a connection point (the small × marks that show when you
  hover a shape) to another one. The wire stays on the pad when you move a shape.
- Board pads have no names in draw.io; use the silkscreen. Yellow labels on the boards are extra labels for
  points without readable silkscreen (top terminals of the IOcore board, Nano pins on the power shield,
  C1–C8 / R1–R8 on the NX connector board). `boards/<board>-pins.csv` lists every point by name.
- Component pins have names (shown on the shape; draw.io also stores them as named connection points).
- The servo wires are coloured like a standard servo cable: orange = signal, red = +5V, brown = GND.
- The relay modules (1-, 2-, 4- and 8-channel) are the common blue 5 V boards with SRD-05VDC-SL-C relays and
  optocouplers. Left: the input header in board order (GND, IN1..INn, VCC) and, on the 4- and 8-channel boards,
  the JD-VCC / VCC / GND jumper header. Right: NO / COM / NC per channel, drawn in rest position (COM on NC).
  Most of these boards are active low (IN low = relay on); the shape tooltip has the JD-VCC jumper notes.
- The turnouts (left- and right-hand, electrofrog) are drawn as track: **A** = stock rail on the straight side,
  **B** = stock rail on the diverging side, **Frog** = the frog. Orange = the rails with frog polarity, red = the
  insulated gaps after the frog. The frog gets A or B with the turnout (relay COM = frog, NO/NC = A/B).
- The **bistable relay** is one latching relay with two coils (A, B, common COM) and two change-over contacts,
  drawn in position B. A Viessmann 5552 holds two of them; check its manual for the terminal numbers.
- **Coil turnout motor (wired left)** has COM between coil A and coil B, in the order of a Power-Core terminal.
- The signals (Dutch 3-lamp, German main signal red/green, German distant signal with 2 yellow and 2 green lamps)
  have a common **+** and one wire per lamp: IOcore outputs switch to GND, so use common-anode signals. The
  distant signal shows Vr 0 = Y1 + Y2, Vr 1 = G1 + G2, Vr 2 = G1 + Y2.

## IO-Core Basic wiring diagrams

`io-core-basic/` has a wiring diagram per kind of part, with the IO-Core Basic and a 12 V supply on POW:

| Diagram | What it shows |
|---|---|
| `servos-16` | 16 servos on P1-P16 (cable colours orange / red / brown) |
| `relays-16` | two 8-channel relay modules on P1-P16 (H/L jumper and JD-VCC notes) |
| `leds-8` | 8 LEDs from TTL to GND (the board has a 330 ohm resistor per port) |
| `button-addons` | two Button Addons on P17 and P18, 8 push buttons each |

```sh
python docs/wiring/make_basic_wiring.py            # all four, as .drawio.svg + .png
python docs/wiring/make_basic_wiring.py --no-svg   # plain .drawio files
```

The TTL header of the Basic is three vertical strips on the right edge (P1 at the bottom). Every wire leaves its
pad to the right with a dot on the pad, gets its own vertical lane, and runs into its part; the parts stand in a
column in header order, so the wires do not cross. The relay modules are drawn upside down (IN8 at the top) for
the same reason.

## Power-Core wiring diagrams

`power-core/` has the same kind of diagrams for the Power-Core, with a 12 V supply on POW:

| Diagram | What it shows |
|---|---|
| `coil-turnouts-8` | 8 coil (solenoid) turnout motors, one per terminal: COM on VCC (+), coil A / B on the two OUTs |
| `bistable-relays-8` | 8 bistable (latching) relays with two coils, such as half of a Viessmann 5552 |
| `led-strips` | an RGBW strip and two single-colour strips on the PWM ports (P1, P3, P4, P7, P8, P9) |
| `button-addon` | a Button Addon on the 3-pin P18 header, 8 push buttons |

```sh
python docs/wiring/make_power_wiring.py            # all five, as .drawio.svg + .png
```

The outputs are eight 3-pin terminals (OUT, VCC (+), OUT) in two columns. A wire of the inner column steps down
half a pin pitch first, so it passes between the pads of the outer terminal; the two columns interleave, so a few
wires cross with a jump. No servos, no sound and no P17 on the Power-Core: P17 (A6) measures the output current.

## Example and tutorial wiring diagrams

`examples/<example>.drawio.svg` is the complete wiring diagram of an example board file in
`software/IOcore-Configurator/examples`, and `tutorial/<lesson>.drawio.svg` that of a tutorial lesson file in
`docs/tutorial`. Both are generated from the file itself, on the real board it is made for (IO-Core Basic or
Power-Core). Next to each is a `.png` at twice the size, because GitHub zooms a PNG much better than an SVG.

```sh
python docs/wiring/make_example_wiring.py                 # all examples and lessons
python docs/wiring/make_example_wiring.py routes-demo     # one (or more names)
python docs/wiring/make_example_wiring.py --no-svg        # only the .drawio files
```

`make_example_wiring.py` reads the outputs and inputs of the file and draws every part it needs, wired pad by pad.
The run stops if a pin of the file ends up without a wire. A **turnout is one group**: the drive (servo, coil motor
or MTB MP1) next to the track, with its frog relay module (5 V on the IO-Core Basic, 12 V on the Power-Core) and the
wires from the relay to the frog and the two stock rails: COM = frog, NO = rail A, NC = rail B for a unifrog; both
COMs on the frog and NO of relay A / B on rail A / B for an electrofrog. The group has its wires to the board on the
left, so a servo always stands next to its turnout. Power supply, DCC, the speaker and the board link stand left of
the board, each at its own terminal. The same wiring of one kind of part is also in the generic diagrams above.
The block signal examples use one **IO-Core Block Addon** per block, drawn as one group: the Addon on its IDC header
(a flat cable, pin 1 to pin 1), the signal or the two semaphore servos on its terminals, and the track feed through
its detector (FAST and SLOW tied, BREAK to the block, STOP to the stop section). The lamps and the detector of a block
are the five ports of its header: A, B, C, D, SENSOR; the run stops if a file uses other pins.

`export_svg.py` turns each diagram into a `.drawio.svg` with draw.io's own renderer (`viewer-static.min.js` from
the VS Code extension, in headless Edge), and takes a PNG of it. The diagram inside the SVG is stored compressed,
the way draw.io does it, and the SVG has one element per line: GitHub cannot show a 300 kB file that is one single
line.

`make_board_overview.py` draws `docs/images/iocore-board.svg`: the board picture with a label for every terminal
and header, used in the [board guide](../Board.md).

The wiring rules are in `docs/examples.md`. In short: servos, frog relays, buttons, detectors, joystick and
ladders on the TTL header; coils, lamps, signals and LED strips on the amplified outputs with their + on VCC (+);
a 3-wire point motor (MTB MP1) like a coil turnout; the board link from LINK OUT to the LINK IN
of the next board. Edit by hand if you like, but a new run overwrites the file.

## Save as `.drawio.svg`

Save diagrams as **`name.drawio.svg`**: GitHub shows it as a normal picture, and it stays editable in VS Code
and draw.io. Keep hand-drawn diagrams small: a big diagram on one line (or with an embedded board picture and
compression off) can be too much for GitHub's file view.

## Regenerate

When a board changes, export its top side again (KiCad 8; run from the repository folder):

```sh
E="kicad-cli pcb export svg --layers Edge.Cuts,F.Silkscreen,F.Mask --exclude-drawing-sheet --page-size-mode 2 --theme _builtin_default"
$E -o docs/wiring/boards/IO-Core-Basic.svg     hardware/IO-Core/IO-Core-Basic.kicad_pcb
$E -o docs/wiring/boards/Power-Core.svg        hardware/Power-Core/Power-Core.kicad_pcb
$E -o docs/wiring/boards/Core-Power-Shield.svg hardware/Core_Power_Shield/Core_Power_Shield.kicad_pcb
$E -o docs/wiring/boards/Button-Addon.svg      "hardware/IO-Core Button Addon/IO-Core-Button-Addon.kicad_pcb"
$E -o docs/wiring/boards/Nx-Controller.svg     hardware/Nx-Controller/Nx-Controller.kicad_pcb
```

(On Windows `kicad-cli` is in `C:\Program Files\KiCad\8.0\bin\`.) Then run:

```sh
python docs/wiring/make_library.py
```

`make_library.py` (Python 3, standard library only):

1. reads each `.kicad_pcb`: the board outline (Edge.Cuts) and every pad with its net and pin function;
2. picks the wiring pads per board (`basic_points`, `power_points`, `shield_points`, `addon_points`, `nx_points`)
   and names them from the net names (P1–P18 TTL with 5V/GND, IDC headers, P1–P16 OUT with VCC (+) traced from
   MOSFET gate to port, DCC, POW, ...), and writes `boards/<board>-pins.csv`;
3. recolours the KiCad SVG (it relies on the default theme colours, see `LAYER_COLOURS`), crops it to the
   board outline, adds the drill holes and the extra yellow labels, and writes `boards/<board>-clean.svg`;
4. writes `iocore-library.xml`: each board as an image shape (6 px per mm) with a connection point per pad,
   and each component as a draw.io stencil with named connection points (see `components()`);
5. writes `test-servo.drawio`.

A board without a PCB (`pcb=None` in `BOARDS`) is taken from its existing `-clean.svg` and `-pins.csv`.

`python make_library.py --preview DIR` also writes an SVG preview of every component into `DIR`.
Existing diagrams keep their copy of a shape; drop the new shape in again to pick up changes.
