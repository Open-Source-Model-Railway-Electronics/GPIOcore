# IOcore examples: what you can build with it

Ready-made ideas, from simple to clever. Each example says **what you need**, **how to wire it** and
**what to set in the IOcore program**. Words like *input*, *output* and *action* are explained in the
[manual](Manual.md); where the wires go on the board is in the [board guide](Board.md).

**New here?** Follow the [tutorial](Tutorial.md): ten lessons from a single coil turnout to signals and joysticks.
All possibilities on one page: [Features](Features.md).

Quick reminder:

- An **output** is something the board switches: a servo, a lamp, a turnout coil, a sound.
- An **input** is something that tells the board to act: a push button, a switch, a sensor, or a DCC
  address from your command station.
- An **action** is a list of steps the board does one after another, with a wait time after each step.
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
  [6. Several turnouts with one button](#6-throw-several-turnouts-with-one-button) ·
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
  [21. Analog shuttle train](#21-an-analog-shuttle-train) ·
  [22. Two servos on a joystick](#22-two-servos-on-a-joystick-pan-and-tilt) ·
  [23. Servo turnouts and a joystick on one board](#23-servo-turnouts-and-a-joystick-on-one-board) ·
  [24. A Dutch signal with a turnout](#24-a-dutch-signal-with-a-turnout) ·
  [25. An Austrian main signal](#25-an-austrian-main-signal-two-outputs-for-one-aspect)
- [Wiring diagrams](#wiring-diagrams)

---

## Ready-made example files

Open them with **File → Open example…**, change what you like and save under your own name. All of them run in
**Simulate**, so you can try them without a board. Each file is made for one of the two IOcore boards (see the
[board guide](Board.md#which-board-do-i-need)); the program warns when a file asks for something the board cannot
do. Pins are called P1–P18, like on the board.

| File | What it is | DCC | Board | Wiring |
|---|---|---|---|---|
| `relay-decoder-16` | 16 relays (single steady) on two 8-channel relay modules that switch on HIGH | 1–16 | IO-Core Basic | [relays][B-rel] |
| `servo-decoder-16` | 16 servos | 1–16 | IO-Core Basic | [servos][B-srv] |
| `servo-decoder-8-unifrog` | 8 servos on P1–P8, their unifrog relays on P9–P16 (one 8-channel relay module) | 1–8 | IO-Core Basic | [servos][B-srv], [relays][B-rel] |
| `servo-decoder-5-electrofrog` | 5 servos on P1–P5, 2 electrofrog relays each on P6–P15; P16 free | 1–5 | IO-Core Basic | [servos][B-srv], [relays][B-rel] |
| `mp1-decoder-8` | 8 stall motors, MTB MP1 and the like (double steady), each on two relay channels | 1–8 | IO-Core Basic | [recipe 5](#5-stall-motors-mtb-mp1-and-similar) |
| `coil-decoder-8` | 8 coil turnouts (double pulse, 200 ms); also 8 bistable relays, for example for stall motors | 1–8 | Power-Core | [coils][P-coil], [bistable relays][P-rel], [stall motors][P-mp1] |
| `coil-decoder-4-electrofrog` | 4 coil turnouts on P1–P8, 2 electrofrog relays (12 V) each on P9–P16 | 1–4 | Power-Core | [coils][P-coil], [recipe 4](#4-coils-with-frog-relays) |
| `coil-decoder-5-unifrog` | 5 coil turnouts on P1–P10, a unifrog relay (12 V) each on P11–P15; P16 free | 1–5 | Power-Core | [coils][P-coil], [recipe 4](#4-coils-with-frog-relays) |
| `signals-8x2-lamps` | 8 signals red / green, common + | 1–8 | Power-Core | [recipe 15](#15-a-signal) |
| `signals-5x3-lamps` | 5 signals red / yellow / green; P16 free | 1–5 | Power-Core | [recipe 15](#15-a-signal) |
| `signals-4x4-lamps` | 4 signals red / yellow / green / white | 1–4 | Power-Core | [recipe 15](#15-a-signal) |
| `day-night-rgbw` | An RGBW strip on P1 / P3 / P4 / P7: morning, day, evening, night with slow fades | 101–104 | Power-Core | [LED strips][P-led] |
| `level-crossing-nl-ahob` | Dutch AHOB: red lights in turn, bell, half barriers with a steady barrier light; the bell stops when the barriers are down | 50 | IO-Core Basic | [servos][B-srv], [LEDs][B-led] |
| `level-crossing-nl-aki` | Dutch AKI: red lights in turn and the bell, no barriers | 51 | IO-Core Basic | [LEDs][B-led] |
| `level-crossing-de` | Germany: yellow for 3 s, then steady red, then the half barriers; no bell | 52 | IO-Core Basic | [servos][B-srv], [LEDs][B-led] |
| `level-crossing-be` | Belgium: a white light flashes while open; closing: red lights in turn, bell, barriers | 53 | IO-Core Basic | [servos][B-srv], [LEDs][B-led] |
| `joystick-motor-servo` | A joystick: P17 drives a motor through a motor driver (forward on P1, reverse on P9), P18 a crane servo | – | IO-Core Basic | [recipe 19](#19-a-joystick-drives-a-motor-and-a-crane) |
| `ladder-16-routes-a6-a7` | 16 actions from two Button Addons (8 buttons on P17, 8 on P18), one step each to fill in. Import the **inputs** into your own board | – | IO-Core Basic | [Button Addons][B-btn] |
| `controller-board-link` | A controller for linked boards: the same 16 ladder actions, also on DCC 201–216, each sending one command over the board link | 201–216 | IO-Core Basic | [Button Addons][B-btn] |
| `block-signals-3-colour` | 4 block signals red / yellow / green on linked blocks; block 5 is the first block of the next board, on P17 | – | IO-Core Basic | with the Block Addon, coming |
| `block-signals-main-distant` | 3 main signals (red / green) with their distant signals (yellow / green); blocks not linked | – | IO-Core Basic | with the Block Addon, coming |
| `block-signals-semaphore` | 4 main and 4 distant semaphore arms on servos, 90° = stop, 135° = clear | – | IO-Core Basic | [servos][B-srv] |
| `tutorial-1-coils-dcc` | Tutorial lesson 1: 4 coil turnouts on DCC 1–4 | 1–4 | Power-Core | [coils][P-coil], [lesson 1](Tutorial.md#lesson-1-four-coil-turnouts-on-dcc-addresses) |
| `tutorial-2-coils-ladder` | Lesson 2: the same, each also with a button of a ladder on P18 | 1–4 | Power-Core | [Button Addon][P-btn], [lesson 2](Tutorial.md#lesson-2-add-push-buttons-on-one-pin) |
| `tutorial-3-servo-turnouts` | Lessons 3–6: servo turnouts with a unifrog and an electrofrog relay, a bouncing semaphore arm, a crane with DCC extended angle and two actions | 1–5, 10–11 | IO-Core Basic | [servos][B-srv], [relays][B-rel], [lesson 3](Tutorial.md#lesson-3-servo-turnouts) |
| `tutorial-4-signal-nl` | Lesson 7: a Dutch 3-aspect signal and a coil turnout; two actions set them in the right order | 1, 2, 10 | Power-Core | [recipe 24](#24-a-dutch-signal-with-a-turnout) |
| `tutorial-5-signal-austria` | Lesson 8: an Austrian main signal on two outputs and a distant signal; **lamp assignment is an assumption** | 20–23, 30 | Power-Core | [recipe 25](#25-an-austrian-main-signal-two-outputs-for-one-aspect) |
| `joystick-2-servos-pan-tilt` | A joystick drives two servos: pan on P17, tilt on P18 | – | IO-Core Basic | [recipe 22](#22-two-servos-on-a-joystick-pan-and-tilt) |
| `servos-2-turnouts-joystick` | Two servo turnouts (DCC 1–2), a joystick that drives a motor (P17) and a crane (P18) | 1–2 | IO-Core Basic | [recipe 23](#23-servo-turnouts-and-a-joystick-on-one-board) |
| `routes-demo` | A bit of everything: servo turnouts with frog relays, a signal, a lamp and a crane, with two actions | 1–3, 10–11 | IO-Core Basic | [servos][B-srv], [relays][B-rel], [LEDs][B-led] |

[B-srv]: wiring/io-core-basic/servos-16.png
[B-rel]: wiring/io-core-basic/relays-16.png
[B-led]: wiring/io-core-basic/leds-8.png
[B-btn]: wiring/io-core-basic/button-addons.png
[P-coil]: wiring/power-core/coil-turnouts-8.png
[P-rel]: wiring/power-core/bistable-relays-8.png
[P-mp1]: wiring/power-core/stall-motors-4.png
[P-led]: wiring/power-core/led-strips.png
[P-btn]: wiring/power-core/button-addon.png

The *Wiring* links show how each kind of part goes on the board (all [wiring diagrams](wiring/README.md)). Want
sound with the day and night, or servos next to coils? Use an IO-Core Basic and a Power-Core and link them with
two wires: see [board link](Manual.md#board-link-let-boards-work-together).

## Wiring rules

- **Servos, relay modules, buttons, sensors, joysticks and ladders** go on the **pin header** of the **IO-Core
  Basic**: TTL (signal), 5V and GND.
- **LEDs** go straight from a TTL pin to GND on the IO-Core Basic (a 330 Ω resistor is on the board), about 8 at
  a time.
- **Coils, bistable relays, lamps, signals with a common + and LED strips** go on the **amplified outputs** of the
  **Power-Core**: the part's **+** on **VCC (+)**, its **−** on **OUT**. OUT switches to GND.
- **Relays for turnouts** sit on the pins right after the turnouts, so one relay module takes one row of the pin
  header (P1–P8 servos, P9–P16 relays). The common blue relay modules switch on LOW: the servo examples have
  **Relays switch on LOW** ticked. On the Power-Core, frog relays are 12 V relays on the outputs (coil on
  VCC (+) and OUT): they switch on when the output is on, so that box is not ticked.
- **A plain relay decoder** (`relay-decoder-16`) uses modules that switch on HIGH (jumper H / L on **H**).
- **Buttons on the Power-Core** only through a Button Addon on its P18 header: P1–P16 are outputs, P17 measures
  the current.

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

**You need:** a Power-Core, coil turnouts and a power supply that suits the coils, mostly 12–18 V DC.

**Wiring:** the common wire of the turnout motor on **VCC (+)**, each coil wire on its own **OUT** terminal.

**In the program:** preset **"8 double pulse"**. Per output: type **Double pulse**, two pins (one per coil) and
the **pulse length**. Start with 200 ms: too short and the turnout doesn't throw, too long and the coils get hot.

---

## 4. Coils with frog relays

As example 3, plus relays for the frog. On the Power-Core the frog relays are 12 V relays on outputs of their
own: relay coil on **VCC (+)** and **OUT**, the contacts switch the frog like in example 2 (COM = frog, NO / NC = the
stock rails). These relays switch on when the output is on: leave **Relays switch on LOW** off. Presets
**"5 double pulse + unifrog relay"** or **"4 double pulse + electrofrog relays"**, or the example files.

---

## 5. Stall motors (MTB MP1 and similar)

**What it does:** stall motors (MTB MP1, Tortoise, Cobalt) don't want a pulse but a **constant voltage**. Its
polarity decides the direction.

**You need:** an IO-Core Basic, two relay channels per motor (8 motors = two 8-channel relay modules) and a
12 V DC supply for the motors. Or a Power-Core with a bistable relay per motor (below).

**Wiring on the IO-Core Basic:** a stall motor needs both polarities. So each motor gets two relays as a reversing
switch, on the pin header: relay A on pin A, relay B on pin B. NO of both relays to the **+** of the motor
supply, NC of both to its **−**, the motor between the two COM contacts. Half of the relays are always on
(about 70 mA each): with many motors, feed the relay coils from their own 5 V on JD-VCC.

**In the program:** output type **Double steady**: pin A follows the state, pin B is always the opposite. One
relay is on, the other off, so the motor always gets "left" or "right" and keeps pushing gently against its end
stop. That is how a stall motor is meant to work.

**On the Power-Core:** a bistable relay with two coils and two change-over contacts per motor (half a Viessmann
5552, for example): coil COM on **VCC (+)**, coil A and coil B on the two OUTs of a terminal, output type **Double
pulse** (the `coil-decoder-8` example). The contacts reverse the polarity of a separate 12 V supply for the motor:
see the [stall motor diagram](wiring/power-core/stall-motors-4.png). The relay holds its position without power,
so the motor keeps its direction.

---

## 6. Throw several turnouts with one button

**What it does:** you press one button on your control panel (or send one DCC address) and the board throws
several turnouts one after another, for example "track 3 into the station".

**In the program:**

1. Click an input, set **Function** to **Action**.
2. Add steps: *Out 1 straight*, *Out 2 curved*, *Out 5 curved* …
3. Set the wait time after each step (0.3 s is fine for servos and keeps the power supply calm).

> Several actions may share turnouts. Under *Board settings* you can choose that only one action at a time may run
> (**interlocking**), so two actions don't fight over the same turnout.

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
3. Choose what the button does: **Direct control** (Toggle or Absolute) of an output, or an **Action**.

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

1. *Board settings…* → tick **Own wait time per action step** (otherwise every step waits the same time).
2. Output: **Servo** for the crane arm. Straight = parked, curved = over the tender.
3. An input on the sensor's pin, **Function: Action**, with these steps:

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

> With DCC instead of a sensor: two action inputs on the same DCC address. One with **Action starts on: straight
> only** (close both doors), one with **curved only** (open both doors).

---

## 10. A crane with several servos

**What it does:** a loading crane turns, lowers its hook, lifts, turns back: a little show.

**You need:** two or three servos (turn, boom up/down, hook).

**In the program:** one **Action** (from a button or a DCC address) with steps that set **angles** directly (the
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

**You need:** one light sensor (LDR), and LEDs (IO-Core Basic: straight on TTL) or lamps for 12 V (Power-Core;
the sensor then goes on an IO-Core Basic, linked to it).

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

Sensor before the crossing → **Action** "close":

| Step | Output | Value | Wait after |
|---|---|---|---|
| 1 | Light effect (swing light) | on | 0 s |
| 2 | Sound | track 1 (bell) | 4 s |
| 3 | Barrier left | curved (down) | 0.5 s |
| 4 | Barrier right | curved (down) | 0 s |

Sensor after the crossing → **Action** "open":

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

- an **action step** with the track number (0 = stop);
- a **Direct control** input (Toggle or Absolute) with **Custom values**, for example *off = stop*, *on = track
  3* (ticked by themselves when the input is linked to a sound output);
- a **DCC extended** command with the track number.

> The MP3 player shares its line with the USB connection. **Sound only plays when no PC is connected.** With the
> program connected, the output shows "♪ 3" instead.

---

## 14. Light effects

Every output can be a little light show, controlled like any other output (button, DCC or action):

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

**Wiring:** on the Power-Core a signal with a **common +**: the common wire on **VCC (+)**, each lamp on its own
**OUT**. On the IO-Core Basic a signal with LEDs and a **common −**: the common wire on GND, each lamp on its own TTL
pin.

**In the program:** output type **4-aspect signal**, lamps on pins A–D. The command station sends the aspect with
**DCC extended**, or an action step sets it (click the aspect picker next to the value and tick the lamps). Lamps
can also flash; set the blink rate once per signal.

---

## 16. Day and night: lights that fade slowly

**What it does:** the layout lighting slowly goes from day to night and back, like a sunset, for example in one
minute.

**You need:** a Power-Core and LED strips or lamps for 12 V on its PWM ports (P1, P3, P4, P7, P8, P9). One
output per group: daylight, evening light, street lights. (On the IO-Core Basic single LEDs can fade too,
straight on a TTL pin.)

**Wiring:** the **+** of the strip on **VCC (+)**, the **−** on the **OUT** of a PWM port: P1, P3, P4, P7, P8 or
P9. On a bare Nano you need a MOSFET module per strip.

**In the program:**

1. Output type **PWM**, set the **Fade time**: the time a full change from off to fully on takes, for example
   60 s. A half change takes half that time.
2. An input (a switch, a button or a DCC address) with **Direct control** and **Custom values**: *Off / curved* =
   0, *On / straight* = 255. Every change now fades instead of jumping.
3. For a real evening, use an **action** that sets several outputs to different brightnesses with wait times in
   between:

| Step | Output | Value | Wait after |
|---|---|---|---|
| 1 | Daylight | PWM 80 (dusk) | 30 s |
| 2 | Street lights | PWM 255 | 20 s |
| 3 | Daylight | PWM 0 (night) | 0 s |

A second action does the morning the other way round. With a light sensor (example 11) the room light can even
start the evening by itself. The example file `day-night-rgbw` does all this with an RGBW strip on a Power-Core. For sound with it, add
an IO-Core Basic on the board link.

---

## 17. Automatic block signals

**What it does:** a line divided into blocks, each with a light signal. A train sets the signal behind it to
red, the one before that to yellow, the rest stays green, like the Dutch 3-aspect system. No DCC needed.

**You need:** one occupancy detector per block (a current detector with an optocoupler output, or an IR / reed
sensor) and three-lamp signals with a common +.

**Wiring:** through the IO-Core Block Addon. Its wiring diagram follows.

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

1. **Board settings:** switch on *Own wait time per action step*.
2. A **PWM** output for the strip, fade time 60 s; a **Sound effect** output.
3. An input with function **Action**, started by the button, with the steps:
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
2. Detector at end A, function **Action**: forward → 0 (the train brakes), wait 20 s, reverse → 150.
3. Detector at end B, function **Action**: reverse → 0, wait 20 s, forward → 150.
4. To start: a button with an action forward → 150.

The H-bridge pair makes sure the train always stops before it changes direction.

---

## 22. Two servos on a joystick (pan and tilt)

**What it does:** a joystick moves a camera, a searchlight or a crane arm in two directions: one servo for left and
right (pan), one for up and down (tilt).

**You need:** a joystick module (two potentiometers) and two servos.

**Wiring:** joystick X on the TTL pin of **P17**, Y on **P18**, its + and − on 5V and GND. Pan servo on **P1**, tilt
servo on **P2**.

**In the program:** open the example `joystick-2-servos-pan-tilt`, or:

1. Two **Servo** outputs on P1 (pan, 30° to 150°) and P2 (tilt, 60° to 120°), 10 ms per degree.
2. Two inputs, **Read as → Analog — follow**, *Whole range*, dead zone 0: P17 → pan, P18 → tilt.

A smaller range between the two positions gives a finer control. The servo goes to the same part of the way as the
joystick, at its own speed.

---

## 23. Servo turnouts and a joystick on one board

**What it does:** one IO-Core Basic drives two servo turnouts from DCC and, on the side, a motor and a crane from a
joystick.

**You need:** two turnouts with servos, a joystick, a motor driver with two inputs and a servo for the crane.

**Wiring:** servo turnouts on **P2** and **P3**, crane servo on **P7**, motor driver IN1 on **P1** and IN2 on **P9**,
joystick X on **P17** and Y on **P18**. The motor outputs need **PWM** pins (P1, P9); a servo on P7 or P8 takes
those away from dimming.

**In the program:** open the example `servos-2-turnouts-joystick`:

- Outputs 1 and 2: PWM on P1 and P9, **H-bridge pair**. Inputs: P17 *upper half* → output 1, *lower half* → output 2.
- Outputs 3 and 4: servos with DCC 1 and 2, as in [recipe 1](#1-servo-decoder).
- Output 5: the crane servo, P18 *whole range*.

The turnouts and the joystick do not get in each other's way: every input has its own trigger and its own output.

---

## 24. A Dutch signal with a turnout

**What it does:** a 3-lamp signal (green, yellow, red) at a turnout. One DCC address sets the whole route: the signal
goes red, the turnout moves, then the signal shows green (straight) or yellow (diverging, proceed slowly).

**You need:** a Power-Core, a coil turnout, a 3-lamp signal with a common +.

**Wiring:** the turnout on **P1 / P2**, the signal's common wire on **VCC (+)**, green on **P3**, yellow on **P4**, red
on **P5**.

**In the program:** open the example `tutorial-4-signal-nl`: a *4-aspect signal* with lamps A (green), B (yellow) and D
(red); two **actions** on address 10, one *straight only* (red → turnout straight → green), one *curved only* (red →
turnout curved → yellow). The aspect numbers are green 1, yellow 2, red 8. The full explanation is in
[lesson 7](Tutorial.md#lesson-7-a-dutch-3-aspect-signal).

---

## 25. An Austrian main signal: two outputs for one aspect

**What it does:** a main signal with more lamps than one signal output has. Two outputs (head 1 and head 2) together
show one aspect; one action per aspect sets both. A distant signal with two yellow or two green lamps sits on its own
output.

**Assumption:** the lamps follow the terminal list of the Roco Z21 signal decoder for the ÖBB main signal and have
**not** been checked against the official ÖBB signal catalogue. Check them against the signal you copy.

**In the program:** open the example `tutorial-5-signal-austria`: *Halt* (DCC 20) = red; *Frei* (21) = green;
*Frei mit 40 km/h* (22) = yellow; *Frei mit 60 km/h* (23) = green on head 1 **and** on head 2. Every action sets **both**
heads, so no lamp stays on from the aspect before. The distant signal is DCC 30. Explained in
[lesson 8](Tutorial.md#lesson-8-an-austrian-main-signal-two-outputs-for-one-aspect).

---

## Wiring diagrams

The [wiring diagrams](wiring/README.md) show every kind of part on the real boards: servos, relay modules, LEDs
and Button Addons on the [IO-Core Basic](Board.md#io-core-basic); coils, bistable relays, stall motors, LED strips
and a Button Addon on the [Power-Core](Board.md#power-core). The *Wiring* column of the
[table above](#ready-made-example-files) says which diagrams an example needs. A diagram per example file is being
redrawn for the new boards.
