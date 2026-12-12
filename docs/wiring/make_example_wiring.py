"""Wiring diagrams for every example file and every tutorial lesson, generated from the board files themselves.

    python docs/wiring/make_example_wiring.py [name ...] [--no-svg]

Reads software/IOcore-Configurator/examples/*.json and docs/tutorial/*.json and writes
docs/wiring/examples/<example>.drawio.svg and docs/wiring/tutorial/<lesson>.drawio.svg (and a .png each):
the real board (IO-Core Basic or Power-Core) with every part the file needs, wired pad by pad. A diagram is
checked against its file: every pin the file uses must have a wire, or the run stops.

A turnout is drawn as one group: the drive (servo, coil motor or MTB MP1) next to the track, with its frog relay
module and the wires from the relay to the rails and the frog. Everything that belongs together sits together;
the wires to the board come in on the left of the group.

Run make_library.py first when a board or a shape changed. --no-svg keeps the plain .drawio files.
"""
import json
import math
import os
import sys

import make_library as L
import make_basic_wiring as B
import make_power_wiring as PW
from make_basic_wiring import (Diagram, StencilShape, SHAPES, ADDON, LANE, V5, GND, SIG, POW_C, SERVO_C,
                               header_wires, stack, power, vflip)

HERE = B.HERE
EXAMPLES = os.path.join(L.REPO, 'software', 'IOcore-Configurator', 'examples')
TUTORIAL = os.path.join(L.REPO, 'docs', 'tutorial')
OUT_EXAMPLES = os.path.join(HERE, 'examples')
OUT_TUTORIAL = os.path.join(HERE, 'tutorial')
B.GAP = 34                                   # room for the labels between the groups
PINS = [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 17, 18, 19]          # P1-P16 = D3-D12, A0-A5
OUT_C, VCC_C = PW.OUT_C, PW.VCC_C
RAIL, FROG, RAIL_A, RAIL_B = '#495057', '#f08c00', '#495057', '#868e96'
LINK_C, DCC_C = '#1971c2', '#7048e8'
BASIC, POWER = B.BASIC, PW.POWER


def pnum(pin):
    """Arduino pin (20 / 21 = A6 / A7) -> P number."""
    return {20: 17, 21: 18}.get(pin) or PINS.index(pin) + 1


# ---------------------------------------------------------------------------
# drawing helpers for the group shapes
# ---------------------------------------------------------------------------
def paste(dst, src, dx, dy):
    """Copy the drawing primitives of src into dst, moved by (dx, dy)."""
    for op in src.ops:
        k = op[0]
        if k == 'poly':
            dst.ops.append((k, [(x + dx, y + dy) for x, y in op[1]]) + op[2:])
        else:                                   # rect, ellipse, text: x and y come first
            dst.ops.append((k, op[1] + dx, op[2] + dy) + op[3:])


class Pen:
    """Draws wires inside a shape; where a wire crosses an earlier one it hops over it."""
    R = 4

    def __init__(self, shape):
        self.s, self.h, self.v = shape, [], []

    def line(self, pts, colour, sw=2):
        out = [pts[0]]
        R = self.R
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if y0 == y1:
                xs = sorted((x for x, ya, yb in self.v if min(ya, yb) < y0 < max(ya, yb)
                             and min(x0, x1) + R < x < max(x0, x1) - R), reverse=x1 < x0)
                for x in xs:
                    d = 1 if x1 > x0 else -1
                    out += [(x - d * R, y0), (x - d * R * .7, y0 - R * .7), (x, y0 - R), (x + d * R * .7, y0 - R * .7),
                            (x + d * R, y0)]
                self.h.append((y0, min(x0, x1), max(x0, x1)))
            else:
                ys = sorted((y for y, xa, xb in self.h if min(xa, xb) < x0 < max(xa, xb)
                             and min(y0, y1) + R < y < max(y0, y1) - R), reverse=y1 < y0)
                for y in ys:
                    d = 1 if y1 > y0 else -1
                    out += [(x0, y - d * R), (x0 + R * .7, y - d * R * .7), (x0 + R, y), (x0 + R * .7, y + d * R * .7),
                            (x0, y + d * R)]
                self.v.append((x0, min(y0, y1), max(y0, y1)))
            out.append((x1, y1))
        self.s.line(out, stroke=colour, sw=sw)

    def dot(self, x, y, colour):
        self.s.circle(x, y, 2.6, fill=colour, stroke=colour)


def dashed(s, p0, p1, colour='#868e96', sw=1.5, dash=7, gap=4):
    (x0, y0), (x1, y1) = p0, p1
    n = math.hypot(x1 - x0, y1 - y0)
    t = 0.0
    while t < n:
        a, b = t / n, min(t + dash, n) / n
        s.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], stroke=colour, sw=sw)
        t += dash + gap


def plain_track(s, ox, oy):
    """A turnout with a plastic (dead) frog, drawn as track: nothing to feed."""
    k = 55.0 / 170
    out = lambda x: 70 + k * (x - 70)
    inn = lambda x: 50 + k * (x - 70)
    for x in range(26, 241, 11):
        s.line([(ox + x, oy + 44), (ox + x, oy + max(76, out(x) + 6))], stroke='#dee2e6', sw=3)
    s.line([(ox + 20, oy + 50), (ox + 240, oy + 50)], stroke=RAIL, sw=3)
    s.line([(ox + 20, oy + 70), (ox + 70, oy + 70), (ox + 240, oy + out(240))], stroke=RAIL, sw=3)
    s.line([(ox + 78, oy + 68), (ox + 240, oy + 70)], stroke=RAIL, sw=3)
    s.line([(ox + 72, oy + 52), (ox + 240, oy + inn(240))], stroke=RAIL, sw=3)


def relay12(n):
    """A 12 V relay (or two) for the Power-Core: the coil on VCC (+) and an OUT, one change-over contact each."""
    s = L.Shape('Relay 12 V, %d change-over' % n, 240, 80 * n,
                'A 12 V relay (or a relay module with 12 V relays). The coil between VCC (+) and an OUT: the relay is '
                'on while the output is on. Every OUT has a flyback diode on the board. Contacts drawn at rest.')
    s.body(20, 0, 220, 80 * n)
    for i in range(1, n + 1):
        y0 = 80 * (i - 1) + 20
        s.rect(96, y0 + 6, 16, 28, fill='#ffffff', stroke=L.INK, sw=1.2)
        s.line([(96, y0 + 10), (112, y0 + 30)], sw=1)
        s.text(104, y0 + 46, 'K%d' % i, size=8, align='center', colour='#868e96')
        s.line([(20, y0 + 8), (96, y0 + 8)], stroke='#868e96')
        s.line([(20, y0 + 32), (96, y0 + 32)], stroke='#868e96')
        s.line([(184, y0), (146, y0), (146, y0 + 10)], stroke='#868e96')
        s.line([(184, y0 + 40), (146, y0 + 40), (146, y0 + 30)], stroke='#868e96')
        s.line([(184, y0 + 20), (172, y0 + 20)], stroke='#868e96')
        s.circle(146, y0 + 12, 2, fill='#ffffff')
        s.circle(146, y0 + 28, 2, fill='#ffffff')
        s.line([(172, y0 + 20), (148, y0 + 29)], sw=1.5)
        s.circle(172, y0 + 20, 2, fill=L.INK)
        s.pin('coil + %d' % i, 'L', y0 + 8, '+')
        s.pin('coil - %d' % i, 'L', y0 + 32, '−')
        s.pin('NO%d' % i, 'R', y0)
        s.pin('COM%d' % i, 'R', y0 + 20)
        s.pin('NC%d' % i, 'R', y0 + 40)
    return s


def mp1_motor():
    s = L.Shape('Point motor MTB MP1 (3 wires)', 160, 80,
                'MTB MP1: COM (+) and one wire per position (poz1, poz2). The voltage may stay on: the motor stops '
                'itself at the end of its travel. 8-16 V, about 150 mA while it moves.')
    s.body(20, 0, 160, 80)
    L.motor_icon(s, 100, 36)
    s.text(100, 66, 'MTB MP1', size=9, align='center', colour='#495057')
    s.pin('A', 'L', 12, 'poz1')
    s.pin('COM', 'L', 40, 'COM (+)')
    s.pin('B', 'L', 68, 'poz2')
    return s


DRIVES = {'servo': SHAPES['Servo (cable left)'], 'coil': SHAPES['Coil turnout motor (wired left)'], 'mp1': mp1_motor()}
RELAY5 = {1: SHAPES['Relay module 1-channel (5 V)'], 2: SHAPES['Relay module 2-channel (5 V)']}
RELAY12 = {1: relay12(1), 2: relay12(2)}
_TURNOUT_CACHE = {}


def turnout_group(drive, frog):
    """One shape for a turnout: drive, track and (for a live frog) the frog relay with its wires.

    drive: servo / coil / mp1. frog: none / uni (one relay) / electro (two relays).
    Pins, all on the left: the drive's own, then the relay's (R ...)."""
    key = (drive, frog)
    if key in _TURNOUT_CACHE:
        return _TURNOUT_CACHE[key]
    src = DRIVES[drive]
    live = frog != 'none'
    rx = 330 if live else 230                                   # x of the track
    n = {'none': 0, 'uni': 1, 'electro': 2}[frog]
    w, h = rx + 270, max(165 if live else 150, (100 + 80 * n) if live else 80)
    title = 'Turnout: %s%s' % ({'servo': 'servo', 'coil': 'coil motor', 'mp1': 'MTB MP1'}[drive],
                               {'none': '', 'uni': ', unifrog relay', 'electro': ', electrofrog relays'}[frog])
    note = ('The drive (left) moves the points; the dashed line is the linkage. ' + (
        'Plastic frog: nothing to feed.' if not live else
        'Live frog: the relay gives the frog the polarity of the route that is set (COM = frog).'))
    s = L.Shape(title, w, h, note)
    pen = Pen(s)
    paste(s, src, 0, 0)
    for name, x, y in src.pins:
        s.pins.append((name, x, y))
    ty_link = 58
    if not live:
        plain_track(s, rx, 0)
        dashed(s, (160, 40), (rx + 75, ty_link))
        s.text(215, 66, 'linkage', size=9, align='center', colour='#868e96')
        _TURNOUT_CACHE[key] = s
        return s
    paste(s, L.turnout('right', True), rx, 0)
    dashed(s, (160, 40), (rx + 75, ty_link))
    s.text(215, 66, 'linkage', size=9, align='center', colour='#868e96')
    relays = RELAY5 if drive == 'servo' else RELAY12
    paste(s, relays[n], 0, 100)
    A, Bp, F = (rx, 20), (rx, 135), (rx, 150)                       # the feeders of the track drawing
    pins = {1: ['GND', 'IN', 'VCC'], 2: ['GND', 'IN A', 'IN B', 'VCC']}[n] if drive == 'servo' else None
    if drive == 'servo':
        ys = {1: [20, 40, 60], 2: [20, 40, 60, 80]}[n]
        for nm, y in zip(pins, ys):
            s.pins.append(('R ' + nm, 0, 100 + y))
    else:
        for i in range(1, n + 1):
            y0 = 80 * (i - 1) + 20
            s.pins.append(('R+ %d' % i if n > 1 else 'R+', 0, 100 + y0 + 8))
            s.pins.append(('R- %d' % i if n > 1 else 'R-', 0, 100 + y0 + 32))
    if n == 1:
        no, com, nc = (240, 120), (240, 140), (240, 160)
        pen.line([no, (255, 120), (255, 20), A], RAIL_A)
        pen.line([nc, (270, 160), (270, 135), Bp], RAIL_B)
        pen.line([com, (285, 140), (285, 150), F], FROG)
    else:
        pen.line([(240, 120), (252, 120), (252, 20), A], RAIL_A)                  # NO of relay A -> rail A
        pen.line([(240, 200), (264, 200), (264, 135), Bp], RAIL_B)                # NO of relay B -> rail B
        pen.line([(240, 140), (288, 140), (288, 150), F], FROG)                   # COM of relay A -> frog
        pen.line([(240, 220), (300, 220), (300, 150)], FROG)                      # COM of relay B -> frog
        pen.dot(300, 150, FROG)
    _TURNOUT_CACHE[key] = s
    return s


def motor_group():
    """A DRV8871 motor driver with its own motor supply and the motor: the logic pins on the left."""
    key = ('motor',)
    if key in _TURNOUT_CACHE:
        return _TURNOUT_CACHE[key]
    drv = SHAPES['Motor driver DRV8871']
    sup = SHAPES['12 V DC power supply'].mirrored('Motor supply (wires left)')
    mot = SHAPES['DC motor']
    s = L.Shape('Motor on a DRV8871', 520, 240,
                'The motor driver gets its own supply (VM and GND), 8-45 V, as the motor needs. IN1 and IN2 come '
                'from two board pins; GND (logic) goes to the board GND. The motor (or the track of an analog '
                'train) is on OUT1 and OUT2.')
    pen = Pen(s)
    paste(s, drv, 0, 0)
    for name, x, y in drv.pins:
        if x == 0:
            s.pins.append((name, x, y))
    paste(s, sup, 280, 0)
    paste(s, mot, 280, 120)
    pen.line([(200, 20), (280, 20)], V5)                           # VM -> supply +
    pen.line([(200, 40), (280, 40)], GND)                          # GND -> supply -
    pen.line([(200, 60), (240, 60), (240, 150), (280, 150)], '#e8590c')       # OUT1 -> motor
    pen.line([(200, 80), (225, 80), (225, 200), (440, 200), (440, 150), (420, 150)], '#e8590c')   # OUT2 -> motor
    s.text(350, 100, 'motor supply', size=9, align='center', colour='#868e96')
    _TURNOUT_CACHE[key] = s
    return s


def button_shape(title='Push button (wires left)', toggle=False):
    s = L.Shape(title, 140, 60, 'A push button or a switch between the pin and GND.')
    s.body(20, 0, 140, 60)
    L.switch_icon(s, 66, 110, 36, push=not toggle)
    s.line([(20, 20), (46, 20), (46, 36), (64, 36)], stroke='#868e96')
    s.line([(20, 40), (130, 40), (130, 36), (112, 36)], stroke='#868e96')
    s.pin('1', 'L', 20, '1')
    s.pin('2', 'L', 40, '2')
    return s


def next_board():
    s = L.Shape('Next board (LINK IN)', 160, 60,
                'The next IOcore board on the board link: LINK OUT (TX, +5V) of this board to its LINK IN, two wires, '
                'either way round (AC optocoupler); the boards need no common GND.')
    s.body(0, 0, 140, 60)
    s.text(36, 24, 'next', size=10, align='center', bold=True)
    s.text(36, 38, 'board', size=10, align='center', bold=True)
    s.pin('IN 1', 'R', 20, 'LINK IN')
    s.pin('IN 2', 'R', 40, 'LINK IN')
    return s


def previous_board():
    s = L.Shape('Previous board (LINK OUT)', 160, 60,
                'The sending board: its LINK OUT (TX, +5V) to LINK IN of this board, two wires, either way round.')
    s.body(0, 0, 140, 60)
    s.text(36, 24, 'sending', size=10, align='center', bold=True)
    s.text(36, 38, 'board', size=10, align='center', bold=True)
    s.pin('OUT 1', 'R', 20, 'LINK OUT')
    s.pin('OUT 2', 'R', 40, 'LINK OUT')
    return s


def signal_shape(lamps, distant=False):
    """A light signal with a common +, from the lamp letters used (A green, B yellow, C white, D red)."""
    if distant:
        return SHAPES['Distant signal DE Vr (2 yellow, 2 green)']
    colours = {'A': 'green', 'B': 'yellow', 'C': 'white', 'D': 'red'}
    name = ' / '.join(colours[c] for c in lamps)
    key = ('signal', lamps)
    if key not in _TURNOUT_CACHE:
        n = len(lamps)
        ls = [(colours[c], colours[c], colours[c], (150, 28 + 20 * i)) for i, c in enumerate(lamps)]
        _TURNOUT_CACHE[key] = L.light_signal('Signal %s' % name, ls, L.SIGNAL_NOTE, (136, 14, 28, 20 * (n - 1) + 28))
    return _TURNOUT_CACHE[key]


# ---------------------------------------------------------------------------
# the IO-Core Block Addon with what hangs on it
# ---------------------------------------------------------------------------
CABLE_C = '#495057'
COLOUR_NAMES = {'#22c55e': 'green', '#facc15': 'yellow', '#f8fafc': 'white', '#ef4444': 'red'}
J3_ROWS = ['VCC', 'A', 'B', 'C', 'D', 'GND']                    # signal terminals (J3), top to bottom
J2_ROWS = ['A', 'B', '+5V', '+5V', 'GND', 'GND']                # servo header (J2), pin 1 to 6
IDC_ROWS = ['GND', 'A', 'B', 'GND', 'C', 'D', 'SENSOR', '+5V', 'GND', 'VCC']      # IDC header (J4), pin 1 to 10
HA = 330                                                        # height of the Addon box in the group
_BLOCK_CACHE = {}


def block_signal_shape(letters, colours):
    """A light signal (common +) with the lamps of the given letters in the given colours."""
    key = ('bsignal', letters, colours)
    if key not in _BLOCK_CACHE:
        ls = [(c, colours[i], colours[i], (150, 28 + 20 * i)) for i, c in enumerate(letters)]
        name = ' / '.join(colours)
        _BLOCK_CACHE[key] = L.light_signal('Signal %s (Block Addon)' % name, ls, L.SIGNAL_NOTE,
                                           (136, 14, 28, 20 * (len(letters) - 1) + 28))
    return _BLOCK_CACHE[key]


def block_group(signals, servos):
    """One block: the Block Addon, what is on its signal terminals or servo header, and the track.

    signals: [(letters, colours)] light signals on the signal terminals (J3); servos: [(letter, label)] servos on
    the servo header (J2). One pin, 'IDC': the end of the flat cable that goes to the IDC header of the board."""
    key = ('block', tuple(signals), tuple(servos))
    if key in _BLOCK_CACHE:
        return _BLOCK_CACHE[key]
    W, TOP = 880, HA
    sigs = [block_signal_shape(l, c) for l, c in signals]
    h = TOP + 150
    what = ' + '.join('%s signal %s' % (''.join(l), '/'.join(c)) for l, c in signals) + ', '.join(lb for _, lb in servos)
    s = L.Shape('IO-Core Block Addon: %s' % what, W, h,
                'The IO-Core Block Addon on a 10-way flat cable from an IDC header of the IO-Core Basic (pin 1 to pin 1). '
                'Lamp D also switches the relay in front of the signal; lamp B the slow relay. The track feed runs '
                'through the detector: FAST and SLOW are tied together here, BREAK goes to the block, STOP to the '
                'stop section in front of the signal.')
    pen = Pen(s)
    s.rect(20, 0, 260, HA, fill='#e9ecef', stroke=L.INK, sw=1.5, r=6)
    s.text(150, 14, 'IO-Core Block Addon', size=11, align='center', bold=True)
    # J4: the flat cable
    s.text(30, 34, 'IDC cable (J4)', size=8, colour='#868e96')
    for i, nm in enumerate(IDC_ROWS):
        s.text(30, 52 + 17 * i, '%d  %s' % (i + 1, nm), size=8)
    s.line([(0, 150), (20, 150)], stroke=CABLE_C, sw=7)
    s.circle(3, 150, 3, fill=CABLE_C, stroke=CABLE_C)
    s.pins.append(('IDC', 0, 150))
    # J3: signal terminals
    s.text(268, 22, 'signal (J3)', size=8, align='right', colour='#868e96')
    j3 = {}
    for i, nm in enumerate(J3_ROWS):
        y = 40 + 20 * i
        s.text(268, y, nm, size=8, align='right')
        s.circle(280, y, 3, fill='#ffffff', stroke=L.INK, sw=1.2)
        j3[nm] = y
    # J2: servo header
    s.text(268, 168, 'servo (J2)', size=8, align='right', colour='#868e96')
    j2 = []
    for i, nm in enumerate(J2_ROWS):
        y = 190 + 20 * i
        s.text(268, y, '%d  %s' % (i + 1, nm), size=8, align='right')
        s.circle(280, y, 3, fill='#ffffff', stroke=L.INK, sw=1.2)
        j2.append(y)
    # J5: the track terminals on the bottom edge
    tx = {'SLOW': 60, 'FAST': 110, 'BREAK': 190, 'STOP': 240}
    s.text(150, HA - 40, 'track (J5)', size=8, align='center', colour='#868e96')
    for nm, x in tx.items():
        s.text(x, HA - 18, nm, size=8, align='center')
        s.circle(x, HA, 3, fill='#ffffff', stroke=L.INK, sw=1.2)
    # the signals
    n = 0
    oy = 0
    for (letters, colours), sig in zip(signals, sigs):
        paste(s, sig, 340, oy)
        pen.line([(280, j3['VCC']), (296 + 8 * n, j3['VCC']), (296 + 8 * n, oy + 20), (340, oy + 20)], VCC_C)
        n += 1
        for i, c in enumerate(letters):
            pen.line([(280, j3[c]), (296 + 8 * n, j3[c]), (296 + 8 * n, oy + 40 + 20 * i), (340, oy + 40 + 20 * i)], OUT_C)
            n += 1
        oy += sig.h + 12
    # the servos: cable A + 5V + GND on the first column of the header, B on the second
    sv = SHAPES['Servo (cable left)']
    oy = 170
    for k, (letter, label) in enumerate(servos):
        paste(s, sv, 340, oy)
        s.text(370, oy - 8, label, size=9, colour='#495057')
        cols = (SERVO_C['SIG'], SERVO_C['+5V'], SERVO_C['GND'])
        rows = (j2[k], j2[2 + k], j2[4 + k])
        for i, (y, col) in enumerate(zip(rows, cols)):
            pen.line([(280, y), (296 + 8 * n, y), (296 + 8 * n, oy + 20 + 20 * i), (340, oy + 20 + 20 * i)], col)
            n += 1
        oy += 100
    # the track
    ty = TOP
    r1, r2 = ty + 115, ty + 85                                     # the far rail and the rail through the Addon
    for x in range(310, 850, 14):
        s.line([(x, r2 - 12), (x, r1 + 12)], stroke='#dee2e6', sw=4)
    s.line([(150, r1), (860, r1)], stroke=RAIL, sw=3)               # far rail: feed K straight on
    s.line([(300, r2), (590, r2)], stroke=RAIL, sw=3)               # block rail, from BREAK
    s.line([(612, r2), (860, r2)], stroke=RAIL, sw=3)               # stop section rail, from STOP
    s.text(600, r2 - 22, 'gap', size=8, align='center', colour='#868e96')
    s.text(445, r1 + 26, 'block (detected)', size=9, align='center', colour='#495057')
    s.text(735, r1 + 26, 'stop section (dead at red)', size=9, align='center', colour='#495057')
    s.rect(20, r2 - 10, 130, 50, fill='#ffffff', stroke=L.INK, sw=1.5, r=5)
    s.text(85, r2 + 15, 'Track feed (DCC or DC)', size=8, align='center')
    s.circle(150, r2, 3, fill=DCC_C, stroke=DCC_C)
    s.circle(150, r1, 3, fill=DCC_C, stroke=DCC_C)
    s.text(140, r2 + 10, 'J', size=8, align='right')
    s.text(140, r1 - 10, 'K', size=8, align='right')
    pen.line([(150, r2), (172, r2), (172, TOP + 34), (tx['FAST'], TOP + 34), (tx['FAST'], TOP)], DCC_C)
    pen.line([(tx['SLOW'], TOP), (tx['SLOW'], TOP + 20), (tx['FAST'], TOP + 20)], DCC_C)
    pen.dot(tx['FAST'], TOP + 20, DCC_C)
    pen.line([(tx['BREAK'], TOP), (tx['BREAK'], r2 - 25), (300, r2 - 25), (300, r2)], RAIL_A)
    pen.line([(tx['STOP'], TOP), (tx['STOP'], TOP + 45), (640, TOP + 45), (640, r2)], RAIL_B)
    pen.dot(640, r2, RAIL_B)
    _BLOCK_CACHE[key] = s
    return s


def block_units(bd):
    """The block signal examples: one Block Addon per IDC header; its lamps (or servos) and detector are fixed
    on the five ports of the header: A, B, C, D, SENSOR."""
    cfg = bd.cfg
    outs = [o for o in cfg['outputs'] if o['type'] != 'notInUse']
    ins = [i for i in cfg['inputs'] if i['type'] != 'notInUse']
    heads = {}
    for o in outs:
        nm = o.get('name', '')
        if o['type'] == 'blockSignal':
            ls = lamps_of(o)
            letters = ''.join(c for c, _ in ls)
            colours = tuple(COLOUR_NAMES[o['lampColors']['ABCD'.index(c)]] for c in letters)
            k = (pnum(ls[0][1]) - 1) // 5
            for c, pin in ls:
                if pnum(pin) != 5 * k + 1 + 'ABCD'.index(c):
                    raise SystemExit('%s: lamp %s of "%s" must be on P%d (Block Addon)' % (bd.name, c, nm, 5 * k + 1 + 'ABCD'.index(c)))
                bd.used.add(pnum(pin))
            heads.setdefault(k, {'signals': [], 'servos': []})['signals'].append((letters, colours))
        elif o['type'] == 'servo':
            p = pnum(o['pinA'])
            k, idx = (p - 1) // 5, (p - 1) % 5
            if idx > 1:
                raise SystemExit('%s: servo "%s" must be on lamp A or B of a Block Addon' % (bd.name, nm))
            bd.used.add(p)
            heads.setdefault(k, {'signals': [], 'servos': []})['servos'].append(('AB'[idx], nm))
        else:
            raise SystemExit('%s: %s is not drawn on a Block Addon' % (bd.name, o['type']))
    rest = []
    for i in ins:
        p = pnum(i['pin']) if i.get('pin') is not None else None
        if i['type'] == 'sensor' and p is not None and p % 5 == 0 and (p - 1) // 5 in heads:
            bd.used.add(p)
        else:
            rest.append(i)
    for k, hd in sorted(heads.items()):
        hd['servos'].sort()
        shape = block_group(hd['signals'], hd['servos'])
        first, last = 5 * k + 1, 5 * k + 5
        pad = 'IDC P%d-P%d pin 1 (GND)' % (first, last)
        what = 'signal' if hd['signals'] else 'semaphore arms'
        bd.units.append(Unit(StencilShape(shape), 'Block Addon on IDC P%d-P%d (%s, detector on P%d)' % (first, last, what, last),
                             [(pad, 'IDC', CABLE_C)], first))
    ladders, follow, extra = collect_inputs(bd, rest)
    for kind, p, nm in extra:
        bd.units.append(Unit(StencilShape(SHAPES['Occupancy detector']), 'Detector of the first block of the next board (P%d)' % p,
                             [('P%d TTL' % p, 'OUT', SIG), ('P%d GND' % p, 'GND', GND), ('P%d 5V' % p, 'V+', V5)], p))


# ---------------------------------------------------------------------------
# units: a shape (or a group of shapes) with its board wires
# ---------------------------------------------------------------------------
class Unit:
    def __init__(self, shape, label, wires, key):
        self.shape, self.label, self.wires, self.key = shape, label, wires, key
        self.h = shape.h


class Ladder:
    """A Button Addon with its buttons, on P17 or P18 (the wires come in from above, as in the Button Addon diagram)."""

    def __init__(self, port, buttons, key):
        self.port, self.nb, self.key = port, buttons, key
        self.btn = StencilShape(SHAPES['Push button (vertical)'])
        self.h = ADDON.h + 30 + self.btn.h + 40

    def place(self, d, x, top):
        a = d.add(B.ADDON, 'Button Addon on P%d' % self.port, x, top, label_right=True)
        conns = []
        lvl = {'OUT (P17/P18)': top - 12, '+5V': top - 24, 'GND': top - 36}
        for pad, pin, col in (('P%d TTL' % self.port, 'OUT (P17/P18)', SIG), ('P%d 5V' % self.port, '+5V', V5),
                              ('P%d GND' % self.port, 'GND', GND)):
            conns.append((pad, a, pin, col, lvl[pin]))
        bus = top + ADDON.h + 30 + self.btn.h + 16
        cx, cy = a.at('COM right')
        for i in range(1, self.nb + 1):
            px, py = a.at('Button %d' % i)
            s = d.add(self.btn, '', px - self.btn.w * self.btn.pins['1'][0],
                      top + ADDON.h + 30)
            d.wire(a, 'Button %d' % i, s, '1', SIG)
            bx, by = s.at('2')
            d.wire(s, '2', a, 'COM right', GND, [(bx, bus), (cx, bus)])
        return conns


def lamp_name(o, letter):
    return {'A': 'green', 'B': 'yellow', 'C': 'white', 'D': 'red'}[letter]


# ---------------------------------------------------------------------------
# reading a board file
# ---------------------------------------------------------------------------
def frog_of(o):
    if o.get('relayA') is not None and o.get('relayB') is not None:
        return 'electro', [o['relayA'], o['relayB']]
    if o.get('relayC') is not None:
        return 'uni', [o['relayC']]
    return 'none', []


def lamps_of(o):
    return [(c, o['pin' + c]) for c in 'ABCD' if o.get('pin' + c) is not None]


class Build:
    """Everything one diagram needs, collected from a board file."""

    def __init__(self, cfg, name, opts):
        self.cfg, self.name, self.opts = cfg, name, opts
        self.board = cfg['board']['type']
        self.units, self.notes = [], []
        self.left = []                        # parts left of the board: (shape, label, [(pin, pad, colour)])
        self.dcc = False
        self.used = set()                     # P numbers the file uses: each one needs a wire
        self.low = False


def collect_inputs(bd, ins):
    """Inputs with a pin or an analog channel become buttons, detectors, joystick, ladders."""
    ladders, follow, extra = {}, {}, []
    if not ins:
        bd.dcc = True               # outputs only (the decoder examples): the DCC inputs are imported separately
    for i in ins:
        a = i.get('analog')
        if i.get('address') is not None:
            bd.dcc = True
        if a:
            port = 17 if a['channel'] == 6 else 18
            bd.used.add(port)
            if a['mode'] == 'at':
                ladders[port] = ladders.get(port, 0) + 1
            elif a['mode'] == 'follow':
                follow[a['channel']] = port
            else:
                extra.append(('detector', port, i.get('name', 'Detector')))
        elif i.get('pin') is not None:
            p = pnum(i['pin'])
            bd.used.add(p)
            if i['type'] == 'sensor':
                extra.append(('detector', p, i.get('name', 'Detector')))
            elif i['type'] == 'latching':
                extra.append(('switch', p, i.get('name', 'Switch')))
            else:
                extra.append(('button', p, i.get('name', 'Button')))
    return ladders, follow, extra


def basic_units(bd):
    cfg = bd.cfg
    outs = [o for o in cfg['outputs'] if o['type'] != 'notInUse']
    ins = [i for i in cfg['inputs'] if i['type'] != 'notInUse']
    motor = {}
    for o in outs:
        t, nm = o['type'], o.get('name', '')
        lab = lambda *ps: '%s (%s)' % (nm, ', '.join('P%d' % p for p in ps))
        if t == 'servo':
            p = pnum(o['pinA'])
            bd.used.add(p)
            frog, rl = frog_of(o)
            if o.get('invertFrog') and rl:
                bd.low = True
            wires = [('P%d TTL' % p, 'SIG', SERVO_C['SIG']), ('P%d 5V' % p, '+5V', SERVO_C['+5V']),
                     ('P%d GND' % p, 'GND', SERVO_C['GND'])]
            if nm.startswith('Turnout') or frog != 'none':
                shape = turnout_group('servo', frog)
                rp = [pnum(r) for r in rl]
                bd.used.update(rp)
                if frog == 'uni':
                    wires += [('P%d GND' % rp[0], 'R GND', GND), ('P%d TTL' % rp[0], 'R IN', SIG),
                              ('P%d 5V' % rp[0], 'R VCC', V5)]
                elif frog == 'electro':
                    wires += [('P%d GND' % rp[0], 'R GND', GND), ('P%d TTL' % rp[0], 'R IN A', SIG),
                              ('P%d TTL' % rp[1], 'R IN B', SIG), ('P%d 5V' % rp[0], 'R VCC', V5)]
                bd.units.append(Unit(StencilShape(shape), lab(p, *rp), wires, p))
            else:
                bd.units.append(Unit(StencilShape(SHAPES['Servo (cable left)']), lab(p), wires, p))
        elif t in ('singleSteady', 'singleFlashing', 'singlePulse', 'lightEffect'):
            for k, c in enumerate(lamps_of(o)):
                p = pnum(c[1])
                bd.used.add(p)
                label = nm if len(lamps_of(o)) == 1 else '%s %d' % (nm, k + 1)
                bd.units.append(Unit(StencilShape(SHAPES['LED (resistor on the board)']), '%s (P%d)' % (label, p),
                                     [('P%d TTL' % p, '+', SIG), ('P%d GND' % p, '-', GND)], p))
        elif t in ('fourToneSignal', 'blockSignal'):
            for c, pin in lamps_of(o):
                p = pnum(pin)
                bd.used.add(p)
                bd.units.append(Unit(StencilShape(SHAPES['LED (resistor on the board)']),
                                     '%s, %s (P%d)' % (nm, lamp_name(o, c), p),
                                     [('P%d TTL' % p, '+', SIG), ('P%d GND' % p, '-', GND)], p))
        elif t == 'pwm':
            p = pnum(o['pinA'])
            bd.used.add(p)
            if 'IN1' in nm or 'IN2' in nm:
                motor['IN1' if 'IN1' in nm else 'IN2'] = p
            else:
                bd.units.append(Unit(StencilShape(SHAPES['LED (resistor on the board)']), lab(p),
                                     [('P%d TTL' % p, '+', SIG), ('P%d GND' % p, '-', GND)], p))
        elif t == 'soundEffect':
            bd.sound = True
        elif t == 'boardLink':
            bd.link_out = True
    if motor:
        p1, p2 = motor['IN1'], motor['IN2']
        bd.units.append(Unit(StencilShape(motor_group()), 'Motor driver (IN1 P%d, IN2 P%d)' % (p1, p2),
                             [('P%d TTL' % p1, 'IN1', SIG), ('P%d TTL' % p2, 'IN2', SIG), ('P%d GND' % p1, 'GND (logic)', GND)],
                             min(p1, p2)))
    ladders, follow, extra = collect_inputs(bd, ins)
    for kind, p, nm in extra:
        nm = {'detector': 'Occupancy detector', 'switch': 'Switch', 'button': 'Push button'}[kind]
        if kind == 'detector':
            bd.units.append(Unit(StencilShape(SHAPES['Occupancy detector']), '%s (P%d)' % (nm, p),
                                 [('P%d TTL' % p, 'OUT', SIG), ('P%d GND' % p, 'GND', GND), ('P%d 5V' % p, 'V+', V5)], p))
        else:
            shape = button_shape('Switch (wires left)' if kind == 'switch' else 'Push button (wires left)', kind == 'switch')
            bd.units.append(Unit(StencilShape(shape), '%s (P%d)' % (nm, p),
                                 [('P%d TTL' % p, '1', SIG), ('P%d GND' % p, '2', GND)], p))
    if follow:
        wires = []
        if 6 in follow:
            wires.append(('P17 TTL', 'VRx', SIG))
        if 7 in follow:
            wires.append(('P18 TTL', 'VRy', SIG))
        wires += [('P17 5V', 'VCC', V5), ('P17 GND', 'GND', GND)]
        bd.units.append(Unit(StencilShape(SHAPES['Joystick module']),
                             'Joystick (X on P17, Y on P18)' if len(follow) == 2 else
                             'Joystick (%s on %s)' % (('X', 'P17') if 6 in follow else ('Y', 'P18')), wires, 17))
    for port, n in sorted(ladders.items()):
        bd.units.append(Ladder(port, n, port))


def power_units(bd):
    cfg = bd.cfg
    outs = [o for o in cfg['outputs'] if o['type'] != 'notInUse']
    ins = [i for i in cfg['inputs'] if i['type'] != 'notInUse']
    vcc = lambda p: 'VCC (+) P%d/P%d' % ((p - 1) // 2 * 2 + 1, (p - 1) // 2 * 2 + 2)
    out = lambda p: 'P%d OUT' % p
    rgbw = {}
    for o in outs:
        t, nm = o['type'], o.get('name', '')
        if t in ('doublePulse', 'doubleSteady'):
            a, b = pnum(o['pinA']), pnum(o['pinB'])
            bd.used.update((a, b))
            frog, rl = frog_of(o)
            drive = 'mp1' if t == 'doubleSteady' else 'coil'
            wires = [(out(a), 'A', OUT_C), (vcc(a), 'COM', VCC_C), (out(b), 'B', OUT_C)]
            rp = [pnum(r) for r in rl]
            bd.used.update(rp)
            if frog == 'uni':
                wires += [(vcc(rp[0]), 'R+', VCC_C), (out(rp[0]), 'R-', OUT_C)]
            elif frog == 'electro':
                wires += [(vcc(rp[0]), 'R+ 1', VCC_C), (out(rp[0]), 'R- 1', OUT_C),
                          (vcc(rp[1]), 'R+ 2', VCC_C), (out(rp[1]), 'R- 2', OUT_C)]
            bd.units.append(Unit(StencilShape(turnout_group(drive, frog)),
                                 '%s (P%d, P%d%s)' % (nm, a, b, ''.join(', relay P%d' % r for r in rp)), wires, min(a, b)))
        elif t in ('fourToneSignal', 'blockSignal'):
            ls = lamps_of(o)
            letters = ''.join(c for c, _ in ls)
            distant = len(ls) == 4 and 'istant' in nm
            shape = signal_shape(letters, distant)
            first = pnum(ls[0][1])
            wires = [(vcc(first), '+', VCC_C)]
            names = {'A': 'G1', 'B': 'Y1', 'C': 'G2', 'D': 'Y2'} if distant else {
                c: {'A': 'green', 'B': 'yellow', 'C': 'white', 'D': 'red'}[c] for c in letters}
            for c, pin in ls:
                bd.used.add(pnum(pin))
                wires.append((out(pnum(pin)), names[c], OUT_C))
            bd.used.add(first)
            bd.units.append(Unit(StencilShape(shape), '%s (%s)' % (nm, ', '.join('P%d' % pnum(p) for _, p in ls)), wires,
                                 min(pnum(p) for _, p in ls)))
        elif t == 'pwm':
            p = pnum(o['pinA'])
            bd.used.add(p)
            if nm in ('Red', 'Green', 'Blue', 'White'):
                rgbw[nm[0]] = p
            else:
                bd.units.append(Unit(StencilShape(SHAPES['LED strip']), '%s (P%d)' % (nm, p),
                                     [(vcc(p), '+', VCC_C), (out(p), '-', OUT_C)], p))
        elif t in ('singleSteady', 'singleFlashing', 'singlePulse'):
            p = pnum(o['pinA'])
            bd.used.add(p)
            bd.units.append(Unit(StencilShape(SHAPES['LED strip']), '%s (P%d)' % (nm, p),
                                 [(vcc(p), '+', VCC_C), (out(p), '-', OUT_C)], p))
        elif t == 'boardLink':
            bd.link_out = True
    if rgbw:
        wires = [(vcc(rgbw['R']), '+', VCC_C)] + [(out(p), k, OUT_C) for k, p in rgbw.items()]
        bd.units.append(Unit(StencilShape(SHAPES['RGBW LED strip (12 V)']),
                             'RGBW LED strip (%s)' % ', '.join('%s P%d' % (k, p) for k, p in rgbw.items()), wires,
                             min(rgbw.values())))
    ladders, follow, extra = collect_inputs(bd, ins)
    for port, n in sorted(ladders.items()):
        bd.units.append(Ladder(port, n, port))
    if follow or extra:
        raise SystemExit('%s: inputs on the Power-Core other than a Button Addon on P18 are not drawn' % bd.name)


# ---------------------------------------------------------------------------
# the diagram
# ---------------------------------------------------------------------------
class Wiring(Diagram):
    def save(self):
        lines = max(1, math.ceil(len(self.note) / 150))
        self.text(self.title, 0, self.top - 60 - 18 * lines - 40, 1400, 30, size=20)
        self.text(self.note, 0, self.top - 60 - 18 * lines - 4, 1400, 18 * lines + 6, size=13, bold=False)
        return super_save(self)


def super_save(d):
    os.makedirs(d.out_dir, exist_ok=True)
    model = ('<mxGraphModel grid="1" gridSize="10" guides="1" connect="1" arrows="1" page="0">'
             '<root><mxCell id="0"/><mxCell id="1" parent="0"/>%s</root></mxGraphModel>' % ''.join(d.cells))
    path = os.path.join(d.out_dir, d.name + '.drawio')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('<mxfile compressed="false"><diagram id="%s" name="%s">%s</diagram></mxfile>\n' % (d.name, d.name, model))
    return path


def left_parts(d, b, bd):
    """Power supply, DCC, speaker and board link left of the board, each near its terminal."""
    ps = StencilShape(SHAPES['12 V DC power supply'])
    items = []                                                    # (centre y, shape, label, [(pin, pad, colour)])
    mid = lambda a, c: (b.at(a)[1] + b.at(c)[1]) / 2
    if 'POW ~1' in b.shape.pins:
        items.append((mid('POW ~1', 'POW ~2'), ps, 'Power supply 12-18 V', [('+', 'POW ~1', POW_C), ('-', 'POW ~2', POW_C)]))
    if bd.dcc and 'DCC A' in b.shape.pins:
        items.append((mid('DCC A', 'DCC B'), StencilShape(SHAPES['DCC (track / command station)']),
                      'DCC (command station)', [('J', 'DCC A', DCC_C), ('K', 'DCC B', DCC_C)]))
    if getattr(bd, 'link_out', False):
        items.append((mid('LINK OUT TX', 'LINK OUT +5V'), StencilShape(next_board()), 'Next board',
                      [('IN 1', 'LINK OUT TX', LINK_C), ('IN 2', 'LINK OUT +5V', V5)]))
    if getattr(bd, 'link_in', False):
        items.append((mid('LINK IN 1', 'LINK IN 2'), StencilShape(previous_board()), 'Sending board',
                      [('OUT 1', 'LINK IN 1', LINK_C), ('OUT 2', 'LINK IN 2', V5)]))
    if getattr(bd, 'sound', False) and 'SPK1' in b.shape.pins:
        sp = StencilShape(SHAPES['Speaker'].mirrored('Speaker (wires right)'))
        items.append((mid('SPK1', 'SPK2'), sp, 'Speaker (8 ohm)', [('SPK1', 'SPK1', '#495057'), ('SPK2', 'SPK2', '#868e96')]))
    items.sort(key=lambda t: t[0])
    y_prev = -1e9
    for k, (cy, shape, label, wires) in enumerate(items):
        y = max(cy - shape.h / 2, y_prev + 24)
        y_prev = y + shape.h + 24
        x = b.x - 70 - shape.w - 40
        it = d.add(shape, label, x, y)
        pins = sorted(wires, key=lambda w: it.at(w[0])[1])
        pads = sorted(wires, key=lambda w: b.at(w[1])[1])
        for k2, (pw, pd_) in enumerate(zip(pins, pads)):
            lane = b.x - 55 + 11 * k2 - 9 * k
            sx, sy = it.at(pw[0])
            d.wire(it, pw[0], b, pd_[1], pd_[2], [(lane, sy), (lane, b.at(pd_[1])[1])])


def build_diagram(name, cfg, out_dir, title, note, opts=None):
    opts = opts or {}
    bd = Build(cfg, name, opts)
    bd.sound, bd.link_out, bd.link_in = False, False, opts.get('link_in', False)
    basic = cfg['board']['type'] == 'iocore-basic'
    blocks = any(o['type'] == 'blockSignal' for o in cfg['outputs']) or name.startswith('block-signals')
    (block_units if blocks else basic_units if basic else power_units)(bd)
    d = Wiring(name, title, note)
    d.out_dir = out_dir
    board = BASIC if basic else POWER
    b = d.add(board, 'IO-Core Basic' if basic else 'Power-Core', 0, 0)
    exit_fn = B.exit_y if basic else PW.pc_exit
    if basic:
        exit_fn = lambda bb, pad: bb.at(pad)[1] + 12.7 if pad.startswith('IDC') else B.exit_y(bb, pad)
    ladders = [u for u in bd.units if isinstance(u, Ladder)]
    shapes = [u for u in bd.units if not isinstance(u, Ladder)]
    shapes.sort(key=lambda u: sum(exit_fn(b, w[0]) for w in u.wires) / len(u.wires))      # top first
    nwires = sum(len(u.wires) for u in shapes) + 3 * len(ladders)
    x0 = b.x + b.w + 30
    xp = x0 + nwires * LANE + 40
    # the group column, centred on the pads it uses
    pads = [w[0] for u in shapes for w in u.wires]
    ys = [exit_fn(b, p) for p in pads] or [b.h / 2]
    centre = (min(ys) + max(ys)) / 2
    tops = stack([u.h for u in shapes], centre) if shapes else []
    ladder_bottom = b.y
    conns = []
    # ladders: one Button Addon above the group column (P18 is at the top of both boards)
    ytop = b.y
    for u in sorted(ladders, key=lambda u: -u.key):
        conns += u.place(d, xp, ytop)
        ytop += u.h + 20
    ladder_bottom = ytop
    if ladders and shapes and tops[0] < ladder_bottom:
        shift = ladder_bottom - tops[0]
        tops = [t + shift for t in tops]
    for u, y in zip(shapes, tops):
        it = d.add(u.shape, u.label, xp, y)
        for pad, pin, col in u.wires:
            conns.append((pad, it, pin, col, None))
    header_wires(d, b, conns, x0, exit_fn)
    left_parts(d, b, bd)
    # check: every pin of the file has a wire
    wired = set()
    for pad, *_ in conns:
        if pad.startswith('P') and ' ' in pad:
            wired.add(int(pad.split()[0][1:]))
        elif pad.startswith('IDC P'):                       # a flat cable carries all five ports of the header
            lo, hi = pad.split()[1][1:].split('-P')
            wired.update(range(int(lo), int(hi) + 1))
    missing = sorted(p for p in bd.used if p not in wired and not (not basic and p == 18))
    if missing:
        raise SystemExit('%s: no wire for P%s' % (name, ', P'.join(map(str, missing))))
    return d, bd


# ---------------------------------------------------------------------------
# what gets drawn
# ---------------------------------------------------------------------------
NOTE_SERVO = ('A servo cable goes on the pin header: orange = signal (TTL), red = 5V, brown = GND. Check the colours of '
              'your servo first. The servo arm moves the points; the dashed line is the linkage.')
NOTE_UNI = ('Unifrog: one relay per turnout. The relay module sits on the same header (IN on a TTL pin, VCC on 5V, '
            'GND on GND); its COM goes to the frog, NO to rail A (stock rail on the straight side), NC to rail B '
            '(diverging side).')
NOTE_ELECTRO = ('Electrofrog: two relays per turnout (a 2-channel module). Both COMs go to the frog, NO of relay A to '
                'rail A, NO of relay B to rail B. Both relays are off while the servo moves: no short circuit.')
NOTE_LOW = 'The blue relay modules switch on LOW: the file has "Relays switch on LOW" ticked.'
NOTE_COIL = ('A coil turnout: the common wire on VCC (+), each coil on its own OUT of the same terminal. VCC (+) is '
             'the voltage on POW: use a supply that suits your coils. Use pulse outputs, so a coil cannot burn out.')
NOTE_COIL_RELAY = ('Frog relays on the Power-Core are 12 V relays: coil between VCC (+) and an OUT, contacts to the '
                   'frog and the rails as with the servo. They switch on while the output is on: do not tick '
                   '"Relays switch on LOW".')
NOTE_MP1 = ('An MTB MP1 has three wires: COM (+) on VCC (+), poz1 and poz2 on the two OUTs of the terminal, like a '
            'coil turnout. The voltage may stay on: the motor stops itself at the end of its travel. Its own '
            'change-over contact (1 A) can switch a frog.')
NOTE_SIGNAL = ('Signals with a common +: the common wire on VCC (+), each lamp on its own OUT. LEDs need their '
               'series resistor in the signal. Red (stop) is always lamp D.')
NOTE_LED = ('Every pin of the IO-Core Basic has a 330 ohm resistor on the board: an LED (long leg, +) goes from the '
            'TTL pin to GND and needs no resistor of its own. Keep to about 8 LEDs on at the same time.')
NOTE_BLOCK = ('Every block has an IO-Core Block Addon on its own IDC header, on a 10-way flat cable (pin 1 to pin 1): the '
              'five ports of the header are lamp A, B, C, D and the detector (P5, P10, P15). The track feed runs through '
              'the detector; FAST and SLOW are tied together, BREAK goes to the block, STOP to the stop section in front '
              'of the signal (lamp D, red, cuts it).')
NOTE_BLOCK_SIGNAL = ('The signal has a common + on the VCC terminal of the Addon (the voltage on POW: use a signal that suits '
                     'it, or LEDs with a series resistor) and one wire per lamp.')
NOTE_DCC = 'DCC from the command station on the DCC terminal, power 12-18 V DC on the 12V terminal.'


def titles():
    """name -> (title, note) for the examples and the tutorial lessons that need their own text."""
    T = {}
    T['servo-decoder-16'] = ('IO-Core Basic: 16 servo turnouts', NOTE_SERVO + ' ' + NOTE_DCC)
    T['servo-decoder-8-unifrog'] = ('IO-Core Basic: 8 servo turnouts with a frog relay each (8 servos + 8 relays)',
                                    NOTE_SERVO + ' ' + NOTE_UNI + ' ' + NOTE_LOW)
    T['servo-decoder-5-electrofrog'] = ('IO-Core Basic: 5 servo turnouts with two electrofrog relays each',
                                        NOTE_SERVO + ' ' + NOTE_ELECTRO + ' ' + NOTE_LOW)
    T['coil-decoder-8'] = ('Power-Core: 8 coil turnouts', NOTE_COIL)
    T['coil-decoder-4-electrofrog'] = ('Power-Core: 4 coil turnouts with two electrofrog relays each',
                                       NOTE_COIL + ' ' + NOTE_COIL_RELAY)
    T['coil-decoder-5-unifrog'] = ('Power-Core: 5 coil turnouts with a unifrog relay each', NOTE_COIL + ' ' + NOTE_COIL_RELAY)
    T['mp1-decoder-8'] = ('Power-Core: 8 point motors with 3 wires (MTB MP1)', NOTE_MP1)
    T['signals-8x2-lamps'] = ('Power-Core: 8 signals, red / green', NOTE_SIGNAL)
    T['signals-5x3-lamps'] = ('Power-Core: 5 signals, red / yellow / green', NOTE_SIGNAL)
    T['signals-4x4-lamps'] = ('Power-Core: 4 signals, red / yellow / green / white', NOTE_SIGNAL)
    T['day-night-rgbw'] = ('Power-Core: an RGBW LED strip for day and night',
                           'The + of the strip on VCC (+), red, green, blue and white on four outputs that can dim '
                           '(PWM): P1, P3, P4 and P7. VCC (+) is the voltage on POW: use 12 V for a 12 V strip. ' + NOTE_DCC)
    T['level-crossing-nl-ahob'] = ('IO-Core Basic: Dutch level crossing with half barriers (AHOB)',
                                   NOTE_LED + ' The barriers are servos; the bell is track 1 on the DFPlayer of the board: '
                                   'a speaker on the SPEAKER terminal. ' + NOTE_DCC)
    T['level-crossing-nl-aki'] = ('IO-Core Basic: Dutch level crossing without barriers (AKI)',
                                  NOTE_LED + ' The bell is track 1 on the DFPlayer of the board: a speaker on the '
                                  'SPEAKER terminal. ' + NOTE_DCC)
    T['level-crossing-de'] = ('IO-Core Basic: German level crossing with half barriers',
                              NOTE_LED + ' The barriers are servos. ' + NOTE_DCC)
    T['level-crossing-be'] = ('IO-Core Basic: Belgian level crossing',
                              NOTE_LED + ' The barriers are servos; the bell is track 1 on the DFPlayer of the board: '
                              'a speaker on the SPEAKER terminal. ' + NOTE_DCC)
    T['joystick-motor-servo'] = ('IO-Core Basic: a joystick drives a motor and a crane',
                                 'The joystick (X on P17, Y on P18, 5V and GND from P17) drives a motor through a '
                                 'DRV8871 motor driver (IN1 on P1, IN2 on P9) and a crane servo on P7. The driver has its '
                                 'own motor supply.')
    T['joystick-2-servos-pan-tilt'] = ('IO-Core Basic: a joystick drives two servos (pan and tilt)',
                                       'The joystick: X on P17 (pan), Y on P18 (tilt), 5V and GND from P17. ' + NOTE_SERVO)
    T['servos-2-turnouts-joystick'] = ('IO-Core Basic: two servo turnouts, a motor and a crane on a joystick',
                                       NOTE_SERVO + ' The joystick: X on P17 (motor), Y on P18 (crane). The motor driver '
                                       'has its own motor supply. ' + NOTE_DCC)
    T['routes-demo'] = ('IO-Core Basic: servo turnouts with frog relays, a signal, a lamp and a crane',
                        NOTE_SERVO + ' ' + NOTE_UNI + ' ' + NOTE_ELECTRO + ' ' + NOTE_LED + ' ' + NOTE_DCC)
    T['ladder-8-button-addon'] = ('IO-Core Basic: 8 buttons on one Button Addon (P17)',
                                  'The Button Addon is a resistor ladder: 8 buttons on one analog input. Its header goes '
                                  'to P17 (OUT on TTL, 5V on 5V, GND on GND). A button goes between its number and COM. '
                                  'Set the ladder values of P17 in the program.')
    T['ladder-16-routes-a6-a7'] = ('IO-Core Basic: 16 buttons on two Button Addons (P17 and P18)',
                                   'Each Button Addon is a resistor ladder: 8 buttons on one analog input. Its header goes '
                                   'to P17 or P18 (OUT on TTL, 5V on 5V, GND on GND). A button goes between its number and '
                                   'COM. Set the ladder values of P17 / P18 in the program.')
    T['controller-board-link'] = ('IO-Core Basic: a controller with 16 buttons that sends over the board link',
                                  'Two Button Addons on P17 and P18; LINK OUT (TX, +5V) goes to LINK IN of the board '
                                  'that throws the turnouts. ' + NOTE_DCC)
    T['block-signals-3-colour'] = ('IO-Core Basic: 3 linked block signals (red / yellow / green) on 3 Block Addons',
                                   NOTE_BLOCK + ' ' + NOTE_BLOCK_SIGNAL + ' Block 3 looks at the first block of the next '
                                   'board: the detector on P17 stands for it (its detector output, occupied = low).')
    T['block-signals-main-distant'] = ('IO-Core Basic: 3 blocks with a main signal (red / green) and a distant signal '
                                       '(yellow / green)', NOTE_BLOCK + ' ' + NOTE_BLOCK_SIGNAL + ' The main signal uses '
                                       'lamps A (green) and D (red), the distant signal lamps B (yellow) and C (green).')
    T['block-signals-semaphore'] = ('IO-Core Basic: 3 blocks with a main and a distant semaphore arm',
                                    NOTE_BLOCK + ' The two arms are servos on the servo header of the Block Addon '
                                    '(A = main arm, B = distant arm, 5 V from the board). Servo cable: orange = signal, red = 5V, brown = GND; '
                                    'check the colours of your servo first.')
    return T


TUTORIAL_NOTES = {
    'lesson-01-coils-dcc': ('Lesson 1, Power-Core: 4 coil turnouts on DCC addresses 1 to 4', NOTE_COIL + ' ' + NOTE_DCC),
    'lesson-02-coils-ladder': ('Lesson 2, Power-Core: 4 coil turnouts with 4 buttons on a Button Addon',
                               NOTE_COIL + ' The Button Addon on the P18 header is a resistor ladder: 4 push buttons on '
                               'one analog input. A button goes between its number and COM. ' + NOTE_DCC),
    'lesson-03-servo-turnouts': ('Lesson 3, IO-Core Basic: 3 servo turnouts',
                                 NOTE_SERVO + ' Turnout 1 also has a push button on P11 (between P11 and GND). ' + NOTE_DCC),
    'lesson-04-frogs': ('Lesson 4, IO-Core Basic: frogs: unifrog, electrofrog and a plastic frog',
                        NOTE_SERVO + ' ' + NOTE_UNI + ' ' + NOTE_ELECTRO + ' ' + NOTE_LOW),
    'lesson-05-servo-extras': ('Lesson 5, IO-Core Basic: turnouts, a semaphore arm and a crane',
                               NOTE_SERVO + ' ' + NOTE_UNI + ' ' + NOTE_ELECTRO + ' The semaphore arm and the crane '
                               'are servos on their own.'),
    'lesson-06-actions': ('Lesson 6, IO-Core Basic: actions on turnouts, a semaphore arm and a crane',
                          'The wiring is that of lesson 5: actions only change what the board does, not what is '
                          'connected. ' + NOTE_SERVO + ' ' + NOTE_UNI + ' ' + NOTE_ELECTRO),
    'lesson-07-signal-nl': ('Lesson 7, Power-Core: a Dutch 3-aspect signal and a turnout', NOTE_COIL + ' ' + NOTE_SIGNAL),
    'lesson-08-signal-austria': ('Lesson 8, Power-Core: an Austrian main signal (two heads) and a distant signal',
                                 NOTE_SIGNAL + ' Head 2 and the distant signal are separate signal outputs, set by '
                                 'the same action. The lamp assignment is an assumption (see the lesson).'),
    'lesson-09a-joystick-pan-tilt': ('Lesson 9, IO-Core Basic: a joystick and two servos',
                                     'The joystick: X on P17 (pan), Y on P18 (tilt), 5V and GND from P17. ' + NOTE_SERVO),
    'lesson-09b-servos-joystick-motor': ('Lesson 9, IO-Core Basic: two servo turnouts, a motor and a crane',
                                         NOTE_SERVO + ' The joystick: X on P17 (motor), Y on P18 (crane). The motor '
                                         'driver has its own motor supply. ' + NOTE_DCC),
    'lesson-10a-sender': ('Lesson 10, IO-Core Basic: the sending board with buttons',
                          'A Button Addon on P17 (3 buttons) and a panel switch on P11. LINK OUT (TX, +5V) goes to '
                          'LINK IN of the receiving board: two wires. Power 12-18 V DC on the 12V terminal.'),
    'lesson-10b-receiver': ('Lesson 10, Power-Core: the receiving board with 4 coil turnouts',
                            NOTE_COIL + ' LINK IN (two wires) comes from LINK OUT of the sending board.'),
}


def jobs():
    """(output folder, name, board file, title, note, options) for everything that is drawn."""
    T = titles()
    out = []
    for f in sorted(os.listdir(EXAMPLES)):
        if not f.endswith('.json') or f == 'relay-decoder-16.json' or f.startswith('dcc-inputs-'):
            continue   # no wiring: relay modules are drawn elsewhere, the DCC inputs are not on a pin
        name = f[:-5]
        title, note = T[name]
        out.append((OUT_EXAMPLES, name, os.path.join(EXAMPLES, f), title, note, {}))
    for f in sorted(os.listdir(TUTORIAL)):
        if f.endswith('.json'):
            name = f[:-5]
            title, note = TUTORIAL_NOTES[name]
            out.append((OUT_TUTORIAL, name, os.path.join(TUTORIAL, f), title, note, {'link_in': name.endswith('receiver')}))
    return out


def main():
    keep = '--no-svg' in sys.argv
    want = [a for a in sys.argv[1:] if not a.startswith('--')]
    js = None if keep else __import__('export_svg').viewer()
    made = []
    for out_dir, name, path, title, note, opts in jobs():
        if want and name not in want:
            continue
        cfg = json.load(open(path, encoding='utf-8'))
        if title is None:
            continue
        d, bd = build_diagram(name, cfg, out_dir, title, note or '', opts)
        made.append(d.save())
        print('%-44s %3d wires' % (name, sum(1 for c in d.cells if 'edge="1"' in c)))
    if keep:
        return
    import export_svg
    for p in made:
        dst = export_svg.export(p, js)
        os.remove(p)
        print('%-60s %4d kB' % (os.path.relpath(dst, HERE), os.path.getsize(dst) // 1024))


if __name__ == '__main__':
    main()
