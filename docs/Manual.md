# IOcore Manual

IOcore consists of two pieces of software: the **firmware** that runs on the decoder, and the **GUI** (the
configurator) that runs on your PC.

With it an Arduino Nano, a DCCnext or an IOcore board can do almost anything on your model railway: from one
lamp to servos and complete routes. There are light effects, signals that need no settings, sound, and an
automatic block system that can be functional or just for show.

Everything is one chain: **trigger → input → output → actuator**.

| | What it is | Examples |
|---|---|---|
| **Trigger** | something that happens | a DCC command, a push on a button, a train on a sensor, a turn of a knob or a joystick |
| **Input** | the board notices the trigger and decides what to do | toggle, follow the level, start a route, follow a knob |
| **Output** | the board switches one or more pins in the right way | on / off, a pulse, flashing, a servo movement, a PWM level |
| **Actuator** | the thing on your layout that does the work | turnout coils, motors, servos, lamps, relays, a loudspeaker |

So: you press a button (trigger), input 1 sees it and toggles output 3 (input), output 3 moves its servo
(output), and the turnout goes over (actuator). In the program you set up the middle two: the inputs and the
outputs.

**Where do the wires go?** That is in the [IOcore board guide](Board.md). Every example also has a complete
wiring diagram: see [examples](examples.md).

# About this manual

First the basic controls of the program. Then the outputs: what the board can actually do. Then the inputs: how
you control the outputs. Last the advanced features, such as linking boards and the automatic block signals.

# Getting started: the GUI basic controls

![](./images/gui-elements.png)

| Part | What it does |
|---|---|
| **Open / Save** | Open or save a board file. Your files are in `Documents\IOcore\boards`. |
| **Port / Connect** | Choose the COM port of your board and click **Connect**. Next to it you see the state: *Offline*, *Connected* or *Simulation*. ⟳ looks for ports again. |
| **Read board / Write all** | **Read board** loads what is on the board (it replaces what is on screen). **Write all** puts everything on screen on the board. |
| **Preset** | A ready-made configuration. Choose one and click **Apply**. |
| **Board / Board settings…** | Which board you have (Nano, DCCnext, ...) and the settings for the whole board. |
| **GUI mode** | Configure, Simulate or Live test, see below. |

## The three modes

| Mode | What you do |
|---|---|
| **● Configure** | Change things. Offline you prepare a board; connected, every change goes to the board at once. |
| **● Simulate** | Your configuration on a pretend board. No board needed. Click the buttons on the inputs and watch the outputs. You cannot change anything here. |
| **● Live test** | The same, but with the real board. It connects by itself. Use this to check your wiring. |

**Tip:** first try it in Simulate. Works? Then write it to the board and check it in Live test.

The **(i)** buttons everywhere in the program explain the thing next to them.

## Main menu items

![](./images/File.png)

- **New board (offline)**: start with an empty board, without a board connected.
- **Open configuration / Save / Save as**: your board files.
- **Open example**: ready-made examples, such as a level crossing. Open one and look how it is made.
- **Export / Import**: save the outputs, inputs or board settings in a file of their own, or add them from
  another file. See *Reusing parts: export and import*.
- **Open the boards folder**: opens `Documents\IOcore\boards`.

![](./images/Board.png)

- **Connect**, **Read board**, **Write changes**: the same as the buttons. *Write changes* only writes what you
  changed.
- **Revert**: throws away the changes that are not on the board yet.
- **Board settings / Apply a preset**: the same as the buttons.
- **Flash firmware**: puts the newest firmware on the board.
- **Phone remote**: adjust servos with your phone, while you stand at the layout. See below.
- **Set up Bluetooth (HC-05)**: a wireless connection instead of the USB cable.

![](./images/view.png)

- **Beginner / Advanced / Expert**: how much the program shows you. Can't find something? Choose a higher level.
  - *Beginner*: servos, lights, turnout coils, buttons, DCC addresses and simple routes.
  - *Advanced*: also light effects, signals, PWM, sound, frog relays, analog inputs and custom values.
  - *Expert*: also automatic block signals, sensor inputs, semaphore arms and servo bounce.
- **Show unused inputs and outputs**: also show the empty ones.
- **Sound folder / Mute sounds**: in Simulate and Live test the PC plays the tracks of a sound effect output. Put
  them in `Documents\IOcore\sounds` with the same names as on the SD card (`0001.mp3`, `0002.mp3`, ...).
- **Theme**: light or dark. **Language**: works after a restart.

## Saving your work

- **The board remembers everything itself**, also without power.
- **Save** (Ctrl+S) stores your setup in a **board file** on your PC, in `Documents\IOcore\boards`. The file
  also has the **names** of your inputs and outputs: those are not stored on the board.
- The program finds the right file by the **name of the board** (see *Board settings*). So give every board its
  own name.
- **Read board** loads what is on the board; **Write all** puts what is on screen on the board, for example
  after working offline.
- Closing the program with unsaved changes? It asks what to do.

## Reusing parts: export and import

Made a nice turnout setup or a level crossing, and you want it on the next board too? You don't have to click it
together again.

**Export** (*File → Export…*)

1. Tick what you want to save: **Outputs**, **Inputs** and / or **Board settings**.
2. Choose a file name. The file is a normal board file, with the names, settings and routes of everything that is
   in use.

Tip: export takes all outputs or all inputs in use. Want only a part, for example just the level crossing? Save a
copy with **Save as**, remove everything else, and export that.

**Import** (*File → Import…*)

1. Choose a board file: an export, an example, or the file of another board.
2. Tick what you want to take: **Outputs**, **Inputs** and / or **Board settings**.
3. Choose where it goes:
   - **Into free slots** (the default): the imported items go to the first free outputs and inputs. The lines
     between them are renumbered for you, so each input still drives the right output. Your own items stay.
   - **Same numbers (replace)**: every item goes to its own number. Your items on those numbers are replaced; the
     program shows which ones and asks first.

**Good to know**

- **Pins:** if an imported item uses a pin that one of your items already uses, the imported item gets the pin.
  Your own item keeps its settings but loses that pin. The program lists these items afterwards: give them
  another pin.
- **Not enough room?** A board has 16 outputs and 16 inputs. If there are not enough free ones, the program says
  so and imports nothing.
- **DCC addresses** are copied as they are. Two boards with the same addresses react to the same command: change
  them if that is not what you want.
- After an import, try it in **Simulate** before you write it to the board.

## Other controls

### Board settings

![](./images/board-settings.png)

- **Name**: up to 16 letters, stored on the board. The program finds the file of a board by this name, so give
  every board its own name.
- **Board type**: Arduino Nano, DCCnext or IOcore board. It decides which pins you can choose; on a DCCnext and an IOcore board the pins are called P1, P2, ... like on the board (IOcore board: P17 = A6, P18 = A7).
- **Own wait time per route step**: off = every route step waits the same time (*Wait time per step*). On = every
  step has its own wait time, but the board has room for fewer steps.
- **Route interlocking**: what happens when a route starts while another one is still running.
  *Off* = both run. *On* = the second one is ignored. *Automatic* = routes with turnouts run one at a time,
  routes with only lights may run together.
- **Block signals flash at**: how fast flashing block signals blink. 1 Hz = once a second.
- **D0 / D1 as inputs and outputs (no board link)**: see *Advanced features*.

### Phone remote

![](./images/phone-remote.png)

Adjust your servos with your phone, standing next to the layout. The phone must be on the same Wi-Fi as the PC.
Scan the code with the camera of your phone and keep the program open. The first time Windows may ask whether the
program may use the network: allow it for private networks.

# Outputs

The most important chapter, the outputs! The things your decoder can do.

![](./images/outputs_explained_1.png)

## Basic outputs

These outputs are available:

- **Single steady**: one pin, on or off. For a lamp, a relay, etc.
- **Single pulse**: one short pulse on one pin. Useful for decouplers.
- **Single flashing**: one pin that turns on and off all the time. For a single blinking light.
- **Double steady**: two pins; one is high while the other is low. For turnout motors such as the MTB MP1, or a
  red / green signal (but see the signals below).
- **Double pulse**: for turnouts with coils (magnetic point motors).
- **Double flashing**: two pins that blink in turn.

**Where to connect them:** servos and relay modules on the pin header (TTL, 5V, GND); lamps, coils and
signals on the amplified **OUT** terminals with their + on **VCC (+)**. See [the two kinds of
outputs](Board.md#the-two-kinds-of-outputs).

**Note 1.** Every flashing and pulse output has its own time.

![](./images/flashTime.png)

**Note 2.** Steady and pulse outputs (not flashing) and the servo can also switch relays for the frog of a turnout.

![](./images/outputs_explained_frogs.png)

- **Unifrog**: one relay connects the frog to the right rail. With a servo it switches exactly halfway the move.
- **Electrofrog**: two relays. When the turnout moves, the frog is first made dead, then the turnout moves, and
  then the other relay gives the frog its new polarity.

## Light effects

There are several light effects for your layout:

![](./images/light_effects.png)

| Effect | What it is | Pins |
|---|---|---|
| Swing light | level crossing lights, two lamps blinking in turn | 2 |
| Fireplace | a flickering fire or campfire | 2, PWM (~) |
| TL tube | a fluorescent tube that flickers a few times before it stays on | 1, PWM (~) |
| Welder | random blue welding flashes | 1 |
| Photographer | a camera flash now and then | 1 |
| Rotating beacon | a beam that sweeps past, like an orange light on a truck or a crane | 1, PWM (~) |
| Double flash | two short flashes every second, a modern beacon | 1 |
| Police / ambulance | a double flash on lamp A, then on lamp B, in turn | 2 |

The fireplace, the TL tube and the rotating beacon need PWM pins (marked with **~**). The rotating beacon also
works on another pin, but then it is a short blink instead of a beam.

## Board link

Connects more than one board to each other, so they work together. See *Advanced features*.

## 4-aspect signal

A signal with up to four lamps. Which aspect it shows is set by your train program (with a DCC extended
command) or by a route. A normal turnout command shows red (curved) or green (straight).

At the top you choose the colours of the lamps. They are only used in the program, so you can see what you are
doing.

Choose up to 4 pins. A lamp can also flash; you set the speed in blinks per second (Hz).

The **Aspect numbers** button opens a small window. Choose for each lamp: on, off, flashing or flashing in counter
phase. The window shows the DCC extended number for that aspect. Put that number in your train program or in a
route.

![](./images/4-aspect-signal.png)

**Wiring:** use a signal with a **common +** (common anode). The common wire goes to **VCC (+)**, each lamp to
its own **OUT** terminal.

## Servo

The servo output drives one servo motor. Servos are good for turnouts, semaphores, gates, doors and really anything
that has to move... except the trains themselves.

A servo moves between two positions that you set with the sliders. Tick **Live** and the servo moves along while
you slide.

The speed is set in ms per degree; the total time of a move is shown next to it.

A servo also listens to DCC extended commands: then it goes straight to the angle you send. You can also do this
in a route, see *Inputs*.

![](./images/servo-explained.png)

At the bottom you can tick **Follows a detector (semaphore arm)**. The servo then works as part of an automatic block system.
See *Advanced features*.

**Bounce** (Expert level): tick *Bounces at position 0* and / or *at position 1*. When the servo reaches that
position it bounces back a few degrees and settles, like a real semaphore arm that drops onto its stop. Usually
you tick it for the *stop* position only.

### Setting servos at the layout

You don't have to run between the PC and the layout.

**With your phone:** see *Phone remote* above. Slide **curved** or **straight** and the servo moves along. The
position is saved at once.

**With the config button and your throttle (no PC needed):**

The IOcore board has a **CONFIG** button. On a bare Nano the config button is a push button from **D2** (the DCC
input) to GND.

1. **Hold the config button for 2 seconds.** The LED on the board blinks: config mode.
2. **Short press:** the next servo is selected and moves, so you see which one it is.
3. On your throttle, select **loco address 9999**:
   - the **speed knob** moves the servo;
   - **F1** saves the curved position, **F2** the straight position;
   - **F3** moves the servo over, **F4** inverts its frog relays, **F5** selects the next servo.
4. **Hold the button for 2 seconds** again to stop.

## PWM

The board has 6 PWM pins. PWM makes a lamp or LED strip dim, for example for day and night. Through a motor
driver (an H-bridge) PWM also sets the speed of a motor.

You set the level with DCC extended commands, a route, or a **knob or joystick** (a *follow* input, see
*Inputs*). The **fade time** is the time a change from 0 to 255 takes, so a light changes slowly and a motor
speeds up and slows down gently.

![](./images/PWM.png)

**Note 1:** as soon as you use a servo, D9 and D10 (P7 and P8 on a DCCnext) can no longer do PWM.

**Note 2:** only pins marked with **~ PWM** can be used.

**Note 3:** the pins do not all switch equally fast:

| Pins | PWM frequency | Good for |
|---|---|---|
| D3, D11 | 122 Hz | small motors: more pull at low speed |
| D5, D6 | 976 Hz | lamps, LED strips |
| D9, D10 | 490 Hz | lamps (not with a servo in use) |

Below about 100 Hz a lamp flickers; 122 Hz is just above that, but a phone camera may show stripes.

## Sound effect

Plays MP3 files (a bell, an announcement, a whistle) with a **DFPlayer Mini** module.

**Wiring:**

- **IOcore board:** the DFPlayer is already on the board. Connect a small 4–8 Ω speaker to the **SPK**
  terminal.
- **Arduino Nano:** DFPlayer RX ← **TX (D1)** of the Nano through a 1 kΩ resistor, VCC → 5 V, GND → GND, a small
  speaker on SPK1 / SPK2 of the DFPlayer.

**SD card:** a folder `MP3` with the files `0001.mp3`, `0002.mp3`, ... The number is the track number. Only MP3.

**In the program:** add one output of type **Sound effect**. It has no settings: whatever starts the sound
chooses the track:

- a **route step** with the track number;
- a **Direct control** input with **Custom values** (for example off = stop, on = track 3). These are ticked by
  themselves when you connect an input to a sound output;
- a **DCC extended** command with the track number.

Track **0 = stop**. Without custom values: on = track 1, off = stop.

**Free sounds:** IOcore comes with 15 sounds that you may use and share freely (CC0): level crossing bells, a
station gong, thunder, rain, birds, crickets, church bells, a steam whistle, a diesel horn, a guard's whistle,
welding, a crane and a dog. They are in the `sounds` folder of the program (`C:\Program Files\IOcore\sounds`);
`sounds.txt` says which track is which. Copy the `MP3` folder to the SD card, and the files to
`Documents\IOcore\sounds` to hear them in Simulate.

**Good to know**

- D1 is also the USB connection. **Sound only plays when no PC is connected.** With the program connected the
  output shows "♪ 3" instead, so you can still see which track would play.
- Sound and the board link both use D1: you can use only one of them.
- In Simulate and Live test the PC plays the track, if you put the same files in `Documents\IOcore\sounds`.

## Block signal

A special 4-aspect signal that sets itself from the track occupancy. See *Advanced features*.

# Inputs

An output does nothing on its own. An input tells it what to do. And we control the inputs: we push buttons,
send DCC commands, our trains drive over sensors.

There are 3 types of inputs: **Direct control**, **Route** and **Sensor (occupancy)**. The last one does not
switch anything by itself.

All inputs have a **Triggered by** section: a DCC address, a pin, or both. So you can run your layout with a
computer program and still have buttons on the panel.

An input pin can also be analog: a voltage between 0 V and 5 V. Think of a light dependent resistor (LDR), or many
buttons on one pin with a resistor ladder. A Nano has 8 of these pins (A0–A7).

An analog pin triggers when the value is **below** a value, **above** a value, or **at** a value (with a small
margin). The last one is for the resistor ladder.

Calculating the right value is not always easy, so the program shows the live value. Press **Use this value** and
the current value becomes the threshold.

![](./images/analogInputs.png)

### Follow: a knob or a joystick

The fourth way to read an analog pin is **Analog — follow (potentiometer, joystick)**. The input does not
switch: it passes the voltage on to its output, every 50 ms and in proportion.

![](./images/follow-input.png)

- A **PWM** output gets 0–255: the speed of a motor, the brightness of a lamp.
- A **servo** goes to the same part of the way between its two positions, at its own speed.
- A **board link** sends the value on, so a joystick on one board drives a motor or servo on another one.
- Other outputs ignore a follow input.

**Follow** sets which part of the knob counts, and a **dead zone**:

| Follow | 0 … middle (512) … 1023 gives |
|---|---|
| Whole range | 0 … 128 … 255 |
| Upper half | 0 in the lower half, then 0 → 255 from the middle up |
| Lower half | 255 → 0 down to the middle, 0 in the upper half |
| Both halves | 255 … 0 … 255: the distance from the middle |

The dead zone is a band around the middle (for *whole range*: at 0) where the output stays 0, so a joystick
that springs back to the middle really stops.

**A joystick drives a motor** (example *joystick-motor-servo*): a motor driver with two inputs (IN1, IN2) on
D3 and D11. Two follow inputs on the same pin A6: *upper half* → the output on IN1, *lower half* → the output
on IN2. Joystick forward: the motor runs one way; back: the other way; in the middle: stop. A fade time on the
outputs makes it start and stop gently. The second axis on A7 drives a crane servo with *whole range*.

![](./images/joystick-canvas.png)

**H-bridge pair.** Set **H-bridge pair** on one of the two PWM outputs and choose the other one (it is set on
both). An output of the pair only starts when the other one is at 0. Pull the joystick from forward straight to
back, and the motor first slows down to a stop (at the fade time), and only then runs the other way, like a real
train. Without it, both bridge inputs are on for a moment: the motor brakes hard against itself.

With a reversing relay instead: one PWM output with *both halves*, and an **Analog — above a value** input
(threshold 512) on the same pin that switches the relay. Keep the fade time at *at once* then: the relay must
not switch while the motor still runs.

**Good to know**

- Wire a knob with **three wires**: the ends to 5 V and GND, the wiper to the pin.
- The pull-up resistor on the pin bends the curve a little in the middle. A knob of **1–2 kΩ** stays almost
  straight; with a 10 kΩ joystick, make the dead zone larger or use a small op-amp buffer.
- DCC commands to a follow input are ignored: the knob decides.

## Direct control

A direct control input controls one output. That's it.

![](./images/inputs_explained.png)

Connect an input to an output by drawing a line between them, or choose the output in the list under
**Controls**.

![](./images/inputs_explained_2.png)

Under **Behaviour** you choose:

- **Absolute**: the output follows the input. Input high → output high. Input low → output low.
- **Toggle**: every press switches the output over. With a DCC address it does not matter whether you send
  straight or curved: every command switches the output over.

With **Custom values** straight and curved get other values. For example two brightness levels of an LED strip,
or two different sounds.

## Routes & Sequences

One of the best features of this board: set a complete route or a sequence, each step with its own value and, if
you want, its own wait time.

This lets you make a small program that does anything. A few examples:

- A level crossing started by a DCC command.
- Routes for turnouts: choose a track with a DCC command or a button, and set up to 16 turnouts.
- An animation for a crane with servos.
- An LED strip with day and night.
- Lights in houses that go on and off one by one.

A route starts in the same way as direct control: a button, a DCC address or an analog sensor.

## Making a route

Set the **Function** of the input to **Route**.

![](./images/routes_explained.png)

Draw lines from the input to the outputs you want: each line is a step. Then set the value of each step, and if
you want the wait time. The default is 0.3 s.

**Add step** adds more steps, up to 16 per route.

After each step there are 3 buttons: two arrows and a bin. The bin removes the step; the arrows change the order.
For turnouts the order hardly matters, but for a level crossing the order and timing matter a lot.

**A route always finishes.** Once it has started, it runs to its last step. Triggering it again while it runs
does nothing (a repeating route: see below).

## Repeating a route

Tick **Repeat: start again after the last step** under the steps. After the last step and its wait time the route
starts again from the first step, over and over: a day that runs by itself, a crane that keeps working, a
church bell every quarter of an hour.

- **The pause between two rounds** is the wait time of the last step. To set it, switch on *Own wait time per
  route step* in **Board settings**.
- **Stopping:** trigger the route again (the button, the DCC command). It **finishes the round it is in** and then
  stops, so your outputs always end the way the last step leaves them. Trigger it once more before the end and
  it goes on after all.
- A route starts when a button is **pressed**. A switch therefore starts it when you switch it on; switching it
  off does nothing. Switch it off and on again to stop it.
- With **Route interlocking: On** a running route blocks all other routes, and a repeating route keeps running.
  Use *Automatic* or *Off* when you have repeating routes.

## Custom values

Servos, PWM and signals can get a custom value in a route. A servo can also simply go to one of its two positions.

For signals you choose the aspect lamp by lamp; the route uses the right number. No calculations needed.

![](./images/route-aspect.png)

## Board 2 board connections

A route can also set turnouts and signals on other boards that are connected to this one. Not only straight or
curved, but custom values as well: an aspect on a signal of another board, or a 3-position semaphore, no problem.
See *Advanced features*.

![](./images/TX-link-route.png)

## Interlocking

What if you start a route while another one is still running? You choose that in **Board settings → Route
interlocking**:

- **Off**: both routes run at the same time. Fast on a large yard, but if two routes use the same turnout, you
  get a mess.
- **On**: one route at a time; the second one is ignored.
- **Automatic**: routes with turnouts one at a time, routes with only lights may run together.

## Sensor (occupancy)

The last type of input is the sensor or occupancy detector. It does not control an output itself: block signals
and servos read it, so they know what to do. Apart from the trigger there are no settings. See *Advanced
features*.

![](./images/detector-explained.png)

# Advanced Features

## TX link: let boards work together

One board with all the buttons, and the turnouts and signals on other boards? Link the boards with two wires.

![](./images/TX-link-output.png)

**Wiring**

- IOcore board: **LINK OUT** (TX, +5V) of the first board goes to **LINK IN** of the second board, two wires,
  either way round. LINK OUT of the second board to LINK IN of the third, and so on. An optocoupler on LINK IN
  keeps the boards apart: no common GND needed. See the wiring diagram of the `controller-board-link` example.
- A Nano or DCCnext without link terminals: **TX (D1)** to **RX (D0)** of the next board, and connect the GND of
  all boards.
- Up to 16 boards after the first one.
- Do not connect the last board back to the first.
- Keep the wires short: this is for boards close to each other.

**The first board (the one that sends)**

1. Add an output of type **Board link (TX)**. It is always on D1.
2. Add an input of type **Route**. Each step to the board link gets:
   - an **address** (#1–#255), and
   - **Curved**, **Straight**, or **Value** (0–255: a signal aspect, a servo angle, a PWM value, a sound track).
3. The **wait time** of each step is also the time between the commands. So the turnouts move one by one.

**Own address:** give the board link output an address, and you can also use it without a route. A direct control
input then sends straight or curved to that address. One button, one turnout on another board.

**The other boards (the ones that receive)**

Set them up as a normal DCC decoder. Every board does two things with a command:

1. it passes it on to the next board at once, and
2. it carries it out, exactly as if it came from your DCC command station.

So an input with DCC address 5 on any board reacts to the step "#5 Straight". A **Value** step works like a DCC
extended command: a signal shows that aspect, a servo goes to that angle. The receiving boards need no other
setting.

**Good to know**

- The board link and your DCC command station use the same addresses. Address 5 over the link and address 5 from
  your command station switch the same input. Use addresses your command station does not use, unless you want
  both to work.
- The link only works **without a PC**: 5 seconds after power-up the serial line becomes the board link. With the
  program connected, the line belongs to the program.
- D1 is used by the board link, so it cannot also be used for a sound effect output (the DFPlayer).
- Not on a DCCnext: it has no D0 / D1 on its terminals.

### Not a link, but D0 / D1 as normal pins

Don't need the board link? Tick **D0 / D1 as inputs and outputs (no board link)** in **Board settings**. Without a
PC connected, D0 and D1 are then normal pins. For example: pass an occupancy detector to the next board, with a
Single steady output on D1 and, through an optocoupler, a Sensor input on D0 of the next board. With the PC
connected these two pins belong to the USB connection.

## Block signals

![](./images/blockSignals_explained.png)

A **Block signal** output sets its own aspect from track occupancy, without DCC or a route. You choose:

- **Own block:** the detector input of the block behind the signal;
- **Next block:** the detector input of the block after that, or *none*;
- three **aspects** (any combination of lamps, also flashing): *own block occupied*, *next block occupied* and
  *both free*.

The board looks at the detectors every 50 ms, so the signals are right again straight after power-up. Inputs,
routes and DCC cannot set a block signal.

| Signal | Own block | Next block | Occupied | Next occupied | Free |
|---|---|---|---|---|---|
| Dutch 3-aspect, linked blocks | its block | the next block | red | yellow | green |
| Main signal, blocks not linked | its block | none | red | – | green |
| Distant signal (own output) | the block of the main signal ahead | none | yellow | – | green |

One detector may drive several signals (a main signal and its distant signal).

**Detectors:** use inputs with function **Sensor (occupancy)**: occupied = the pin is pulled to GND (or the
analog condition is true). Any input in use counts as a detector, so an **Absolute** input can be a detector
*and* switch an output, for example a panel LED or the line to the next board.

**Semaphore signals:** a servo can follow a detector (*Follows a detector (semaphore arm)*): occupied = curved
(stop), free = straight (clear), or swapped.

**Linking boards:** the last signal of a board needs the first block of the next board. Pass that detector on
with D0 / D1 (see *TX link*) or through an optocoupler to a free pin, as a Sensor input.

# When something doesn't work

| Problem | Try this |
|---|---|
| The port is not in the list | Use a data USB cable (some cables only charge). Click ⟳. A CH340 clone may need the CH340 driver. |
| "Port busy" / can't connect | Close other programs that use the port (Arduino IDE, serial monitor). |
| Servos twitch or the Nano restarts | On a bare Nano: give the servos their own 5 V supply and connect its GND to the GND of the Nano. On the IOcore board: check that no servo is blocked. |
| Nothing works on the IOcore board | Check the power on **POW** (12–18 V DC). USB alone powers only the microcontroller: servos, outputs and sound need POW. |
| A coil turnout doesn't throw | Make the pulse longer (start at 200 ms); check the coil supply and the driver. |
| No sound | Sound only plays without the PC connected. Check the folder and file names (`MP3/0001.mp3`), the speaker on **SPK**, and on a bare Nano the 1 kΩ resistor. |
| A repeating route does not stop at once | That is on purpose: it finishes its round first. |
| The joystick is in the middle, but the motor creeps | Make the dead zone larger, or use a 1–2 kΩ knob (see *Follow*). |
| A button on a resistor ladder triggers the wrong input | Use the live reading and **Use this value** for every button; keep at least ~40 between the values. |
| The board link does nothing | It only works without a PC connected. Check the two wires LINK OUT → LINK IN of the next board (either way round, no common GND needed), and the DCC addresses on the receiving board. |
| After a firmware update the board is empty | A new firmware can reset the settings. Open your board file and click **Write all**. |
| The program says the firmware is too old | **Board → Flash firmware…** puts the newest version on the board. |
