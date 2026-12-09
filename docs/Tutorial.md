# IOcore tutorial: from one turnout to signals and joysticks

Ten lessons, from easy to hard. Every lesson builds on the one before, tells you **what to set in the program**
and ends with a file that holds the finished result, in the folder [`tutorial`](tutorial/). **Stuck? Peek:** open
that file with **File → Open…**, compare it with your own board and carry on. Screenshots of all the results are at
the [bottom of this page](#the-results-screenshots). Everything works in **Simulate** mode, so you can follow along without a board.

| # | Lesson | New things |
|---|---|---|
| 1 | [Four coil turnouts on DCC addresses](#lesson-1-four-coil-turnouts-on-dcc-addresses) | output, input, DCC address, *Learn the DCC address*, *Roco / Z21 offset* |
| 2 | [Add push buttons on one pin](#lesson-2-add-push-buttons-on-one-pin) | resistor ladder, *at a value*, toggle |
| 3 | [Servo turnouts](#lesson-3-servo-turnouts) | servo, positions, speed, setting at the layout |
| 4 | [Frogs](#lesson-4-frogs) | unifrog, electrofrog, relay modules |
| 5 | [More from a servo: angles, bounce, actions](#lesson-5-more-from-a-servo-angles-bounce-actions) | DCC extended, custom values, bounce |
| 6 | [Actions: one command, many things](#lesson-6-actions-one-command-many-things) | steps, wait times, repeat, interlocking |
| 7 | [A Dutch 3-aspect signal](#lesson-7-a-dutch-3-aspect-signal) | 4-aspect signal output, aspect numbers, signal + turnout |
| 8 | [An Austrian main signal: two outputs for one aspect](#lesson-8-an-austrian-main-signal-two-outputs-for-one-aspect) | signals with more lamps, one action sets two outputs |
| 9 | [A joystick and two servos on one board](#lesson-9-a-joystick-and-two-servos-on-one-board) | follow inputs, PWM, H-bridge pair |
| 10 | [Two boards: the board link](#lesson-10-two-boards-the-board-link) | board link, action steps to other boards, own address |

**Before you start**

- The program has three levels: **Beginner**, **Advanced**, **Expert**. Some things in this tutorial only show
  at a higher level; the lesson says so. Switch levels in the program ([Manual](Manual.md#beginner-advanced-expert)).
- Pins are called **P1–P18** like on the board. P17 is A6 and P18 is A7 (analog input only).
- **Straight = 1, curved = 0**, like the green and the red button of a throttle.
- Words like *input*, *output* and *action* are explained at the top of the [Manual](Manual.md). Where the wires go
  on the board is in the [board guide](Board.md). All possibilities on one page: [Features](Features.md).

---

## Lesson 1: Four coil turnouts on DCC addresses

**Goal:** four coil turnouts (Peco, Roco, Fleischmann) that you switch from your command station, addresses 1 to 4.

**You need:** a **Power-Core** (it has the amplified outputs for coils), a 12–16 V supply, four turnouts with
coils, a DCC signal on the board.

**Wire:** each coil turnout takes **two outputs**: coil A on one OUT, coil B on another, the common wire on
**VCC (+)**. Turnout 1 on P1 and P2, turnout 2 on P3 and P4, and so on. The complete wiring is at the end of this
lesson.

**In the program**

1. **Board type:** *Power-Core*.
2. **Output 1:** type **Double pulse**. Pin A = P1, pin B = P2. Set the **switch time** to **200 ms**. Too short and
   the turnout does not move; too long and the coil gets hot. Never use *steady* for a coil.
3. **Input 1:** function **Direct control**, behaviour **Absolute**, **DCC address 1**, controls **output 1**.
   (Shortcut: drag output 1 onto an unused input.)
4. Do the same for turnouts 2 to 4: outputs on P3–P4, P5–P6, P7–P8; inputs on addresses 2, 3, 4.
5. **Write** to the board, or press the green and red buttons in **Simulate** to see the outputs switch.

**Why Absolute for DCC?** The command station says "straight" or "curved" and the output does exactly that. That
is what you want for a throttle.

**Good to know:** a command station sends every command a few times. The board takes the first one and ignores the
same address for half a second.

### Board options for addresses

Two board settings help when the addresses do not come out right. Both are in **Board settings**, Advanced level.

- **Learn the DCC address with the config button.** You do not have to type addresses: press the **CONFIG**
  button **twice** (short), the LED flashes twice a second, and then send any turnout command from your command
  station. That address becomes the **first** one; the others follow in input order (address + 1, + 2, …). Only
  *toggle* and *absolute* inputs with an address take part. Leave it off when the board has actions on DCC
  addresses: with it on, an action cannot have an address.
- **Roco / Z21 address offset.** A Roco or Z21 command station in its factory addressing mode counts accessory
  addresses 4 off. If you type address 1 on the throttle but input 1 wants 5 (or the other way round), tick this
  and the board adds 4 to every address it receives. Or set the Z21 to its RCN-213 addressing mode and leave this
  off. The test buttons in the program are not shifted.

> **Not verified:** the offset direction is built after Roco's description, but not tested on a real Z21 yet. If
> the turnouts answer on the wrong address with the box ticked, leave it off and use the other mode.

**Wiring** of the file: the real board, every pin of the file wired, each part next to what it drives.

[![Wiring of lesson-01-coils-dcc](wiring/tutorial/lesson-01-coils-dcc.png)](wiring/tutorial/lesson-01-coils-dcc.png)

**Result:** [`lesson-01-coils-dcc.json`](tutorial/lesson-01-coils-dcc.json) ([screenshot](#lesson-1))

---

## Lesson 2: Add push buttons on one pin

**Goal:** a panel with four push buttons, one per turnout, next to the DCC control. Four buttons on **one** pin.

**Why one pin?** A board has few pins. A **resistor ladder** puts up to 8 buttons on one analog pin: every button
connects the pin through a different resistance to GND, so every button gives its own voltage. The **Button
Addon** has this ladder ready.

**Wire:** the Button Addon on **P18** (A7). On a Power-Core only P18 takes buttons.

**In the program**

1. Open input 1 and change the function to **Direct control**, behaviour **Toggle**. The DCC address stays at 1.
2. Under the trigger, tick **a pin**, choose **P18** and **Read as: Analog – at a value**.
3. Press button 1 on your panel and look at **Live reading**. Press **Use this value** and the reading becomes the
   threshold. The board accepts the value ±10. Resistors differ a little, so always measure; do not type
   numbers from a drawing.
4. Do the same for inputs 2 to 4 with buttons 2 to 4. Same pin, other value.

**One input, two triggers.** The input now reacts to the DCC address **and** to the button. It is one input, so
the two stay in step: DCC sets the state (straight = on, curved = off), and the button **toggles from there**.
Throw the turnout from the throttle, then press the button: it goes back, as you expect. That is why a button
and DCC on one input should be **Toggle**, not Absolute.

**Try:** more buttons on the same ladder, for the turnouts of a whole yard. A ladder has 8; use P17 (A6) too on
the IO-Core Basic. The `ladder-16-routes-a6-a7` example has two ladders with 16 buttons.

**Wiring** of the file: the real board, every pin of the file wired, each part next to what it drives.

[![Wiring of lesson-02-coils-ladder](wiring/tutorial/lesson-02-coils-ladder.png)](wiring/tutorial/lesson-02-coils-ladder.png)

**Result:** [`lesson-02-coils-ladder.json`](tutorial/lesson-02-coils-ladder.json) ([screenshot](#lesson-2))

---

## Lesson 3: Servo turnouts

**Goal:** a turnout driven by a servo: slow, realistic, without a coil that can burn out.

**You need:** an **IO-Core Basic**. Servos go on the pin header: signal (TTL), 5V and GND. Use a separate
5 V supply for many servos. The complete wiring is at the end of this lesson.

**In the program**

1. **Board type:** *IO-Core Basic*.
2. **Output 1:** type **Servo**, pin P1. Two sliders set the end positions: **Position 0 (curved)** and **Position 1
   (straight)**. Tick **Live** and the servo moves while you slide. Start with 80° and 100°.
3. **Speed:** in milliseconds per degree. 20 ms/° takes 0.4 s for 20°. Higher is slower. The total time is shown
   next to it.
4. **Input 1:** Direct control, **DCC address 1**, controls output 1. As in lesson 1, add a button on a pin if you
   like (lesson 2).
5. Output 2 and 3 in the same way. Give output 3 a slow speed (50 ms/°): that is the look of a heavy turnout.

**Good to know**

- Position 0 may be larger than position 1: the servo then turns the other way. Use this to swap the direction
  without touching the linkage.
- At power-up a servo **stays where it was**: no sweep across the layout.
- A servo does not need a pulse like a coil: it **holds** its position.

### Setting servos at the layout

The final positions are always found with your hands on the layout, not in front of the PC.

- **Phone remote:** slide **curved** or **straight** and the servo moves along. It is saved at once.
- **CONFIG button and your throttle:** hold CONFIG for 2 s (the LED blinks). A short press selects the next servo
  and it moves. Select **loco address 9999**: the **speed knob** moves the servo, **F1** saves the curved
  position, **F2** the straight position, **F3** moves the servo over, **F5** selects the next servo. Hold CONFIG
  2 s again to stop. Details: [Manual](Manual.md#setting-servos-at-the-layout).

**Wiring** of the file: the real board, every pin of the file wired, each part next to what it drives.

[![Wiring of lesson-03-servo-turnouts](wiring/tutorial/lesson-03-servo-turnouts.png)](wiring/tutorial/lesson-03-servo-turnouts.png)

**Result:** [`lesson-03-servo-turnouts.json`](tutorial/lesson-03-servo-turnouts.json) ([screenshot](#lesson-3))

---

## Lesson 4: Frogs

**Goal:** a turnout with a live frog that always has the right polarity.

The **frog** is the metal point where the two rails cross. On a *live frog* turnout (Peco Electrofrog, most
hand-built turnouts) it must get the polarity of the route that is set. Otherwise a loco stalls on it, or causes
a short circuit. On an *insulated* frog (Peco Insulfrog) nothing is needed: choose **None (dead frog)**.

| Choice | Relays | When |
|---|---|---|
| **None** | 0 | plastic frog |
| **Unifrog** | 1 change-over relay | a frog fed from one side; the relay switches the frog to the right rail |
| **Electrofrog** | 2 relays (A = straight, B = curved) | both ways, with **break before make**: while the turnout moves both relays are off for a moment, so there is never a short circuit |

**Wire:** a relay **module** (with a transistor and a diode: a pin cannot drive a bare relay), on pins right after
the servos so one module takes one row of the header. In `lesson-04-frogs`, turnout 1 (P1) has a
unifrog relay on P5, turnout 2 (P2) has electrofrog relays on P6 and P7, and turnout 3 (P3) has a plastic frog
and needs no relay.

**How a relay goes on a turnout** (the wiring at the end of this lesson shows it for both kinds):

- **Unifrog, one relay:** COM to the **frog**, NO to **stock rail A** (the straight side), NC to **stock rail B**
  (the diverging side). The relay connects the frog to the rail of the route that is set.
- **Electrofrog, two relays:** both COMs to the **frog**, NO of relay A to **stock rail A**, NO of relay B to
  **stock rail B**. Only one relay is on at a time, and both are off while the servo moves.
- The relay module itself goes on the pin header: IN on a TTL pin, VCC on 5V, GND on GND.

**In the program**

1. Open output 1. Under **Frog relays** choose **Unifrog** and pin **P5**.
2. Open output 2. Choose **Electrofrog** and pins **P6** (relay A) and **P7** (relay B).
3. Tick **Relays switch on LOW** if your module is one of the usual blue ones with an optocoupler: they switch when
   their input is LOW. What the relays *mean* stays the same.

**When does the relay switch?** With a servo, the unifrog relay switches **exactly when the servo passes the middle**
of its travel. With a coil turnout it switches at the end of the pulse (on the Power-Core the frog relays are 12 V
relays on two more outputs, and you do *not* tick *LOW*).

**Check it** with a lamp or a meter on the frog before you put a loco on it. If the polarity is wrong, swap the
frog connections at the relay, or in a servo with the CONFIG button press **F4**: that inverts its frog relays.

**Wiring** of the file: the real board, every pin of the file wired, each part next to what it drives.

[![Wiring of lesson-04-frogs](wiring/tutorial/lesson-04-frogs.png)](wiring/tutorial/lesson-04-frogs.png)

**Result:** [`lesson-04-frogs.json`](tutorial/lesson-04-frogs.json) ([screenshot](#lesson-4))

---

## Lesson 5: More from a servo: angles, bounce, actions

Outputs 4 and 5 of `lesson-05-servo-extras` are a **semaphore arm** and a **crane**. They show what else a servo
can do.

### An angle with DCC extended

A normal DCC command is straight or curved. The **DCC extended** command carries a number from 0 to 255. A servo
takes it as an **angle between 10° and 170°**. In the example the crane is input 5, address 5. Send "extended 45"
from your throttle or program and the crane goes to 45°, "extended 135" to 135°, at its own speed. One address
gives you all positions: a crane arm, a gate that opens to any width.

### Custom values

You do not need DCC extended to get other angles: open an input and tick **Custom values**. Each of the two states
(off / on) then sends its own angle, for example **off = 45°, on = 135°**. The turnout buttons, a button on a
panel or DCC straight / curved now move the servo to these angles. The two values take two steps of the board's
action memory. (Custom values work for a signal, PWM and sound as well.)

### Bounce (Expert level)

A real semaphore arm falls on its stop and bounces a little. Tick **Bounces at position 0** (the *stop* position)
on output 4: when the arm reaches that position it bounces back a few degrees and settles. Combine it with a
speed of about 15 ms/° and a stop position of 90° (horizontal), a clear position of 135°.

Even better: the arm **follows a detector** (Expert level). A *Sensor* input on a track pin tells the arm: occupied
= stop, free = clear. No DCC needed. See the `block-signals-semaphore` example.

### A crane that moves by itself (an action)

The crane can also move by itself: out to 45°, wait 3 s, to 135°, wait 3 s, back to 90°, started by one DCC
command (address 10) or one button. That is an **Action**, and actions are the next lesson (input 6 of
`lesson-06-actions`).

**Wiring** of the file: the real board, every pin of the file wired, each part next to what it drives.

[![Wiring of lesson-05-servo-extras](wiring/tutorial/lesson-05-servo-extras.png)](wiring/tutorial/lesson-05-servo-extras.png)

**Result:** [`lesson-05-servo-extras.json`](tutorial/lesson-05-servo-extras.json) ([screenshot](#lesson-5))

---

## Lesson 6: Actions: one command, many things

An **Action** is a list of steps that the board does one after another. Each step sets **one output** to **one
value** and then waits. Everything with more than one output at a time is an action: a track route, a crane
animation, a level crossing.

**Make one** (the *All turnouts straight* action of `lesson-06-actions`, input 7):

1. Input 7: function **Action**, **DCC address 11**. *Action starts on:* *any command*.
2. Add the steps: *Turnout 1 → straight*, wait 1 s; *Turnout 2 → straight*, wait 1 s; *Turnout 3 → straight*.
   Draw lines from the input to the outputs, or use **+ Add step**.
3. Set the **value** of every step: curved / straight, an angle for a servo, an aspect for a signal, a level for
   PWM, a track number for sound.
4. **Wait time:** without *Own wait time per action step* (Board settings) every step waits the board's fixed time
   (0.3 s). With it every step has its own time. In this example it is on.

**Rules of an action**

- **Starts** on a button press (not when you let go), or on a DCC command: *any*, *straight only* or *curved
  only*. Two actions can share one address: a level crossing on address 50 closes on *straight* and opens on
  *curved*. That is the pattern of lesson 7.
- **Always finishes.** Starting it again while it runs does nothing.
- Up to **16 steps**. The same output may occur more than once (a servo first to 45°, then to 135°).
- **Repeat:** tick *Repeat: start again after the last step* and the action loops: a crane that keeps working, a
  day that runs by itself. Trigger it again and it **finishes this round**, then stops. The pause between two rounds
  is the wait time of the last step.
- **Order matters.** For turnouts hardly, but one by one saves current. For a signal and a turnout a lot: lesson 7.

**Interlocking** decides what happens when an action starts while another still runs (Board settings): *Off* (both
run), *On* (the second is ignored) and *Automatic* (actions with turnouts one at a time, lights may run together).
Use *Automatic* or *Off* with a repeating action.

**Wiring** of the file: the real board, every pin of the file wired, each part next to what it drives.

[![Wiring of lesson-06-actions](wiring/tutorial/lesson-06-actions.png)](wiring/tutorial/lesson-06-actions.png)

**Result:** [`lesson-06-actions.json`](tutorial/lesson-06-actions.json) ([screenshot](#lesson-6)). More ideas: [examples](examples.md), recipes 6, 8, 9, 10.

---

## Lesson 7: A Dutch 3-aspect signal

**Goal:** a signal with a green, a yellow and a red lamp, together with a turnout. First by hand, then in one
action that sets both in the right order.

**Aspects used:** green = clear, yellow = proceed slowly, red = stop. (On a real Dutch layout the meaning of yellow
depends on the era and the signal; use what fits yours.)

**You need:** a **Power-Core**, a signal with a **common +**: the common wire on **VCC (+)**, each lamp on its own
OUT. LEDs need their series resistor in the signal. In `lesson-07-signal-nl`: turnout on P1 and P2, signal lamps
on **P3 (A, green), P4 (B, yellow), P5 (D, red)**.

**The 4-aspect signal output.** A signal has up to four lamps: **A green, B yellow, C white, D red**. Red (stop) is
always **D**, also on a 2- or 3-lamp signal. The signal in this lesson uses A, B and D.

**In the program**

1. **Output 2:** type **4-aspect signal**, pins **A = P3, B = P4, D = P5** (C not used). The start aspect is
   **red**.
2. **Direct control, the easy way.** Input 2 (address 2): *Direct control*, *Absolute*, controls output 2. A
   normal turnout command now gives **red (curved)** and **green (straight)**. The example uses custom values for
   this (off = red, on = green).
3. **Yellow with DCC extended.** Send the number 2 to address 2: yellow. Every aspect is a number: lamp A = 1,
   B = 2, C = 4, D = 8, added up; flashing lamps 16, 32, 64, 128. Click **Aspect numbers** and the window works it
   out: choose for each lamp *on*, *off* or *flashing*, and it shows the number.

   | Aspect | Lamps | Number |
   |---|---|---|
   | Green | A | 1 |
   | Yellow | B | 2 |
   | Red | D | 8 |

**The route with an action.** A signal must not show green while the turnout is still moving. Make two actions on
**address 10**:

| Action | Start on | Steps |
|---|---|---|
| Straight ahead | DCC 10, *straight only* | 1. signal **red** (wait 0.5 s) → 2. turnout **straight** (wait 1 s) → 3. signal **green** |
| Diverging | DCC 10, *curved only* | 1. signal **red** (wait 0.5 s) → 2. turnout **curved** (wait 1 s) → 3. signal **yellow** (proceed slowly) |

The steps of a signal take its aspect as a **value** (1, 2 or 8: click the aspect picker and tick the lamps). Now a
single green or red button on the throttle sets the whole route in the right order.

**Block signals.** If the signal must be red whenever the block behind it is occupied, use the **Block signal**
output with a **Sensor** input. See the [Manual](Manual.md#block-signals) and recipe 17.

**Wiring** of the file: the real board, every pin of the file wired, each part next to what it drives.

[![Wiring of lesson-07-signal-nl](wiring/tutorial/lesson-07-signal-nl.png)](wiring/tutorial/lesson-07-signal-nl.png)

**Result:** [`lesson-07-signal-nl.json`](tutorial/lesson-07-signal-nl.json) ([screenshot](#lesson-7)). Also: `signals-5x3-lamps` (five 3-lamp signals).

---

## Lesson 8: An Austrian main signal: two outputs for one aspect

**Goal:** a signal that shows **more lamps than one signal output has**, and a signal aspect that lights lamps in
**two** outputs at once.

A 4-aspect signal output has four lamps. An Austrian (ÖBB) main signal (Hauptsignal) needs more: besides red,
green and yellow there are a second green and a white lamp. So use **two signal outputs for one signal**: one per
**head**. One **action per aspect** sets both heads, in one go.

> **Assumptions, read this first.** The lamp assignment below follows the terminal list of the **Roco Z21 signal
> decoder** for the ÖBB main signal (red; green; yellow for *Frei mit 40 km/h*; a second green for *Frei mit
> 60 km/h*; white lamps for the substitute signal and other aspects). I could **not** check it against the
> official ÖBB signal book (the catalogue of signals in the Austrian railway regulations): in particular **how
> many green lamps *Frei* has and exactly how the 40 and 60 aspects are shown on a real signal is not
> confirmed**. The distant signal is the same: two yellow lamps for *Vorsicht*, two green lamps for *Frei*.
> Treat the file as a template to change. Check against a photo or the description of the signal you copy, and
> change the aspect values in the actions (the steps below show how). The mechanism is the point of this lesson.

**You need:** a Power-Core, a signal with a common +, three signal outputs (main head 1, main head 2, distant).

**In the program** (file `lesson-08-signal-austria`)

| Output | Lamps | Pins |
|---|---|---|
| 1 Main signal, head 1 | A green, B yellow, D red | P1, P2, P3 |
| 2 Main signal, head 2 | A green (the second one), C white | P4, P5 |
| 3 Distant signal | A green, B yellow, C green (2), D yellow (2) | P6–P9 |

The lamps are the same 4-aspect signal outputs as in lesson 7. The colours at the top are only for the screen; set
them to what you use.

**The aspects, one action each** (DCC addresses 20 to 23, *any command*):

| Aspect | Address | Head 1 | Head 2 |
|---|---|---|---|
| Halt (stop) | 20 | red = **8** | off = **0** |
| Frei (clear) | 21 | green = **1** | off = **0** |
| Frei mit 40 km/h | 22 | yellow = **2** | off = **0** |
| Frei mit 60 km/h | 23 | green = **1** | green = **1** |

Every action has **two steps** with wait 0: first head 1, then head 2. In the last row **two outputs together show
one aspect**. Note the **0** on head 2 in the other rows: an action must set **every output it owns**. If *Frei*
did not switch head 2 off, a second green left over from *Frei mit 60* would stay on.

**The distant signal** announces the **next** main signal, not this one, so it gets its **own** control: input 5,
address 30, direct control with custom values: *curved* = **10** (yellow + yellow = *Vorsicht*), *straight* = **5**
(green + green = *Frei*). Your command station or an action of the *next* signal sets it. Put it on the same mast
only when your signal really has one.

**More aspects.** The unused lamps (white on head 2) are for the other aspects: the substitute signal, *Fahrverbot
aufgehoben*, and so on. Add an action per aspect with the lamps from the signal's description: the **Aspect
numbers** window gives the numbers.

**Same trick for other signals.** Every signal that needs more lamps than four is solved like this: split the
lamps over outputs and let **one action set them all**.

**Wiring** of the file: the real board, every pin of the file wired, each part next to what it drives.

[![Wiring of lesson-08-signal-austria](wiring/tutorial/lesson-08-signal-austria.png)](wiring/tutorial/lesson-08-signal-austria.png)

**Result:** [`lesson-08-signal-austria.json`](tutorial/lesson-08-signal-austria.json) ([screenshot](#lesson-8))

---

## Lesson 9: A joystick and two servos on one board

**Goal:** a crane with two servos (pan and tilt) that you steer with a joystick, and, on one board, servo turnouts
and a joystick-driven motor.

**How a joystick works.** A joystick is two knobs: one per direction, each giving a voltage between 0 V (one end) and
5 V (the other end) and 2.5 V in the middle. A **follow** input reads that voltage and hands it to an output, every
50 ms, in proportion.

**Wire:** the joystick with **three wires** per axis: ends to 5V and GND, the middle (wiper) to the pin. X on
**P17 (A6)**, Y on **P18 (A7)**.

### Pan and tilt: two servos on a joystick

File `lesson-09a-joystick-pan-tilt`.

1. **Output 1:** *Servo*, P1, positions 30° and 150°, 10 ms/°. Name it *Pan*.
2. **Output 2:** *Servo*, P2, positions 60° and 120°, name *Tilt*.
3. **Input 1:** function **Direct control**, *Read as* **Analog – follow**, pin **P17**, **Follow: whole range**,
   dead zone **0**, controls output 1.
4. **Input 2:** the same on **P18**, controls output 2.

A servo follows the same part of the way between its two positions, at its own speed. Joystick in the middle: the
servo stands in the middle of its two positions. Narrow the end positions to set the range.

### Two servo turnouts, a motor and a crane on one board

File `lesson-09b-servos-joystick-motor`. It is the joystick example of lesson 9, now with two turnouts next to it:

| Output | What | Pin |
|---|---|---|
| 1 | Motor forward (IN1 of a motor driver), PWM | P1 |
| 2 | Motor reverse (IN2), PWM | P9 |
| 3, 4 | Servo turnouts, DCC 1 and 2 | P2, P3 |
| 5 | Crane servo | P7 |

- **The motor** needs **two follow inputs on the same pin (P17)**: *upper half* drives output 1 (forward), *lower half*
  drives output 2 (reverse). The middle, with a **dead zone** (a band where the output stays 0), stops the motor.
- **H-bridge pair:** set it on output 1 and choose output 2. An output of the pair only starts once the other is at
  0, so a joystick pulled straight from forward to back first slows the motor, and only then reverses it. Give
  the outputs a **fade time** (1 s) so it also starts and stops gently.
- **PWM pins.** Only pins marked **~** can dim: P1, P3, P4, P7, P8, P9. A servo on P7 or P8 takes them away, so the
  motor outputs use P1 and P9, the servos P2, P3 and P7.
- **The crane** is the second axis (P18), **whole range**, dead zone 0.
- A **10 kΩ** joystick bends the middle a little: make the dead zone larger.
- **The turnouts** are normal servo turnouts (lesson 3), unaffected by the joystick.

**Wiring** of the files: the real board, every pin of the file wired, each part next to what it drives.

[![Wiring of lesson-09a-joystick-pan-tilt](wiring/tutorial/lesson-09a-joystick-pan-tilt.png)](wiring/tutorial/lesson-09a-joystick-pan-tilt.png)

[![Wiring of lesson-09b-servos-joystick-motor](wiring/tutorial/lesson-09b-servos-joystick-motor.png)](wiring/tutorial/lesson-09b-servos-joystick-motor.png)

**Result:** [`lesson-09a-joystick-pan-tilt.json`](tutorial/lesson-09a-joystick-pan-tilt.json) ([screenshot](#lesson-9)) and [`lesson-09b-servos-joystick-motor.json`](tutorial/lesson-09b-servos-joystick-motor.json) ([screenshot](#lesson-9)). Also: the `joystick-motor-servo` example.

---

## Lesson 10: Two boards: the board link

**Goal:** a control board with buttons and turnouts and signals on another board.

Link the boards with two wires: **LINK OUT** of the first to **LINK IN** of the second (either way round). Every
board passes the commands on and carries them out as if they came from your command station. So: **a step "#5
straight" over the link acts exactly like a DCC command for address 5**.

**The receiving board** needs nothing special. Take the board of lesson 1 (`lesson-10b-receiver`): its four turnouts answer to
addresses 1 to 4, from your command station and from the link.

**The sending board** (`lesson-10a-sender`, an IO-Core Basic with the buttons of a ladder on P17):

1. **Output 1:** type **Board link (TX)**. This is the output that sends.
2. **Input 1:** function **Action**, a button on a pin (or a DCC address). Its steps go to the board link output
   and each one carries an **address** (#1–#255) and **curved**, **straight** or a **value**:
   - step 1: board link → address 1, straight, wait 1 s
   - step 2: board link → address 2, straight

   Button 1 now sets turnouts 1 and 2 straight, one after the other. Button 2 does the same *curved*, button 3
   sets turnout 3.
3. The wait time of a step is also the **time between the commands**, so the turnouts move one by one.

A **value** step works like DCC extended: a signal on the other board shows that aspect, a servo goes to that angle.
So the lesson 8 signal can sit on a third board and be set by one action on the control board.

**Rules**

- The link and your command station share the same addresses. Take addresses your command station does not use,
  unless you want both.
- The link only works **without a PC**: 5 seconds after power-up the serial line becomes the board link.
- A board with a sound output cannot send, and a Bluetooth module in its socket blocks LINK IN.
- Up to 16 boards after the first. Never connect the last back to the first.

### Action or own address?

Use an **Action** for almost everything: the button does not care which board a turnout is on. One place to
read what happens, and later you add a signal to the same button without a new wire.

The board link output also has an **Own address**. It is used when a step does not bring its own address, and so
for the two things that have **no steps**:

| Use own address for | Why an action does not fit |
|---|---|
| a **two-position switch** (a panel switch for a turnout on another board) | a switch has two states and no press to start an action from; *Absolute* sends straight or curved to the address |
| a **follow** input (a joystick on this board, a motor or servo on another) | the value changes all the time |
| **DCC extended** from your command station, handed on to a board link output | no steps |

If you find yourself setting an own address for a push button, make it an action instead.

In the file the board link output has **own address 4**, and input 4 is a **panel switch on P11**, direct control,
*Absolute*, without steps: the switch sends straight or curved to address 4, so it throws turnout 4 of the receiving
board.

**Wiring** of the files: the real board, every pin of the file wired, each part next to what it drives.

[![Wiring of lesson-10a-sender](wiring/tutorial/lesson-10a-sender.png)](wiring/tutorial/lesson-10a-sender.png)

[![Wiring of lesson-10b-receiver](wiring/tutorial/lesson-10b-receiver.png)](wiring/tutorial/lesson-10b-receiver.png)

**Result:** [`lesson-10a-sender.json`](tutorial/lesson-10a-sender.json) ([screenshot](#lesson-10)) and [`lesson-10b-receiver.json`](tutorial/lesson-10b-receiver.json) (the board of lesson 1).

---

## What next?

- [Examples](examples.md): level crossings, block signals, semaphores, day and night, a shuttle train, sound.
- [Manual](Manual.md): the complete reference.
- [Features](Features.md): the whole list on one page.
- Build your own: **File → Open example…**, change it, save it under your own name.

---

## The results (screenshots)

How your board looks at the end of each lesson, with the file it comes from. Dark theme, Expert level.

### Lesson 1

Output 1 is a double pulse (P1, P2, 200 ms), input 1 has DCC address 1. File: [`lesson-01-coils-dcc.json`](tutorial/lesson-01-coils-dcc.json)

![Lesson 1](images/tutorial/lesson-01-coils-dcc.png)

### Lesson 2

Input 1 has a DCC address *and* the button of a ladder on P18 (*at a value*, threshold 176). File: [`lesson-02-coils-ladder.json`](tutorial/lesson-02-coils-ladder.json)

![Lesson 2](images/tutorial/lesson-02-coils-ladder.png)

### Lesson 3

Three servo turnouts with DCC addresses 1 to 3, turnout 1 also on a button (P11). File: [`lesson-03-servo-turnouts.json`](tutorial/lesson-03-servo-turnouts.json)

![Lesson 3](images/tutorial/lesson-03-servo-turnouts.png)

### Lesson 4

Turnout 2 with an electrofrog (relays on P6 and P7); turnout 1 has a unifrog on P5. File: [`lesson-04-frogs.json`](tutorial/lesson-04-frogs.json)

![Lesson 4](images/tutorial/lesson-04-frogs.png)

### Lesson 5

The semaphore arm: bounce at position 0, 15 ms per degree. The crane has custom values 45° / 135°. File: [`lesson-05-servo-extras.json`](tutorial/lesson-05-servo-extras.json)

![Lesson 5](images/tutorial/lesson-05-servo-extras.png)

### Lesson 6

Input 6, an action for the crane: three steps with their wait times. Input 7 sets all turnouts straight. File: [`lesson-06-actions.json`](tutorial/lesson-06-actions.json)

![Lesson 6](images/tutorial/lesson-06-actions.png)

### Lesson 7

The action *Straight ahead* (DCC 10, straight only): the signal red, the turnout, then green. File: [`lesson-07-signal-nl.json`](tutorial/lesson-07-signal-nl.json)

![Lesson 7](images/tutorial/lesson-07-signal-nl.png)

### Lesson 8

*Frei mit 60 km/h*: one action with two steps, so two outputs together show one aspect. File: [`lesson-08-signal-austria.json`](tutorial/lesson-08-signal-austria.json)

![Lesson 8](images/tutorial/lesson-08-signal-austria.png)

### Lesson 9

Two follow inputs, one per axis of the joystick: pan on P17, tilt on P18. The file of part two, *lesson-09b-servos-joystick-motor*, has the same look with a motor and two turnouts added. File: [`lesson-09a-joystick-pan-tilt.json`](tutorial/lesson-09a-joystick-pan-tilt.json)

![Lesson 9](images/tutorial/lesson-09a-joystick-pan-tilt.png)

### Lesson 10

The sender: buttons 1 to 3 are actions with steps to the board link (#1, #2, ...), the panel switch uses the own address 4. File: [`lesson-10a-sender.json`](tutorial/lesson-10a-sender.json)

![Lesson 10](images/tutorial/lesson-10a-sender.png)

Lesson 10 also has [`lesson-10b-receiver.json`](tutorial/lesson-10b-receiver.json): the board of lesson 1, which receives the commands.
