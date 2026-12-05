# Video and presentation plan

A plan for a YouTube series about IOcore, and for slide decks to go with it. Each episode is short (5–15 min),
stands on its own, and links to the page in these docs that covers the same ground. Viewers who want detail
read the docs; the video shows how it looks and feels.

## Formats

Three kinds of footage. Most episodes mix two of them.

| Format | What it is | Good for |
|---|---|---|
| **Slides** | A 16:9 deck with voice-over. The narration is in the speaker notes, so the deck is the script. | ideas, overviews, "why" |
| **Screen + webcam** | A screen recording of the IOcore Configurator or the NX-Editor, with a small webcam picture in a corner | the configuration tool, step by step |
| **Bench** | A camera looking down at the bench: boards, wires, a servo moving, an LED strip fading | hardware, soldering, "it really works" |

### Recording setup

- **OBS Studio** with three scenes: *Slides* (the deck full screen, webcam small), *Screen* (the program, webcam
  small), *Bench* (the top-down camera full screen, the program small). Switch scenes with hotkeys while
  recording, so one take covers a whole section.
- **Screen:** record at 1920×1080. Set the program window to 1600×900 or so and zoom in (Windows Magnifier, or
  zoom in the edit) on small controls. Use the program's light theme for video: it compresses better.
- **Bench camera:** a phone on a boom arm, or a webcam on a stand, with a light from two sides (no shadows of
  your hands). A plain dark mat under the boards.
- **Sound:** a clip-on or USB microphone, not the webcam microphone. Record a few seconds of silence for noise
  removal.
- **Edit:** chapters in the YouTube description (one per section below), and a link to the doc page in the first
  line.

### Slides

`scripts/make_presentation.py` already builds a deck (`docs/IOcore-presentation.pptx`) with python-pptx: a dark
title slide, cards, screenshot slides, and the narration in the speaker notes. Use it as the template for every
episode: one deck per episode, generated from a script, with the pictures from `docs/images` and the wiring
diagrams from `docs/wiring/*/*.png`. Then a new screenshot or a new board picture updates every deck by running
the script again. PowerPoint and LibreOffice Impress both open the decks.

## The episodes

### 0. Trailer (1 min)

**Format:** bench + screen, fast cuts.
A turnout throws, a signal changes, a level crossing closes, a route sets on the NX panel, an LED strip goes from
day to night. Ends on the board and the GitHub link.

### 1. What IOcore can do

**Format:** slides with bench clips.
**Docs:** [README](../../README.md), [examples](../examples.md).

1. One decoder, 16 ports: servos, relays, coils, signals, LEDs, LED strips, sound.
2. The boards: IO-Core Basic (TTL ports, servos), Power-Core (amplified outputs), Core Power Shield (for a
   Nano), the dccNext extensions.
3. Board link: one board with the buttons, other boards with the turnouts, two wires between them.
4. Routes: one button sets several turnouts and signals in order.
5. Level crossings: barriers, lights and bell on one board (NL, BE, DE examples).
6. Signals: light signals and semaphores, block signals.
7. What's next in the series.

**Assets:** the 3D renders in `docs/images`, the example list, clips of each example running.

### 2. Hardware: ordering, soldering, and what you connect

**Format:** bench, with slides for the overview and a screen recording of the order.
**Docs:** [Board guide](../Board.md), [wiring diagrams](../wiring/README.md).

1. Which board for which job: IO-Core Basic or Power-Core (the comparison table from the board guide).
2. Ordering at JLCPCB: the Gerbers and the BOM / position files from the release, assembly options. Mention the
   default surface finish (choose HASL or ENIG).
3. What is still hand soldering: terminals, headers, the DFPlayer.
4. First power-up: the 5V OK and VCC OK LEDs, USB, the program finds the board.
5. What you connect, one clip each:
   - LEDs with Dupont leads on the TTL header (resistor on the board),
   - a servo straight on the header,
   - 5 V relay modules,
   - the Power-Core outputs: a coil turnout, an LED strip, a bistable relay,
   - the Button Addon on P17 / P18,
   - the NX connector board,
   - the Core Power Shield with a Nano,
   - the Block Addon.

**Assets:** `docs/wiring/io-core-basic/*.png`, `docs/wiring/power-core/*.png`, the board photos.

### 3. Configuration tool #1: the program

**Format:** screen + webcam.
**Docs:** [Manual](../Manual.md).

Install, connect over USB or Bluetooth, the main window, the three modes (edit, simulate, live), save / open a
board file, the board type, firmware update, light and dark theme.

### 4. Configuration tool #2: outputs

**Format:** screen + webcam, bench clips of each output.

Output types one by one with something real on the bench: servo (end positions, speed, frog relay), relay, coil
(pulse), LED and blinking, signal, LED strip with PWM, sound effect. Show the pin map filling up, and what the
program does not allow on a board (no servos on the Power-Core, for example).

### 5. Configuration tool #3: inputs

**Format:** screen + webcam, bench.

Buttons and switches, occupancy detectors, DCC addresses, the resistor ladder on P17 / P18 (Button Addon: learn
the 8 button values), the joystick, following another input.

### 6. Configuration tool #4: routes and sequences

**Format:** screen + webcam, bench.

A route as a list of steps; the order and the delays; a route from a button, from DCC, from the board link.
Build the routes demo example live and run it in the simulator first, then on the layout.

### 7. Configuration tool #5: extended features

**Format:** screen + webcam, bench.

- Block signals: light signal and semaphore arm.
- A potentiometer that sets a PWM output (dimmer, speed).
- Driving a train: the motor driver board and an H-bridge pair.

### 8. Block signals explained

**Format:** slides (an animation of a train moving through blocks), then bench with the Block Addon.
**Docs:** the block signal sections in the manual, `docs/images/blockSignals_explained.png`.

What a block is, occupied / free, how the aspect of a signal follows from the next blocks, main and distant
signals, how the Block Addon detects a train and drives the lamps.

### 9. The NX controller

**Format:** bench + screen (NX-Editor), then slides.
**Docs:** the NX-Controller and NX-Editor READMEs; the hosted editor at
<https://open-source-model-railway-electronics.github.io/GPIOcore/nx-editor/>.

1. The idea: press the button at the start and the button at the end of a route, and the panel sets it.
2. A small example on the bench: 4 buttons and 2 servo turnouts. Draw it in the NX-Editor, let it find the routes,
   simulate, write to the board, press the buttons.
3. The big example: the station loosely based on Alkmaar (`software/NX-Editor/examples/station-middelgroot.json`).
   Walk through its routes, with an AI-made explanation of what the editor found (*assumption: "AI uitleg" means
   an AI-written narration of the routes; adjust*).

## Order of work

1. Episodes 3–6 first: the program is finished, and screen recordings need no new hardware.
2. Episode 2 when the boards are assembled (the Power-Core and the Basic with the GND vias done).
3. Episodes 1 and 0 last: they reuse clips from all the others.

## Per episode, before recording

- [ ] The deck generated and read aloud once (timing).
- [ ] The example board file ready in `software/IOcore-Configurator/examples`.
- [ ] The hardware for the bench clips wired and tested, following the wiring diagram.
- [ ] Notifications off, desktop clean, program in the light theme, window size set.
- [ ] Doc links for the description checked.
