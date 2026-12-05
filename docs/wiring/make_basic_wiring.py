"""Wiring diagrams for the IO-Core Basic: servos, relay modules, LEDs and the Button Addon.

    python docs/wiring/make_basic_wiring.py [--no-svg]

Writes docs/wiring/io-core-basic/<diagram>.drawio.svg (and a .png) with the IO-Core Basic and the Button Addon
from iocore-library.xml. Run make_library.py first when a board or a shape changed. --no-svg keeps the plain
.drawio files instead.

Layout: the TTL header of the Basic is three vertical strips on the right edge (TTL, 5V, GND; P1 at the bottom).
Every wire leaves its pad to the right (TTL a little above the pad row, 5V a little below, GND on the row), gets
its own vertical lane right of the board and runs into its part. The parts stand in a column right of the lanes,
in header order, so the wires do not cross. Where the pin order of a part differs from the header (a servo:
+5V before GND), draw.io draws a small jump.
"""
import csv
import html
import json
import os
import re
import sys
from xml.sax.saxutils import escape

import make_library as L
import export_svg

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, 'io-core-basic')
SCALE = 10          # px per mm for the boards
ROW = 8             # px above (TTL) / below (5V) the pad row where a wire leaves its pad
LANE = 8            # px between two vertical lanes
GAP = 16            # px between two parts in the column

SIG, V5, GND, POW_C = '#1971c2', '#e03131', '#212529', '#c2255c'
SERVO_C = {'SIG': '#f08c00', '+5V': '#e03131', 'GND': '#8b5a2b'}


# ---------------------------------------------------------------------------
# library
# ---------------------------------------------------------------------------
def load_library():
    text = open(os.path.join(HERE, 'iocore-library.xml'), encoding='utf-8').read()
    lib = json.loads(html.unescape(re.search(r'<mxlibrary>(.*)</mxlibrary>', text, re.S).group(1)))
    return {e['title']: e for e in lib}


LIB = load_library()
SHAPES = {s.title: s for s in L.components()}


class BoardShape:
    def __init__(self, title, name):
        e = LIB[title]
        self.title = title
        self.style = html.unescape(re.search(r'style="([^"]*)"', e['xml']).group(1)).replace('html=1;', 'html=0;')
        self.w = round(e['w'] / L.PX_PER_MM * SCALE)
        self.h = round(e['h'] / L.PX_PER_MM * SCALE)
        with open(os.path.join(HERE, 'boards', name + '-pins.csv'), encoding='utf-8') as f:
            self.pins = {r['name']: (float(r['fx']), float(r['fy'])) for r in csv.DictReader(f)}


BASIC = BoardShape('IO-Core Basic', 'IO-Core-Basic')
ADDON = BoardShape('IO-Core Button Addon', 'Button-Addon')


def vflip(s, title):
    """An upside-down copy of a shape (text stays readable): pins in the reverse order."""
    m = L.Shape(title, s.w, s.h, s.note)
    H = s.h
    for op in s.ops:
        k = op[0]
        if k == 'rect':
            m.ops.append((k, op[1], H - op[2] - op[4]) + op[3:])
        elif k == 'poly':
            m.ops.append((k, [(x, H - y) for x, y in op[1]]) + op[2:])
        elif k == 'ellipse':
            m.ops.append((k, op[1], H - op[2]) + op[3:])
        else:
            valign = {'top': 'bottom', 'bottom': 'top'}.get(op[6], op[6])
            m.ops.append((k, op[1], H - op[2], op[3], op[4], op[5], valign) + op[7:])
    m.pins = [(n, x, H - y) for n, x, y in s.pins]
    return m


class StencilShape:
    """A component from make_library as a placeable shape: pins as 0..1 fractions."""
    cache = {}

    def __init__(self, shape):
        self.title, self.w, self.h, self.note = shape.title, shape.w, shape.h, shape.note
        self.pins = {n: (x / shape.w, y / shape.h) for n, x, y in shape.pins}
        if shape.title not in self.cache:
            self.cache[shape.title] = (L.COMPONENT_STYLE % L.compress(shape.stencil())).replace('html=1;', 'html=0;')
        self.style = self.cache[shape.title]


# ---------------------------------------------------------------------------
# diagram
# ---------------------------------------------------------------------------
class Item:
    def __init__(self, cid, shape, x, y):
        self.id, self.shape, self.x, self.y = cid, shape, x, y
        self.w, self.h = shape.w, shape.h

    def at(self, pin):
        fx, fy = self.shape.pins[pin]
        return self.x + fx * self.w, self.y + fy * self.h


class Diagram:
    def __init__(self, name, title, note):
        self.name, self.cells, self.n = name, [], 0
        self.title, self.note = title, note
        self.out_dir = OUT_DIR
        self.top = 0                                   # smallest y used so far (parts and wire bends)

    def _id(self, prefix):
        self.n += 1
        return '%s%d' % (prefix, self.n)

    def text(self, value, x, y, w, h, size=13, bold=True):
        style = ('text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;fontSize=%d;fontStyle=%d;'
                 'fontColor=#212529;' % (size, 1 if bold else 0))
        self.cells.append('<mxCell id="%s" value="%s" style="%s" vertex="1" parent="1">'
                          '<mxGeometry x="%s" y="%s" width="%s" height="%s" as="geometry"/></mxCell>' % (
                              self._id('t'), escape(value, {'"': '&quot;'}), style, x, y, w, h))

    def add(self, shape, label, x, y, label_right=False):
        it = Item(self._id('p'), shape, round(x, 1), round(y, 1))
        self.top = min(self.top, it.y)
        tip = getattr(shape, 'note', None)
        style = shape.style
        if label_right:                                # board pictures: label beside it, out of the wires
            style = style.replace('verticalLabelPosition=bottom;verticalAlign=top;',
                                  'labelPosition=right;align=left;verticalLabelPosition=middle;verticalAlign=middle;')
        self.cells.append(L.vertex(it.id, label, style, it.x, it.y, shape.w, shape.h, tooltip=tip))
        return it

    def wire(self, a, apin, b, bpin, colour, points=()):
        afx, afy = a.shape.pins[apin]
        bfx, bfy = b.shape.pins[bpin]
        style = ('endArrow=none;startArrow=oval;startFill=1;startSize=5;html=0;rounded=0;jumpStyle=arc;'
                 'jumpSize=6;strokeWidth=2;strokeColor=%s;'
                 'exitX=%s;exitY=%s;exitDx=0;exitDy=0;exitPerimeter=0;'
                 'entryX=%s;entryY=%s;entryDx=0;entryDy=0;entryPerimeter=0;' % (colour, afx, afy, bfx, bfy))
        self.top = min([self.top] + [y for _, y in points])
        pts = ''.join('<mxPoint x="%s" y="%s"/>' % (round(x, 1), round(y, 1)) for x, y in points)
        self.cells.append('<mxCell id="%s" style="%s" edge="1" parent="1" source="%s" target="%s">'
                          '<mxGeometry relative="1" as="geometry"><Array as="points">%s</Array></mxGeometry>'
                          '</mxCell>' % (self._id('w'), style, a.id, b.id, pts))

    def save(self):
        os.makedirs(self.out_dir, exist_ok=True)
        self.text(self.title, 0, self.top - 150, 1100, 30, size=20)
        self.text(self.note, 0, self.top - 112, 1100, 90, size=13, bold=False)
        model = ('<mxGraphModel grid="1" gridSize="10" guides="1" connect="1" arrows="1" page="0">'
                 '<root><mxCell id="0"/><mxCell id="1" parent="0"/>%s</root></mxGraphModel>' % ''.join(self.cells))
        path = os.path.join(self.out_dir, self.name + '.drawio')
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write('<mxfile compressed="false"><diagram id="%s" name="%s">%s</diagram></mxfile>\n' % (
                self.name, self.name, model))
        return path


# ---------------------------------------------------------------------------
# routing from the TTL header
# ---------------------------------------------------------------------------
def exit_y(board, pad):
    y = board.at(pad)[1]
    return y - ROW if pad.endswith(' TTL') else y + ROW if pad.endswith(' 5V') else y


def header_wires(d, board, conns, x0, exit=exit_y):
    """conns: (pad, part, pin, colour, top_level or None). A top_level makes the wire come in from above at
    that y (for pads inside a board picture); otherwise it comes in from the left at the pin's height.
    Wires going up get the inner lanes (upper pads first), wires going down the outer ones (lower pads first)."""
    rows = []
    for pad, part, pin, colour, level in conns:
        e = exit(board, pad)
        tx, ty = part.at(pin)
        rows.append(dict(pad=pad, part=part, pin=pin, colour=colour, e=e, tx=tx, ty=ty, level=level,
                         y=level if level is not None else ty))
    up = sorted((r for r in rows if r['y'] < r['e']), key=lambda r: r['e'])
    down = sorted((r for r in rows if r['y'] >= r['e']), key=lambda r: -r['e'])
    for i, r in enumerate(up + down):
        lane = x0 + i * LANE
        px = board.at(r['pad'])[0]
        pts = [(px, r['e'])] if r['e'] != board.at(r['pad'])[1] else []
        pts += [(lane, r['e']), (lane, r['y'])]
        if r['level'] is not None:
            pts.append((r['tx'], r['level']))
        d.wire(board, r['pad'], r['part'], r['pin'], r['colour'], pts)
    return x0 + len(rows) * LANE


def stack(heights, centre):
    """Top y of parts stacked with GAP, centred on y = centre."""
    total = sum(heights) + GAP * (len(heights) - 1)
    y, out = centre - total / 2, []
    for h in heights:
        out.append(y)
        y += h + GAP
    return out


def power(d, board):
    """12 V supply left of the board on POW (polarity does not matter: the board has a bridge rectifier)."""
    ps = SHAPES['12 V DC power supply']
    if ps.pins[0][1] < ps.w / 2:                  # pins on the left: turn it round
        ps = ps.mirrored('12 V DC power supply (wires right)')
    ps = StencilShape(ps)
    p1, p2 = board.at('POW ~1'), board.at('POW ~2')
    cy = (p1[1] + p2[1]) / 2
    s = d.add(ps, 'Power supply 12-18 V', board.x - 90 - ps.w, cy - ps.h / 2)
    pins = sorted(ps.pins, key=lambda n: s.at(n)[1])               # upper pin first
    pads = sorted(('POW ~1', 'POW ~2'), key=lambda n: board.at(n)[1])
    for k, (pin, pad) in enumerate(zip(pins, pads)):
        sx, sy = s.at(pin)
        lane = board.x - 50 + 20 * k        # the supply is centred on the pads: one wire up, one down
        d.wire(s, pin, board, pad, POW_C, [(lane, sy), (lane, board.at(pad)[1])])


def basic_board(d):
    return d.add(BASIC, 'IO-Core Basic', 0, 0)


def header_centre(board, pads):
    ys = [exit_y(board, p) for p in pads]
    return (min(ys) + max(ys)) / 2


# ---------------------------------------------------------------------------
# the diagrams
# ---------------------------------------------------------------------------
def servos():
    d = Diagram('servos-16', 'IO-Core Basic: 16 servos',
                'A servo cable fits straight on a column of the header: orange = TTL, red = 5V, brown = GND. '
                'Check the colours of your servo first. A servo that blocks draws a lot of current: keep the '
                'servo arms free.')
    b = basic_board(d)
    power(d, b)
    shape = StencilShape(SHAPES['Servo (cable left)'])
    ports = list(range(16, 0, -1))                                   # P16 at the top
    x0 = b.x + b.w + 30
    xp = x0 + 3 * len(ports) * LANE + 40
    tops = stack([shape.h] * len(ports), header_centre(b, ['P1 TTL', 'P16 TTL']))
    conns = []
    for p, y in zip(ports, tops):
        s = d.add(shape, 'Servo P%d' % p, xp, y)
        conns += [('P%d TTL' % p, s, 'SIG', SERVO_C['SIG'], None), ('P%d 5V' % p, s, '+5V', SERVO_C['+5V'], None),
                  ('P%d GND' % p, s, 'GND', SERVO_C['GND'], None)]
    header_wires(d, b, conns, x0)
    return d


def relays():
    d = Diagram('relays-16', 'IO-Core Basic: 16 relays on two 8-channel relay modules',
                'IN1-IN8 on TTL, VCC on 5V, GND on GND (the modules are drawn upside down so the wires do not '
                'cross). A relay per output: use modules that switch on HIGH (jumper H/L on H). Frog relays on '
                'modules that switch on LOW: tick "Relays switch on LOW" in the program. All 16 relays on at '
                'once draw more than 1 A from the 5 V: feed the relay coils through JD-VCC from their own 5 V '
                'supply if that is too much.')
    b = basic_board(d)
    power(d, b)
    mod = StencilShape(vflip(SHAPES['Relay module 8-channel (5 V)'], 'Relay module 8-channel (5 V), upside down'))
    x0 = b.x + b.w + 30
    xp = x0 + 20 * LANE + 40
    tops = stack([mod.h, mod.h], header_centre(b, ['P1 GND', 'P17 5V']))
    hi = d.add(mod, 'Relay module 8-ch (P9-P16)', xp, tops[0])
    lo = d.add(mod, 'Relay module 8-ch (P1-P8)', xp, tops[1])
    conns = [('P17 5V', hi, 'VCC', V5, None)]
    conns += [('P%d TTL' % (8 + i), hi, 'IN%d' % i, SIG, None) for i in range(8, 0, -1)]
    conns += [('P9 GND', hi, 'GND', GND, None), ('P9 5V', lo, 'VCC', V5, None)]
    conns += [('P%d TTL' % i, lo, 'IN%d' % i, SIG, None) for i in range(8, 0, -1)]
    conns += [('P1 GND', lo, 'GND', GND, None)]
    header_wires(d, b, conns, x0)
    return d


def leds():
    d = Diagram('leds-8', 'IO-Core Basic: 8 LEDs',
                'Each LED from TTL (long leg, +) to GND. Every port has a 330 ohm resistor on the board, so an '
                'LED gets about 9 mA and needs no resistor of its own. The microcontroller gives about '
                '150-200 mA in total: keep it to about 8 LEDs on at the same time, or use low-current LEDs.')
    b = basic_board(d)
    power(d, b)
    shape = StencilShape(SHAPES['LED (resistor on the board)'])
    ports = list(range(8, 0, -1))
    x0 = b.x + b.w + 30
    xp = x0 + 2 * len(ports) * LANE + 40
    tops = stack([shape.h] * len(ports), header_centre(b, ['P1 TTL', 'P8 GND']))
    conns = []
    for p, y in zip(ports, tops):
        s = d.add(shape, 'LED P%d' % p, xp, y)
        conns += [('P%d TTL' % p, s, '+', SIG, None), ('P%d GND' % p, s, '-', GND, None)]
    header_wires(d, b, conns, x0)
    return d


def buttons():
    d = Diagram('button-addons', 'IO-Core Basic: 16 buttons on two Button Addons (P17 and P18)',
                'Each Button Addon is a resistor ladder: 8 buttons on one analog input. Its header goes to '
                'P17 or P18 (OUT on TTL, 5V on 5V, GND on GND). A button goes between its number and COM. '
                'Set the ladder values of P17 / P18 in the program.')
    b = basic_board(d)
    power(d, b)
    btn = StencilShape(SHAPES['Push button (vertical)'])
    x0 = b.x + b.w + 30
    xp = x0 + 6 * LANE + 60
    block = ADDON.h + 30 + btn.h + 40                                # addon, buttons, COM bus
    tops = stack([block, block], header_centre(b, ['P17 GND', 'P18 TTL']) + 60)
    conns = []
    for port, top in zip((18, 17), tops):
        a = d.add(ADDON, 'Button Addon on P%d' % port, xp, top, label_right=True)
        lvl = {'OUT (P17/P18)': top - 12, '+5V': top - 24, 'GND': top - 36}
        conns += [('P%d TTL' % port, a, 'OUT (P17/P18)', SIG, lvl['OUT (P17/P18)']),
                  ('P%d 5V' % port, a, '+5V', V5, lvl['+5V']),
                  ('P%d GND' % port, a, 'GND', GND, lvl['GND'])]
        bus = top + ADDON.h + 30 + btn.h + 16
        cx, cy = a.at('COM right')
        for i in range(1, 9):
            px, py = a.at('Button %d' % i)
            s = d.add(btn, '', px - btn.w * btn.pins['1'][0], top + ADDON.h + 30)
            d.wire(a, 'Button %d' % i, s, '1', SIG)
            bx, by = s.at('2')
            d.wire(s, '2', a, 'COM right', GND, [(bx, bus), (cx, bus)])
    header_wires(d, b, conns, x0)
    return d


DIAGRAMS = [servos, relays, leds, buttons]


def main(diagrams=DIAGRAMS):
    keep = '--no-svg' in sys.argv
    js = None if keep else export_svg.viewer()
    for make in diagrams:
        path = make().save()
        if keep:
            print(os.path.relpath(path, HERE))
            continue
        dst = export_svg.export(path, js)
        os.remove(path)
        print('%-45s %4d kB' % (os.path.relpath(dst, HERE), os.path.getsize(dst) // 1024))


if __name__ == '__main__':
    main()
