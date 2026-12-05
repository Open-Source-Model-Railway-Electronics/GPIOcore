# NX-Editor

A web page to draw the track plan of an NX (entrance-exit) control panel. The editor finds the routes between the
buttons by itself, shows them in a simulation and writes them to the board over USB.

**Open it online:** <https://open-source-model-railway-electronics.github.io/GPIOcore/nx-editor/>

> The editor's own labels are still in Dutch; this page gives each label with its meaning, for example
> **Verbind USB** (connect USB). An English interface follows with the translations.

## Use

1. Open the editor in **Chrome or Edge**: online (link above), or `index.html` from this folder. Drawing and
   simulating also work from the file on your disk. Web Serial (USB) needs a "secure" page: the online version
   is one. If Chrome does not count your local file as secure, run a local server (`python -m http.server` in
   this folder, then <http://localhost:8000>). Firefox and Safari cannot open a USB port.
2. **Draw.** There is no "loaded tool", so you never overwrite anything by accident.
   - **Drag** a part from the list on the left (**Onderdelen**, parts) onto the grid to place it. **Click** a part
     in the list to pick it up: click in the grid to put it down, Shift+click to put down another one.
   - While dragging or carrying, rotate with **← →**, **R** or the mouse wheel: one part turns 45°, a group (a
     selection or a pasted block) turns 90° as a whole, so everything stays connected. The list on the left does
     not rotate.
   - **Click** a part to select it (its properties are on the right), **drag** it to move it (green = free, red =
     taken). **Ctrl+click** adds to the selection.
   - **Drag over an empty grid** to select a block. Then click a part in the list to fill the empty squares
     (Shift+click: overwrite everything).
   - **Shift+click** draws straight track from the previous piece: horizontal, vertical or at 45°.
   - **Ctrl+C / X / V**: copy, cut, paste (the pasted block hangs on the mouse; turnouts, signals and buttons get
     new numbers). **Ctrl+A**: everything. **Delete**: remove. **Arrow keys**: move the selection one square.
     **R / Shift+R / right mouse button**: rotate (one part 45°, a selection 90° as a group).
   - **Ctrl+Z / Ctrl+Y** (or ↶ ↷ at the top): undo and redo everything, including routes, signal aspects and an
     opened file.
   - A **red dot** is a track end that connects to nothing.
   - New turnouts, signals and buttons get the next free number.
3. **Routes** are worked out again after every change. The list is on the right:
   - mouse over a route = the route shows blue in the plan;
   - ▶ = set the route in the simulation, ✎ = edit by hand, ✕ = hide / delete;
   - **+ Nieuwe route** (new route) makes a route by hand, also for a single button (exit button "none").
   - While editing, click turnouts in the plan (0 → 1 → out) and signals (in / out).
4. **Simuleren** (simulate): click a button (it stays yellow), then a second button. The route is set and shows
   green for a moment. The same button again = a single-button route. Click a turnout to throw it by hand. `Esc`
   lets go of a button.
5. **Plan opslaan / Openen…** (save / open): the plan as a JSON file. The editor also keeps the last plan in the
   browser (localStorage). **Voorbeeld** loads the example plan.
6. **Board**: **Verbind USB** (connect USB) chooses the COM port; **Test-board** is a simulated board in the
   browser, to test without hardware. Then **Schrijf naar board** (write to board) or **Lees van board** (read
   from board). What goes over the line is in the browser console (F12); errors also show in the status bar.

Nothing needs to be installed on the PC except Chrome or Edge and, if Windows does not find it by itself, the
CH340 driver from WCH.

## Signals

A signal is a straight piece of track with a signal on it. The **arrow on the track** shows the direction of
travel it is for (rotate with R). Properties: address (an address of its own, not that of a turnout), 2–4 lamps,
and the **aspect in the route**.

**Lamps:** A green, B yellow, C white, **D red**. Red (stop) is always on D, also on 2- and 3-lamp signals (A + D,
A + B + D): on the IO-Core Block Addon, D also switches the relay that cuts the power of the track in front of the
signal. That is why D never blinks. You can change the colour of A, B and C.

**What a route does with the signals** (the editor works it out, the board just sends the list):

1. **Stop first**, red (D only):
   - **opposing signal**: a signal on the route that faces the other way;
   - **flank**: a signal that faces a turnout of this route that now lies the wrong way (one of its own routes
     wants that turnout the other way).
2. **Then the turnouts.**
3. **Last, the signals in the direction of travel**, with the aspect of the route.

So when ten tracks join into one, the signals of the nine other tracks go to red. Signals count towards the
maximum per route (20 for the NX-Controller, 14 for IOcore).

In the route list every signal shows its lamps and a label (*tegensein* = opposing, *flank*): **click a lamp** to
set it off / on / blinking, **✕** takes the signal out of this route, **↺** puts it back. Such a change is kept,
also when you draw on and the route is worked out again.

Note: a signal only goes back to red when a next route does so. Going back to red as soon as the train has
passed needs occupancy detectors (later).

The aspect is a DCC extended value: lamp A = 1, B = 2, C = 4, D = 8, added up; blinking 16, 32, 64. Over the
board link it goes as an extended frame.

## IOcore (export)

Choose **IOcore (export)** at the top. On IOcore there is one button per route (up to 16), and the export is
made for the **IO-Core Basic** (it uses P17 / P18 and the board link). There are two ways to make a route, and
you can mix them:

1. **Teach a route button.** Drag a **Rijwegknop** (route button, R1–R16; only in the list in IOcore mode)
   anywhere on the panel; it does not belong on the track. **Click** it to start teaching. Click the
   **turnouts** in the plan (0 = straight, 1 = diverging, again = out) and the **signals** (in / out); what
   belongs to the route turns orange. On the right you throw a turnout or set the aspect of a signal. **Enter** =
   save, **Esc** = cancel; clicking another route button saves and goes on with that one. **Begin met** (start
   with) takes over a worked-out route for you to add to. **Dragging** moves the button (no teaching then).
2. **Choose a worked-out route** with the **IO** button in the route list (buttons on the track as start and end).

A route button R*n* is always IOcore route *n*; the IO routes fill the free numbers, in the order you choose
them. In the simulation, click a route button to set its route.

**Exporteer IOcore-bestand** (export IOcore file) makes a board file for the IOcore Configurator (open it, or use
*File → Import* on an existing board):

- routes 1–8 on a resistor ladder on **P17 (A6)**, 9–16 on **P18 (A7)**: a Button Addon on each. The values in
  the file assume 1 kΩ steps with a 4k7 pull-up; the Button Addon has a 10 kΩ pull-up, so teach the real value
  of every button in the Configurator (*Use this value*);
- route *n* also on DCC address *first address* + *n* − 1 (201 by default): either direction starts it;
- an **LED per route** on P1–P15 (single steady): on as the first step, off as the last, so it is lit while the
  route is being set. **Route 16 has no LED**: IOcore has 16 outputs and one of them is the board link;
- the turnouts and signals as steps to one output **Board link (TX)**; interlocking *on*.

On IOcore a route may have up to 14 turnouts and signals (16 steps with the LED), all routes together 254 steps.
Empty route buttons and routes that are too long give a message instead of a file.

## Rules for routes

- A route runs from button to button and **never through another button**. Make longer routes by putting two
  routes one after the other.
- If there are several ways between two buttons, the editor takes the shortest (fewest squares).
- A → B and B → A are two separate routes, each with its own signals.
- Up to 20 turnouts per route; a double slip counts as 2 (two addresses).
- Addresses 1–255 (the addresses of the board link and the IOcore decoders), buttons 1–64 (an 8 × 8 matrix:
  button = row × 8 + column + 1).
- Up to 496 routes; the board says how many fit when you connect.
- Routes made by hand win over automatic routes with the same buttons, and are kept when the plan changes. A
  hidden automatic route comes back with **herstellen** (restore).

## Files

| File | Contents |
|---|---|
| `index.html` | page layout and CSS |
| `js/model.js` | directions, part types, plan functions, JSON in / out for the plan |
| `js/protocol.js` | frame and route coding, following the NX-Controller protocol |
| `js/routes.js` | route search (breadth-first search), route helpers |
| `js/render.js` | drawing on the canvas |
| `js/serial.js` | Web Serial port, a simulated NX-Controller board (`MockLink`), protocol client |
| `js/iocore.js` | export to an IOcore board file (route buttons, an LED per route, board link) |
| `js/example.js` | built-in example plan (same as `examples/voorbeeld.json`) |
| `js/app.js` | user interface: drawing, simulation, route list, files, board |
| `tests.html` + `js/tests.js` | automatic tests; open `tests.html` in the browser |
| `PROTOCOL.md` | points to `../NX-Controller/PROTOCOL.md`, the contract with the firmware |
| `examples/` | example plans; `station-middelgroot.json` is a medium-size station loosely after Alkmaar (made by `make_station.py`) |

Plain `<script>` files: no build step, no external libraries. Everything hangs on the global object `NX`; the UI
state is in the console as `NXApp.st`.

The online version is published by the Pages workflow (`.github/workflows/pages.yml`) on every push to `master`
that changes this folder.

## Data model

**Directions**: 0 = N, 1 = NE, 2 = E, 3 = SE, 4 = S, 5 = SW, 6 = W, 7 = NW (y runs down). A square has 8
connection points: 4 sides and 4 corners. Diagonal track runs from corner to corner.

**Parts** (`NX.TILE_TYPES`, in rotation 0): a part is a list of *paths* between two connection points. A path has
a `set` with the turnout position it needs (`s1` = `addr1`, `s2` = `addr2`). Rotation `rot` (0–7) adds `rot` to
every connection point (45° per step).

| Type | Paths in rotation 0 |
|---|---|
| straight | W–E |
| curve | W–NE (45°, *wide curve*) |
| curve90 | W–N (90°, *tight curve*: drawn straight between the two connections) |
| end | connection W only (buffer stop) |
| button | W–E, with a button number |
| turnoutL | W–E (s1=0), W–NE (s1=1) |
| turnoutR | W–E (s1=0), W–SE (s1=1) |
| cross45 | W–E and SW–NE |
| cross90 | W–E and S–N |
| dslip | W–E (0,0), SW–NE (1,1), W–NE (0,1), SW–E (1,0) |

Double slip: `addr1` = left side (0 = W leg, 1 = SW leg), `addr2` = right side (0 = E leg, 1 = NE leg). If that
does not match the drive, change it in the decoder.

**Route search** (`NX.findPath`): breadth-first search from a button through both ends. A step is (square,
entry, exit). A button with another number stops the search. A path that uses the same square again with
another turnout position is skipped.

## JSON file

```json
{
  "format": "nx-editor", "version": 1,
  "grid": { "w": 18, "h": 10 },
  "tiles": [ { "x": 4, "y": 3, "type": "turnoutR", "rot": 0, "addr1": 1 } ],
  "routes": [ { "k1": 3, "k2": 255, "auto": false,
                "entries": [ { "addr": 1, "value": 0, "signal": false } ] } ],
  "suppressed": [ "1>3" ]
}
```

When a file is opened only the routes made by hand (`auto: false`) are taken over; the automatic ones are worked
out again. `suppressed` holds hidden automatic routes as `"k1>k2"`.

## Still to do

- An English interface.
- Ladder values for the Button Addon (10 kΩ pull-up) in the IOcore export.
- Signals that go back to red when the train has passed (needs occupancy detectors).
- Firmware: `software/NX-Controller` (protocol: `../NX-Controller/PROTOCOL.md`).
