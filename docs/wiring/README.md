# Wiring diagrams

A draw.io (diagrams.net) shape library for IOcore wiring diagrams: the boards as pictures with a connection
point on every wiring pad, and the parts you connect to them (servo, relay modules, turnouts, signals, DFPlayer, motor driver, ...).

| File | What it is |
|---|---|
| `iocore-library.xml` | the draw.io library (boards + components) |
| `boards/<board>.svg` | KiCad export of the board (input) |
| `boards/<board>-clean.svg` | board picture: green board, white silkscreen, gold pads |
| `boards/<board>-pins.csv` | every wiring point: name, position in mm from the top-left corner, and as a 0..1 fraction |
| `test-servo.drawio` | small test: a servo wired to P1 of the IOcore board |
| `make_library.py` | regenerates everything above from the KiCad files |

## Load the library in VS Code

Install the **Draw.io Integration** extension (`hediet.vscode-drawio`), then either:

- **Every diagram, automatically:** add this to your (workspace) `settings.json`. `${workspaceFolder}` is the
  folder you opened in VS Code; adjust the path if that is not the GPIOcore folder.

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
- The signals (Dutch 3-lamp, German main signal red/green, German distant signal with 2 yellow and 2 green lamps)
  have a common **+** and one wire per lamp: IOcore outputs switch to GND, so use common-anode signals. The
  distant signal shows Vr 0 = Y1 + Y2, Vr 1 = G1 + G2, Vr 2 = G1 + Y2.

## Example wiring diagrams

`examples/<example>.drawio.svg` is the complete wiring diagram of every example board file in
`software/IOcore-Configurator/examples`, generated from the file itself. Next to it, `examples/<example>.png` is
the same diagram at twice the size: [examples.md](../examples.md) shows the PNG, because GitHub zooms a PNG much
better than an SVG. The block signal examples are skipped: they are wired through the block PCB, and their
diagrams follow when that board is ready.

```sh
python docs/wiring/make_wiring.py            # all examples
python docs/wiring/make_wiring.py routes-demo  # one
```

`make_wiring.py` reads the outputs and inputs of the example, picks a part per output / input, places the
parts in a row below the board (power, DCC and the speaker above it) and routes every wire on its own lane and
level, with jumps where two wires cross. Parts wired to other parts (turnouts on relay contacts, motors) stand
in a column next to their relay module or driver. `export_svg.py` then turns each diagram into a `.drawio.svg`
with draw.io's own renderer (`viewer-static.min.js` from the VS Code extension, in headless Edge), and takes a
PNG of it. The diagram inside the SVG is stored compressed, the way draw.io does it, and the SVG has one element
per line: GitHub cannot show a 300 kB file that is one single line.

`make_board_overview.py` draws `docs/images/iocore-board.svg`: the board picture with a label for every terminal
and header, used in the [board guide](../Board.md).

The wiring rules are in `docs/examples.md`. In short: servos, frog relays, buttons, detectors, joystick and
ladders on the TTL header; coils, lamps, signals and LED strips on the amplified outputs with their + on VCC (+);
a stall motor on two relay channels (the outputs only switch to GND); the board link from LINK OUT to the LINK IN
of the next board. Edit by hand if you like, but a new run overwrites the file.

## Save as `.drawio.svg`

Save diagrams as **`name.drawio.svg`**: GitHub shows it as a normal picture, and it stays editable in VS Code
and draw.io. Keep hand-drawn diagrams small: a big diagram on one line (or with an embedded board picture and
compression off) can be too much for GitHub's file view.

## Regenerate

When a board changes, export its top side again (KiCad 8; run from the GPIOcore folder):

```sh
kicad-cli pcb export svg --layers Edge.Cuts,F.Silkscreen,F.Mask --exclude-drawing-sheet --page-size-mode 2 \
  --theme _builtin_default -o docs/wiring/boards/IO-Core.svg hardware/IO-Core-Power/IO-Core-Power.kicad_pcb
kicad-cli pcb export svg --layers Edge.Cuts,F.Silkscreen,F.Mask --exclude-drawing-sheet --page-size-mode 2 \
  --theme _builtin_default -o docs/wiring/boards/Nx-Controller.svg hardware/Nx-Controller/Nx-Controller.kicad_pcb
kicad-cli pcb export svg --layers Edge.Cuts,F.Silkscreen,F.Mask --exclude-drawing-sheet --page-size-mode 2 \
  --theme _builtin_default -o docs/wiring/boards/IO-Core-Power-Shield.svg hardware/DCC_Power_Shield/IO-Core-Power-Shield.kicad_pcb
```

(On Windows `kicad-cli` is in `C:\Program Files\KiCad\8.0\bin\`.) Then run:

```sh
python docs/wiring/make_library.py
```

`make_library.py` (Python 3, standard library only):

1. reads each `.kicad_pcb`: the board outline (Edge.Cuts) and every pad with its net and pin function;
2. picks the wiring pads per board (`iocore_points`, `nx_points`, `shield_points`) and names them from the net
   names (P1–P16 outputs, P1–P18 TTL with 5V/GND, DCC, POW, ...), and writes `boards/<board>-pins.csv`;
3. recolours the KiCad SVG (it relies on the default theme colours, see `LAYER_COLOURS`), crops it to the
   board outline, adds the drill holes and the extra yellow labels, and writes `boards/<board>-clean.svg`;
4. writes `iocore-library.xml`: each board as an image shape (6 px per mm) with a connection point per pad,
   and each component as a draw.io stencil with named connection points (see `components()`);
5. writes `test-servo.drawio`.

`python make_library.py --preview DIR` also writes an SVG preview of every component into `DIR`.
Existing diagrams keep their copy of a shape; drop the new shape in again to pick up changes.
