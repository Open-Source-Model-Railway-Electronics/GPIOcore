# IOcore – what you can build with it

Ready-made ideas, from simple to clever. Each example says **what you need**, **how to wire it** and
**what to set in the IOcore program**. Words like *input*, *output* and *route* are explained in the
[manual](Manual.md).

Quick reminder:

- An **output** is something the decoder switches: a servo, a lamp, a turnout coil, a sound.
- An **input** is something that tells the decoder to act: a push button, a switch, a sensor, or a DCC
  address from your command station.
- A **route** is a list of steps the decoder does one after another, with a wait time after each step.
  Think of it as a little script.

> **No DCC? No problem.** Every example works with only buttons and sensors. DCC is optional.

---

## Ready-made example files

Open them with **File → Open example…**: change what you like and save under your own name. All of them run in
**Simulate**. Pins are P1–P16 = D3–D12, A0–A5 (on a DCCnext and an IOcore board the program shows P1, P2, …).

| File | What it is | DCC | Wiring |
|---|---|---|---|
| `relay-decoder-16` | 16 relays (single steady) | 1–16 | [diagram](wiring/examples/relay-decoder-16.drawio.svg) |
| `servo-decoder-16` | 16 servos | 1–16 | [diagram](wiring/examples/servo-decoder-16.drawio.svg) |
| `servo-decoder-8-unifrog` | 8 servos on P1–P8, their unifrog relays on P9–P16 (one 8-channel relay module) | 1–8 | [diagram](wiring/examples/servo-decoder-8-unifrog.drawio.svg) |
| `servo-decoder-5-electrofrog` | 5 servos on P1–P5, 2 electrofrog relays each on P6–P15; P16 free | 1–5 | [diagram](wiring/examples/servo-decoder-5-electrofrog.drawio.svg) |
| `coil-decoder-8` | 8 coil turnouts (double pulse, 200 ms) | 1–8 | [diagram](wiring/examples/coil-decoder-8.drawio.svg) |
| `mp1-decoder-8` | 8 stall motors, MTB MP1 and the like (double steady), each on two relay channels as an H-bridge | 1–8 | [diagram](wiring/examples/mp1-decoder-8.drawio.svg) |
| `coil-decoder-4-electrofrog` | 4 coil turnouts on P1–P8, 2 electrofrog relays each on P9–P16 | 1–4 | [diagram](wiring/examples/coil-decoder-4-electrofrog.drawio.svg) |
| `coil-decoder-5-unifrog` | 5 coil turnouts on P1–P10, a unifrog relay each on P11–P15; P16 free | 1–5 | [diagram](wiring/examples/coil-decoder-5-unifrog.drawio.svg) |
| `signals-8x2-lamps` | 8 signals red / green | 1–8 | [diagram](wiring/examples/signals-8x2-lamps.drawio.svg) |
| `signals-5x3-lamps` | 5 signals red / yellow / green; P16 free | 1–5 | [diagram](wiring/examples/signals-5x3-lamps.drawio.svg) |
| `signals-4x4-lamps` | 4 signals red / yellow / green / white | 1–4 | [diagram](wiring/examples/signals-4x4-lamps.drawio.svg) |
| `day-night-rgbw-sound` | RGBW strip: morning, day, evening, night with slow fades and a sound per part of the day; a 4-position switch on D4 / D7 / D8 / D10; any track 1–255 with DCC extended | 101–104, 105 ext. | [diagram](wiring/examples/day-night-rgbw-sound.drawio.svg) |
| `joystick-motor-servo` | a joystick: A6 drives a motor through an H-bridge (forward on D3, reverse on D11), A7 a crane servo | – | [diagram](wiring/examples/joystick-motor-servo.drawio.svg) |
| `level-crossing-nl-ahob` | NL AHOB: red lights in turn, bell, half barriers with a steady barrier light (P5); the bell stops when they are down | 50 | [diagram](wiring/examples/level-crossing-nl-ahob.drawio.svg) |
| `level-crossing-nl-aki` | NL AKI: red lights in turn and the bell, no barriers | 51 | [diagram](wiring/examples/level-crossing-nl-aki.drawio.svg) |
| `level-crossing-de` | Germany: yellow for 3 s, then steady red, then the half barriers; no bell | 52 | [diagram](wiring/examples/level-crossing-de.drawio.svg) |
| `level-crossing-be` | Belgium: white light flashes while open; closing: red lights in turn, bell, barriers | 53 | [diagram](wiring/examples/level-crossing-be.drawio.svg) |
| `ladder-16-routes-a6-a7` | 16 routes from two resistor ladders (8 buttons on A6, 8 on A7), one step each to fill in. Import the **inputs** into your own board | – | [diagram](wiring/examples/ladder-16-routes-a6-a7.drawio.svg) |
| `controller-board-link` | Controller for linked boards: the same 16 ladder routes, also on DCC 201–216, each sending one command over the board link; add the rest yourself | 201–216 | [diagram](wiring/examples/controller-board-link.drawio.svg) |
| `block-signals-3-colour` | 4 block signals red / yellow / green on linked blocks; block 5 = the first block of the next board on A6 | – | [diagram](wiring/examples/block-signals-3-colour.drawio.svg) |
| `block-signals-main-distant` | 3 main signals (red / green) with their distant signals (yellow / green); blocks not linked | – | [diagram](wiring/examples/block-signals-main-distant.drawio.svg) |
| `block-signals-semaphore` | 4 main and 4 distant semaphore arms on servos, 90° = stop, 135° = clear | – | [diagram](wiring/examples/block-signals-semaphore.drawio.svg) |
| `routes-demo` | A bit of everything: turnouts, a signal, a lamp and a crane with two routes | 1–3, 10–11 | [diagram](wiring/examples/routes-demo.drawio.svg) |

**Wiring diagrams:** every example has a complete wiring diagram (the *diagram* links). They are
`.drawio.svg` files: a picture, and in VS Code (Draw.io Integration) or diagrams.net an editable diagram. The rules:

- Servos, frog relays, buttons, detectors, joysticks and ladders on the **TTL header** (signal, 5V, GND).
- Coils, lamps, signals and LED strips on the **amplified outputs** (OUT): they switch to GND, the + of the part
  goes to the **VCC (+)** terminal between two outputs.
- Relays that belong to turnouts sit on **following pins after the turnouts**, so one relay module takes one row of
  the TTL header (P1–P8 servos, P9–P16 relays). The common blue relay modules switch on LOW: these examples have
  **Relays switch on LOW** ticked.
- A plain relay decoder (`relay-decoder-16`) has the relay inputs on the amplified outputs: output on = relay on,
  also with modules that switch on LOW, and the relays stay off while the board starts.

**Level crossings:** one DCC address: *straight* closes, *curved* opens. The bell is track 1 on the DFPlayer: use a
sound file that lasts longer than the crossing is closed. The timings of the German and Belgian crossings are a
good-looking guess, not taken from a rulebook.

**Signals:** lamps A green, B yellow, C white, **D red**: red (stop) is always on D, also on a 2- or 3-lamp signal
(A + D, or A + B + D). A normal turnout command shows red (curved) or green (straight). Any other aspect with DCC extended:
lamp A = 1, B = 2, C = 4, D = 8, added up (flashing: 16, 32, 64, 128). Yellow on a 3-lamp signal = 2. The
**Aspect numbers** button of the signal works it out for you.

**Resistor ladder (1 kΩ steps, 4k7 pull-up):** button *k* pulls the pin through *k* × 1 kΩ to GND. The values are
176, 304, 400, 472, 528, 576, 616 and 648; the board accepts ±10. The last buttons are close together (32 apart):
use 1 % resistors, and set each button with **Live reading → Use this value**.

**Day and night:** the RGBW values follow the colour of daylight: dawn pink-red, morning warm gold (about 3000 K),
day white with the W channel, sunset orange-red, night a dim moonlight blue. Every colour change fades in 30 s.
Board setting *interlocking on*: while one part of the day is still fading, a new one is ignored.

---

## Contents

- [IOcore – what you can build with it](#iocore--what-you-can-build-with-it)
  - [Contents](#contents)
  - [1. Plain servo decoder](#1-plain-servo-decoder)
  - [2. Servo decoder with frog polarisation](#2-servo-decoder-with-frog-polarisation)
  - [3. Coil decoder (solenoid turnouts)](#3-coil-decoder-solenoid-turnouts)
  - [4. Coil decoder with frog polarisation](#4-coil-decoder-with-frog-polarisation)
  - [5. Stall motors (MTB MP1 and similar)](#5-stall-motors-mtb-mp1-and-similar)
  - [6. Set a whole route of turnouts with one button](#6-set-a-whole-route-of-turnouts-with-one-button)
  - [7. Many buttons on one pin (resistor ladder)](#7-many-buttons-on-one-pin-resistor-ladder)
  - [8. Water crane: a train arrives, the crane swings out and back](#8-water-crane-a-train-arrives-the-crane-swings-out-and-back)
  - [9. Engine shed doors that open and close by themselves](#9-engine-shed-doors-that-open-and-close-by-themselves)
  - [10. A crane with several servos](#10-a-crane-with-several-servos)
  - [11. Street and house lights that come on when it gets dark](#11-street-and-house-lights-that-come-on-when-it-gets-dark)
  - [12. Level crossing with flashing lights, barriers and a bell](#12-level-crossing-with-flashing-lights-barriers-and-a-bell)
  - [13. Playing sounds](#13-playing-sounds)
  - [14. Light effects](#14-light-effects)
  - [15. A signal](#15-a-signal)
  - [16. Day and night: lights that fade slowly](#16-day-and-night-lights-that-fade-slowly)
  - [17. Automatic block signals](#17-automatic-block-signals)
  - [18. Semaphore signals that follow the track](#18-semaphore-signals-that-follow-the-track)

---

## 1. Plain servo decoder

**What it does:** up to 16 servo turnouts, each on its own DCC address and/or push button.

**You need:** servos (SG90 or MG90), 12V - 18V DC power supply

**Wiring:** servo cable can be directly connected to the board. Make sure to plug it in correctly

**In the program:**

1. *File → New board*, choose the preset **"16 servos"**.
2. Click an output, set **Position 0 (curved)** and **Position 1 (straight)**. Tick **Live** to see the servo
   move while you slide.
3. Set the **Speed** (higher = slower, smoother).
4. Each input is already linked to the output with the same number, on DCC address 1, 2, 3 …, as
   **Absolute**: "straight" on your throttle sets the turnout straight, "curved" sets it curved. Change the
   addresses if you like. Add a push button to an input's pin and choose behaviour **Toggle**: every press
   throws the turnout over.

> Tip: set the end positions at the layout with your phone (*Board → Phone remote…*) or with the config
> button and your throttle. See the manual.

---

## 2. Servo decoder with frog polarisation

**What it does:** like example 1, but the decoder also switches the power on the frog of the turnout, so
locos don't stall on it.

**You need:** a relay module per turnout (a 5 V relay board works).

**Wiring:** the relay module on the TTL header: IN to the signal pin, VCC to 5V, GND to GND. Put the relays on
following pins after the servos, so one module takes one row (8 servos on P1–P8, 8 relays on P9–P16). The frog to
COM, the two stock rails to NO and NC (unifrog), or each relay from the frog to one rail (electrofrog). The common
blue modules switch on LOW: tick **Relays switch on LOW** at the output.

- **Unifrog / one relay:** one relay switches the frog between the two rails.
- **Electrofrog / two relays:** the decoder turns *both* relays off while the servo moves and switches the
  right one on halfway. No short circuit while the points move.

**In the program:** preset **"8 servos + unifrog relay"** or **"5 servos + electrofrog relays"**. Per
servo output, choose the **Frog** type and the relay pins.

---

## 3. Coil decoder (solenoid turnouts)

**What it does:** drives turnouts with two coils (e.g. Peco, Roco, Fleischmann): a short pulse on one coil
throws the turnout, a pulse on the other throws it back.

**You need:** a suitable board with amplified outputs, Plus a 18V DC power supply

**Wiring:** each coil between its OUT terminal and the **VCC (+)** terminal between the two outputs (the common
wire of the turnout motor on VCC (+)).

**In the program:** preset **"8 double pulse"**. Per output type **Double pulse**, two pins (one per coil)
and the **pulse length** (start with 200 ms; too short = doesn't throw, too long = hot coils).

---

## 4. Coil decoder with frog polarisation

As example 3, plus a relay for the frog. Presets **"5 double pulse + unifrog relay"** or
**"4 double pulse + electrofrog relays"**.

---

## 5. Stall motors (MTB MP1 and similar)

**What it does:** stall motors (MTB MP1, Tortoise, Cobalt) don't want a pulse but a **constant voltage**
whose polarity decides the direction.

**You need:** a 12 V DC power supply and two relay channels per motor (8 motors = two 8-channel relay modules).

**Wiring:** a stall motor needs both polarities, and the amplified outputs only switch to GND, so a motor cannot go
on two OUT terminals. Each motor gets two relays as an H-bridge, on the TTL header: relay A on pin A, relay B on
pin B. NO of both relays to **VCC (+)**, NC of both to GND, the motor between the two COM contacts. Double steady
keeps one relay on and the other off; the other way round reverses the motor. Half of the relays are always on
(about 70 mA each from 5 V): with many motors, feed the relay coils from their own 5 V on JD-VCC.

**In the program:** output type **Double steady**: pin A follows the state, pin B is always the opposite.
So the driver always gets "left" or "right" and the motor keeps pushing gently against its end stop, which is
how a stall motor is meant to work.

---

## 6. Set a whole route of turnouts with one button

**What it does:** you press one button on your control panel (or send one DCC address) and the decoder
throws several turnouts one after another, e.g. "track 3 into the station".

**In the program:**

1. Click an input, set **Function** to **Route**.
2. Add steps: *Out 1 straight*, *Out 2 curved*, *Out 5 curved* …
3. Set the wait time after each step (0.3 s is fine for servos; it keeps the power supply calm).

> Several routes may share turnouts. Under *Board settings* you can choose that only one route at a time
> may run (**interlocking**), so two routes don't fight over the same turnout.

---

## 7. Many buttons on one pin (resistor ladder)

**What it does:** saves pins. Five, eight or more push buttons share **one analog pin**. Each button
makes a different voltage; the decoder recognises which button was pressed. Recommended is to use pin 6 for this board.

**You need:** push buttons and resistors.

**Wiring (one common way):**

```text
                         +5V
                          │
                       [10 kΩ]
                          │
       A0 ────────────────┼────────[button 1]──── GND
                          │
                       [1 kΩ]
                          │
                          ├────────[button 2]──── GND
                          │
                       [1 kΩ]
                          │
                          ├────────[button 3]──── GND
                          │
                       [1 kΩ]
                          │
                          ├────────[button 4]──── GND
                          │
                       [1 kΩ]
                          │
                         GND
```

No button pressed: A6 reads about 1023. Each button pulls A6 down to its own value.

**In the program**, for each button one input:

1. **Read as:** *Analog – at a value (resistor ladder)*, **Analog pin:** A0 (all buttons use A0).
2. Press the real button and look at **Live reading**: e.g. "Now: 93". Click **Use this value**.
3. Choose what the button does: **Direct control** (Toggle or Absolute) of an output, or a **Route**.

The decoder accepts the value ±10, so leave at least about 40 between two buttons. Theory and practice
differ (resistor tolerances, cable length): **always use the live reading**, not a calculator.

> Only one button at a time: pressing two buttons together gives a third value that matches none (or the
> wrong one).

---

## 8. Water crane: a train arrives, the crane swings out and back

**What it does:** a loco stops at the water crane. After 5 seconds the crane arm swings over the tender,
"fills up" for 30 seconds and swings back.

**You need:** one servo for the arm, a sensor in the track: a sensor of any kind to detect a loco

**In the program:**

1. *Board settings…* → tick **Own wait time per route step** (otherwise every step waits the same fixed
   time).
2. Output: **Servo** for the crane arm. Straight = parked, curved = over the tender.
3. Input on the sensor pin:
   - a reed switch or IR sensor: a normal digital pin;
   - or an LDR (the loco covers it): **Read as** *Analog – below a value* and use the live reading to find the
     value with and without a loco above it.
4. **Function: Route**, with these steps:

| Step | Output | Value | Wait after |
|---|---|---|---|
| 1 | Crane servo | straight (it is already there) | 5 s |
| 2 | Crane servo | curved (swing out) | 30 s |
| 3 | Crane servo | straight (swing back) | 0 s |

Step 1 changes nothing; it is only there to wait 5 s before the crane moves. Add a sound step (example 13)
for the water noise.

---

## 9. Engine shed doors that open and close by themselves

**What it does:** a loco drives up to the shed, both doors open; when the sensor is free again, the doors
close.

**You need:** two servos (one per door), one sensor in front of the doors (LDR or IR sensor on an analog
pin).

**In the program:** one sensor, two inputs that **share the same analog pin**:

1. Input 1: **Read as** *Analog – below a value* on A2, **Direct control – Absolute**, output = left door
   servo.
2. Input 2: exactly the same, output = right door servo.
3. Use **Custom values** to set the exact door angles for "open" and "closed".

Absolute means: the door follows the sensor. Sensor covered → door opens, sensor free → door closes.
Give the right door a slightly different threshold if you want the doors to move one after the other.

> With DCC instead of a sensor: two route inputs on the same DCC address. One with **Route starts on:
> straight only** (close both doors), one with **curved only** (open both doors).

---

## 10. A crane with several servos

**What it does:** a loading crane turns, lowers its hook, lifts, turns back – a little show.

**You need:** two or three servos (turn, boom up/down, hook).

**In the program:** one **Route** (from a button or a DCC address) with steps that set **angles**
directly (the value of a step can be an angle instead of straight/curved):

| Step | Output | Value | Wait after |
|---|---|---|---|
| 1 | Turn servo | 40° | 2 s |
| 2 | Hook servo | 150° (down) | 3 s |
| 3 | Hook servo | 60° (up) | 2 s |
| 4 | Turn servo | 140° | 2 s |
| 5 | Hook servo | 150° | 3 s |
| 6 | Hook servo | 60° | 0 s |

Every servo moves at its own **Speed**, so slow servos give a realistic, heavy movement.

---

## 11. Street and house lights that come on when it gets dark

**What it does:** when you dim the room light, the houses light up **one by one**; when it gets light,
they go off again one by one.

**You need:** one light sensor (LDR) and a resistor, LEDs with resistors (or a transistor per house for
more LEDs).

**Wiring:** `5 V ── LDR ──┬── A1`, and `A1 ── 10 kΩ ── GND`. Light = high value, dark = low value.

**In the program:** one input per house, all on **A1**:

| Input | Read as | Threshold | Function (Direct control) | Output |
|---|---|---|---|---|
| House 1 | Analog – above a value | 600 | Absolute | house 1 lights |
| House 2 | Analog – above a value | 520 | Absolute | house 2 lights |
| House 3 | Analog – above a value | 440 | Absolute | street lights |

While the room is light (above the threshold) the lights are off; below it they come on. Because the
thresholds differ, the houses switch one after another. The decoder waits 20 points before switching
back, so a light never flickers on the edge.

Check the real values with **Live reading** in your room, day and evening.

---

## 12. Level crossing with flashing lights, barriers and a bell

**What it does:** a train approaches: the red lights start flashing, the bell rings, a few seconds later
the barriers come down. After the train has passed, the barriers go up and the lights stop.

**You need:** two red LEDs (or the crossing's lamps), two servos for the barriers, a DFPlayer Mini with
a bell sound (see example 13), two track sensors (one before, one after the crossing).

**Outputs:**

- **Light effect** *swing light* for the two red lamps (they flash alternately).
- **Servo** for each barrier.
- **Sound effect** for the bell.

**Inputs:**

Sensor before the crossing → **Route** "close":

| Step | Output | Value | Wait after |
|---|---|---|---|
| 1 | Light effect (swing light) | on | 0 s |
| 2 | Sound | track 1 (bell) | 4 s |
| 3 | Barrier left | curved (down) | 0.5 s |
| 4 | Barrier right | curved (down) | 0 s |

Sensor after the crossing → **Route** "open":

| Step | Output | Value | Wait after |
|---|---|---|---|
| 1 | Barrier left | straight (up) | 0.5 s |
| 2 | Barrier right | straight (up) | 3 s |
| 3 | Light effect (swing light) | off | 0 s |
| 4 | Sound | 0 (stop) | 0 s |

Set a slow servo **Speed** so the barriers move like the real thing.

---

## 13. Playing sounds

**What it does:** plays MP3 files: a bell, a station announcement, a steam whistle, water, birds.

**You need:** a **DFPlayer Mini** module, a micro-SD card, a small speaker (3 W, 4–8 Ω). or a board that already contains such a module.

**Wiring:**

- on board *DFPlayer**
- Speaker on the designated speaker pins

**SD card:** put the files in a folder `MP3` and name them `0001.mp3`, `0002.mp3`, `0003.mp3` … The number is
the track; the order in which you copy them does not matter. MP3 only.

**In the program:** one output of type **Sound effect** (always on D1). Then choose the track where you
start it:

- a **route step** with the track number (0 = stop);
- a **Direct control** input (Toggle or Absolute) with **Custom values**, e.g. *off = stop*, *on = track 3*
  (ticked by themselves when the input is linked to a sound output);
- a **DCC extended** command with the track number.

> The DFPlayer shares D1 with the USB connection. **Sound only plays when no PC is connected**: start the
> layout without the program (or wait 5 seconds after power-up before connecting). With the program
> connected, it shows "♪ 3" on the output instead.

---

## 14. Light effects

Every output can be a little light show, controlled like any other output (button, DCC or route):

| Type | Looks like | Pins |
|---|---|---|---|
| **Single flashing** | a blinking warning light | 1 |
| **Double flashing** | two lamps blinking in turn | 2 |
| **Light effect** → *swing light* | level crossing lights | 2 |
| **Light effect** → *fireplace* | flickering fire or a campfire (needs PWM pins: D3, D5, D6, D9, D10, D11) | 2 |
| **Light effect** → *TL tube* | a fluorescent tube that flickers a few times before it stays on | 1 (PWM) |
| **Light effect** → *welder* | random blue welding flashes in a workshop | 1 |
| **Light effect** → *photographer* | a camera flash now and then, sometimes with a pre-flash | 1 |
| **Light effect** → *rotating beacon* | an orange beacon on a truck, a crane or a level crossing barrier | 1 (PWM) |
| **Light effect** → *double flash* | a modern flashing beacon | 1 |
| **Light effect** → *police / ambulance* | blue lights flashing in turn | 2 |
| **PWM** | a lamp at a set brightness, which can **fade** slowly to a new brightness | 1 (PWM) |

---

## 15. A signal

**What it does:** a light signal with up to four lamps (e.g. red, green, yellow, white).

**In the program:** output type **4-aspect signal**, lamps on pins A–D. The command station sends the
aspect with **DCC extended**, or a route step sets it (click the aspect picker next to the value and tick
the lamps). Lamps can also flash; set the blink rate once per signal.

---

## 16. Day and night: lights that fade slowly

**What it does:** the layout lighting slowly goes from day to night and back, like a sunset, for example
in one minute.

**You need:** LED strips or lamps with a **MOSFET module** (an Arduino pin can't power a strip by itself), on
a PWM pin (D3, D5, D6, D9, D10, D11). One output per group: daylight, evening light, street lights.

**In the program:**

1. Output type **PWM**, set the **Fade time**: the time a full change from off to fully on takes, e.g.
   60 s. A half change takes half that time.
2. An input (a switch, a button or a DCC address) with **Direct control** and **Custom values**:
   *Off / curved* = 0, *On / straight* = 255. Every change now fades instead of jumping.
3. For a real evening, use a **route** that sets several outputs to different brightnesses with wait times
   in between:

| Step | Output | Value | Wait after |
|---|---|---|---|
| 1 | Daylight | PWM 80 (dusk) | 30 s |
| 2 | Street lights | PWM 255 | 20 s |
| 3 | Daylight | PWM 0 (night) | 0 s |

A second route does the morning the other way round. With an LDR (example 11) the room light can even
start the evening by itself.

---

## 17. Automatic block signals

**What it does:** a line divided into blocks, each with a light signal. A train sets the signal behind it to
red, the one before that to yellow, the rest stays green, like the Dutch 3-aspect system. No DCC needed.

**You need:** one occupancy detector per block (current detection module with an optocoupler output, or
an IR / reed sensor), three-lamp signals.

**In the program**, for 4 blocks:

1. Inputs 0–3: **Function: Sensor (occupancy)**, one per detector.
2. Outputs 0–3: type **Block signal**, lamps on pins A (green), B (yellow), C (red).
3. Signal *n*: **Own block** = sensor *n*, **Next block** = sensor *n + 1*, aspects
   *own occupied* = red, *next occupied* = yellow, *both free* = green.
4. The last signal: **Next block** = the first block of the next board (see the README, *Linking boards*),
   or *none*.

Test it in **Simulate**: click a sensor to make its block occupied. A long train in two blocks gives red, red,
yellow, green.

**Unlinked blocks with distant signals:** a main signal with *Next block: none* shows red / green. Its distant
signal is a second block signal output with the **same detector** as own block and aspects yellow / green.

---

## 18. Semaphore signals that follow the track

**What it does:** a semaphore arm (servo) goes to *stop* when its block is occupied and back to *clear* when
it is free. A combined post with a main arm and a distant arm uses two servos.

**In the program:** output type **Servo**, set the stop and clear positions as *curved* and *straight*,
then tick **Follows a detector** and choose the Sensor input. Use **Swap** if your arm works the other way.
The arm moves at the servo's own speed. **Bounce** (Expert level): tick *Bounces at position 0* and the arm
bounces on its stop like a real one.

---

## 19. A joystick drives a motor and a crane

**What it does:** a joystick moves a crane: one axis turns its motor forwards and backwards, the other axis
lifts the arm (a servo). In the middle the motor stops.

**You need:** a joystick module (two potentiometers), a small motor driver with two inputs (for example a
DRV8871 module), a servo.

**Wiring:** joystick X → A6, Y → A7, its + and − to 5 V and GND. Motor driver IN1 → D3, IN2 → D11, its motor
supply from your own power supply, GND to the GND of the board. Servo signal → D9.

**In the program:** open the example `joystick-motor-servo`, or:

1. Two **PWM** outputs on D3 and D11, fade time 1 s, **H-bridge pair** with each other; one **Servo** output
   on D9.
2. Three inputs, **Read as → Analog — follow**:
   - A6, *Upper half*, dead zone 40 → the output on D3;
   - A6, *Lower half*, dead zone 40 → the output on D11;
   - A7, *Whole range* → the servo.
3. Try it in **Simulate**: click the input and move the slider.

**Tip:** D3 and D11 run at 122 Hz, which gives a small motor more pull at low speed. Does the motor creep with
the joystick in the middle? Make the dead zone larger.

---

## 20. A day that runs by itself

**What it does:** morning, day, evening and night follow each other, over and over, without a PC or a command
station. Birds sing in the morning, crickets chirp at night.

**You need:** an LED strip for daylight on a PWM pin (through a MOSFET module), a DFPlayer Mini with the free
sounds (track 7 birds, track 8 crickets), a button.

**In the program:**

1. **Board settings:** switch on *Own wait time per route step*.
2. A **PWM** output for the strip, fade time 60 s; a **Sound effect** output.
3. An input with function **Route**, triggered by the button, with the steps:
   - strip → 120 (dawn), sound → track 7, wait 2 min;
   - strip → 255 (day), wait 10 min;
   - strip → 80 (evening), wait 2 min;
   - strip → 10 (night), sound → track 8, wait 5 min.
4. Tick **Repeat: start again after the last step**.

Press the button and the day begins. Press it again and the current day finishes; the layout stays at night.

---

## 21. An analog shuttle train

**What it does:** a train on an analog (DC) track drives to the end, brakes, waits and drives back. No DCC needed.

**You need:** a motor driver with two inputs (for example a Pololu DRV8874 carrier), two occupancy detectors or
reed switches near the ends, a 12 V supply.

**Wiring:** driver IN1 → D3, IN2 → D11, OUT1 / OUT2 → the two rails, the 12 V supply to the driver, GND of
the driver to GND of the board. The detectors on two input pins.

**In the program:**

1. Two **PWM** outputs on D3 and D11, fade time 3 s (that is the braking and speeding up), **H-bridge pair**
   with each other.
2. Detector at end A, function **Route**: forward → 0 (the train brakes), wait 20 s, reverse → 150.
3. Detector at end B, function **Route**: reverse → 0, wait 20 s, forward → 150.
4. To start: a button with a route forward → 150.

The H-bridge pair makes sure the train always stops before it changes direction.
