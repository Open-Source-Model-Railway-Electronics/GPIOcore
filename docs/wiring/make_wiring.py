"""Wiring diagrams for the IOcore examples, generated from the example board files.

    python docs/wiring/make_wiring.py [example ...] [--no-svg]

Reads software/IOcore-Configurator/examples/*.json and writes docs/wiring/examples/<example>.drawio.svg: the
IOcore board (from iocore-library.xml) with every part the example needs, wired to the board pads. The
.drawio.svg is a picture (GitHub, the docs) that VS Code / draw.io open as an editable diagram; it is made by
export_svg.py with draw.io's own renderer. --no-svg keeps the plain .drawio files instead. Run make_library.py
first when a board or a shape changed.

Rules (the same as in docs/examples.md):
- servos, frog relays, buttons, detectors, joystick and ladders on the TTL header (signal, 5V, GND);
- coils, lamps, signals, LED strips and the relays of a plain relay decoder on the amplified outputs (OUT,
  they switch to GND), with their + on the VCC (+) terminal between two outputs;
- a stall motor (MP1) needs both polarities, so it gets two relay channels as an H-bridge;
- power on POW, DCC on DCC, a speaker on SPK, the board link on LINK OUT -> LINK IN of the next board.
"""
import csv
import html
import json
import os
import re
import sys
from xml.sax.saxutils import escape

import make_library as L

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES = os.path.join(L.REPO, 'software', 'IOcore-Configurator', 'examples')
OUT_DIR = os.path.join(HERE, 'examples')
SCALE = 10                      # px per mm for the board in the diagrams
PINS = [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 17, 18, 19]     # P1-P16 = D3-D12, A0-A5
LANE = 9.5                      # px beside a header pin: the TTL wire leaves left, the 5V wire right
STEP = 9                        # px between two horizontal wire levels
GAP = 40                        # px between two parts (plus their wire lanes)

# wire colours
SIG, V5, GND, VP, OUTW = '#1971c2', '#e03131', '#212529', '#c2255c', '#e8590c'
SERVO_C = ('#f08c00', '#e03131', '#8b5a2b')
DCC_C, FROG_C, RAIL_A, RAIL_B = '#7048e8', '#f08c00', '#495057', '#868e96'


# ---------------------------------------------------------------------------
# library: board picture and shapes
# ---------------------------------------------------------------------------
def load_board():
    text = open(os.path.join(HERE, 'iocore-library.xml'), encoding='utf-8').read()
    lib = json.loads(html.unescape(re.search(r'<mxlibrary>(.*)</mxlibrary>', text, re.S).group(1)))
    entry = next(e for e in lib if e['title'] == 'IOcore board')
    style = html.unescape(re.search(r'style="([^"]*)"', entry['xml']).group(1))
    pads = {}
    with open(os.path.join(HERE, 'boards', 'IO-Core-pins.csv'), encoding='utf-8') as f:
        for r in csv.DictReader(f):
            pads[r['name']] = (float(r['x_mm']), float(r['y_mm']), float(r['fx']), float(r['fy']))
    w_mm, h_mm = entry['w'] / L.PX_PER_MM, entry['h'] / L.PX_PER_MM
    return style, round(w_mm * SCALE), round(h_mm * SCALE), pads


BOARD_STYLE, BW, BH, PADS = load_board()
SHAPES = {s.title: s for s in L.components()}
SHAPES['Turnout (points right)'] = L.turnout('right', wired_left=True)


def net_label(text, colour):
    """A net label: a short wire to a named supply (+V, GND) instead of a long wire."""
    s = L.Shape('Net ' + text, 60, 24)
    s.line([(0, 12), (16, 12)], stroke=colour, sw=1.5)
    s.rect(16, 2, 42, 20, fill='#ffffff', stroke=colour, sw=1.2, r=4)
    s.text(37, 12, text, size=10, align='center', colour=colour, bold=True)
    s.pins.append(('net', 0, 12))
    return s


def top_parts():
    """Speaker, DCC and power for above the board: pins at the bottom, one pad pitch (3.5 mm) apart, in the
    order of the terminals on the board, so the wires drop straight down without crossing."""
    pitch = 3.5 * SCALE
    sp = L.Shape('Speaker (top)', 100, 80)
    sp.body(0, 0, 100, 60)
    sp.rect(36, 14, 10, 16, fill='#ffffff', stroke=L.INK, sw=1.2)
    sp.line([(46, 14), (62, 4), (62, 40), (46, 30)], stroke=L.INK, sw=1.2, fill='#ffffff', close=True)
    sp.pin('SPK2', 'B', 50 - pitch / 2, '2')
    sp.pin('SPK1', 'B', 50 + pitch / 2, '1')
    dc = L.Shape('DCC (top)', 140, 80)
    dc.body(0, 0, 140, 60)
    dc.text(40, 24, 'DCC', size=13, align='center', bold=True)
    for x in (88, 102):
        dc.line([(x, 10), (x, 34)], stroke='#868e96', sw=2)
    for y in (14, 22, 30):
        dc.line([(84, y), (106, y)], stroke='#868e96', sw=1.5)
    dc.pin('K', 'B', 70 - pitch / 2)
    dc.pin('J', 'B', 70 + pitch / 2)
    ps = L.Shape('Power (top)', 140, 80)
    ps.body(0, 0, 140, 60)
    ps.text(44, 24, '12 V', size=13, align='center', bold=True)
    ps.line([(84, 18), (108, 18)], sw=1.5)
    for i in range(3):
        ps.line([(84 + 9 * i, 23), (90 + 9 * i, 23)], sw=1.5)
    ps.pin('-', 'B', 70 - pitch / 2, '−')
    ps.pin('+', 'B', 70 + pitch / 2, '+')
    return sp, dc, ps


for _s in top_parts():
    SHAPES[_s.title] = _s
SHAPES['Net +V'] = net_label('+V', VP)
SHAPES['Net GND'] = net_label('GND', GND)
STYLE_CACHE = {}


def shape_style(shape):
    if shape.title not in STYLE_CACHE:
        STYLE_CACHE[shape.title] = (L.COMPONENT_STYLE % L.compress(shape.stencil())).replace('html=1;', 'html=0;')
    return STYLE_CACHE[shape.title]


def ttl(p):
    return {17: 'P17 TTL (A6)', 18: 'P18 TTL (A7)'}.get(p, 'P%d TTL' % p)


def v5(p):
    return 'P%d 5V' % p


def gnd(p):
    return 'P%d GND' % p


def out_pad(p):
    return 'P%d OUT' % p


def vcc(p):
    m = (p - 1) // 2 * 2 + 1
    return 'VCC (+) P%d/P%d' % (m, m + 1)


def pnum(pin):
    """Arduino pin (or 20/21 = A6/A7) -> P number."""
    return {20: 17, 21: 18}.get(pin) or PINS.index(pin) + 1


def pad_lane(name):
    if ' TTL' in name:
        return -LANE
    if name.endswith(' 5V'):
        return LANE
    return 0


# ---------------------------------------------------------------------------
# diagram model
# ---------------------------------------------------------------------------
class Part:
    def __init__(self, shape, label, host=None):
        self.shape, self.label, self.host = shape, label, host
        self.x = self.y = 0
        self.id = None
        self.sats = []                     # satellite parts (wired to this part, not to the board)
        self.anchor = None                 # (pin of the host, dx): placed right next to that pin
        if host:
            host.sats.append(self)

    @property
    def w(self):
        return self.shape.w

    @property
    def h(self):
        return self.shape.h

    def pin(self, name):
        for n, px, py in self.shape.pins:
            if n == name:
                side = 'L' if px == 0 else 'R' if px == self.w else 'T' if py == 0 else 'B'
                return px, py, side
        raise KeyError('%s has no pin %s' % (self.shape.title, name))


class Wire:
    """A wire from a board pad to a part pin."""

    def __init__(self, part, pin, pad, colour, board=None):
        self.part, self.pin, self.pad, self.colour = part, pin, pad, colour
        self.board = board                 # None = the main board


class Link:
    """A wire between two parts (routed by draw.io)."""

    def __init__(self, a, pa, b, pb, colour):
        self.a, self.pa, self.b, self.pb, self.colour = a, pa, b, pb, colour


class Diagram:
    def __init__(self, title):
        self.title = title
        self.cells = []
        self.n = 0
        self.bottom, self.top = [], []     # parts below / above the board (not satellites)
        self.wires, self.links = [], []
        self.notes = []
        self.extra_boards = []

    def nid(self, prefix):
        self.n += 1
        return '%s%d' % (prefix, self.n)

    def part(self, shape_title, label, where='bottom', host=None):
        p = Part(SHAPES[shape_title], label, host)
        if not host:
            (self.bottom if where == 'bottom' else self.top).append(p)
        return p

    def wire(self, part, pin, pad, colour):
        assert pad in PADS, pad
        self.wires.append(Wire(part, pin, pad, colour))

    def link(self, a, pa, b, pb, colour):
        self.links.append(Link(a, pa, b, pb, colour))

    # cells ----------------------------------------------------------------
    def vertex(self, value, style, x, y, w, h, tooltip=None, prefix='v'):
        cid = self.nid(prefix)
        v = escape(value, {'"': '&quot;', '\n': '&#xa;'})
        st = escape(style, {'"': '&quot;'})
        if tooltip:
            self.cells.append('<UserObject label="%s" tooltip="%s" id="%s"><mxCell style="%s" vertex="1" parent="1">'
                              '<mxGeometry x="%s" y="%s" width="%s" height="%s" as="geometry"/></mxCell></UserObject>'
                              % (v, escape(tooltip, {'"': '&quot;'}), cid, st, fmt(x), fmt(y), fmt(w), fmt(h)))
        else:
            self.cells.append('<mxCell id="%s" value="%s" style="%s" vertex="1" parent="1">'
                              '<mxGeometry x="%s" y="%s" width="%s" height="%s" as="geometry"/></mxCell>'
                              % (cid, v, st, fmt(x), fmt(y), fmt(w), fmt(h)))
        return cid

    def edge(self, src, sfx, sfy, dst, dfx, dfy, colour, points=None, width=1.5, auto=False):
        style = ('endArrow=none;html=0;rounded=0;jumpStyle=arc;jumpSize=6;strokeWidth=%s;strokeColor=%s;%s'
                 'exitX=%s;exitY=%s;exitDx=0;exitDy=0;exitPerimeter=0;'
                 'entryX=%s;entryY=%s;entryDx=0;entryDy=0;entryPerimeter=0;') % (
            width, colour, 'edgeStyle=orthogonalEdgeStyle;' if auto else 'edgeStyle=none;',
            round(sfx, 4), round(sfy, 4), round(dfx, 4), round(dfy, 4))
        pts = ''
        if points:
            pts = '<Array as="points">%s</Array>' % ''.join('<mxPoint x="%s" y="%s"/>' % (fmt(x), fmt(y))
                                                            for x, y in points)
        self.cells.append('<mxCell id="%s" style="%s" edge="1" parent="1" source="%s" target="%s">'
                          '<mxGeometry relative="1" as="geometry">%s</mxGeometry></mxCell>'
                          % (self.nid('w'), escape(style, {'"': '&quot;'}), src, dst, pts))

    def xml(self):
        model = ('<mxGraphModel grid="1" gridSize="10" guides="1" connect="1" arrows="1" page="0" math="0" '
                 'shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>%s</root></mxGraphModel>'
                 % ''.join(self.cells))
        name = escape(self.title, {'"': '&quot;'})
        return '<mxfile compressed="false"><diagram id="wiring" name="%s">%s</diagram></mxfile>\n' % (name, model)


def fmt(v):
    v = round(v, 1)
    return str(int(v)) if v == int(v) else str(v)


# ---------------------------------------------------------------------------
# layout and routing
# ---------------------------------------------------------------------------
def pad_xy(pad, bx, by):
    x_mm, y_mm, fx, fy = PADS[pad]
    return bx + fx * BW, by + fy * BH


def col_gap(part):
    """Room between a part (and its anchored labels) and its satellite column: one lane per wire."""
    n = len({(id(k.a), k.pa) for k in LINKS if k.a is part and not k.b.anchor})
    return 40 + 8 * n


def group_size(part):
    """Width and height of a part with its satellites (in a column to its right)."""
    w, h = part.w, part.h
    col = [s for s in part.sats if not s.anchor]
    shift = max([s.anchor[1] + s.w for s in part.sats if s.anchor] + [0])
    if col:
        sw = max(s.w for s in col)
        sh = sum(s.h for s in col) + 50 * (len(col) - 1)
        w += col_gap(part) + shift + sw
        h = max(h, sh)
    else:
        w += shift
    return w, h


def place_sats(part):
    """Satellites in a column right of their host, spread over its height."""
    shift = 0
    for s in part.sats:
        if s.anchor:
            pin, dx = s.anchor
            s.x, s.y = part.x + part.w + dx, part.y + part.pin(pin)[1] - s.h / 2
            shift = max(shift, dx + s.w)
    col = [s for s in part.sats if not s.anchor]
    if not col:
        return
    x = part.x + part.w + col_gap(part) + shift
    total = sum(s.h for s in col) + 50 * (len(col) - 1)
    y = part.y + max(0, (part.h - total) / 2)
    for s in col:
        s.x, s.y = x, y
        y += s.h + 50


def lanes_for(parts, wires, below):
    """The x of the vertical lane next to each part pin that gets a board wire (deeper pin = farther out)."""
    lane = {}
    for p in parts:
        for side in ('L', 'R'):
            pins = sorted({w.pin for w in wires if w.part is p and p.pin(w.pin)[2] == side},
                          key=lambda n: p.pin(n)[1] if below else -p.pin(n)[1])
            for rank, n in enumerate(pins):
                lane[(id(p), n)] = (p.x - 14 - 9 * rank) if side == 'L' else (p.x + p.w + 14 + 9 * rank)
    return lane


def side_counts(p, wires):
    left = len({w.pin for w in wires if w.part is p and p.pin(w.pin)[2] == 'L'})
    right = len({w.pin for w in wires if w.part is p and p.pin(w.pin)[2] == 'R'})
    return left, right


def assign_levels(items):
    """items: (key, src_x, dst_x). Returns {key: level}. Wires going left: the leftmost source gets the level
    nearest the board; going right: the rightmost. A level is shared when the spans do not overlap."""
    taken = {}                                         # level -> [(lo, hi)]
    levels = {}

    def fit(key, lo, hi, start):
        lv = start
        while any(not (hi + 4 < a or lo - 4 > b) for a, b in taken.get(lv, [])):
            lv += 1
        taken.setdefault(lv, []).append((lo, hi))
        levels[key] = lv
        return lv

    left = sorted((i for i in items if i[2] < i[1] - 0.5), key=lambda i: i[1])
    right = sorted((i for i in items if i[2] > i[1] + 0.5), key=lambda i: -i[1])
    for seq in (left, right):
        last = -1
        for key, sx, dx in seq:
            last = fit(key, min(sx, dx), max(sx, dx), last + 1)
    return levels


def route(d, parts, wires, bx, by, below):
    """Place parts in a row below (or above) the board and route the board wires to them."""
    if not parts:
        return 0
    # order parts by the mean x of their board pads
    def key(p):
        xs = [pad_xy(w.pad, bx, by)[0] for w in wires if w.part is p]
        return sum(xs) / len(xs) if xs else bx + BW / 2
    parts.sort(key=key)
    widths = []
    for i, p in enumerate(parts):
        gw, gh = group_size(p)
        l, r = side_counts(p, wires)
        widths.append((gw, l, r))
    total = sum(w for w, _, _ in widths)
    for i in range(1, len(parts)):
        total += GAP + 9 * (widths[i - 1][2] + widths[i][1])
    # below: centred on the board; above: centred over the pads (power, DCC, speaker sit at one end)
    pads = [pad_xy(w.pad, bx, by)[0] for w in wires]
    x = (bx + BW / 2 if below else sum(pads) / len(pads)) - total / 2
    for i, p in enumerate(parts):
        if i:
            x += GAP + 9 * (widths[i - 1][2] + widths[i][1])
        p.x = x
        x += widths[i][0]
    # levels: source = the pad lane, destination = the part pin lane
    lane = lanes_for(parts, wires, below)
    items = []
    for k, w in enumerate(wires):
        sx = pad_xy(w.pad, bx, by)[0] + pad_lane(w.pad)
        px, py, side = w.part.pin(w.pin)
        dx = lane[(id(w.part), w.pin)] if side in 'LR' else w.part.x + px
        items.append((k, sx, dx))
    levels = assign_levels(items)
    nlev = max(levels.values()) + 1 if levels else 0
    edge_y = by + BH + 30 if below else by - 30
    row_gap = STEP * nlev + 40
    for p in parts:
        gw, gh = group_size(p)
        p.y = edge_y + row_gap if below else edge_y - row_gap - max(p.h, gh)
        if not below:
            p.y += max(p.h, gh) - p.h          # bottom-aligned above the board
        place_sats(p)
    # cells for the parts, then the wires
    for p in parts:
        add_part(d, p)
    for k, w in enumerate(wires):
        _, sx, dx = items[k]
        x0, y0 = pad_xy(w.pad, bx, by)
        px, py, side = w.part.pin(w.pin)
        ty = w.part.y + py
        lv = levels.get(k)
        pts = []
        if abs(sx - x0) > 0.1:
            pts.append((sx, y0))
        if lv is not None:
            ly = edge_y + STEP * lv if below else edge_y - STEP * lv
            pts += [(sx, ly), (dx, ly)]
        if side in 'LR':
            pts.append((dx, ty))
        x_mm, y_mm, fx, fy = PADS[w.pad]
        d.edge(w.board or 'board', fx, fy, w.part.id, px / w.part.w, py / w.part.h, w.colour, pts)
    return row_gap + max(group_size(p)[1] for p in parts)


def add_part(d, p):
    style = shape_style(p.shape)
    if p.id is None:
        p.id = d.vertex(p.label, style, p.x, p.y, p.w, p.h, p.shape.note, prefix='p')
    for s in p.sats:
        add_part(d, s)


def draw_links(d):
    """Wires from a part to its satellites: right from the pin to its own lane, along the lane, into the pin."""
    # lanes: per host, one per source pin. Wires going down: the lowest source gets the nearest lane, wires
    # going up: the highest source; then the wires do not cross each other.
    lanes = {}
    hosts = {}
    for k in d.links:
        if not k.b.anchor:
            hosts.setdefault(id(k.a), {}).setdefault(k.pa, k)
    for hid, srcs in hosts.items():
        def ends(k):
            return k.a.y + k.a.pin(k.pa)[1], k.b.y + k.b.pin(k.pb)[1]
        down = sorted((k for k in srcs.values() if ends(k)[1] >= ends(k)[0]), key=lambda k: -ends(k)[0])
        up = sorted((k for k in srcs.values() if ends(k)[1] < ends(k)[0]), key=lambda k: ends(k)[0])
        for i, k in enumerate(up + down):
            shift = max([s.anchor[1] + s.w for s in k.a.sats if s.anchor] + [0])
            lanes[(hid, k.pa)] = k.a.x + k.a.w + shift + 20 + 8 * i
    for k in d.links:
        ax, ay, _ = k.a.pin(k.pa)
        bx_, by_, side = k.b.pin(k.pb)
        x0, y0 = k.a.x + ax, k.a.y + ay
        x1, y1 = k.b.x + bx_, k.b.y + by_
        if k.b.anchor:
            pts = []
        else:
            lx = lanes[(id(k.a), k.pa)]
            if side == 'L':
                pts = [(lx, y0), (lx, y1)]
            else:                                  # pin on the far side: around under the part
                ty = k.b.y + k.b.h + 12
                rx = k.b.x + k.b.w + 16
                pts = [(lx, y0), (lx, ty), (rx, ty), (rx, y1)]
        d.edge(k.a.id, ax / k.a.w, ay / k.a.h, k.b.id, bx_ / k.b.w, by_ / k.b.h, k.colour, pts)


# ---------------------------------------------------------------------------
# what each example needs
# ---------------------------------------------------------------------------
def relay_modules(d, channels, via_out=False):
    """channels: list of (P number, label). Consecutive P numbers share a module (1/2/4/8 channels).
    Returns {P number: (module part, channel number)}."""
    chans = sorted(channels)
    runs, run = [], []
    for p, lab in chans:
        if run and (p != run[-1][0] + 1 or len(run) == 8):
            runs.append(run)
            run = []
        run.append((p, lab))
    if run:
        runs.append(run)
    where = {}
    for run in runs:
        n = next(k for k in (1, 2, 4, 8) if k >= len(run))
        first = run[0][0]
        label = 'Relay module %d-ch (P%d%s)' % (n, first, '' if len(run) == 1 else '-P%d' % run[-1][0])
        m = d.part('Relay module %d-channel (5 V)' % n, label)
        for i, (p, lab) in enumerate(run):
            ch = i + 1
            d.wire(m, 'IN' if n == 1 else 'IN%d' % ch, out_pad(p) if via_out else ttl(p), SIG)
            where[p] = (m, ch)
        d.wire(m, 'VCC', v5(first), V5)
        d.wire(m, 'GND', gnd(first), GND)
    return where


def contact(module, ch, name):
    n = int(re.search(r'(\d+)-channel', module.shape.title).group(1))
    return name if n == 1 else '%s%d' % (name, ch)


def signal_part(d, o, label):
    lamps = [(l, o['pin' + l]) for l in 'ABCD' if o.get('pin' + l) is not None]
    used = ''.join(l for l, _ in lamps)
    shape, names = {
        'AD': ('Main signal DE Hp0/Hp1 (red/green)', {'A': 'green', 'D': 'red'}),
        'ABD': ('Signal NL (3 lamps)', {'A': 'green', 'B': 'yellow', 'D': 'red'}),
        'ABCD': ('Signal 4 lamps (green, yellow, white, red)', {'A': 'green', 'B': 'yellow', 'C': 'white', 'D': 'red'}),
        'AB': ('Signal 2 lamps (green, yellow)', {'A': 'green', 'B': 'yellow'}),
    }[used]
    s = d.part(shape, label)
    first = pnum(lamps[0][1])
    d.wire(s, '+', vcc(first), VP)
    for l, pin in lamps:
        d.wire(s, names[l], out_pad(pnum(pin)), OUTW)


def lamp(d, pin, label):
    p = pnum(pin)
    s = d.part('LED + resistor', label)
    d.wire(s, '+', vcc(p), VP)
    d.wire(s, '-', out_pad(p), OUTW)


LINKS = []


def build(name, cfg):
    d = Diagram(name)
    LINKS.clear()
    d.links = LINKS
    outs = [o for o in cfg['outputs'] if o['type'] != 'notInUse']
    ins = [i for i in cfg['inputs'] if i['type'] != 'notInUse']
    label = lambda o, *pins: '%s (%s)' % (o.get('name') or o['type'], ', '.join('P%d' % pnum(p) for p in pins))

    # relays: frog relays (TTL, active low with invertFrog), MP1 H-bridges (TTL), relay decoder (OUT)
    frog, hbridge, plain = [], [], []
    for o in outs:
        for r in ('relayA', 'relayB', 'relayC'):
            if o.get(r) is not None:
                frog.append((pnum(o[r]), o.get('name', '')))
        if o['type'] == 'doubleSteady':
            hbridge += [(pnum(o['pinA']), ''), (pnum(o['pinB']), '')]
        if o['type'] == 'singleSteady' and o.get('name', '').startswith('Relay'):
            plain.append((pnum(o['pinA']), o['name']))
    rel = relay_modules(d, frog + hbridge)
    rel.update(relay_modules(d, plain, via_out=True))
    if frog:
        d.notes.append('Frog relays: the blue 5 V relay modules switch on LOW; this example has "Relays switch on '
                       'LOW" ticked. Feed rails A and B like the plain track.')
    if plain:
        d.notes.append('The relay inputs are on the amplified outputs (OUT): output on = relay on, also with '
                       'modules that switch on LOW. The module GND goes to the board GND.')
    if hbridge:
        d.notes.append('A stall motor needs both polarities and the amplified outputs only switch to GND, so each '
                       'motor gets two relay channels as an H-bridge (double steady: one on, one off). '
                       '+V = the VCC (+) terminal, GND = the board GND. Half of the relays are always on '
                       '(about 70 mA each from 5 V): with many motors, feed the relay coils from their own 5 V '
                       'on JD-VCC.')

    rgbw = {}
    for o in outs:
        t = o['type']
        if t == 'servo':
            s = d.part('Servo', label(o, o['pinA']))
            p = pnum(o['pinA'])
            for pin, pad, c in zip(('SIG', '+5V', 'GND'), (ttl(p), v5(p), gnd(p)), SERVO_C):
                d.wire(s, pin, pad, c)
        elif t == 'doublePulse':
            s = d.part('Coil turnout motor', label(o, o['pinA'], o['pinB']))
            d.wire(s, 'A', out_pad(pnum(o['pinA'])), OUTW)
            d.wire(s, 'B', out_pad(pnum(o['pinB'])), OUTW)
            d.wire(s, 'COM', vcc(pnum(o['pinA'])), VP)
        elif t == 'doubleSteady':
            ma, ca = rel[pnum(o['pinA'])]
            mb, cb = rel[pnum(o['pinB'])]
            m = d.part('Stall motor (MP1)', label(o, o['pinA'], o['pinB']), host=ma)
            d.link(ma, contact(ma, ca, 'COM'), m, 'M1', OUTW)
            d.link(mb, contact(mb, cb, 'COM'), m, 'M2', OUTW)
            for mod, ch in ((ma, ca), (mb, cb)):
                for c, net, col in (('NO', '+V', VP), ('NC', 'GND', GND)):
                    t_ = d.part('Net ' + net, '', host=mod)
                    t_.anchor = (contact(mod, ch, c), 24)
                    d.link(mod, contact(mod, ch, c), t_, 'net', col)
        elif t in ('fourToneSignal', 'blockSignal'):
            signal_part(d, o, o.get('name', 'Signal'))
        elif t in ('singleSteady', 'singleFlashing', 'singlePulse'):
            if not o.get('name', '').startswith('Relay') and o.get('pinA') is not None:
                lamp(d, o['pinA'], label(o, o['pinA']))
        elif t == 'lightEffect':
            pins = [o[k] for k in ('pinA', 'pinB', 'pinC', 'pinD') if o.get(k) is not None]
            for k, pin in enumerate(pins):
                lamp(d, pin, '%s %d (P%d)' % (o.get('name', 'Lamp'), k + 1, pnum(pin)))
        elif t == 'pwm':
            nm = o.get('name', '')
            if nm in ('Red', 'Green', 'Blue', 'White'):
                rgbw[nm[0]] = pnum(o['pinA'])
            elif 'IN1' in nm or 'IN2' in nm:
                rgbw.setdefault('motor', {})['IN1' if 'IN1' in nm else 'IN2'] = pnum(o['pinA'])
            else:
                lamp(d, o['pinA'], label(o, o['pinA']))
        elif t == 'soundEffect':
            if not any(p.shape.title == 'Speaker (top)' for p in d.top):
                s = d.part('Speaker (top)', 'Speaker (on-board DFPlayer)', 'top')
                d.wire(s, 'SPK1', 'SPK1', '#495057')
                d.wire(s, 'SPK2', 'SPK2', '#868e96')
                d.notes.append('Sound: put the MP3 files on the micro SD card of the DFPlayer on the board.')
        elif t == 'boardLink':
            d.extra_boards.append('Next board')
        # frog of a servo / coil turnout
        rs = [(r, pnum(o[r])) for r in ('relayA', 'relayB', 'relayC') if o.get(r) is not None]
        if rs:
            m0, c0 = rel[rs[0][1]]
            tn = d.part('Turnout (points right)', '%s frog' % o.get('name', 'Turnout'), host=m0)
            if len(rs) == 1:                               # unifrog: one change-over contact
                d.link(m0, contact(m0, c0, 'COM'), tn, 'Frog', FROG_C)
                d.link(m0, contact(m0, c0, 'NO'), tn, 'A', RAIL_A)
                d.link(m0, contact(m0, c0, 'NC'), tn, 'B', RAIL_B)
            else:                                          # electrofrog: relay A -> rail A, relay B -> rail B
                for (r, p), rail, col in zip(rs, ('A', 'B'), (RAIL_A, RAIL_B)):
                    m, c = rel[p]
                    d.link(m, contact(m, c, 'COM'), tn, 'Frog', FROG_C)
                    d.link(m, contact(m, c, 'NO'), tn, rail, col)
    if set(rgbw) & set('RGBW'):
        s = d.part('RGBW LED strip (12 V)', 'RGBW LED strip (%s)' % ', '.join(
            '%s P%d' % (k, rgbw[k]) for k in 'RGBW' if k in rgbw))
        d.wire(s, '+', vcc(rgbw['R']), VP)
        for k in 'RGBW':
            if k in rgbw:
                d.wire(s, k, out_pad(rgbw[k]), OUTW)
    if 'motor' in rgbw:
        mt = rgbw['motor']
        h = d.part('H-bridge DRV8874 (Pololu)', 'Motor driver (IN1 P%d, IN2 P%d)' % (mt['IN1'], mt['IN2']))
        d.wire(h, 'IN1', ttl(mt['IN1']), SIG)
        d.wire(h, 'IN2', ttl(mt['IN2']), SIG)
        d.wire(h, 'nSLEEP', v5(mt['IN1']), V5)
        d.wire(h, 'PMODE', v5(mt['IN2']), V5)
        d.wire(h, 'GND (logic)', gnd(mt['IN1']), GND)
        d.wire(h, 'VM', vcc(1), VP)
        d.wire(h, 'GND', gnd(mt['IN2']), GND)
        m = d.part('DC motor', 'Motor (or the track of an analog train)', host=h)
        d.link(h, 'OUT1', m, 'M1', OUTW)
        d.link(h, 'OUT2', m, 'M2', OUTW)

    # inputs
    ladders, follow, switch_pins = set(), {}, []
    rotary = name.startswith('day-night')
    for i in ins:
        a = i.get('analog')
        if a:
            ch = a['channel']
            p = 17 if ch == 6 else 18
            if a['mode'] == 'at':
                ladders.add(p)
            elif a['mode'] == 'follow':
                follow[ch] = p
            else:
                s = d.part('Occupancy detector', '%s (P%d, A%d)' % (i.get('name', 'Detector'), p, ch))
                d.wire(s, 'OUT', ttl(p), SIG)
                d.wire(s, 'GND', gnd(p), GND)
                d.wire(s, 'V+', v5(p), V5)
        elif i.get('pin') is not None:
            p = pnum(i['pin'])
            if i['type'] == 'sensor':
                s = d.part('Occupancy detector', '%s (P%d)' % (i.get('name', 'Detector'), p))
                d.wire(s, 'OUT', ttl(p), SIG)
                d.wire(s, 'GND', gnd(p), GND)
                d.wire(s, 'V+', v5(p), V5)
            elif rotary:
                switch_pins.append((p, i.get('name', '')))
            else:
                s = d.part('Push button', '%s (P%d)' % (i.get('name', 'Button'), p))
                d.wire(s, '1', ttl(p), SIG)
                d.wire(s, '2', gnd(p), GND)
    for p in sorted(ladders):
        s = d.part('Button ladder (PCB coming)', 'Button ladder (P%d = A%d)' % (p, p - 11))
        d.wire(s, 'OUT', ttl(p), SIG)
        d.wire(s, 'GND', gnd(p), GND)
    if follow:
        s = d.part('Joystick module', 'Joystick (X on A6, Y on A7)')
        if 6 in follow:
            d.wire(s, 'VRx', ttl(17), SIG)
        if 7 in follow:
            d.wire(s, 'VRy', ttl(18), SIG)
        d.wire(s, 'VCC', v5(17), V5)
        d.wire(s, 'GND', gnd(17), GND)
    if switch_pins:
        s = d.part('Rotary switch (4 positions)', 'Day part switch')
        for k, (p, nm) in enumerate(switch_pins):
            d.wire(s, str(k + 1), ttl(p), SIG)
        d.wire(s, 'C', gnd(switch_pins[0][0]), GND)

    # power, DCC
    ps = d.part('Power (top)', 'Power 12-18 V DC', 'top')
    d.wire(ps, '+', 'POW ~1', VP)
    d.wire(ps, '-', 'POW ~2', GND)
    if any(i.get('address') for i in ins):
        dc = d.part('DCC (top)', 'DCC', 'top')
        d.wire(dc, 'J', 'DCC A', DCC_C)
        d.wire(dc, 'K', 'DCC B', DCC_C)
    return d


def render(name, d):
    bx, by = 0, 0
    d.vertex('IOcore board', BOARD_STYLE.replace('html=1;', 'html=0;'), bx, by, BW, BH, prefix='board')
    d.cells[-1] = d.cells[-1].replace('id="board1"', 'id="board"')
    below = route(d, d.bottom, [w for w in d.wires if w.part in d.bottom], bx, by, True)
    above = route(d, d.top, [w for w in d.wires if w.part in d.top], bx, by, False)
    draw_links(d)
    if d.extra_boards:
        # the next board on the board link: LINK OUT TX/+5V -> LINK IN (polarity does not matter: AC optocoupler)
        nx = bx + BW + 260
        d.vertex('Next board (LINK IN)', BOARD_STYLE.replace('html=1;', 'html=0;'), nx, by, BW, BH, prefix='board')
        d.cells[-1] = d.cells[-1].replace('id="board%d"' % d.n, 'id="board2"')
        for k, (a, b, col) in enumerate((('LINK OUT TX', 'LINK IN 1', SIG), ('LINK OUT +5V', 'LINK IN 2', V5))):
            x0, y0 = pad_xy(a, bx, by)
            x1, y1 = pad_xy(b, nx, by)
            # up, straight across under the wires of the parts above the board, down: TX starts left of +5V and
            # ends right of it, so TX takes the higher level and the two do not cross
            ly = by - 22 + 8 * k
            fa, fb = PADS[a], PADS[b]
            d.edge('board', fa[2], fa[3], 'board2', fb[2], fb[3], col, [(x0, ly), (x1, ly)], width=2)
        d.notes.append('Board link: LINK OUT (TX, +5V) of this board to LINK IN of the next board, two wires. '
                       'Either way round (AC optocoupler); the boards need no common GND.')
    # title and notes, left of the board
    d.vertex(name, 'text;html=0;align=left;verticalAlign=top;fontSize=18;fontStyle=1;', bx - 460, by - 40, 420, 30,
             prefix='note')
    if d.notes:
        d.vertex('\n\n'.join('- ' + n for n in d.notes),
                 'text;html=0;whiteSpace=wrap;align=left;verticalAlign=top;fontSize=13;spacing=10;'
                 'fillColor=#fff9db;strokeColor=#fab005;rounded=1;arcSize=4;',
                 bx - 460, by, 420, 30 + 75 * len(d.notes), prefix='note')


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    # block signals are wired through the block PCB: their diagrams follow when that board is done
    names = [a for a in sys.argv[1:] if not a.startswith('--')] or sorted(
        f[:-5] for f in os.listdir(EXAMPLES) if f.endswith('.json') and not f.startswith('block-signals'))
    for name in names:
        cfg = json.load(open(os.path.join(EXAMPLES, name + '.json'), encoding='utf-8'))
        d = build(name, cfg)
        render(name, d)
        with open(os.path.join(OUT_DIR, name + '.drawio'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(d.xml())
        print('%-32s %3d parts %3d wires %3d links' % (
            name, len(d.bottom) + len(d.top) + sum(len(p.sats) for p in d.bottom), len(d.wires), len(d.links)))
    if '--no-svg' not in sys.argv:          # .drawio -> .drawio.svg (a picture that stays editable)
        import export_svg
        js = export_svg.viewer()
        for name in names:
            src = os.path.join(OUT_DIR, name + '.drawio')
            export_svg.export(src, js)
            os.remove(src)


if __name__ == '__main__':
    main()
