# IOcore: everything it can do

One page with all the possibilities, sorted by subject. For each one: what it is, where to read more, and which
tutorial lesson or example shows it. Not sure where to start? Do the [tutorial](Tutorial.md): it goes from a
single coil turnout to signals and joysticks.

| I want to … | Read | Try |
|---|---|---|
| switch turnouts from my command station | [1](#1-turnouts) | [Lesson 1](Tutorial.md#lesson-1-four-coil-turnouts-on-dcc-addresses) |
| switch them with buttons too | [3](#3-triggers-what-starts-an-input) | [Lesson 2](Tutorial.md#lesson-2-add-push-buttons-on-one-pin) |
| use servos for turnouts | [2](#2-servos) | [Lesson 3](Tutorial.md#lesson-3-servo-turnouts) |
| switch the frog (puntstuk) | [1](#1-turnouts), [2](#2-servos) | [Lesson 4](Tutorial.md#lesson-4-frogs-puntstukken) |
| build a signal | [4](#4-signals) | [Lesson 7](Tutorial.md#lesson-7-a-dutch-3-aspect-signal), [Lesson 8](Tutorial.md#lesson-8-an-austrian-main-signal-two-outputs-for-one-aspect) |
| set up a whole track route with one command | [5](#5-actions) | [Lesson 6](Tutorial.md#lesson-6-actions-one-command-many-things) |
| drive a motor or servo with a joystick | [3](#3-triggers-what-starts-an-input) | [Lesson 9](Tutorial.md#lesson-9-a-joystick-and-two-servos-on-one-board) |
| use more than one board | [6](#6-more-than-one-board) | [Lesson 10](Tutorial.md#lesson-10-two-boards-the-board-link) |

## 1. Turnouts

| Part | Output type | Board | Notes |
|---|---|---|---|
| Coil turnout (Peco, Roco, Fleischmann) | **Double pulse**: pin A = one coil, B = the other | Power-Core | 100–500 ms, start with 200–250 ms. Never *steady* on a coil. |
| Servo turnout | **Servo** | IO-Core Basic | see [2](#2-servos) |
| Point motor with 3 wires (MTB MP1) | **Double steady**: COM (+) on VCC (+), the other two wires on two OUTs | Power-Core | |
| Bistable relay, polarity reverser | **Double pulse** | Power-Core | |
| Frog of a live-frog turnout | frog relays on the turnout output | both | **Unifrog** (1 relay) or **Electrofrog** (2 relays, break before make). *Relays switch on LOW* for the usual blue relay modules. |

Every turnout output can have **one DCC address** (a turnout command: *straight* = 1, *curved* = 0) and **one
button** at the same time.

## 2. Servos

Everything a servo output can do:

| Feature | What it does | Level |
|---|---|---|
| **Two end positions** | *curved* and *straight*, set with sliders; **Live** moves the servo along | Beginner |
| **Speed** | ms per degree, so a turnout moves slowly and realistically | Beginner |
| **Reverse** | position 0 larger than position 1 turns the other way | Beginner |
| **Frog relays** | unifrog switches exactly when the servo passes the middle; electrofrog with break before make | Beginner |
| **No sweep at power-up** | the servo stays where it was | – |
| **DCC extended** | goes straight to an angle 10°–170° | Beginner |
| **Custom values** | a button or DCC state sends its own angle instead of curved / straight | Beginner |
| **Action steps** | an exact angle per step: crane, doors, animations | Beginner |
| **Follow a knob or joystick** | the voltage sets the angle, at the servo's own speed | Advanced |
| **Bounce** | bounces back a few degrees at an end, like a semaphore arm falling on its stop | Expert |
| **Semaphore arm follows a detector** | free = arm up, occupied = arm horizontal, no DCC needed | Expert |
| **Set at the layout** | with the **CONFIG** button and loco 9999 (F1–F5), or with the [phone remote](Manual.md#phone-remote) | – |

Read more: [Manual, Servo](Manual.md#servo). Try it: [Lesson 3](Tutorial.md#lesson-3-servo-turnouts),
[Lesson 5](Tutorial.md#lesson-5-more-from-a-servo-angles-bounce-actions).

## 3. Triggers: what starts an input

Every input has a **trigger**: a DCC address, a pin, or both.

| Trigger | Notes |
|---|---|
| **DCC address** | turnout command: *straight* = 1, *curved* = 0. 500 ms lockout after a command. **DCC extended** (0–255) also works on direct control inputs: servo angle, signal aspect, PWM value, sound track. |
| **Digital pin** | push button or switch to GND. Toggle acts on the press. |
| **Analog pin** (A0–A3, A6, A7) | *below*, *above* or *at a value* (a light sensor, **a resistor ladder with 8 buttons on one pin**), or *follow* (knob, joystick). |
| **Sensor** | an occupancy detector for block signals and semaphores |

What an input does with its trigger (its **function**):

| Function | Controls | Behaviour |
|---|---|---|
| **Direct control, Toggle** | one output | every press switches over; DCC sets the state, the button toggles from there |
| **Direct control, Absolute** | one output | the output follows the input, like a light switch |
| **Action** | up to 16 steps | starts on a press, or on DCC *any*, *straight only* or *curved only* |
| **Sensor** | – | read by block signals and semaphore arms |
| **Follow** | one output, in proportion | knob or joystick: motor speed, lamp brightness, servo angle |

Read more: [Manual, Inputs](Manual.md#4-inputs). Try it: [Lesson 2](Tutorial.md#lesson-2-add-push-buttons-on-one-pin).

## 4. Signals

| Signal | Output | What you need |
|---|---|---|
| Light signal with 2 to 4 lamps | **4-aspect signal**: lamp A green, B yellow, C white, **D red** | Power-Core (common +) or IO-Core Basic (common −) |
| One command gives red or green | normal turnout command on the signal | nothing else |
| Any aspect | **DCC extended** with the aspect number (A = 1, B = 2, C = 4, D = 8, flashing 16, 32, 64, 128) or an action step | the **Aspect numbers** window calculates it |
| A signal with more lamps than 4, or two heads | **two (or more) signal outputs** that one action sets together | [Lesson 8](Tutorial.md#lesson-8-an-austrian-main-signal-two-outputs-for-one-aspect) |
| Automatic block signals | **Block signal** output + **Sensor** inputs: red = own block occupied, yellow = next block occupied, green = free | optional Block Addon |
| Semaphore signal | **Servo** that follows a detector, with bounce | [example](examples.md#18-semaphore-signals-that-follow-the-track) |

Read more: [Manual, 4-aspect signal](Manual.md#4-aspect-signal). Try it:
[Lesson 7](Tutorial.md#lesson-7-a-dutch-3-aspect-signal).

## 5. Actions

An **Action** is a list of up to 16 steps. Each step sets one output to a value and then waits.

- **Starts on:** a button press, or a DCC command (*any*, *straight only*, *curved only*). Two actions can share one
  address: straight starts one, curved the other.
- **Values per step:** curved / straight, an angle, a signal aspect, a PWM level, a sound track, a board link
  address with a value.
- **Wait time:** the board's fixed time, or with *Own wait time per action step* a time per step.
- **Always finishes.** Starting it again while it runs does nothing.
- **Repeat:** the action starts again after its last step. Triggering it again stops it after the current round.
- **Interlocking:** *off* (all together), *on* (one action at a time), *automatic* (turnout actions one at a time).

Typical uses: a track route (turnouts + signal), a crane animation, house lights, a day that runs by itself.
Read more: [Manual, Actions](Manual.md#5-actions). Try it: [Lesson 6](Tutorial.md#lesson-6-actions-one-command-many-things).

## 6. More than one board

The **board link** sends commands over two wires to the other boards, which carry them out as if they came from the
command station.

**Which way do I control another board?** There are three ways. Use the first one unless you have a reason not to.

| Way | Use it for | Why |
|---|---|---|
| **An Action** with steps to the board link output (address + curved / straight / value) | almost everything: a button that sets turnouts and signals on several boards | one place to read what happens, and the order and the waits are yours |
| **Own address** on the board link output: a direct control input sends to that one address | **two-position switches** (a panel switch for a turnout on another board) and **follow** (a joystick on one board, a motor or servo on another) | a switch has two states and no press to start an action from |
| **DCC extended** from your command station | an angle or an aspect on a board that has the matching input | the board link is not involved |

If a button triggers something, make it an Action, even for a single turnout: later you add a signal to it and nothing
else changes.

Read more: [Manual, Board link](Manual.md#board-link-let-boards-work-together). Try it:
[Lesson 10](Tutorial.md#lesson-10-two-boards-the-board-link).

## 7. Sound, light and motion

| What | Output |
|---|---|
| Lamp, relay | **Single steady** |
| Warning light | **Single flashing** / **Double flashing** |
| Light effects (swing light, fireplace, TL tube, welder, beacons, …) | **Light effect**, IO-Core Basic |
| Dimmer, motor speed, LED strip colours | **PWM**, with a fade time. **H-bridge pair** for a motor with a reversing driver |
| Sound (DFPlayer) | **Sound effect**: a track per state or step, 0 = stop |
| Day and night with an RGBW strip | PWM outputs + actions on DCC addresses |

## 8. Board settings

| Setting | What it does |
|---|---|
| **Own wait time per action step** | a wait time per step instead of one fixed time |
| **Wait time per step** | the fixed time (0.3 s by default) |
| **Action interlocking** | off, on or automatic |
| **Block signals flash at** | the speed of flashing lamps in a block signal |
| **D0 / D1 as pins** | use the serial pins as normal pins (no board link, no DFPlayer) |
| **Learn the DCC address with the config button** | press CONFIG twice, send any turnout command: the addresses of the board follow, in input order |
| **Roco / Z21 address offset** | for command stations that count addresses 4 higher (Roco / Z21 style): the board adds 4 to every address it receives |

Read more: [Manual, Board settings](Manual.md#board-settings) and [Learn the DCC address](Manual.md#learn-the-dcc-address).

## 9. Limits

16 outputs, 16 inputs, 16 steps per action, and a shared pool of action steps (about 250 with a fixed wait time, about 150 with own wait times).
The full list is in the [Manual, Limits](Manual.md#7-limits). A level crossing detector is a parked idea: see the
[to-do list](TODO.md). Until then, build a crossing with an Action and the [crossing examples](examples.md).

## Where next

- [Tutorial](Tutorial.md): learn it step by step.
- [Examples](examples.md): 21+ recipes and ready-made files (**File → Open example…**).
- [Manual](Manual.md): the full reference.
- [Board guide](Board.md): where the wires go.
