# IOcore Manual

IOcore consists of two pieces of software: the **firmware** that runs on the decoder, and the **program** (the
configurator) that runs on your PC. The firmware runs on an IOcore board (IO-Core Basic or Power-Core), an Arduino Nano (also on the Core Power
Shield) or a DCCnext.

With it one board can do almost anything on your model railway: from one lamp to servos and complete actions. There
are light effects, signals, sound, actions, and an automatic block system that can be functional or just for show.

Everything is one chain: **trigger → input → output → actuator**.

| | What it is | Examples |
|---|---|---|
| **Trigger** | something that happens | a DCC command, a push on a button, a train on a sensor, a turn of a knob or a joystick |
| **Input** | the board notices the trigger and decides what to do | toggle, follow the level, start an action, follow a knob |
| **Output** | the board switches one or more pins in the right way | on / off, a pulse, flashing, a servo movement, a PWM level |
| **Actuator** | the thing on your layout that does the work | turnout coils, motors, servos, lamps, relays, a loudspeaker |

So: you press a button (trigger), input 1 sees it and toggles output 3 (input), output 3 moves its servo
(output), and the turnout goes over (actuator). In the program you set up the middle two: the inputs and the
outputs.

**Where do the wires go?** That is in the [board guide](Board.md). Every example also has a complete wiring
diagram: see [examples](examples.md).

**Learning it?** Follow the [tutorial](Tutorial.md): ten lessons from one coil turnout to signals and joysticks. All
possibilities on one page: [Features](Features.md).

## Contents

1. [Install and connect](#1-install-and-connect)
2. [The program](#2-the-program)
3. [Outputs](#3-outputs)
4. [Inputs](#4-inputs)
5. [Actions](#5-actions)
6. [Advanced features](#6-advanced-features)
7. [Limits](#7-limits)
8. [When something doesn't work](#8-when-something-doesnt-work)
9. [Words used in this manual](#9-words-used-in-this-manual)

---

# 1. Install and connect

## What you need

- A **Windows PC** (Windows 10 or 11) and a **USB cable** that can carry data (some cables only charge).
- An **IOcore board**, an Arduino Nano or a DCCnext. See the [board guide](Board.md) for which board you need.
- A **power supply** for the board: 12–18 V DC for an IOcore board. USB alone is enough to set it up.

## Install the program

IOcore runs on Windows. You need one file:

1. Open the [Releases page](https://github.com/Open-Source-Model-Railway-Electronics/IO-Core/releases) and download
   **`IOcore-v…-setup.exe`** from the *Assets* of the newest release. That is the whole program in one file: do not
   unzip anything, and ignore the *Source code* files, which are for developers.
2. Run it. Windows may say *Windows protected your PC*, because the installer is not signed: click *More info*, then
   *Run anyway*. It asks for administrator rights, because it installs into `C:\Program Files\IOcore`.
3. Click through. The setup puts the program, the examples, the presets, the free sounds and the newest firmware
   in that folder, and the production files of the boards (Gerbers, BOM, CPL) in `Documents\IOcore\Hardware`, with
   a *IOcore PCB files* shortcut in the Start menu.
4. Start **IOcore** from the Start menu.

Your own files go to `Documents\IOcore`: board files in `boards`, sounds for the simulator in `sounds`. An update
(run the new setup) replaces the program and leaves your own files alone.

## Connect a board

1. Plug the board into the PC with the USB cable.
2. At the top, choose the **Port** of the board. It usually says *CH340* or *USB Serial*. Not in the list? Click
   **⟳**. Still nothing? Windows may need the CH340 driver (search for "CH340 driver").
3. Click **Connect**. The program and the board say hello to each other; the state next to it says
   *Connected*.
4. **The first time**, or when the program says the firmware is too old: **Board → Flash firmware…** puts the
   newest firmware on the board. See [Updating the firmware](#updating-the-firmware).
5. Open **Board settings…** and choose the **board type** (IO-Core Basic, Power-Core, Arduino Nano or DCCnext) and a
   **name** for the board.

No board yet? Everything works offline, and **Simulate** shows what a board would do.

## Updating the firmware

![](./images/update-firmware.png)

1. Plug in the board and close other programs that use it (Arduino IDE, serial monitor).
2. **Board → Flash firmware…**
3. **Port:** the board. **Firmware file:** normally already filled in (`IOcore.hex`).
4. **Board type:** *Arduino Uno / Nano (new bootloader)* for the IOcore board and most Nanos. Older or cheaper
   Nanos need *old bootloader*. Not sure? Start with the first one: if the board does not answer, the program
   tries the other one by itself.
5. Click **Flash** and wait 10 to 30 seconds. Do not unplug the board while it is busy.

Your settings on the board are normally kept. To be safe, use **File → Save** first. A failed upload does not
break the board: just try again.

---

# 2. The program

![](./images/gui-elements.png)

| Part | What it does |
|---|---|
| **Open / Save** | Open or save a board file. Your files are in `Documents\IOcore\boards`. |
| **Port / Connect** | Choose the COM port of your board and click **Connect**. Next to it you see the state: *Offline*, *Connected* or *Simulation*. ⟳ looks for ports again. |
| **Read board / Write all** | **Read board** loads what is on the board (it replaces what is on screen). **Write all** puts everything on screen on the board. |
| **Preset** | A ready-made configuration. Choose one and click **Apply**. |
| **Board / Board settings…** | Which board you have and the settings for the whole board. |
| **GUI mode** | Configure, Simulate or Live test, see below. |

The **inputs** are in the left column, the **outputs** in the right column. A line from an input to an output
means: this input drives that output. Click an input or an output to see its settings: the input's settings
open on the left, the output's on the right.

The **(i)** buttons everywhere in the program explain the thing next to them.

## The three modes

| Mode | What you do |
|---|---|
| **● Configure** | Change things. Offline you prepare a board; connected, every change goes to the board at once. |
| **● Simulate** | Your configuration on a pretend board. No board needed. Click the buttons on the inputs and watch the outputs. You cannot change anything here. |
| **● Live test** | The same, but with the real board. It connects by itself. Use this to check your wiring. |

**Tip:** first try it in Simulate. Works? Then write it to the board and check it in Live test.

## Beginner, Advanced, Expert

**View → Beginner / Advanced / Expert** decides how much the program shows you. Can't find something? Choose a
higher level. Switching down never deletes settings.

| Level | Shows |
|---|---|
| **Beginner** | servos, lights, turnout coils, buttons, DCC addresses and simple actions |
| **Advanced** | also light effects, signals, PWM, sound, frog relays, analog inputs, custom values, own wait time per step, interlocking |
| **Expert** | also automatic block signals, sensor inputs, semaphore arms and servo bounce |

## Main menu items

![](./images/File.png)

- **New board (offline)**: start with an empty board, without a board connected.
- **Open configuration / Save / Save as**: your board files.
- **Open example**: opens the file window in the folder with the ready-made examples, such as a level crossing.
  Open one and look how it is made. An example opens as a template: **Save** asks for a new name.
- **Export / Import**: save the outputs, inputs or board settings in a file of their own, or add them from
  another file. See [Reusing parts](#reusing-parts-export-and-import).
- **Open the boards folder**: opens `Documents\IOcore\boards`.

![](./images/Board.png)

- **Connect**, **Read board**, **Write changes**: the same as the buttons. *Write changes* only writes what you
  changed.
- **Revert**: throws away the changes that are not on the board yet.
- **Board settings / Apply a preset**: the same as the buttons.
- **Flash firmware**: puts the newest firmware on the board.
- **Phone remote**: adjust servos with your phone, while you stand at the layout. See below.
- **Set up Bluetooth (HC-05)**: a wireless connection instead of the USB cable. See below.

![](./images/view.png)

- **Beginner / Advanced / Expert**: see above.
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

## Presets

A preset is a ready-made configuration for a common job: *16 servos*, *8 servos + unifrog relay*, *8 double
pulse*, and so on. Choose one in the **Preset** list at the top and click **Apply**. The preset replaces what is
on screen; save your own work first.

## Reusing parts: export and import

Made a nice turnout setup or a level crossing, and you want it on the next board too? You don't have to click it
together again.

**Export** (*File → Export…*)

1. Tick what you want to save: **Outputs**, **Inputs** and / or **Board settings**.
2. Choose a file name. The file is a normal board file, with the names, settings and actions of everything that is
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

## Board settings

![](./images/board-settings.png)

- **Name**: up to 16 letters, stored on the board. The program finds the file of a board by this name, so give
  every board its own name.
- **Board type**: Arduino Nano / Core Power Shield, DCCnext, **IO-Core Basic** or **Power-Core**. It decides which
  pins you can choose and what they can do. On the IOcore boards and a DCCnext the pins are called P1, P2, … like
  on the board (P17 = A6, P18 = A7). On a **Power-Core** P1–P16 are outputs only, P17 is not free (it measures the
  output current) and P18 takes buttons only; there are no servos, no sound, no light effects and no block signals. When you open a
  file with something the board cannot do, the program lists it.
- **Own wait time per action step**: off = every action step waits the same time (*Wait time per step*, 0.3 s by
  default). On = every step has its own wait time, but the board has room for fewer steps.
- **Action interlocking**: what happens when an action starts while another one is still running. *Off* = both run.
  *On* = the second one is ignored. *Automatic* = actions with turnouts run one at a time, actions with only lights
  may run together.
- **Block signals flash at**: how fast flashing block signals blink. 1 Hz = once a second.
- **D0 / D1 as inputs and outputs (no board link)**: see [D0 / D1 as normal pins](#d0--d1-as-normal-pins).
- **Learn the DCC address with the config button** (Advanced level and up): see
  [Learn the DCC address](#learn-the-dcc-address).
- **Roco / Z21 address offset** (Advanced level and up): a Roco or Z21 command station in its factory addressing
  mode counts the accessory addresses 4 off. Tick this and the board adds 4 to every address it receives, so the
  address you type on your throttle is the address of the input. Or set the Z21 to the RCN-213 addressing mode and
  leave this off. The test buttons in the program are not shifted.

## Phone remote

![](./images/phone-remote.png)

Adjust your servos with your phone, standing next to the layout. The phone must be on the same Wi-Fi as the PC.
Scan the code with the camera of your phone and keep the program open. The first time Windows may ask whether the
program may use the network: allow it for private networks.

## Bluetooth (HC-05)

With an HC-05 Bluetooth module you can set up the board without a USB cable.

- **IOcore board:** plug the module into the **Bluetooth socket**. No wiring needed.
- **Arduino Nano:** VCC → 5 V, GND → GND; RXD → D1 through a voltage divider (1 kΩ from D1 to RXD, 2 kΩ from RXD
  to GND); TXD → D0 through a Schottky diode (BAT85 or 1N5819), stripe at the HC-05.

**Setting it up (once):**

1. Hold the button on the HC-05 while you plug in the USB cable. Its LED blinks slowly (every 2 seconds): the
   module is in AT mode.
2. Connect the program over USB.
3. **Board → Set up Bluetooth (HC-05)** and click **Start**. The board sets the module to 115200 baud and the name
   *IOcore-&lt;board name&gt;*. This takes a few seconds.
4. Unplug the board and plug it in again, without holding the button.
5. In the Windows Bluetooth settings, pair *IOcore…* (PIN 1234, or 0000 on some modules). Windows makes a COM
   port for it (sometimes two: use the *outgoing* one). Choose that port in IOcore.

Over Bluetooth the board does not restart when you connect. If the board is already running the layout, press
the **CONFIG** button briefly: then the serial line belongs to the program again for 5 seconds.

While a Bluetooth module is in its socket, the board link input (LINK IN) does not work. Bluetooth is for
setting up, not for running the layout.

---

# 3. Outputs

The most important chapter: the outputs, the things your board can do. A board has **16 outputs**.

![](./images/outputs_explained_1.png)

**Where to connect them:** servos, relay modules and LEDs on the pin header of the IO-Core Basic (TTL, 5V, GND);
coils, bistable relays, lamps and LED strips on the amplified **OUT** terminals of the Power-Core, with their + on
**VCC (+)**. See [the board guide](Board.md#which-board-do-i-need).

## Choosing pins

- Every output gets one or more pins (**A, B, C, D**). A pin that is already used shows red with who uses it. If
  you choose it anyway, the other input or output loses that pin.
- **Not available:** D2 (DCC input and CONFIG button), D13 (the LED) and D0 / D1 (the serial line).
- **PWM pins** (marked **~**) can dim: P1, P3, P4, P7, P8, P9 (D3, D5, D6, D9, D10, D11). While any servo is in
  use, P7 and P8 (D9, D10) cannot dim.
- **P17 / P18 (A6 / A7)** are inputs only.
- A pin of the microcontroller gives only a little current (max. 20 mA): enough for an LED or a servo signal.
  For relays, coils and lamps you need a relay module, a Power-Core or another driver.

## Basic outputs

| Type | What it does | For |
|---|---|---|
| **Single steady** | one pin, on or off | an LED, a lamp, a relay |
| **Single pulse** | one short pulse on one pin | an uncoupler, a single-coil device |
| **Single flashing** | one pin that blinks while switched on | a warning light |
| **Double steady** | two pins: A on and B off, or the other way round | a 3-wire point motor (MTB MP1), a red / green signal, two relays |
| **Double pulse** | two pins, one of them gets a short pulse | coil turnouts (Peco, Roco, Fleischmann): A = one coil, B = the other |
| **Double flashing** | two pins that blink in turn | two warning lights |

**Switch time.** Every pulse and flashing output has its own time. The program shows it in milliseconds.

![](./images/flashTime.png)

- **Coil turnouts:** 100–500 ms. Start with 250 ms. Too short and the turnout does not move; too long and the coil
  gets hot.
- **Flashing lights:** 500 ms on, 500 ms off is a normal warning light.
- **Never use *steady* for a coil:** the coil stays on and burns out.

## Frog relays

Steady and pulse outputs (not flashing) and the servo can also switch relays for the frog of a turnout. The frog
is the metal point where the two rails cross: on a *live frog* turnout it must get the polarity of the route that
is set, or locos stall and cause a short circuit.

![](./images/outputs_explained_frogs.png)

- **None (dead frog):** the frog is plastic (Peco Insulfrog, most set track). Nothing to do.
- **Unifrog (one relay):** one change-over relay connects the frog to the right rail. With a servo it switches
  exactly when the servo passes the middle; with a coil motor at the end of the pulse.
- **Electrofrog (two relays):** relay A is on for *straight*, relay B for *curved*. While the turnout moves both
  are off for a moment (break before make), so there is never a short circuit.
- **Relays switch on LOW:** tick this for relay modules that switch on when their input is LOW (most cheap blue
  modules with an optocoupler). What the relays mean stays the same.

Use a relay **module** (with transistor and diode): a pin of the microcontroller cannot drive a bare relay.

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

## 4-aspect signal

A signal with up to four lamps: **A green, B yellow, C white, D red**. Red (stop) is always on D, also on a 2- or
3-lamp signal. Which aspect it shows is set by your train program (with a DCC extended command) or by an action. A
normal turnout command shows red (curved) or green (straight).

At the top you choose the colours of the lamps. They are only used in the program, so you can see what you are
doing. A lamp can also flash; you set the speed in blinks per second (Hz).

The **Aspect numbers** button opens a small window. Choose for each lamp: on, off, flashing or flashing in counter
phase. The window shows the DCC extended number for that aspect: lamp A = 1, B = 2, C = 4, D = 8, added up
(flashing: 16, 32, 64, 128). Put that number in your train program or in an action.

![](./images/4-aspect-signal.png)

**Wiring:** on the Power-Core, a signal with a **common +**: the common wire on VCC (+), each lamp on its own OUT.
On the IO-Core Basic, a signal with a **common −** on GND and each lamp on its own TTL pin, or a signal with a common +
through the IO-Core Block Addon.

## Servo

The servo output drives one servo motor. Servos are good for turnouts, semaphores, gates, doors and really anything
that has to move... except the trains themselves.

![](./images/servo-explained.png)

- A servo moves between two positions that you set with the sliders: **Position 0 (curved)** and **Position 1
  (straight)**. Tick **Live** and the servo moves along while you slide.
- The **speed** is set in ms per degree; the total time of a move is shown next to it. Higher = slower.
- Position 0 may be larger than position 1: the servo then simply turns the other way.
- A servo also listens to DCC extended commands: then it goes straight to the angle you send (10°–170°). You can
  also do this in an action.
- **Follows a detector (semaphore arm)** (Expert level): the servo follows a sensor input. See
  [Block signals](#block-signals).
- **Bounce** (Expert level): tick *Bounces at position 0* and / or *at position 1*. When the servo reaches that
  position it bounces back a few degrees and settles, like a real semaphore arm that drops onto its stop. Usually
  you tick it for the *stop* position only.
- At power-up a servo stays where it was: it does not sweep.

### Setting servos at the layout

You don't have to run between the PC and the layout.

**With your phone:** see [Phone remote](#phone-remote). Slide **curved** or **straight** and the servo moves
along. The position is saved at once.

**With the CONFIG button and your throttle (no PC needed):**

The IOcore board has a **CONFIG** button. On a bare Nano the config button is a push button from **D2** (the DCC
input) to GND.

1. **Hold the CONFIG button for 2 seconds.** The LED on the board blinks: config mode.
2. **Short press:** the next servo is selected and moves, so you see which one it is.
3. On your throttle, select **loco address 9999**:
   - the **speed knob** moves the servo, the direction button decides which way;
   - **F1** saves the curved position, **F2** the straight position;
   - **F3** moves the servo over (to check), **F4** inverts its frog relays, **F5** selects the next servo.
4. **Hold the button for 2 seconds** again to stop. The LED stays on.

The new positions are stored at once. Connect the program later and it reads them back.

### Learn the DCC address

For a simple decoder, for example eight coil turnouts or servos with one address each, the board can learn its
addresses from your command station. Switch it on in the board settings: **Learn the DCC address with the config
button**. It is off by default; leave it off when the board has actions on DCC addresses or other complex things.

- The inputs that take part are the **toggle** and **absolute** inputs that have a DCC address. An input without a
  DCC address, an action, a sensor or a follow input is skipped. An input that starts without a DCC address stays
  without one.
- The addresses are **consecutive, in input order**: the first input that takes part has the address you learn, the
  next one that address + 1, and so on. In the program you only type the first address; the others follow.
- With this option on, an action cannot have a DCC address. A button still starts it.

To learn: **press the config button twice** (short, not in config mode). The LED flashes twice a second. Now send
any turnout command from your command station: that address is the first one. The LED blinks three times. If
there is no room (the last address would be above 4094) or nothing takes part, the LED goes off for a second and
nothing changes. After 30 seconds without a command, or when you press the button twice again, the board goes back
to normal. The learning command itself switches nothing.

Connect the program afterwards and it reads the new addresses back.

## PWM

PWM makes a lamp or LED strip dim, for example for day and night. Through a motor driver (an H-bridge) PWM also
sets the speed of a motor.

![](./images/PWM.png)

- You set the level (0–255) with DCC extended commands, an action, custom values, or a **knob or joystick** (a
  *follow* input, see [Follow](#follow-a-knob-or-a-joystick)).
- The **fade time** is the time a change from 0 to 255 takes, so a light changes slowly and a motor speeds up and
  slows down gently.
- Only pins marked **~ PWM** can be used. As soon as you use a servo, P7 and P8 (D9, D10) can no longer do PWM.
- **H-bridge pair:** for a motor driver with two inputs. See [Follow](#follow-a-knob-or-a-joystick).

The pins do not all switch equally fast:

| Pins | PWM frequency | Good for |
|---|---|---|
| P1, P9 (D3, D11) | 122 Hz | small motors: more pull at low speed |
| P3, P4 (D5, D6) | 976 Hz | lamps, LED strips |
| P7, P8 (D9, D10) | 490 Hz | lamps (not with a servo in use) |

Below about 100 Hz a lamp flickers; 122 Hz is just above that, but a phone camera may show stripes.

## Sound effect

Plays MP3 files (a bell, an announcement, a whistle) with a **DFPlayer Mini** MP3 player.

**Wiring:**

- **IO-Core Basic and Core Power Shield:** the DFPlayer is already on the board. Connect a small 4–8 Ω speaker to
  the **SPEAKER** terminal. The Power-Core has no sound.
- **Arduino Nano:** DFPlayer RX ← **TX (D1)** of the Nano through a 1 kΩ resistor, VCC → 5 V, GND → GND, a small
  speaker on SPK1 / SPK2 of the DFPlayer.

**SD card:** a folder `MP3` with the files `0001.mp3`, `0002.mp3`, ... The number is the track number. Only MP3.

**In the program:** add one output of type **Sound effect**. It has no settings: whatever starts the sound
chooses the track:

- an **action step** with the track number;
- a **Direct control** input with **Custom values** (for example off = stop, on = track 3). These are ticked by
  themselves when you connect an input to a sound output;
- a **DCC extended** command with the track number.

Track **0 = stop**. Without custom values: on = track 1, off = stop. A track always starts from the beginning,
also when it was already playing.

**Free sounds:** IOcore comes with 15 sounds that you may use and share freely (CC0): level crossing bells, a
station gong, thunder, rain, birds, crickets, church bells, a steam whistle, a diesel horn, a guard's whistle,
welding, a crane and a dog. They are in the `sounds` folder of the program (`C:\Program Files\IOcore\sounds`);
`sounds.txt` says which track is which. Copy the `MP3` folder to the SD card, and the files to
`Documents\IOcore\sounds` to hear them in Simulate.

**Good to know**

- The DFPlayer listens to the serial line, which is also the USB connection. **Sound only plays when no PC is
  connected.** With the program connected the output shows "♪ 3" instead, so you can still see which track would
  play.
- Sound and the board link share the same line: a board uses one of the two.
- In Simulate and Live test the PC plays the track, if you put the same files in `Documents\IOcore\sounds`.

## Board link output

Sends commands to other boards. See [Board link](#board-link-let-boards-work-together).

## Block signal

A signal that sets its own aspect from the track occupancy. See [Block signals](#block-signals).

---

# 4. Inputs

An output does nothing on its own. An input tells it what to do. A board has **16 inputs**, and every input has two
sides: what **triggers** it, and what it **controls**.

```text
trigger                      input                    output
button, switch, sensor  -->  Direct control      -->  one output
DCC address             -->  Action              -->  several outputs, one after another
```

![](./images/inputs_explained.png)

The **function** of an input says what it does with its trigger:

| Function | What it does |
|---|---|
| **Direct control** | drives one output: one button for one turnout |
| **Action** | does several things one after another: one button for "track 3 into the station" |
| **Sensor (occupancy)** | switches nothing itself; block signals and semaphore arms read it |
| **Not in use** | does nothing |

Tip: you do not have to choose first. Dragging an output onto an unused input makes it *Direct control*.

## What triggers an input

An input does nothing until it gets a signal. That signal, the trigger, is a **DCC address**, a **pin**, or both.
Both is useful: your computer program runs the layout through the DCC address, and a small control panel with
buttons on the pins still works for the same turnouts.

Not every function uses every trigger. A *Sensor* has a pin and no DCC address, and a *follow* input (a knob or
a joystick) has a pin and ignores DCC.

### A DCC address

Tick the box and type the accessory address you use on your throttle or in your computer program. When the command
station switches that address, the input reacts.

- A DCC accessory command is either **straight (1)** or **curved (0)**: the green and the red button of a throttle.
  *Direct control* hands this on to its output, *Action* starts its steps (see
  [When does an action start?](#when-does-an-action-start)).
- A command station sends every command a few times. A toggle input and an action take the first one and ignore the
  same address for half a second.
- Two inputs with the same address both react. That can be on purpose (two actions on one address), but usually
  it is a typo.
- Besides straight and curved there is the **DCC extended** command: a number between 0 and 255. It is made for
  signals with more than two aspects, so one address is enough instead of many. *Direct control* hands the number
  on to its output: a signal shows that aspect, a servo goes to that angle, a PWM output to that level, a sound
  output plays that track. For other outputs a number means nothing: use straight and curved. An *Action* has no
  single output, so it ignores the number.

### A pin

A pin can read a **digital** signal: a push button, a toggle switch, or an occupancy detector. One wire goes to the
TTL pin, the other to GND. No resistor needed: the board has a pull-up on every pin. Never connect a button to 5 V
or 12 V.

```text
P7 (TTL) ---[ button ]--- GND
```

A pin can also read a **voltage** (an *analog* input): a light sensor, up to a handful of buttons on one pin, a
knob or a joystick. See [Analog inputs](#analog-inputs).

## Direct control: toggle or absolute

![](./images/inputs_explained_2.png)

Connect an input to an output by drawing a line between them, or choose the output in the list under
**Controls**. Then choose the **behaviour**:

- **Toggle:** every press switches the output over: straight → curved → straight. Use this for a push button. The
  output changes when you press, not when you let go. With DCC, the command sets the state ("straight" = on,
  "curved" = off) and the button switches over from there, so a button and DCC on one input stay in step.
- **Absolute:** the output follows the input, like a light switch. Use this for a toggle switch, or for DCC: the
  command station says "straight" or "curved" and the output does exactly that. With a switch: contact closed =
  state 0 (curved / off), contact open = state 1 (straight / on). A switch that was moved while the power was off
  is followed at start-up.

Not sure? DCC from a throttle or a computer program: **Absolute**. One push button on a panel: **Toggle**.
A push button and DCC on the same input: **Toggle**.

## Custom values

Normally an input switches its output to curved / off (0) or straight / on (1). With **Custom values** each of the
two states sends its own value instead, like an action step:

| Output | Custom value |
|---|---|
| Servo | an angle, for example off = 45°, on = 135° |
| 4-aspect signal | an aspect, chosen lamp by lamp |
| PWM | a brightness, for example off = 20 (dimmed), on = 255 |
| Sound effect | a track; stop (0) stops playing |
| Other outputs | curved or straight per state, for example the other way round |

The two values take two steps of the board's action memory. DCC extended commands still send their own value.

## Analog inputs

P11–P14 (A0–A3) and P17 / P18 (A6 / A7) can also read a **voltage** between 0 V and 5 V: a light sensor (LDR), many
buttons on one pin (a resistor ladder), a knob or a joystick. Set **Read as** to one of the analog choices:

![](./images/analogInputs.png)

| Read as | The input is "pressed" when … | For |
|---|---|---|
| Analog – below a value | the value is below the threshold | a light sensor that sees a train, dusk |
| Analog – above a value | the value is above the threshold | the other way round |
| Analog – at a value | the value is the threshold ±10 | one button of a resistor ladder |
| Analog – follow | (does not switch, see below) | a knob or a joystick |

- The value goes from 0 (0 V) to 1023 (5 V).
- **Live reading** shows the value now. Press **Use this value** and the current value becomes the threshold.
  Theory and practice differ (resistors, cable length): always use the live reading.
- *Below* and *above* switch back 20 points later, so a light never flickers on the edge.
- Several inputs may share one analog pin, for example 8 buttons of one ladder, or a sensor that drives two doors.

### Follow: a knob or a joystick

The fourth way to read an analog pin is **Analog — follow (potentiometer, joystick)**. The input does not switch:
it passes the voltage on to its output, every 50 ms and in proportion.

![](./images/follow-input.png)

- A **PWM** output gets 0–255: the speed of a motor, the brightness of a lamp.
- A **servo** goes to the same part of the way between its two positions, at its own speed.
- A **board link** sends the value on, so a joystick on one board drives a motor or servo on another one.
- Other outputs ignore a follow input. DCC commands to a follow input are ignored: the knob decides.

**Follow** sets which part of the knob counts, and a **dead zone**:

| Follow | 0 … middle (512) … 1023 gives |
|---|---|
| Whole range | 0 … 128 … 255 |
| Upper half | 0 in the lower half, then 0 → 255 from the middle up |
| Lower half | 255 → 0 down to the middle, 0 in the upper half |
| Both halves | 255 … 0 … 255: the distance from the middle |

The dead zone is a band around the middle (for *whole range*: at 0) where the output stays 0, so a joystick that
springs back to the middle really stops.

**A joystick drives a motor** (example *joystick-motor-servo*): a motor driver with two inputs (IN1, IN2) on P1
and P9. Two follow inputs on the same pin P17: *upper half* → the output on IN1, *lower half* → the output on
IN2. Joystick forward: the motor runs one way; back: the other way; in the middle: stop. A fade time on the
outputs makes it start and stop gently. The second axis on P18 drives a crane servo with *whole range*.

![](./images/joystick-canvas.png)

**H-bridge pair.** Set **H-bridge pair** on one of the two PWM outputs and choose the other one (it is set on
both). An output of the pair only starts when the other one is at 0. Pull the joystick from forward straight to
back, and the motor first slows down to a stop (at the fade time), and only then runs the other way, like a real
train. Without it, both bridge inputs are on for a moment: the motor brakes hard against itself.

With a reversing relay instead: one PWM output with *both halves*, and an **Analog — above a value** input
(threshold 512) on the same pin that switches the relay. Keep the fade time at *at once* then: the relay must not
switch while the motor still runs.

**Good to know**

- Wire a knob with **three wires**: the ends to 5V and GND, the wiper to the TTL pin.
- The pull-up resistor on the pin bends the curve a little in the middle. A knob of **1–2 kΩ** stays almost
  straight; with a 10 kΩ joystick, make the dead zone larger.

## Sensor (occupancy)

The last type of input is the sensor or occupancy detector. It does not control an output itself: block signals
and semaphore servos read it, so they know what to do. Apart from the trigger there are no settings.

![](./images/detector-explained.png)

- **Occupied** = the pin is pulled to GND (or the analog condition is true).
- Any input in use counts as a detector, so an **Absolute** input can be a detector *and* switch an output, for
  example a panel LED.

---

# 5. Actions

One of the best features of this board: set an action, a series of steps, each step with its own value and, if
you want, its own wait time.

This lets you make a small program that does anything:

- A level crossing started by a DCC command.
- Actions for turnouts: choose a track with a DCC command or a button, and set up to 16 turnouts.
- An animation for a crane with servos.
- An LED strip with day and night.
- Lights in houses that go on and off one by one.

## Making an action

![](./images/routes_explained.png)

1. Set the **Function** of the input to **Action**.
2. Draw lines from the input to the outputs you want: each line is a step. Or choose an output in the first line
   and click **+ Add step** for the next one.
3. Set the **value** of each step:
   - turnout, light, relay: curved (0) or straight (1);
   - 4-aspect signal: an aspect (click the aspect picker and tick the lamps);
   - servo: curved, straight, or an exact angle between 10° and 170°;
   - PWM: a level 0–255;
   - sound: a track number (0 = stop);
   - board link: an address with curved, straight or a value.
4. Set the **wait time** after each step. Without *Own wait time per action step* every step waits the board's
   fixed time (0.3 s by default).
5. Use ▲ ▼ to change the order and the bin to delete a step. For turnouts the order hardly matters, but for a
   level crossing the order and timing matter a lot.

Up to **16 steps** per action. The same output may appear more than once, for example a servo that first goes to
45° and then to 135°.

![](./images/route-aspect.png)

## When does an action start?

- When the button on the input's pin is **pressed** (not when you let go). A switch starts it when you switch it
  on.
- On a DCC command for the input's address. **Action starts on** chooses which command: *any command*, *straight
  only* or *curved only*. So two actions can share one address: a level crossing on address 50 closes on
  *straight* and opens on *curved*.

**An action always finishes.** Once it has started, it runs to its last step. Triggering it again while it runs
does nothing (a repeating action: see below).

## Repeating an action

Tick **Repeat: start again after the last step** under the steps. After the last step and its wait time the action
starts again from the first step, over and over: a day that runs by itself, a crane that keeps working, a church
bell every quarter of an hour.

- **The pause between two rounds** is the wait time of the last step. To set it, switch on *Own wait time per
  action step* in **Board settings**.
- **Stopping:** trigger the action again (the button, the DCC command). It **finishes the round it is in** and then
  stops, so your outputs always end the way the last step leaves them. Trigger it once more before the end and it
  goes on after all.
- A switch starts it when you switch it on; switching it off does nothing. Switch it off and on again to stop it.
- With **Action interlocking: On** a running action blocks all other actions, and a repeating action keeps running.
  Use *Automatic* or *Off* when you have repeating actions.

## Interlocking

What if you start an action while another one is still running? You choose that in **Board settings → Action
interlocking**:

- **Off**: both actions run at the same time. Fast on a large yard, but if two actions use the same turnout, you
  get a mess.
- **On**: one action at a time; the second one is ignored.
- **Automatic**: actions with turnouts run one at a time, actions with only lights may run together.

## Actions on other boards

An action can also set turnouts and signals on other boards that are linked to this one. Not only straight or
curved, but custom values as well: an aspect on a signal of another board, or a 3-position semaphore. See
[Board link](#board-link-let-boards-work-together).

![](./images/TX-link-route.png)

---

# 6. Advanced features

## Board link: let boards work together

One board with all the buttons, and the turnouts and signals on other boards? Link the boards with two wires.

![](./images/TX-link-output.png)

**Wiring**

- **IOcore board:** **LINK OUT** of the first board goes to **LINK IN** of the second board, two wires, either way
  round. LINK OUT of the second board to LINK IN of the third, and so on. An optocoupler on LINK IN keeps the
  boards apart: no common GND needed. See the wiring diagram of the `controller-board-link` example.
- **A Nano or DCCnext without link terminals:** **TX (D1)** to **RX (D0)** of the next board, and connect the GND
  of all boards. (A DCCnext has no D0 / D1 on its terminals: it cannot be linked.)
- Up to 16 boards after the first one. Do not connect the last board back to the first.
- Keep the wires short: this is for boards close to each other.

**The first board (the one that sends)**

1. Add an output of type **Board link (TX)**.
2. Add an input of type **Action**. Each step to the board link gets:
   - an **address** (#1–#255), and
   - **Curved**, **Straight**, or **Value** (0–255: a signal aspect, a servo angle, a PWM value, a sound track).
3. The **wait time** of each step is also the time between the commands. So the turnouts move one by one.

**Own address:** give the board link output an address, and you can also use it without an action. A direct control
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
- The link uses the same line as the DFPlayer: a board with a sound output cannot send on the board link.
- While a Bluetooth module is in the socket of an IOcore board, LINK IN does not work.

## D0 / D1 as normal pins

Don't need the board link? Tick **D0 / D1 as inputs and outputs (no board link)** in **Board settings**. Without a
PC connected, D0 and D1 are then normal pins. For example: pass an occupancy detector to the next board, with a
Single steady output on D1 and, through an optocoupler, a Sensor input on D0 of the next board. With the PC
connected these two pins belong to the USB connection.

## Block signals

![](./images/blockSignals_explained.png)

A **Block signal** output sets its own aspect from track occupancy, without DCC or an action. You choose:

- **Own block:** the detector input of the block behind the signal;
- **Next block:** the detector input of the block after that, or *none*;
- three **aspects** (any combination of lamps, also flashing): *own block occupied*, *next block occupied* and
  *both free*.

The board looks at the detectors every 50 ms, so the signals are right again straight after power-up. Inputs,
actions and DCC cannot set a block signal.

| Signal | Own block | Next block | Occupied | Next occupied | Free |
|---|---|---|---|---|---|
| Dutch 3-aspect, linked blocks | its block | the next block | red | yellow | green |
| Main signal, blocks not linked | its block | none | red | – | green |
| Distant signal (own output) | the block of the main signal ahead | none | yellow | – | green |

One detector may drive several signals (a main signal and its distant signal).

**Detectors:** use inputs with function **Sensor (occupancy)**: occupied = the pin is pulled to GND (or the analog
condition is true).

**Semaphore signals:** a servo can follow a detector (*Follows a detector (semaphore arm)*): occupied = curved
(stop), free = straight (clear), or swapped with **Swap**.

**Linking boards:** the last signal of a board needs the first block of the next board. Pass that detector on
with D0 / D1 (see above) or through an optocoupler to a free pin, as a Sensor input.

**Wiring:** through the IO-Core Block Addon: it has the detector and a driver for signals with a
common + or a common −. See the [board guide](Board.md#add-on-boards).

---

# 7. Limits

| What | Limit |
|---|---|
| Outputs | 16 |
| Inputs | 16 |
| Steps per action | 16 |
| Action steps on the board in total | about 250 (fixed wait time) or about 150 (own wait time per step) |
| Wait time per step | 0.1 s to about 27 minutes (own wait time per step) |
| Servo angle in an action or DCC command | 10°–170° |
| Board name | 16 letters |
| Boards on one board link | 1 sending + up to 16 |
| Board link addresses | 1–255 |
| Current from one pin | 20 mA (an LED, a servo signal, a relay module input) |

Custom values of an input take two steps of the action memory.

---

# 8. When something doesn't work

| Problem | Try this |
|---|---|
| The port is not in the list | Use a data USB cable (some cables only charge). Click ⟳. A CH340 clone may need the CH340 driver. |
| "Port busy" / can't connect | Close other programs that use the port (Arduino IDE, serial monitor). |
| The program says the firmware is too old | **Board → Flash firmware…** puts the newest version on the board. |
| After a firmware update the board is empty | A new firmware can reset the settings. Open your board file and click **Write all**. |
| Nothing works on the IOcore board | Check the power on **POW** (12–18 V DC). USB alone powers only the microcontroller: servos, outputs and sound need POW. |
| Servos twitch or the board restarts | On a bare Nano: give the servos their own 5 V supply and connect its GND to the GND of the Nano. On the IO-Core Basic: check that no servo is blocked. |
| A coil turnout doesn't throw | Make the pulse longer (start at 250 ms); check the coil supply and the wiring on VCC (+) and OUT. |
| A relay module switches the wrong way round | Frog relays: tick **Relays switch on LOW**. A plain relay: set the module's H / L jumper to **H**. |
| LEDs on the IO-Core Basic are dim or the board restarts | Too many LEDs on at the same time: see the [board guide](Board.md#the-pin-header). |
| No sound | Sound only plays without the PC connected. Check the folder and file names (`MP3/0001.mp3`), the speaker on **SPK**, and on a bare Nano the 1 kΩ resistor. |
| A repeating action does not stop at once | That is on purpose: it finishes its round first. |
| A second action does nothing | Action interlocking is *On* or *Automatic* and another action is still running. |
| The joystick is in the middle, but the motor creeps | Make the dead zone larger, or use a 1–2 kΩ knob (see *Follow*). |
| A button on a resistor ladder triggers the wrong input | Use the live reading and **Use this value** for every button; keep at least ~40 between the values. |
| The board link does nothing | It only works without a PC connected. Check the two wires LINK OUT → LINK IN of the next board (either way round, no common GND needed), the DCC addresses on the receiving board, and that no Bluetooth module is in the socket. |
| A pin shows red | Another input or output uses it, or the pin is not available on this board type. Choose another pin. |

---

# 9. Words used in this manual

| Word | Meaning |
|---|---|
| **Absolute** | the output follows the input, like a light switch |
| **Actuator** | the thing on the layout that does the work: a servo, a coil, a lamp |
| **Common anode / common +** | a signal whose lamps share the + wire |
| **Common cathode / common −** | a signal whose lamps share the − wire |
| **DCC extended** | a DCC command with a number (0–255) instead of straight / curved: an aspect, an angle, a level |
| **DFPlayer** | the small MP3 player that plays the sounds |
| **Electrofrog / unifrog** | live-frog turnouts that need two or one relay for the frog |
| **Firmware** | the program that runs on the board |
| **Interlocking** | only one action at a time (or one turnout action at a time) |
| **OUT / VCC (+)** | the amplified output terminals of the Power-Core and their + |
| **Preset** | a ready-made configuration you can apply in one click |
| **PWM** | switching very fast to make a lamp dim or a motor slower |
| **Action** | a list of steps the board does one after another |
| **Toggle** | every press switches the output over |
| **TTL** | the signal pin of a port on the pin header, 0 V or 5 V |
