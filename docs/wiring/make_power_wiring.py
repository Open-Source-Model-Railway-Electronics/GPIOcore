"""Wiring diagrams for the Power-Core: coil turnouts, bistable relays, stall motors, LED strips, Button Addon.

    python docs/wiring/make_power_wiring.py [--no-svg]

Writes docs/wiring/power-core/<diagram>.drawio.svg (and a .png) with the Power-Core from iocore-library.xml.
Run make_library.py first when a board or a shape changed. --no-svg keeps the plain .drawio files instead.

Layout: the outputs of the Power-Core are eight 3-pin terminals (OUT, VCC (+), OUT) in two columns on the right
edge. A wire of the outer column leaves its pad straight to the right; a wire of the inner column first steps down
half a pin pitch, so it passes between the pads of the outer terminal. Every wire then gets its own vertical lane
and runs into its part; the parts stand in a column in the order of the wires. The two columns interleave, so a
few wires cross: draw.io draws a jump there.
"""
import os
import re

import make_basic_wiring as B
from make_basic_wiring import (Diagram, BoardShape, StencilShape, SHAPES, ADDON, LANE, GAP, V5, GND, SIG,
                               header_wires, stack, power, vflip)

OUT_DIR = os.path.join(B.HERE, 'power-core')
B.GAP = 34                           # room for the part labels between the parts
POWER = BoardShape('Power-Core', 'Power-Core')
HALF_PITCH = 3.5 / 2 * B.SCALE       # terminal pitch 3.5 mm
OUT_C, VCC_C = '#1971c2', '#e03131'
MOTOR_P, MOTOR_N = '#c2255c', '#212529'
PWM_PORTS = (1, 3, 4, 7, 8, 9)       # ports with hardware PWM


def inner(board, pad):
    return board.at(pad)[0] < board.x + 0.9 * board.w


def pc_exit(board, pad):
    """Outer terminal column: straight out. Inner column: half a pitch down, between the outer pads."""
    y = board.at(pad)[1]
    if pad.endswith(' OUT') or pad.startswith('VCC'):
        return y + HALF_PITCH if inner(board, pad) else y
    return B.exit_y(board, pad)


def terminals(board):
    """The 3-pin output terminals as dicts (top OUT, VCC, bottom OUT, ports), in the order their wires leave."""
    out = []
    for name in board.shape.pins:
        m = re.fullmatch(r'VCC \(\+\) P(\d+)/P(\d+)', name)
        if not m:
            continue
        a, b = ('P%s OUT' % m.group(1)), ('P%s OUT' % m.group(2))
        top, bot = sorted((a, b), key=lambda p: board.at(p)[1])
        out.append(dict(top=top, vcc=name, bot=bot, ports=sorted(int(m.group(i)) for i in (1, 2))))
    return sorted(out, key=lambda t: pc_exit(board, t['top']))


def port(pad):
    return pad.split()[0]


def new(name, title, note):
    d = Diagram(name, title, note)
    d.out_dir = OUT_DIR
    b = d.add(POWER, 'Power-Core', 0, 0)
    power(d, b)
    return d, b


def centre(board, pads):
    ys = [pc_exit(board, p) for p in pads]
    return (min(ys) + max(ys)) / 2


# ---------------------------------------------------------------------------
# the diagrams
# ---------------------------------------------------------------------------
def coils():
    d, b = new('coil-turnouts-8', 'Power-Core: 8 coil (solenoid) turnout motors',
               'One turnout per terminal: coil COM on VCC (+), coil A and coil B on the two OUTs next to it. Use a '
               'pulse output in the program for both coils, so a coil cannot burn out. VCC (+) is the voltage on '
               'POW: choose the supply for your coils (most want 12-16 V). Every OUT has a flyback diode on the board.')
    shape = StencilShape(SHAPES['Coil turnout motor (wired left)'])
    ts = terminals(b)
    x0 = b.x + b.w + 30
    xp = x0 + 3 * len(ts) * LANE + 40
    tops = stack([shape.h] * len(ts), centre(b, [ts[0]['top'], ts[-1]['bot']]))
    conns = []
    for t, y in zip(ts, tops):
        s = d.add(shape, 'Turnout %s / %s' % (port(t['top']), port(t['bot'])), xp, y)
        conns += [(t['top'], s, 'A', OUT_C, None), (t['vcc'], s, 'COM', VCC_C, None), (t['bot'], s, 'B', OUT_C, None)]
    header_wires(d, b, conns, x0, pc_exit)
    return d


def relays():
    d, b = new('bistable-relays-8', 'Power-Core: 8 bistable (latching) relays',
               'A bistable relay with two coils (for example half of a Viessmann 5552) per terminal: coil COM on '
               'VCC (+), coil A and coil B on the two OUTs. Use pulse outputs: a short pulse flips the relay and it '
               'stays there without power. The contacts (2 change-over per relay) are isolated from the board: '
               'switch frog polarity, track sections or a stall motor with them. Check the coil voltage of your '
               'relay against the supply on POW, and its manual for the terminal numbers.')
    shape = StencilShape(SHAPES['Bistable relay (2 coils, 2 change-over)'])
    ts = terminals(b)
    x0 = b.x + b.w + 30
    xp = x0 + 3 * len(ts) * LANE + 40
    tops = stack([shape.h] * len(ts), centre(b, [ts[0]['top'], ts[-1]['bot']]))
    conns = []
    for t, y in zip(ts, tops):
        s = d.add(shape, 'Relay %s / %s' % (port(t['top']), port(t['bot'])), xp, y)
        conns += [(t['top'], s, 'A', OUT_C, None), (t['vcc'], s, 'COM', VCC_C, None), (t['bot'], s, 'B', OUT_C, None)]
    header_wires(d, b, conns, x0, pc_exit)
    return d


def stall_motors():
    d, b = new('stall-motors-4', 'Power-Core: 4 stall motors (MTB MP1) through bistable relays',
               'An OUT only switches to GND, and a stall motor needs both polarities. A bistable relay with two '
               'change-over contacts reverses the polarity: coil A / coil B on two OUTs (pulse), coil COM on '
               'VCC (+); the contacts give the motor + / - or - / +. The motors get their own 12 V DC supply (it '
               'may be the same supply as POW: the relay contacts are isolated from the board). The switches '
               'inside the MP1 stay free for the frog polarity. Swap M1 and M2 if a motor runs the wrong way.')
    rel = StencilShape(SHAPES['Bistable relay (2 coils, 2 change-over)'])
    mot = StencilShape(SHAPES['Stall motor (MP1)'])
    sup = StencilShape(SHAPES['12 V DC power supply'].mirrored('12 V DC power supply (wires left)'))
    ts = [t for t in terminals(b) if max(t['ports']) <= 8]          # P1-P8
    x0 = b.x + b.w + 30
    xp = x0 + 3 * len(ts) * LANE + 40
    tops = stack([rel.h + 20] * len(ts), centre(b, [ts[0]['top'], ts[-1]['bot']]))
    conns, items = [], []
    for t, y in zip(ts, tops):
        r = d.add(rel, 'Relay %s / %s' % (port(t['top']), port(t['bot'])), xp, y)
        items.append(r)
        conns += [(t['top'], r, 'A', OUT_C, None), (t['vcc'], r, 'COM', VCC_C, None), (t['bot'], r, 'B', OUT_C, None)]
    header_wires(d, b, conns, x0, pc_exit)
    # motor supply above the relays, + and - buses right of the relays
    right = xp + rel.w
    bus_p, bus_n = right + 30, right + 50
    s = d.add(sup, 'Motor supply 12 V DC', bus_n + 40, tops[0] - 120)
    sp, sn = s.at('+'), s.at('-')
    xm = bus_n + 80
    for r in items:
        for pin, bus, colour, sy in (('NO1', bus_p, MOTOR_P, sp[1]), ('NC2', bus_p, MOTOR_P, sp[1]),
                                     ('NC1', bus_n, MOTOR_N, sn[1]), ('NO2', bus_n, MOTOR_N, sn[1])):
            d.wire(s, '+' if colour == MOTOR_P else '-', r, pin, colour, [(bus, sy), (bus, r.at(pin)[1])])
        c1, c2 = r.at('COM1'), r.at('COM2')
        m = d.add(mot, 'MP1', xm, (c1[1] + c2[1]) / 2 - mot.h / 2)
        m1, m2 = m.at('M1'), m.at('M2')
        d.wire(r, 'COM1', m, 'M1', '#f08c00', [(xm - 20, c1[1]), (xm - 20, m1[1])])
        d.wire(r, 'COM2', m, 'M2', '#f08c00', [(m2[0] + 20, c2[1]), (m2[0] + 20, m2[1])])
    return d


def led_strips():
    d, b = new('led-strips', 'Power-Core: LED strips, dimmable (PWM)',
               'The + of a strip on VCC (+), its - on an OUT. Only P1, P3, P4, P7, P8 and P9 can dim (PWM): set the '
               'output to PWM in the program. Other ports switch a strip on and off. Here: an RGBW strip on '
               'P8 (R), P7 (G), P4 (B) and P3 (W), and a single-colour strip on P1 and on P9. VCC (+) is the voltage '
               'on POW: use a 12 V supply for 12 V strips. Up to about 1 A per output.')
    strip = StencilShape(SHAPES['LED strip'])
    strip_up = StencilShape(vflip(SHAPES['LED strip'], 'LED strip, upside down'))
    rgbw = StencilShape(SHAPES['RGBW LED strip (12 V)'])
    ts = {tuple(t['ports']): t for t in terminals(b)}
    pads = [ts[(9, 10)]['top'], ts[(1, 2)]['bot']]
    x0 = b.x + b.w + 30
    xp = x0 + 12 * LANE + 40
    # parts top to bottom in the order of their wires: P9 strip, RGBW (P7/P8 above P3/P4 on the inner column), P1
    t9, t78, t34, t1 = ts[(9, 10)], ts[(7, 8)], ts[(3, 4)], ts[(1, 2)]
    p9_up = b.at('P9 OUT')[1] < b.at(t9['vcc'])[1]
    s9_shape = strip_up if p9_up else strip
    p1_up = b.at('P1 OUT')[1] < b.at(t1['vcc'])[1]
    s1_shape = strip_up if p1_up else strip
    tops = stack([s9_shape.h, rgbw.h, s1_shape.h], centre(b, pads))
    s9 = d.add(s9_shape, 'LED strip P9', xp, tops[0])
    rg = d.add(rgbw, 'RGBW strip P3 / P4 / P7 / P8', xp, tops[1])
    s1 = d.add(s1_shape, 'LED strip P1', xp, tops[2])
    conns = [('P9 OUT', s9, '-', OUT_C, None), (t9['vcc'], s9, '+', VCC_C, None),
             (t78['vcc'], rg, '+', VCC_C, None),
             ('P8 OUT', rg, 'R', OUT_C, None), ('P7 OUT', rg, 'G', OUT_C, None),
             ('P4 OUT', rg, 'B', OUT_C, None), ('P3 OUT', rg, 'W', OUT_C, None),
             ('P1 OUT', s1, '-', OUT_C, None), (t1['vcc'], s1, '+', VCC_C, None)]
    header_wires(d, b, conns, x0, pc_exit)
    return d


def buttons():
    d, b = new('button-addon', 'Power-Core: 8 buttons on a Button Addon (P18)',
               'The 3-pin header P18 (GND, +5V, P18) next to the outputs takes a Button Addon: 8 push buttons on '
               'one analog input. P18 to OUT, +5V to +5V, GND to GND. A button goes between its number and COM. '
               'Set the ladder values of P18 in the program. P17 is not free on the Power-Core: it measures the '
               'output current.')
    btn = StencilShape(SHAPES['Push button (vertical)'])
    top = b.y
    a = d.add(ADDON, 'Button Addon on P18', b.x + b.w + 60, top, label_right=True)
    # the header pins are in the reverse order of the addon pins: nest the wires (TTL lowest, GND highest)
    for k, (pad, pin, colour) in enumerate((('P18 TTL', 'OUT (P17/P18)', SIG), ('P18 5V', '+5V', V5),
                                            ('P18 GND', 'GND', GND))):
        px, py = b.at(pad)
        tx, ty = a.at(pin)
        lvl = top - 24 - 14 * k
        d.wire(b, pad, a, pin, colour, [(px, lvl), (tx, lvl)])
    bus = top + ADDON.h + 30 + btn.h + 16
    for i in range(1, 9):
        px, py = a.at('Button %d' % i)
        s = d.add(btn, '', px - btn.w * btn.pins['1'][0], top + ADDON.h + 30)
        d.wire(a, 'Button %d' % i, s, '1', SIG)
        bx, by = s.at('2')
        cx, cy = a.at('COM right')
        d.wire(s, '2', a, 'COM right', GND, [(bx, bus), (cx, bus)])
    return d


DIAGRAMS = [coils, relays, stall_motors, led_strips, buttons]

if __name__ == '__main__':
    B.main(DIAGRAMS)
