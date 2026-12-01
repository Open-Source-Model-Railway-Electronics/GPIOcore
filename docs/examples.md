# IOcore examples: what you can build with it

Ready-made ideas, from simple to clever. Each example says **what you need**, **how to wire it** and
**what to set in the IOcore program**. Words like *input*, *output* and *route* are explained in the
[manual](Manual.md); where the wires go on the board is in the [board guide](Board.md).

Quick reminder:

- An **output** is something the board switches: a servo, a lamp, a turnout coil, a sound.
- An **input** is something that tells the board to act: a push button, a switch, a sensor, or a DCC
  address from your command station.
- A **route** is a list of steps the board does one after another, with a wait time after each step.
  Think of it as a little script.

> **No DCC? No problem.** Every example works with only buttons and sensors. DCC is optional.

## Contents

- [Ready-made example files](#ready-made-example-files)
- [Wiring rules](#wiring-rules)
- Recipes:
  [1. Servo decoder](#1-servo-decoder) ·
  [2. Servos with frog relays](#2-servos-with-frog-relays) ·
  [3. Coil decoder](#3-coil-decoder) ·
  [4. Coils with frog relays](#4-coils-with-frog-relays) ·
  [5. Stall motors](#5-stall-motors-mtb-mp1-and-similar) ·
  [6. A route of turnouts](#6-set-a-whole-route-of-turnouts-with-one-button) ·
  [7. Many buttons on one pin](#7-many-buttons-on-one-pin-resistor-ladder) ·
  [8. Water crane](#8-water-crane-a-train-arrives-the-crane-swings-out-and-back) ·
  [9. Engine shed doors](#9-engine-shed-doors-that-open-and-close-by-themselves) ·
  [10. Crane](#10-a-crane-with-several-servos) ·
  [11. Lights at dusk](#11-street-and-house-lights-that-come-on-when-it-gets-dark) ·
  [12. Level crossing with sensors](#12-level-crossing-started-by-track-sensors) ·
  [13. Sounds](#13-playing-sounds) ·
  [14. Light effects](#14-light-effects) ·
  [15. A signal](#15-a-signal) ·
  [16. Day and night](#16-day-and-night-lights-that-fade-slowly) ·
  [17. Block signals](#17-automatic-block-signals) ·
  [18. Semaphores](#18-semaphore-signals-that-follow-the-track) ·
  [19. Joystick](#19-a-joystick-drives-a-motor-and-a-crane) ·
  [20. A day that runs by itself](#20-a-day-that-runs-by-itself) ·
  [21. Analog shuttle train](#21-an-analog-shuttle-train)
- [Wiring diagrams of all examples](#wiring-diagrams-of-all-examples)

---

## Ready-made example files

Open them with **File → Open example…**, change what you like and save under your own name. All of them run in
**Simulate**, so you can try them without a board. They are made for the **IOcore boards**: pins are called
P1–P18 like on the board. The wiring diagrams show **IO-Core-Power**; the column *Basic* says whether the example
also works on **IO-Core-Basic** (see the [board guide](Board.md#which-board-do-i-need)).

| File | What it is | DCC | Basic | Wiring |
|---|---|---|---|---|
| `relay-decoder-16` | 16 relays (single steady) | 1–16 | ✓ ¹ | [diagram](#relay-decoder-16) |
| `servo-decoder-16` | 16 servos | 1–16 | ✓ | [diagram](#servo-decoder-16) |
| `servo-decoder-8-unifrog` | 8 servos on P1–P8, their unifrog relays on P9–P16 (one 8-channel relay module) | 1–8 | ✓ | [diagram](#servo-decoder-8-unifrog) |
| `servo-decoder-5-electrofrog` | 5 servos on P1–P5, 2 electrofrog relays each on P6–P15; P16 free | 1–5 | ✓ | [diagram](#servo-decoder-5-electrofrog) |
| `coil-decoder-8` | 8 coil turnouts (double pulse, 200 ms) | 1–8 | – | [diagram](#coil-decoder-8) |
| `coil-decoder-4-electrofrog` | 4 coil turnouts on P1–P8, 2 electrofrog relays each on P9–P16 | 1–4 | – | [diagram](#coil-decoder-4-electrofrog) |
| `coil-decoder-5-unifrog` | 5 coil turnouts on P1–P10, a unifrog relay each on P11–P15; P16 free | 1–5 | – | [diagram](#coil-decoder-5-unifrog) |
| `mp1-decoder-8` | 8 stall motors, MTB MP1 and the like (double steady), each on two relay channels | 1–8 | ✓ | [diagram](#mp1-decoder-8) |
| `signals-8x2-lamps` | 8 signals red / green | 1–8 | ✓ ² | [diagram](#signals-8x2-lamps) |
| `signals-5x3-lamps` | 5 signals red / yellow / green; P16 free | 1–5 | ✓ ² | [diagram](#signals-5x3-lamps) |
| `signals-4x4-lamps` | 4 signals red / yellow / green / white | 1–4 | ✓ ² | [diagram](#signals-4x4-lamps) |
| `level-crossing-nl-ahob` | Dutch AHOB: red lights in turn, bell, half barriers with a steady barrier light; the bell stops when the barriers are down | 50 | ✓ ² | [diagram](#level-crossing-nl-ahob) |
| `level-crossing-nl-aki` | Dutch AKI: red lights in turn and the bell, no barriers | 51 | ✓ ² | [diagram](#level-crossing-nl-aki) |
| `level-crossing-de` | Germany: yellow for 3 s, then steady red, then the half barriers; no bell | 52 | ✓ ² | [diagram](#level-crossing-de) |
| `level-crossing-be` | Belgium: a white light flashes while open; closing: red lights in turn, bell, barriers | 53 | ✓ ² | [diagram](#level-crossing-be) |
| `day-night-rgbw-sound` | RGBW strip: morning, day, evening, night with slow fades and a sound for each; a 4-position switch on P2 / P5 / P6 / P8; any track 1–255 with DCC extended | 101–104, 105 ext. | – | [diagram](#day-night-rgbw-sound) |
| `joystick-motor-servo` | A joystick: P17 drives a motor through a motor driver (forward on P1, reverse on P9), P18 a crane servo | – | ✓ | [diagram](#joystick-motor-servo) |
| `ladder-16-routes-a6-a7` | 16 routes from two resistor ladders (8 buttons on P17, 8 on P18), one step each to fill in. Import the **inputs** into your own board | – | ✓ | [diagram](#ladder-16-routes-a6-a7) |
| `controller-board-link` | A controller for linked boards: the same 16 ladder routes, also on DCC 201–216, each sending one command over the board link | 201–216 | ✓ | [diagram](#controller-board-link) |
| `block-signals-3-colour` | 4 block signals red / yellow / green on linked blocks; block 5 is the first block of the next board, on P17 | – | ✓ ³ | with the block PCB, coming |
| `block-signals-main-distant` | 3 main signals (red / green) with their distant signals (yellow / green); blocks not linked | – | ✓ ³ | with the block PCB, coming |
| `block-signals-semaphore` | 4 main and 4 distant semaphore arms on servos, 90° = stop, 135° = clear | – | ✓ | with the block PCB, coming |
| `routes-demo` | A bit of everything: turnouts, a signal, a lamp and a crane with two routes | 1–3, 10–11 | ✓ ² | [diagram](#routes-demo) |

¹ with relay modules that switch on HIGH (H / L jumper on **H**), on the TTL pins.
² with LEDs on the TTL pins (signals with a common −); lamps of 12–16 V and signals with a common + need
IO-Core-Power or the block signal board.
³ through the block signal board.

## Wiring rules

Every example has a complete wiring diagram (the block signals follow with the block PCB): click *diagram* in
the table above, or scroll to the [end of this page](#wiring-diagrams-of-all-examples). The rules they follow:

- **Servos, relay modules, buttons, sensors, joysticks and ladders** go on the **pin header**: TTL (signal), 5V
  and GND. Both boards.
- **Coils, lamps, signals and LED strips** go on the **amplified outputs** of IO-Core-Power: the part's **+** on
  **VCC (+)**, its **−** on **OUT**. OUT switches to GND.
- **On IO-Core-Basic** LEDs go straight from a TTL pin to GND (a 220 Ω resistor is on the board), a few at a
  time. Coils, lamps and strips need IO-Core-Power.
- **Relays for turnouts** sit on the pins right after the turnouts, so one relay module takes one row of the pin
  header (P1–P8 servos, P9–P16 relays). The common blue relay modules switch on LOW: these examples have
  **Relays switch on LOW** ticked.
- **A plain relay decoder** (`relay-decoder-16`) has the relay inputs on the OUT terminals of IO-Core-Power. On
  IO-Core-Basic: on the TTL pins, with modules that switch on HIGH.

**Level crossings:** one DCC address: *straight* closes the crossing, *curved* opens it. The bell is track 1 on
the DFPlayer. The timings of the German and Belgian crossings look right, but are not taken from a rulebook.

**Signals:** lamps A green, B yellow, C white, **D red**. Red (stop) is always on D, also on a 2- or 3-lamp signal
(A + D, or A + B + D). A normal turnout command shows red (curved) or green (straight). Any other aspect with DCC
extended: lamp A = 1, B = 2, C = 4, D = 8, added up (flashing: 16, 32, 64, 128). Yellow on a 3-lamp signal = 2.
The **Aspect numbers** button of the signal works it out for you.

**Resistor ladders:** button *k* connects the pin through *k* × 1 kΩ to GND. The values in the example files
are a starting point. Resistors and the pull-up on the board make every ladder a little different, so set each
button with **Live reading → Use this value**.

**Day and night:** the RGBW values follow the colour of daylight: dawn pink-red, morning warm gold (about 3000 K),
day white with the W channel, sunset orange-red, night a dim moonlight blue. Every colour change fades in 30 s.
Board setting *interlocking on*: while one part of the day is still fading, a new one is ignored.

---

## 1. Servo decoder

**What it does:** up to 16 servo turnouts, each on its own DCC address and/or push button.

**You need:** servos (SG90 or MG90) and a 12–18 V DC power supply for the board.

**Wiring:** plug each servo straight onto a column of the pin header: **orange = TTL, red = 5V, brown = GND**.
Check the colours of your servo cable before you plug it in.

**In the program:**

1. *File → New board*, choose the preset **"16 servos"**.
2. Click an output, set **Position 0 (curved)** and **Position 1 (straight)**. Tick **Live** to see the servo
   move while you slide.
3. Set the **Speed** (higher = slower and smoother).
4. Each input is already linked to the output with the same number, on DCC address 1, 2, 3 …, as
   **Absolute**: "straight" on your throttle sets the turnout straight, "curved" sets it curved. Change the
   addresses if you like. A push button on the input's pin with behaviour **Toggle** throws the turnout over at
   every press.

> Tip: set the end positions at the layout with your phone (*Board → Phone remote…*) or with the CONFIG
> button and your throttle. See the [manual](Manual.md#setting-servos-at-the-layout).

---

## 2. Servos with frog relays

**What it does:** like example 1, but the board also switches the power on the frog of the turnout, so locos
don't stall on it.

**You need:** one relay channel per turnout (unifrog) or two (electrofrog). The common blue 5 V relay modules
with 1, 2, 4 or 8 relays work fine.

**Wiring:** the relay module on the pin header: IN1, IN2, … on the TTL pins, VCC on 5V, GND on GND. Put the
relays on the pins right after the servos, so one module takes one row (8 servos on P1–P8, 8 relays on P9–P16).

- **Unifrog (one relay):** the frog on COM, the two stock rails on NO and NC. The relay switches the frog between
  the two rails.
- **Electrofrog (two relays):** the frog on both COMs, one stock rail on NO of relay A, the other on NO of relay
  B. The board first switches both relays off, moves the servo, and then switches on the right one. No short
  circuit while the points move.

**In the program:** preset **"8 servos + unifrog relay"** or **"5 servos + electrofrog relays"**, or the example
files. Per servo output: the **Frog** type and the relay pins. Tick **Relays switch on LOW** for the blue modules.

---

## 3. Coil decoder

**What it does:** drives turnouts with two coils (Peco, Roco, Fleischmann, …): a short pulse on one coil throws
the turnout, a pulse on the other throws it back.

**You need:** IO-Core-Power, coil turnouts and a power supply that suits the coils, mostly 16–18 V DC.

**Wiring:** the common wire of the turnout motor on **VCC (+)**, each coil wire on its own **OUT** terminal.

**In the program:** preset **"8 double pulse"**. Per output: type **Double pulse**, two pins (one per coil) and
the **pulse length**. Start with 200 ms: too short and the turnout doesn't throw, too long and the coils get hot.

---

## 4. Coils with frog relays

As example 3, plus relays for the frog, wired as in example 2. Presets **"5 double pulse + unifrog relay"** or
**"4 double pulse + electrofrog relays"**.

---

## 5. Stall motors (MTB MP1 and similar)

**What it does:** stall motors (MTB MP1, Tortoise, Cobalt) don't want a pulse but a **constant voltage**. Its
polarity decides the direction.

**You need:** a 12 V DC power supply for the board and two relay channels per motor (8 motors = two 8-channel
relay modules).

**Wiring:** a stall motor needs both polarities, and an OUT terminal only switches to GND. So each motor gets two
relays as a reversing switch, on the pin header: relay A on pin A, relay B on pin B. NO of both relays to
**VCC (+)**, NC of both to **GND**, the motor between the two COM contacts. Half of the relays are always on
(about 70 mA each): with many motors, feed the relay coils from their own 5 V on JD-VCC.

**In the program:** output type **Double steady**: pin A follows the state, pin B is always the opposite. One
relay is on, the other off, so the motor always gets "left" or "right" and keeps pushing gently against its end
stop. That is how a stall motor is meant to work.

---

## 6. Set a whole route of turnouts with one button

**What it does:** you press one button on your control panel (or send one DCC address) and the board throws
several turnouts one after another, for example "track 3 into the station".

**In the program:**

1. Click an input, set **Function** to **Route**.
2. Add steps: *Out 1 straight*, *Out 2 curved*, *Out 5 curved* …
3. Set the wait time after each step (0.3 s is fine for servos and keeps the power supply calm).

> Several routes may share turnouts. Under *Board settings* you can choose that only one route at a time may run
> (**interlocking**), so two routes don't fight over the same turnout.

---

## 7. Many buttons on one pin (resistor ladder)

**What it does:** saves pins. Up to eight push buttons share **one analog pin**. Each button gives a different
voltage, and the board recognises which button was pressed. On the IOcore board use **P17** or **P18**.

**You need:** push buttons and 1 kΩ resistors (1 %), or the button ladder PCB.

**Wiring:** a chain of 1 kΩ resistors from the TTL pin; each button connects a point of the chain to GND.

```text
P17 (TTL) ──[1 kΩ]──┬──[1 kΩ]──┬──[1 kΩ]──┬── … up to 8 buttons
                    │          │          │
                button 1   button 2   button 3
                    │          │          │
GND ────────────────┴──────────┴──────────┴── …
```

No button pressed: the pin reads about 1023. Each button pulls it down to its own value.

**In the program**, one input for each button:

1. **Read as:** *Analog – at a value (resistor ladder)*, **Analog pin:** P17 (all buttons of this ladder).
2. Press the real button and look at **Live reading**, for example "Now: 93". Click **Use this value**.
3. Choose what the button does: **Direct control** (Toggle or Absolute) of an output, or a **Route**.

The board accepts the value ±10, so the values of two buttons must be at least about 40 apart. Resistors and
wires make every ladder a little different: **always use the live reading**, not a calculator.

> Only one button at a time: two buttons together give a value that matches none of them (or the wrong one).

---

## 8. Water crane: a train arrives, the crane swings out and back

**What it does:** a loco stops at the water crane. After 5 seconds the crane arm swings over the tender, "fills
up" for 30 seconds and swings back.

**You need:** one servo for the arm and a sensor in the track (a reed switch, an IR sensor or an occupancy
detector).

**In the program:**

1. *Board settings…* → tick **Own wait time per route step** (otherwise every step waits the same time).
2. Output: **Servo** for the crane arm. Straight = parked, curved = over the tender.
3. An input on the sensor's pin, **Function: Route**, with these steps:

| Step | Output | Value | Wait after |
|---|---|---|---|
| 1 | Crane servo | straight (it is already there) | 5 s |
| 2 | Crane servo | curved (swing out) | 30 s |
| 3 | Crane servo | straight (swing back) | 0 s |

Step 1 changes nothing: it is only there to wait 5 s before the crane moves. Add a sound step (example 13) for the
water noise.

---

## 9. Engine shed doors that open and close by themselves

**What it does:** a loco drives up to the shed and both doors open; when the sensor is free again, the doors
close.

**You need:** two servos (one per door) and one sensor in front of the doors (a light sensor or an IR sensor).

**In the program:** one sensor, two inputs that **share the same analog pin** (P11–P14 or P17–P18):

1. Input 1: **Read as** *Analog – below a value* on P13, **Direct control – Absolute**, output = left door servo.
2. Input 2: exactly the same, output = right door servo.
3. Use **Custom values** to set the exact door angles for "open" and "closed".

Absolute means: the door follows the sensor. Sensor covered → door opens, sensor free → door closes. Give the
right door a slightly different threshold if you want the doors to move one after the other.

> With DCC instead of a sensor: two route inputs on the same DCC address. One with **Route starts on: straight
> only** (close both doors), one with **curved only** (open both doors).

---

## 10. A crane with several servos

**What it does:** a loading crane turns, lowers its hook, lifts, turns back: a little show.

**You need:** two or three servos (turn, boom up/down, hook).

**In the program:** one **Route** (from a button or a DCC address) with steps that set **angles** directly (the
value of a step can be an angle instead of straight / curved):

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

**What it does:** when you dim the room light, the houses light up **one by one**; when it gets light, they go
off again one by one.

**You need:** one light sensor (LDR), and LEDs (IO-Core-Basic: straight on TTL) or lamps for 12 V (IO-Core-Power).

**Wiring:** the LDR between the **TTL** and the **GND** pin of P11 (A0). The pull-up on the board does the rest:
light = a low value, dark = a high value. Use the OUT terminals of other ports for the lamps, not of P11 itself.

**In the program:** one input per house, all on **P11**:

| Input | Read as | Threshold | Function (Direct control) | Output |
|---|---|---|---|---|
| House 1 | Analog – below a value | 300 | Absolute | house 1 lights |
| House 2 | Analog – below a value | 380 | Absolute | house 2 lights |
| House 3 | Analog – below a value | 460 | Absolute | street lights |

While the room is light (below the threshold) the lights are off; when it gets darker than the threshold they
come on. Because the thresholds differ, the houses switch one after another. The board waits 20 points before it
switches back, so a light never flickers on the edge.

The thresholds above are only a start. Check the real values with **Live reading** in your room, by day and in
the evening.

---

## 12. Level crossing started by track sensors

**What it does:** a train approaches: the red lights start flashing, the bell rings, a few seconds later the
barriers come down. After the train has passed, the barriers go up and the lights stop.

**You need:** two red LEDs (or the crossing's lamps), two servos for the barriers, a speaker for the bell (see
example 13), and two track sensors: one before and one after the crossing.

> This simple version works for trains that run in **one direction**. For DCC control, start from the example
> files `level-crossing-…`.

**Outputs:**

- **Light effect** *swing light* for the two red lamps (they flash in turn).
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

**What it does:** plays MP3 files: a bell, a station announcement, a steam whistle, rain, birds.

**You need:** a micro SD card and a small speaker (4–8 Ω). The IOcore board has the MP3 player (DFPlayer Mini)
on board; on a bare Nano you add a DFPlayer Mini module yourself.

**Wiring:** the speaker on the **SPK** terminal of the board.

**SD card:** put the files in a folder `MP3` and name them `0001.mp3`, `0002.mp3`, `0003.mp3` … The number is
the track; the order in which you copy them does not matter. MP3 only. IOcore comes with 15 free sounds: see the
[manual](Manual.md#sound-effect).

**In the program:** one output of type **Sound effect**. Then choose the track where you start it:

- a **route step** with the track number (0 = stop);
- a **Direct control** input (Toggle or Absolute) with **Custom values**, for example *off = stop*, *on = track
  3* (ticked by themselves when the input is linked to a sound output);
- a **DCC extended** command with the track number.

> The MP3 player shares its line with the USB connection. **Sound only plays when no PC is connected.** With the
> program connected, the output shows "♪ 3" instead.

---

## 14. Light effects

Every output can be a little light show, controlled like any other output (button, DCC or route):

| Type | Looks like | Pins |
|---|---|---|
| **Single flashing** | a blinking warning light | 1 |
| **Double flashing** | two lamps blinking in turn | 2 |
| **Light effect** → *swing light* | level crossing lights | 2 |
| **Light effect** → *fireplace* | a flickering fire or a campfire | 2, PWM |
| **Light effect** → *TL tube* | a fluorescent tube that flickers a few times before it stays on | 1, PWM |
| **Light effect** → *welder* | random blue welding flashes in a workshop | 1 |
| **Light effect** → *photographer* | a camera flash now and then, sometimes with a pre-flash | 1 |
| **Light effect** → *rotating beacon* | an orange beacon on a truck, a crane or a barrier | 1, PWM |
| **Light effect** → *double flash* | a modern flashing beacon | 1 |
| **Light effect** → *police / ambulance* | blue lights flashing in turn | 2 |
| **PWM** | a lamp at a set brightness, which can **fade** slowly to a new brightness | 1, PWM |

PWM pins on the IOcore board: **P1, P3, P4, P7, P8, P9**.

---

## 15. A signal

**What it does:** a light signal with up to four lamps (for example red, green, yellow, white).

**Wiring:** on IO-Core-Power a signal with a **common +**: the common wire on **VCC (+)**, each lamp on its own
**OUT**. On IO-Core-Basic a signal with LEDs and a **common −**: the common wire on GND, each lamp on its own TTL
pin.

**In the program:** output type **4-aspect signal**, lamps on pins A–D. The command station sends the aspect with
**DCC extended**, or a route step sets it (click the aspect picker next to the value and tick the lamps). Lamps
can also flash; set the blink rate once per signal.

---

## 16. Day and night: lights that fade slowly

**What it does:** the layout lighting slowly goes from day to night and back, like a sunset, for example in one
minute.

**You need:** IO-Core-Power and LED strips or lamps for 12 V. One output per group: daylight, evening light,
street lights. (On IO-Core-Basic single LEDs can fade too, straight on a TTL pin.)

**Wiring:** the **+** of the strip on **VCC (+)**, the **−** on the **OUT** of a PWM port: P1, P3, P4, P7, P8 or
P9. On a bare Nano you need a MOSFET module per strip.

**In the program:**

1. Output type **PWM**, set the **Fade time**: the time a full change from off to fully on takes, for example
   60 s. A half change takes half that time.
2. An input (a switch, a button or a DCC address) with **Direct control** and **Custom values**: *Off / curved* =
   0, *On / straight* = 255. Every change now fades instead of jumping.
3. For a real evening, use a **route** that sets several outputs to different brightnesses with wait times in
   between:

| Step | Output | Value | Wait after |
|---|---|---|---|
| 1 | Daylight | PWM 80 (dusk) | 30 s |
| 2 | Street lights | PWM 255 | 20 s |
| 3 | Daylight | PWM 0 (night) | 0 s |

A second route does the morning the other way round. With a light sensor (example 11) the room light can even
start the evening by itself. The example file `day-night-rgbw-sound` does all this with an RGBW strip and sound.

---

## 17. Automatic block signals

**What it does:** a line divided into blocks, each with a light signal. A train sets the signal behind it to
red, the one before that to yellow, the rest stays green, like the Dutch 3-aspect system. No DCC needed.

**You need:** one occupancy detector per block (a current detector with an optocoupler output, or an IR / reed
sensor) and three-lamp signals with a common +.

**Wiring:** through the block PCB. Its wiring diagram follows when that board is ready.

**In the program**, for 4 blocks (or open the example `block-signals-3-colour`):

1. Inputs 1–4: **Function: Sensor (occupancy)**, one per detector.
2. Outputs 1–4: type **Block signal**, lamps on pins A (green), B (yellow) and D (red).
3. Signal *n*: **Own block** = sensor *n*, **Next block** = sensor *n + 1*, aspects *own occupied* = red, *next
   occupied* = yellow, *both free* = green.
4. The last signal: **Next block** = the first block of the next board, or *none*. See *Block signals* in the
   [manual](Manual.md#block-signals).

Test it in **Simulate**: click a sensor to make its block occupied. A long train in two blocks gives red, red,
yellow, green.

**Unlinked blocks with distant signals:** a main signal with *Next block: none* shows red / green. Its distant
signal is a second block signal output with the **same detector** as own block and aspects yellow / green.

---

## 18. Semaphore signals that follow the track

**What it does:** a semaphore arm (servo) goes to *stop* when its block is occupied and back to *clear* when it is
free. A combined post with a main arm and a distant arm uses two servos.

**In the program:** output type **Servo**, set the stop and clear positions as *curved* and *straight*, then tick
**Follows a detector** and choose the Sensor input. Use **Swap** if your arm works the other way round. The arm
moves at the servo's own speed. **Bounce** (Expert level): tick *Bounces at position 0* and the arm bounces on its
stop like a real one.

---

## 19. A joystick drives a motor and a crane

**What it does:** a joystick moves a crane: one axis turns its motor forwards and backwards, the other axis lifts
the arm (a servo). In the middle the motor stops.

**You need:** a joystick module (two potentiometers), a small motor driver with two inputs (for example a
DRV8874 or DRV8871 module) and a servo.

**Wiring:** joystick X on the TTL pin of **P17**, Y on **P18**, its + and − on 5V and GND. Motor driver IN1 on
the TTL pin of **P1**, IN2 on **P9**, its motor supply from VCC (+), GND to GND. The servo on **P7**.

**In the program:** open the example `joystick-motor-servo`, or:

1. Two **PWM** outputs on P1 and P9, fade time 1 s, **H-bridge pair** with each other; one **Servo** output on
   P7.
2. Three inputs, **Read as → Analog — follow**:
   - P17, *Upper half*, dead zone 40 → the output on P1;
   - P17, *Lower half*, dead zone 40 → the output on P9;
   - P18, *Whole range* → the servo.
3. Try it in **Simulate**: click the input and move the slider.

**Tip:** P1 and P9 run at 122 Hz, which gives a small motor more pull at low speed. Does the motor creep with the
joystick in the middle? Make the dead zone larger.

---

## 20. A day that runs by itself

**What it does:** morning, day, evening and night follow each other, over and over, without a PC or a command
station. Birds sing in the morning, crickets chirp at night.

**You need:** an LED strip for daylight on a PWM port, a speaker and the free sounds (track 7 birds, track 8
crickets), and a button.

**In the program:**

1. **Board settings:** switch on *Own wait time per route step*.
2. A **PWM** output for the strip, fade time 60 s; a **Sound effect** output.
3. An input with function **Route**, started by the button, with the steps:
   - strip → 120 (dawn), sound → track 7, wait 2 min;
   - strip → 255 (day), wait 10 min;
   - strip → 80 (evening), wait 2 min;
   - strip → 10 (night), sound → track 8, wait 5 min.
4. Tick **Repeat: start again after the last step**.

Press the button and the day begins. Press it again and the current day finishes; the layout stays at night.

---

## 21. An analog shuttle train

**What it does:** a train on an analog (DC) track drives to the end, brakes, waits and drives back. No DCC
needed.

**You need:** a motor driver with two inputs (for example a Pololu DRV8874 carrier), two occupancy detectors or
reed switches near the ends, and a 12 V DC power supply.

**Wiring:** driver IN1 on the TTL pin of **P1**, IN2 on **P9**, OUT1 / OUT2 to the two rails, the motor supply of
the driver from VCC (+), GND of the driver to GND. The detectors on two other TTL pins.

**In the program:**

1. Two **PWM** outputs on P1 and P9, fade time 3 s (that is the braking and speeding up), **H-bridge pair** with
   each other.
2. Detector at end A, function **Route**: forward → 0 (the train brakes), wait 20 s, reverse → 150.
3. Detector at end B, function **Route**: reverse → 0, wait 20 s, forward → 150.
4. To start: a button with a route forward → 150.

The H-bridge pair makes sure the train always stops before it changes direction.

---

## Wiring diagrams of all examples

Every diagram is drawn from the example file itself. **Click a diagram to open it full size**, then click again
to zoom in. Below each picture is the editable version (`.drawio.svg`): open it in [draw.io](https://app.diagrams.net)
or in VS Code with the Draw.io Integration extension. More about the diagrams: [wiring README](wiring/README.md).

The block signal examples are wired through the block PCB; their diagrams follow when that board is ready.

### relay-decoder-16

[![Wiring of relay-decoder-16](wiring/examples/relay-decoder-16.png)](wiring/examples/relay-decoder-16.png)

Editable diagram: [relay-decoder-16.drawio.svg](wiring/examples/relay-decoder-16.drawio.svg)

### servo-decoder-16

[![Wiring of servo-decoder-16](wiring/examples/servo-decoder-16.png)](wiring/examples/servo-decoder-16.png)

Editable diagram: [servo-decoder-16.drawio.svg](wiring/examples/servo-decoder-16.drawio.svg)

### servo-decoder-8-unifrog

[![Wiring of servo-decoder-8-unifrog](wiring/examples/servo-decoder-8-unifrog.png)](wiring/examples/servo-decoder-8-unifrog.png)

Editable diagram: [servo-decoder-8-unifrog.drawio.svg](wiring/examples/servo-decoder-8-unifrog.drawio.svg)

### servo-decoder-5-electrofrog

[![Wiring of servo-decoder-5-electrofrog](wiring/examples/servo-decoder-5-electrofrog.png)](wiring/examples/servo-decoder-5-electrofrog.png)

Editable diagram: [servo-decoder-5-electrofrog.drawio.svg](wiring/examples/servo-decoder-5-electrofrog.drawio.svg)

### coil-decoder-8

[![Wiring of coil-decoder-8](wiring/examples/coil-decoder-8.png)](wiring/examples/coil-decoder-8.png)

Editable diagram: [coil-decoder-8.drawio.svg](wiring/examples/coil-decoder-8.drawio.svg)

### coil-decoder-4-electrofrog

[![Wiring of coil-decoder-4-electrofrog](wiring/examples/coil-decoder-4-electrofrog.png)](wiring/examples/coil-decoder-4-electrofrog.png)

Editable diagram: [coil-decoder-4-electrofrog.drawio.svg](wiring/examples/coil-decoder-4-electrofrog.drawio.svg)

### coil-decoder-5-unifrog

[![Wiring of coil-decoder-5-unifrog](wiring/examples/coil-decoder-5-unifrog.png)](wiring/examples/coil-decoder-5-unifrog.png)

Editable diagram: [coil-decoder-5-unifrog.drawio.svg](wiring/examples/coil-decoder-5-unifrog.drawio.svg)

### mp1-decoder-8

[![Wiring of mp1-decoder-8](wiring/examples/mp1-decoder-8.png)](wiring/examples/mp1-decoder-8.png)

Editable diagram: [mp1-decoder-8.drawio.svg](wiring/examples/mp1-decoder-8.drawio.svg)

### signals-8x2-lamps

[![Wiring of signals-8x2-lamps](wiring/examples/signals-8x2-lamps.png)](wiring/examples/signals-8x2-lamps.png)

Editable diagram: [signals-8x2-lamps.drawio.svg](wiring/examples/signals-8x2-lamps.drawio.svg)

### signals-5x3-lamps

[![Wiring of signals-5x3-lamps](wiring/examples/signals-5x3-lamps.png)](wiring/examples/signals-5x3-lamps.png)

Editable diagram: [signals-5x3-lamps.drawio.svg](wiring/examples/signals-5x3-lamps.drawio.svg)

### signals-4x4-lamps

[![Wiring of signals-4x4-lamps](wiring/examples/signals-4x4-lamps.png)](wiring/examples/signals-4x4-lamps.png)

Editable diagram: [signals-4x4-lamps.drawio.svg](wiring/examples/signals-4x4-lamps.drawio.svg)

### level-crossing-nl-ahob

[![Wiring of level-crossing-nl-ahob](wiring/examples/level-crossing-nl-ahob.png)](wiring/examples/level-crossing-nl-ahob.png)

Editable diagram: [level-crossing-nl-ahob.drawio.svg](wiring/examples/level-crossing-nl-ahob.drawio.svg)

### level-crossing-nl-aki

[![Wiring of level-crossing-nl-aki](wiring/examples/level-crossing-nl-aki.png)](wiring/examples/level-crossing-nl-aki.png)

Editable diagram: [level-crossing-nl-aki.drawio.svg](wiring/examples/level-crossing-nl-aki.drawio.svg)

### level-crossing-de

[![Wiring of level-crossing-de](wiring/examples/level-crossing-de.png)](wiring/examples/level-crossing-de.png)

Editable diagram: [level-crossing-de.drawio.svg](wiring/examples/level-crossing-de.drawio.svg)

### level-crossing-be

[![Wiring of level-crossing-be](wiring/examples/level-crossing-be.png)](wiring/examples/level-crossing-be.png)

Editable diagram: [level-crossing-be.drawio.svg](wiring/examples/level-crossing-be.drawio.svg)

### day-night-rgbw-sound

[![Wiring of day-night-rgbw-sound](wiring/examples/day-night-rgbw-sound.png)](wiring/examples/day-night-rgbw-sound.png)

Editable diagram: [day-night-rgbw-sound.drawio.svg](wiring/examples/day-night-rgbw-sound.drawio.svg)

### joystick-motor-servo

[![Wiring of joystick-motor-servo](wiring/examples/joystick-motor-servo.png)](wiring/examples/joystick-motor-servo.png)

Editable diagram: [joystick-motor-servo.drawio.svg](wiring/examples/joystick-motor-servo.drawio.svg)

### ladder-16-routes-a6-a7

[![Wiring of ladder-16-routes-a6-a7](wiring/examples/ladder-16-routes-a6-a7.png)](wiring/examples/ladder-16-routes-a6-a7.png)

Editable diagram: [ladder-16-routes-a6-a7.drawio.svg](wiring/examples/ladder-16-routes-a6-a7.drawio.svg)

### controller-board-link

[![Wiring of controller-board-link](wiring/examples/controller-board-link.png)](wiring/examples/controller-board-link.png)

Editable diagram: [controller-board-link.drawio.svg](wiring/examples/controller-board-link.drawio.svg)

### routes-demo

[![Wiring of routes-demo](wiring/examples/routes-demo.png)](wiring/examples/routes-demo.png)

Editable diagram: [routes-demo.drawio.svg](wiring/examples/routes-demo.drawio.svg)
