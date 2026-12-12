"""Generate the IOcore example board files (File > Open example) into software/IOcore-Configurator/examples.

    python make_examples.py [out folder]

"""
import json
import sys
from pathlib import Path

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent   # this folder
PINS = [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 17, 18, 19]   # P1-P16 = D3-D12, A0-A5 (D2 = DCC, D13 = LED)
D1 = 1                                                             # TX: board link and DFPlayer
ABOUT = ("IOcore board file. 'board' = settings stored on the board; outputs[i] / inputs[i] = output / input i (0-15). "
         "Pins: 0-13 = D0-D13, 14-19 = A0-A5, 20-21 = A6-A7 (analog input only), null = not used; pin 2 is the DCC input. "
         "Board type: nano (also the Core Power Shield), dccnext, iocore-basic or power-core. "
         "See docs/PROTOCOL.md for data[] per type and docs/Manual.md for how to use the program.")

RED, YELLOW, GREEN, WHITE = "#ef4444", "#facc15", "#22c55e", "#f8fafc"
LAMP_A, LAMP_B, LAMP_C, LAMP_D = 0x01, 0x02, 0x04, 0x08      # aspect: bits 0-3 lamp on, bits 4-7 flashing
# Lamps by convention: A green, B yellow, C white, D red. Red (stop) is always D, also on a signal with fewer
# lamps: on the Block Addon, D also switches the relay that cuts the track in front of the signal.
COLORS = (GREEN, YELLOW, WHITE, RED)


def out(type_="notInUse", a=None, b=None, c=None, d=None, ra=None, rb=None, rc=None, data=(0, 0, 0, 0), name="",
        state=0, lamps=None, effect=None, invert_frog=True):
    o = {"type": type_, "pinA": a, "pinB": b, "pinC": c, "pinD": d,
         "relayA": ra, "relayB": rb, "relayC": rc, "state": state, "data": list(data)}
    if (ra is not None or rb is not None or rc is not None) and invert_frog:
        o["invertFrog"] = True      # the common blue relay modules switch on LOW
    if lamps:
        o["lampColors"] = list(lamps)
    if effect:
        o["effect"] = effect
    if name:
        o["name"] = name
    return o


def inp(type_="notInUse", address=None, pin=None, output=0, route=(), name="", analog=None, values=None):
    i = {"type": type_, "address": address, "pin": pin, "output": output, "route": list(route)}
    if analog:
        i["analog"] = analog
    if values:                      # custom values: [ off / curved, on / straight ]
        i["values"] = [{"value": v, "raw": True} for v in values]
    if name:
        i["name"] = name
    return i


def step(output, value, raw=False, delay=3, address=None):
    s = {"output": output, "value": value, "raw": raw, "delay": delay}
    if address:
        s["address"] = address      # board link: the target address
    return s


BASIC, POWER = "iocore-basic", "power-core"     # board types: IO-Core Basic, Power-Core


def board(name, outputs, inputs, timing=False, interlock="auto", delay=3, type_=BASIC, learn=False):
    assert len(name) <= 16 and len(outputs) <= 16 and len(inputs) <= 16, name
    outputs = outputs + [out() for _ in range(16 - len(outputs))]
    inputs = inputs + [inp() for _ in range(16 - len(inputs))]
    for i, o in enumerate(outputs):
        o["index"] = i
    for i, x in enumerate(inputs):
        x["index"] = i
    settings = {"name": name, "type": type_, "timing": timing, "interlock": interlock, "delay": delay,
                "blockSignalBlinkHz": 1.0}
    if learn:
        settings["learnAddress"] = True       # board setting: the addresses follow each other (learn / sequential)
    return {"format": "IOcore-config", "version": 2, "about": ABOUT, "board": settings,
            "outputs": outputs, "inputs": inputs}


def save(file, cfg):
    (OUT / file).write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(file)


def dcc_inputs(n, first=1, what=None):
    """Absolute inputs on DCC addresses first.., input k drives output k."""
    return [inp("latching", first + k, None, k, name=f"{what} {k + 1} (DCC {first + k})" if what else f"DCC {first + k}")
            for k in range(n)]


# Files of earlier versions that are replaced by the ones below
for old in ("ahob-level-crossing.json", "aki-level-crossing.json", "servo-decoder-electrofrog.json",
            "servo-decoder-unifrog.json", "switch-decoder-16.json", "inputs-routes-8.json",
            "inputs-resistor-ladder-8.json", "day-night-rgbw-sound.json", "tutorial-1-coils-dcc.json",
            "tutorial-2-coils-ladder.json", "tutorial-3-servo-turnouts.json", "tutorial-4-signal-nl.json",
            "tutorial-5-signal-austria.json"):
    (OUT / old).unlink(missing_ok=True)

# ── Decoders: the outputs only. The DCC addresses 1, 2, 3, ... come with the inputs of dcc-inputs-8-sequential or
# dcc-inputs-16-sequential (File > Import): input k drives output k. ──────────────────────────────────────
SERVO = (80, 100, 20, 0)          # curved 80, straight 100, 20 ms per degree
COIL = (20, 0, 0, 0)              # double pulse: 20 x 10 ms = 200 ms per coil

save("relay-decoder-16.json", board("Relays 16",
     [out("singleSteady", PINS[k], name=f"Relay {k + 1}") for k in range(16)], []))

save("servo-decoder-16.json", board("Servos 16",
     [out("servo", PINS[k], data=SERVO, name=f"Turnout {k + 1}") for k in range(16)], []))

# Frog relays sit on following pins after the turnouts, so one relay module takes one row of the TTL header.
# 8 servos on P1-P8, their unifrog relays on P9-P16 (an 8-channel relay module)
save("servo-decoder-8-unifrog.json", board("Servos unifrog",
     [out("servo", PINS[k], rc=PINS[8 + k], data=SERVO, name=f"Turnout {k + 1}") for k in range(8)],
     []))

# 5 servos on P1-P5, electrofrog relays A and B on P6-P15 (an 8- and a 2-channel module); P16 not in use
save("servo-decoder-5-electrofrog.json", board("Servos electro",
     [out("servo", PINS[k], ra=PINS[5 + 2 * k], rb=PINS[6 + 2 * k], data=SERVO, name=f"Turnout {k + 1}")
      for k in range(5)], []))

# Power-Core: 8 coil turnouts (two coils, short pulse), one per terminal. The same file drives 8 bistable relays,
# for example as polarity reversers.
save("coil-decoder-8.json", board("Coils 8",
     [out("doublePulse", PINS[2 * k], PINS[2 * k + 1], data=COIL, name=f"Turnout {k + 1}") for k in range(8)],
     [], type_=POWER))

# Power-Core: 8 point motors with 3 wires (MTB MP1) directly on the outputs: COM (+) on VCC (+), poz1 on OUT A, poz2 on
# OUT B. The voltage may stay on, the motor stops itself at the end of its travel: double steady, not a pulse.
save("mp1-decoder-8.json", board("MP1 8",
     [out("doubleSteady", PINS[2 * k], PINS[2 * k + 1], name=f"Turnout {k + 1} (MP1)") for k in range(8)],
     [], type_=POWER))

# Power-Core: 4 coil turnouts on P1-P8 (coil A, coil B), electrofrog relays A and B on P9-P16: 12 V relays on the
# outputs (coil on VCC (+) and OUT), which switch on when the output is on
save("coil-decoder-4-electrofrog.json", board("Coils electro",
     [out("doublePulse", PINS[2 * k], PINS[2 * k + 1], ra=PINS[8 + 2 * k], rb=PINS[9 + 2 * k], data=COIL,
          name=f"Turnout {k + 1}", invert_frog=False) for k in range(4)], [], type_=POWER))

# Power-Core: 5 coil turnouts on P1-P10, unifrog relays (12 V) on P11-P15; P16 not in use
save("coil-decoder-5-unifrog.json", board("Coils unifrog",
     [out("doublePulse", PINS[2 * k], PINS[2 * k + 1], rc=PINS[10 + k], data=COIL, name=f"Turnout {k + 1}",
          invert_frog=False) for k in range(5)], [], type_=POWER))

# ── Light signals on the Power-Core (common +): a turnout command gives red (curved) or green (straight), DCC
# extended any aspect ──
def signal_pins(pins, used):
    """The next pins on the lamps that are used ("ABD": A, B and D), the others not in use."""
    it = iter(pins)
    return [next(it) if lamp in used else None for lamp in "ABCD"]


def signals(n, used, label):
    outs, w = [], len(used)
    for k in range(n):
        outs.append(out("fourToneSignal", *signal_pins(PINS[w * k: w * k + w], used), data=(LAMP_D, 10, 0, 0),
                        lamps=COLORS, name=f"Signal {k + 1}"))
    ins = [inp("latching", k + 1, None, k, values=(LAMP_D, LAMP_A), name=f"Signal {k + 1} (DCC {k + 1})")
           for k in range(n)]
    return board(label, outs, ins, type_=POWER)


save("signals-8x2-lamps.json", signals(8, "AD", "Signals 2-lamp"))       # A green, D red
save("signals-5x3-lamps.json", signals(5, "ABD", "Signals 3-lamp"))      # A green, B yellow, D red
save("signals-4x4-lamps.json", signals(4, "ABCD", "Signals 4-lamp"))     # A green, B yellow, C white, D red

# ── Day and night with an RGBW strip on the Power-Core (PWM on P1, P3, P4, P7); DCC 101-104 ──────────────────
# Colours after the black-body colour of daylight: dawn ~1500 K (pink-red), morning ~3000 K (warm gold),
# day ~6000 K (white, the W channel), sunset ~1800 K (orange-red), night = dim moonlight blue.
FADE = 30                                           # s for a full change 0 -> 255 (data[1])
R, G, B, W = range(4)


def rgbw(r, g, b, w, wait=0):
    return [step(R, r, True, 0), step(G, g, True, 0), step(B, b, True, 0), step(W, w, True, wait)]


WAIT = FADE * 10                                    # 0.1 s units: wait for the fade before the next colour
dayparts = [
    ("Morning", 101, rgbw(90, 20, 30, 0, WAIT) + rgbw(255, 160, 70, 60)),
    ("Day",     102, rgbw(100, 110, 120, 255)),
    ("Evening", 103, rgbw(255, 100, 10, 30, WAIT) + rgbw(60, 10, 40, 0)),
    ("Night",   104, rgbw(0, 8, 40, 0)),
]
outs = [out("pwm", 3, data=(0, FADE, 0, 0), name="Red"), out("pwm", 5, data=(0, FADE, 0, 0), name="Green"),
        out("pwm", 6, data=(0, FADE, 0, 0), name="Blue"), out("pwm", 9, data=(0, FADE, 0, 0), name="White")]
ins = [inp("route", a, None, route=s, name=f"{n} (DCC {a})") for n, a, s in dayparts]
save("day-night-rgbw.json", board("Day night", outs, ins, timing=True, interlock="on", type_=POWER))

# ── Level crossings: one DCC address, straight = close, curved = open ───────────────────────────────────────
BARRIER = (20, 110, 40, 0)        # curved = barrier down (20), straight = up (110), slow
SWING = (50, 0, 0, 0)             # light effect swing light: each lamp 0.5 s, no pause


def crossing_board(label, address, outs, close, open_):
    ins = [inp("routeStraight", address, None, route=close, name=f"Close (DCC {address} straight)"),
           inp("routeCurved", address, None, route=open_, name=f"Open (DCC {address} curved)")]
    return board(label, outs, ins, timing=True)


# NL AHOB: red lights flash in turn and the bell rings; the half barriers come down with their lights on steady;
# the bell stops when they are down
save("level-crossing-nl-ahob.json", crossing_board("AHOB NL", 50,
     [out("lightEffect", 3, 4, data=SWING, effect="swing", name="Red lights"),
      out("soundEffect", D1, name="Bell (track 1)"),
      out("servo", 5, data=BARRIER, state=1, name="Barrier left"),
      out("servo", 6, data=BARRIER, state=1, name="Barrier right"),
      out("singleSteady", 7, name="Barrier lights")],
     [step(0, 1, delay=0), step(1, 1, True, 40), step(4, 1, delay=0), step(2, 0, delay=5), step(3, 0, delay=40),
      step(1, 0, True, 0)],
     [step(2, 1, delay=5), step(3, 1, delay=40), step(4, 0, delay=0), step(0, 0, delay=0), step(1, 0, True, 0)]))

# NL AKI: red lights and the bell, no barriers
save("level-crossing-nl-aki.json", crossing_board("AKI NL", 51,
     [out("lightEffect", 3, 4, data=SWING, effect="swing", name="Red lights"),
      out("soundEffect", D1, name="Bell (track 1)")],
     [step(0, 1, delay=0), step(1, 1, True, 0)],
     [step(0, 0, delay=0), step(1, 0, True, 0)]))

# DE: Lichtzeichen: yellow first, then steady red; the half barriers follow; no bell
save("level-crossing-de.json", crossing_board("BU Germany", 52,
     [out("singleSteady", 3, name="Yellow light"), out("singleSteady", 4, name="Red light"),
      out("servo", 5, data=BARRIER, state=1, name="Barrier left"),
      out("servo", 6, data=BARRIER, state=1, name="Barrier right")],
     [step(0, 1, delay=30), step(0, 0, delay=0), step(1, 1, delay=50), step(2, 0, delay=5), step(3, 0, delay=0)],
     [step(2, 1, delay=5), step(3, 1, delay=40), step(1, 0, delay=0)]))

# BE: a white light flashes while the crossing is open; closing: red lights in turn and the bell, then the barriers
save("level-crossing-be.json", crossing_board("Overweg BE", 53,
     [out("singleFlashing", 3, data=(50, 0, 0, 0), state=1, name="White light (open)"),
      out("lightEffect", 4, 5, data=SWING, effect="swing", name="Red lights"),
      out("soundEffect", D1, name="Bell (track 1)"),
      out("servo", 6, data=BARRIER, state=1, name="Barrier left"),
      out("servo", 7, data=BARRIER, state=1, name="Barrier right")],
     [step(0, 0, delay=0), step(1, 1, delay=0), step(2, 1, True, 60), step(3, 0, delay=5), step(4, 0, delay=40),
      step(2, 0, True, 0)],
     [step(3, 1, delay=5), step(4, 1, delay=40), step(1, 0, delay=0), step(2, 0, True, 0), step(0, 1, delay=0)]))

# ── Resistor ladders on A6 and A7: 8 buttons each, 1 kOhm steps, 4k7 pull-up to 5 V ──────────────────────────
# Button k connects the pin through k x 1 kOhm to GND: value = 1023 x k / (k + 4.7), rounded to the board's
# step of 8. The board accepts the value +/- 10. Measure your own buttons with Live reading -> Use this value.
LADDER = [round(1023 * k / (k + 4.7) / 8) * 8 for k in range(1, 9)]     # 176 304 400 472 528 576 616 648


def ladder_input(k, address=None, route=()):
    channel, button = (6, k + 1) if k < 8 else (7, k - 7)
    where = f"P{channel + 11} button {button}"     # A6 = P17, A7 = P18
    name = f"Action {k + 1} ({where}" + (f", DCC {address})" if address else ")")
    return inp("route", address, None, route=route, name=name,
               analog={"mode": "at", "channel": channel, "threshold": LADDER[button - 1]})


save("ladder-16-routes-a6-a7.json", board("Ladder actions",
     [out("singleSteady", None, name="Your output")],
     [ladder_input(k, route=[step(0, 1)]) for k in range(16)]))

# ── Parts to import (File > Import): a Button Addon and eight sequential DCC addresses ──────────────────────
# Button Addon: 8 buttons on P17, 1 kOhm steps, 10 kOhm pull-up to 5 V: value = 1023 x k / (k + 10), rounded to the
# board's step of 8. The board on P17 has a pull-up of its own in parallel, so measure your own buttons with
# Live reading -> Use this value. The 8 inputs are actions without steps: fill them in after the import.
LADDER_10K = [round(1023 * k / (k + 10) / 8) * 8 for k in range(1, 9)]


save("ladder-8-button-addon.json", board("Button Addon",
     [],
     [inp("route", None, None, name=f"Button {k + 1} (P17)",
          analog={"mode": "at", "channel": 6, "threshold": LADDER_10K[k]}) for k in range(8)]))

# 8 or 16 absolute inputs on DCC 1-8 / 1-16, input k drives output k: the inputs for the decoder examples (their
# outputs come without inputs). Board setting "learn the address": with the config button you teach the first address
# and the others follow it. Import the inputs together with the board setting.
save("dcc-inputs-8-sequential.json", board("DCC inputs 8", [], dcc_inputs(8), learn=True))
save("dcc-inputs-16-sequential.json", board("DCC inputs 16", [], dcc_inputs(16), learn=True))

# ── Joystick: A6 drives a motor through an H-bridge (IN1 on D3, IN2 on D11), A7 a crane servo ───────────────
# Follow inputs: the voltage sets the output in proportion, every 50 ms. Upper half of A6 -> IN1, lower half
# -> IN2, the middle (dead zone 40) stops the motor. D3 and D11 run their PWM at 122 Hz (timer 2). The two
# outputs are an H-bridge pair: one side only starts once the other is at 0, so the motor never reverses
# while it still runs (with the 1 s fade it slows down first).
def follow(channel, curve, output, name, dead=40):
    return inp("latching", None, None, output=output, name=name,
               analog={"mode": "follow", "channel": channel, "curve": curve, "deadZone": dead})


save("joystick-motor-servo.json", board("Joystick",
     [out("pwm", 3, data=(0, 1, 0x80 | 1, 0), name="Motor forward (IN1)"),     # H-bridge pair with output 1
      out("pwm", 11, data=(0, 1, 0x80 | 0, 0), name="Motor reverse (IN2)"),    # and with output 0
      out("servo", 9, data=(30, 150, 10, 0), name="Crane")],
     [follow(6, "up", 0, "Joystick X forward"),
      follow(6, "down", 1, "Joystick X reverse"),
      follow(7, "full", 2, "Joystick Y crane", dead=0)]))

# ── Controller: 16 routes from the ladders or DCC 201-216, sent to the other boards over the board link ───────
save("controller-board-link.json", board("Controller",
     [out("boardLink", D1, name="Board link (TX)")],
     [ladder_input(k, 201 + k, [step(0, 1, address=1 + k)]) for k in range(16)]))

# ── Block signals ───────────────────────────────────────────────────────────────────────────────────────────
def block_data(occupied, next_occupied, free, own, nxt=None):
    return (occupied, next_occupied, free, own | (own if nxt is None else nxt) << 4)   # next = own: none


def detectors(pins, first=1):
    return [inp("sensor", None, p, name=f"Block {first + k} occupied") for k, p in enumerate(pins)]


# One IO-Core Block Addon per block, on the IDC headers (P1-P5, P6-P10, P11-P15): the five ports of a header are
# lamp A, lamp B, lamp C, lamp D and the detector (SENSOR), so a board has room for 3 blocks.
def addon(k):
    """The pins of the Block Addon on IDC header k (0-2): lamps A, B, C, D and the detector."""
    return PINS[5 * k: 5 * k + 5]


# 3 linked blocks: red = own block occupied, yellow = next block occupied, green = both free.
# Lamps A green, B yellow, D red. Block 4 is the first block of the next board, on A6 (occupied = below 512).
outs = []
for k in range(3):
    a, b, c, d, s = addon(k)
    outs.append(out("blockSignal", a, b, None, d, data=block_data(LAMP_D, LAMP_B, LAMP_A, k, k + 1),
                    lamps=COLORS, name=f"Signal block {k + 1}"))
ins = detectors([addon(k)[4] for k in range(3)]) + [inp("sensor", None, None, name="Block 4 (next board) occupied",
                                                       analog={"mode": "below", "channel": 6, "threshold": 512})]
save("block-signals-3-colour.json", board("Block 3-colour", outs, ins))

# Main signals (A green, D red) with their distant signals (B yellow, C green), blocks not linked:
# the distant signal shows what the main signal ahead shows, from the same detector.
outs = []
for k in range(3):
    a, b, c, d, s = addon(k)
    outs += [out("blockSignal", a, None, None, d, data=block_data(LAMP_D, LAMP_D, LAMP_A, k), lamps=COLORS,
                 name=f"Main signal {k + 1}"),
             out("blockSignal", None, b, c, None, data=block_data(LAMP_B, LAMP_B, LAMP_C, k),
                 lamps=(GREEN, YELLOW, GREEN, RED), name=f"Distant signal {k + 1}")]
save("block-signals-main-distant.json", board("Block main+dist", outs, detectors([addon(k)[4] for k in range(3)])))

# Semaphore signals: a main arm and a distant arm per block on servos; they follow the detector.
# The servos are on the servo connector of the Block Addon (A and B). Occupied = arm horizontal (90 degrees),
# free = 45 degrees up (135).
ARM = 15                                            # ms per degree: a slow, real-looking move
outs = []
for k in range(3):
    a, b, c, d, s = addon(k)
    follows = 0x80 | k                              # data[3]: follows detector input k
    outs += [out("servo", a, data=(90, 135, ARM, follows), name=f"Main arm {k + 1}"),
             out("servo", b, data=(90, 135, ARM, follows), name=f"Distant arm {k + 1}")]
save("block-signals-semaphore.json", board("Semaphores", outs, detectors([addon(k)[4] for k in range(3)])))

# ── A bit of everything on the IO-Core Basic: servo turnouts, a signal, a lamp and a crane, with two routes ─
save("routes-demo.json", board("Actions demo",
     [out("servo", 3, ra=5, rb=6, data=(70, 110, 20, 0), name="Turnout 1 (electrofrog)"),    # relays P3-P5:
      out("servo", 4, rc=7, data=(60, 120, 15, 0), name="Turnout 2 (unifrog)"),         # one 4-channel module
      out("servo", 8, data=SERVO, name="Turnout 3"),
      out("servo", 10, data=SERVO, name="Turnout 4"),
      out("fourToneSignal", 14, None, None, 15, data=(LAMP_D, 10, 0, 0), lamps=COLORS, name="Entry signal"),
      out("singleSteady", 12, name="Platform lamp"),
      out("servo", 18, data=(30, 150, 10, 0), name="Crane")],
     [inp("momentary", 1, 16, 0, name="Turnout 1 button (DCC 1)"),
      inp("latching", 2, None, 1, name="Turnout 2 (DCC 2)"),
      inp("route", 10, 17, route=[step(0, 1), step(1, 0), step(2, 1, delay=5), step(4, LAMP_A, True, 20),
                                  step(6, 45, True, 10), step(6, 135, True)], name="Entry track 1 (DCC 10)"),
      inp("route", 11, None, route=[step(0, 0), step(3, 1), step(4, LAMP_D, True)], name="Back to normal (DCC 11)"),
      inp("latching", 3, None, 5, name="Platform lamp (DCC 3)"),
      inp("momentary", None, 19, 6, name="Crane button")], timing=True))

# ═══ Tutorial files (docs/Tutorial.md): the board as it is at the END of each lesson, to peek at when you are stuck.
# They go to docs/tutorial, not to this folder.
TUT = OUT.parent.parent.parent / "docs" / "tutorial"
TUT.mkdir(exist_ok=True)


def save_tut(file, cfg):
    global OUT
    keep, OUT = OUT, TUT
    save(file, cfg)
    OUT = keep


# Lesson 1: four coil turnouts with DCC addresses 1-4 (Power-Core)
coils = [out("doublePulse", PINS[2 * k], PINS[2 * k + 1], data=COIL, name=f"Turnout {k + 1}") for k in range(4)]
save_tut("lesson-01-coils-dcc.json", board("Lesson 1", list(coils), dcc_inputs(4, what="Turnout"), type_=POWER))

# Lesson 2: the same turnouts, now also with four buttons on one pin (a resistor ladder on A7 = P18). One input per
# turnout holds both triggers: the DCC address and the button. A toggle input: DCC sets the state, the button
# toggles from there.
ins = [inp("momentary", k + 1, None, k, name=f"Turnout {k + 1} (DCC {k + 1}, button {k + 1})",
           analog={"mode": "at", "channel": 7, "threshold": LADDER[k]}) for k in range(4)]
save_tut("lesson-02-coils-ladder.json", board("Lesson 2", list(coils), ins, type_=POWER))

# Lesson 3: three servo turnouts (IO-Core Basic), DCC 1-3, a button for turnout 1 on P11 (A0)
servos3 = [out("servo", 3, data=(80, 100, 20, 0), name="Turnout 1"),
           out("servo", 4, data=(80, 100, 20, 0), name="Turnout 2"),
           out("servo", 5, data=(70, 110, 50, 0), name="Turnout 3 (slow)")]
ins3 = [inp("momentary", 1, 14, 0, name="Turnout 1 (DCC 1, button on P11)"),
        inp("latching", 2, None, 1, name="Turnout 2 (DCC 2)"),
        inp("latching", 3, None, 2, name="Turnout 3 (DCC 3)")]
save_tut("lesson-03-servo-turnouts.json", board("Lesson 3", servos3, ins3))

# Lesson 4: frog relays: a unifrog on turnout 1 (P5), an electrofrog on turnout 2 (P6, P7)
servos4 = [out("servo", 3, rc=7, data=(80, 100, 20, 0), name="Turnout 1 (unifrog)"),
           out("servo", 4, ra=8, rb=9, data=(80, 100, 20, 0), name="Turnout 2 (electrofrog)"),
           out("servo", 5, data=(70, 110, 50, 0), name="Turnout 3 (slow)")]
save_tut("lesson-04-frogs.json", board("Lesson 4", servos4, ins3))

# Lesson 5: a semaphore arm that bounces at its stop, a crane with custom values (and DCC extended angles)
BOUNCE0 = 0x10                                           # data[3] bit 4: bounces at position 0
servos5 = servos4 + [out("servo", 6, data=(90, 135, 15, BOUNCE0), name="Semaphore arm (bounces at stop)"),
                     out("servo", 10, data=(30, 150, 10, 0), name="Crane")]
ins5 = ins3 + [inp("latching", 4, None, 3, name="Semaphore arm (DCC 4)"),
               inp("latching", 5, None, 4, values=(45, 135), name="Crane (DCC 5: 45 / 135, extended 10-170)")]
save_tut("lesson-05-servo-extras.json", board("Lesson 5", servos5, ins5))

# Lesson 6: two actions: the crane out and back (DCC 10) and all turnouts straight (DCC 11)
ins6 = ins5 + [inp("route", 10, None, route=[step(4, 45, True, 30), step(4, 135, True, 30), step(4, 90, True, 0)],
                   name="Crane: out and back (DCC 10)"),
               inp("route", 11, None, route=[step(0, 1, delay=10), step(1, 1, delay=10), step(2, 1)],
                   name="All turnouts straight (DCC 11)")]
save_tut("lesson-06-actions.json", board("Lesson 6", servos5, ins6, timing=True))

# Lesson 7: a Dutch 3-aspect signal (green, yellow, red) and a coil turnout; two actions (Power-Core)
# Signal lamps: A green = 1, B yellow = 2, D red = 8
outs = [out("doublePulse", 3, 4, data=COIL, name="Turnout"),
        out("fourToneSignal", *signal_pins([5, 6, 7], "ABD"), data=(LAMP_D, 10, 0, 0), lamps=COLORS, name="Entry signal")]
ins = [inp("latching", 1, None, 0, name="Turnout (DCC 1)"),
       inp("latching", 2, None, 1, values=(LAMP_D, LAMP_A), name="Signal red / green (DCC 2, extended 2 = yellow)"),
       inp("routeStraight", 10, None, name="Straight ahead (DCC 10 straight)",
           route=[step(1, LAMP_D, True, 5), step(0, 1, delay=10), step(1, LAMP_A, True, 0)]),
       inp("routeCurved", 10, None, name="Diverging (DCC 10 curved)",
           route=[step(1, LAMP_D, True, 5), step(0, 0, delay=10), step(1, LAMP_B, True, 0)])]
save_tut("lesson-07-signal-nl.json", board("Lesson 7", outs, ins, timing=True, type_=POWER))

# Lesson 8: an Austrian main signal (OeBB): more lamps than one 4-lamp signal output has, so two outputs show ONE
# aspect. ASSUMPTION: the lamp assignment follows the terminal list of the Roco Z21 signal decoder (head 1: red,
# green, yellow; head 2: second green, white); check it against the OeBB signal catalogue before you copy it.
# The distant signal (two yellow = Vorsicht, two green = Frei) is a separate output: it belongs to the NEXT main signal.
outs = [out("fourToneSignal", *signal_pins([3, 4, 5], "ABD"), data=(LAMP_D, 10, 0, 0), lamps=COLORS,
            name="Main signal, head 1"),
        out("fourToneSignal", *signal_pins([6, 7], "AC"), data=(0, 10, 0, 0), lamps=COLORS,
            name="Main signal, head 2"),
        out("fourToneSignal", 8, 9, 10, 11, data=(10, 10, 0, 0), lamps=(GREEN, YELLOW, GREEN, YELLOW),
            name="Distant signal")]
ins = [inp("route", 20, None, name="Halt (DCC 20)", route=[step(0, LAMP_D, True, 0), step(1, 0, True, 0)]),
       inp("route", 21, None, name="Frei (DCC 21)", route=[step(0, LAMP_A, True, 0), step(1, 0, True, 0)]),
       inp("route", 22, None, name="Frei mit 40 km/h (DCC 22)", route=[step(0, LAMP_B, True, 0), step(1, 0, True, 0)]),
       inp("route", 23, None, name="Frei mit 60 km/h (DCC 23)", route=[step(0, LAMP_A, True, 0), step(1, LAMP_A, True, 0)]),
       inp("latching", 30, None, 2, values=(LAMP_B | LAMP_D, LAMP_A | LAMP_C), name="Distant: Vorsicht / Frei (DCC 30)")]
save_tut("lesson-08-signal-austria.json", board("Lesson 8", outs, ins, timing=True, type_=POWER))

# Joysticks: two servos (pan and tilt) on A6 and A7
save("joystick-2-servos-pan-tilt.json", board("Pan tilt",
     [out("servo", 3, data=(30, 150, 10, 0), name="Pan"), out("servo", 4, data=(60, 120, 10, 0), name="Tilt")],
     [follow(6, "full", 0, "Joystick X pan", dead=0), follow(7, "full", 1, "Joystick Y tilt", dead=0)]))

# Two servo turnouts on DCC 1 and 2, a joystick on A6 that drives a motor and a joystick on A7 for a crane servo
save("servos-2-turnouts-joystick.json", board("2 servos + stick",
     [out("pwm", 3, data=(0, 1, 0x80 | 1, 0), name="Motor forward (IN1)"),
      out("pwm", 11, data=(0, 1, 0x80 | 0, 0), name="Motor reverse (IN2)"),
      out("servo", 4, data=SERVO, name="Turnout 1"),
      out("servo", 5, data=SERVO, name="Turnout 2"),
      out("servo", 9, data=(30, 150, 10, 0), name="Crane")],
     [follow(6, "up", 0, "Joystick X forward"), follow(6, "down", 1, "Joystick X reverse"),
      inp("latching", 1, None, 2, name="Turnout 1 (DCC 1)"), inp("latching", 2, None, 3, name="Turnout 2 (DCC 2)"),
      follow(7, "full", 4, "Joystick Y crane", dead=0)]))

# Lesson 9: the same two files, as the end of the lesson
save_tut("lesson-09a-joystick-pan-tilt.json", json.loads((OUT / "joystick-2-servos-pan-tilt.json").read_text(encoding="utf-8")))
save_tut("lesson-09b-servos-joystick-motor.json", json.loads((OUT / "servos-2-turnouts-joystick.json").read_text(encoding="utf-8")))

# Lesson 10: the sender (IO-Core Basic) talks over the board link, the receiver is the board of lesson 1.
# Buttons 1-3 on a ladder on A6 (P17): actions with steps to addresses 1-4. A panel switch on P11 sends straight / curved
# to the OWN address of the board link output (4): there are no steps, so no action.
save_tut("lesson-10a-sender.json", board("Lesson 10 send",
     [out("boardLink", D1, data=(4, 0, 0, 0), name="Board link (own address 4)")],
     [inp("route", None, None, route=[step(0, 1, address=1, delay=10), step(0, 1, address=2)],
          name="Button 1 (P17): turnouts 1 and 2 straight",
          analog={"mode": "at", "channel": 6, "threshold": LADDER[0]}),
      inp("route", None, None, route=[step(0, 0, address=1, delay=10), step(0, 0, address=2)],
          name="Button 2 (P17): turnouts 1 and 2 curved", analog={"mode": "at", "channel": 6, "threshold": LADDER[1]}),
      inp("route", None, None, route=[step(0, 1, address=3)], name="Button 3 (P17): turnout 3 straight",
          analog={"mode": "at", "channel": 6, "threshold": LADDER[2]}),
      inp("latching", None, 14, 0, name="Panel switch (P11): turnout 4, own address")], timing=True))
save_tut("lesson-10b-receiver.json", board("Lesson 10 recv", list(coils), dcc_inputs(4, what="Turnout"), type_=POWER))
