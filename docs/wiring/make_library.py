#!/usr/bin/env python3
"""Generate the IOcore draw.io wiring library.

Reads the KiCad board files and the board SVGs exported with kicad-cli, and writes:

  boards/<name>-clean.svg   board picture: green board, white silkscreen, gold pads, dark drill holes
  boards/<name>-pins.csv    wiring points (pad centres) with their position on the board
  iocore-library.xml        draw.io library: the boards (with connection points) and the components
  test-servo.drawio         small test diagram: a servo wired to P1 of the IOcore board

Usage:  python make_library.py [--preview DIR]
        --preview DIR also writes an SVG preview of every component shape into DIR (for checking).

Only the Python 3 standard library is used.
"""
import base64
import csv
import json
import math
import os
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..'))
BOARD_DIR = os.path.join(HERE, 'boards')

PX_PER_MM = 6            # library size of the board pictures
BOARD_GREEN = '#1e5631'
BOARD_EDGE = '#0f2d19'
SILK = '#ffffff'
GOLD = '#c9a227'
HOLE = '#1b1b1b'
LABEL = '#ffd43b'        # extra labels that are not on the real silkscreen

# KiCad export colours (default theme) -> layer
LAYER_COLOURS = {'#D0D2CD': 'edge', '#F2EDA1': 'silk', '#D864FF': 'mask'}


# ---------------------------------------------------------------------------
# KiCad S-expression reading
# ---------------------------------------------------------------------------
_TOK = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+')


def sexpr(text):
    stack = [[]]
    for m in _TOK.finditer(text):
        t = m.group(0)
        if t == '(':
            stack.append([])
        elif t == ')':
            node = stack.pop()
            stack[-1].append(node)
        else:
            if t[0] == '"':
                t = t[1:-1].replace('\\"', '"')
            stack[-1].append(t)
    return stack[0][0]


def kids(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def kid(node, key):
    r = kids(node, key)
    return r[0] if r else None


def read_pcb(path):
    """Return (board bbox (x0, y0, x1, y1) in mm, outline is a plain rectangle, list of pads)."""
    root = sexpr(open(path, encoding='utf-8').read())
    xs, ys, is_rect = [], [], False
    for key in ('gr_rect', 'gr_line', 'gr_arc', 'gr_circle', 'gr_poly'):
        for g in kids(root, key):
            layer = kid(g, 'layer')
            if not layer or layer[1] != 'Edge.Cuts':
                continue
            if key == 'gr_rect':
                is_rect = True
            for sub in g:
                if isinstance(sub, list) and sub[0] in ('start', 'end', 'mid', 'center', 'xy'):
                    xs.append(float(sub[1]))
                    ys.append(float(sub[2]))
                if isinstance(sub, list) and sub[0] == 'pts':
                    for xy in kids(sub, 'xy'):
                        xs.append(float(xy[1]))
                        ys.append(float(xy[2]))
    bbox = (min(xs), min(ys), max(xs), max(ys))
    is_rect = is_rect and not any(kid(g, "layer")[1] == "Edge.Cuts" for k in ("gr_line", "gr_arc") for g in kids(root, k))

    pads = []
    for fp in kids(root, 'footprint'):
        at = kid(fp, 'at')
        fx, fy = float(at[1]), float(at[2])
        rot = math.radians(float(at[3])) if len(at) > 3 else 0.0
        props = {p[1]: p[2] for p in kids(fp, 'property')}
        for p in kids(fp, 'pad'):
            pa = kid(p, 'at')
            lx, ly = float(pa[1]), float(pa[2])
            # KiCad: positive footprint angle = counter-clockwise on screen (y points down)
            x = fx + lx * math.cos(rot) + ly * math.sin(rot)
            y = fy - lx * math.sin(rot) + ly * math.cos(rot)
            drill = kid(p, 'drill')
            dsize = [float(v) for v in drill[1:] if isinstance(v, str) and re.match(r'^[\d.]+$', v)] if drill else []
            net = kid(p, 'net')
            func = kid(p, 'pinfunction')
            pads.append(dict(ref=props.get('Reference', ''), value=props.get('Value', ''),
                             num=p[1], kind=p[2], x=x, y=y,
                             net=net[2] if net else '', func=func[1] if func else '',
                             drill=min(dsize) if dsize else 0.0))
    return bbox, is_rect, pads


# ---------------------------------------------------------------------------
# Wiring points per board
# ---------------------------------------------------------------------------
def short_net(net):
    return net.split('/')[-1]


def peer_function(pads, net, ref):
    """Pin function of the pad of footprint <ref> on the same net (names unnamed connector nets)."""
    for p in pads:
        if p['ref'] == ref and p['net'] == net:
            return p['func'].replace('_', '')
    return '?'


def iocore_points(pads):
    pts = []
    by_ref = lambda refs: [p for p in pads if p['ref'] in refs]
    # TTL row: P1-P8 = left bank, P9-P16 = right bank, P17 = A6, P18 = A7 (as on the silkscreen)
    ttl_x = {}
    for p in by_ref({'J2801', 'J2802', 'J3001', 'J3002', 'J2901'}):
        n = short_net(p['net'])
        m = re.fullmatch(r'P([LR])_TTL(\d)', n)
        if m:
            col = 'P%d' % (int(m.group(2)) + (8 if m.group(1) == 'R' else 0))
        else:
            col = {'A6': 'P17', 'A7': 'P18'}[n]
        ttl_x[round(p['x'], 1)] = col
        pts.append((col + ' TTL' + (' (%s)' % n if n in ('A6', 'A7') else ''), p))
    for p in by_ref({'J2803', 'J2804', 'J3003', 'J3004', 'J2902'}):
        pts.append((ttl_x[round(p['x'], 1)] + ' 5V', p))
    for p in by_ref({'J2805', 'J2806', 'J3005', 'J3006', 'J2903'}):
        pts.append((ttl_x[round(p['x'], 1)] + ' GND', p))
    # amplified outputs on the two-level screw terminals
    amp = by_ref({'J2601', 'J2602', 'J2701', 'J2702'})
    names = {}
    for p in amp:
        m = re.fullmatch(r'P([LR])_A(\d)', short_net(p['net']))
        if m:
            names[id(p)] = 'P%d' % (int(m.group(2)) + (8 if m.group(1) == 'R' else 0))
    for p in amp:
        if id(p) in names:
            pts.append((names[id(p)] + ' OUT', p))
        else:  # VCC between two outputs: name it after its neighbours
            row = sorted((q for q in amp if q['ref'] == p['ref'] and abs(q['y'] - p['y']) < 0.1 and id(q) in names),
                         key=lambda q: q['x'])
            pts.append(('VCC (+) %s/%s' % (names[id(row[0])], names[id(row[1])]), p))
    # top screw terminals
    fixed = {('J1101', '1'): 'POW ~1', ('J1101', '2'): 'POW ~2',
             ('J301', '1'): 'DCC A', ('J301', '2'): 'DCC B',
             ('J3101', '1'): 'LINK IN 1', ('J3101', '2'): 'LINK IN 2',
             ('J3007', '1'): 'LINK OUT +5V', ('J3007', '2'): 'LINK OUT TX'}
    for p in pads:
        if (p['ref'], p['num']) in fixed:
            pts.append((fixed[(p['ref'], p['num'])], p))
        elif p['ref'] == 'J2501':
            pts.append((short_net(p['net']), p))          # SPK1 / SPK2
    return pts


def nx_points(pads):
    return [(short_net(p['net']), p) for p in pads if p['ref'] == 'J1' and not p['net'].startswith('unconnected')]


# top screw terminals shared by IO-Core Basic and Power-Core
CORE_TERMINALS = {('J1101', '1'): 'POW ~1', ('J1101', '2'): 'POW ~2',
                  ('J301', '1'): 'DCC A', ('J301', '2'): 'DCC B',
                  ('J3101', '1'): 'LINK IN 1', ('J3101', '2'): 'LINK IN 2',
                  ('J2901', '1'): 'LINK OUT TX', ('J2901', '2'): 'LINK OUT +5V'}


def port_name(net):
    """PO1..PO16 / P17 / P18 -> P1..P18; other nets keep their short name (+5VA -> 5V)."""
    n = short_net(net)
    return re.sub(r'^PO?(\d+)$', r'P\1', n).replace('+5VA', '5V')


def basic_points(pads):
    pts = [(CORE_TERMINALS[(p['ref'], p['num'])], p) for p in pads if (p['ref'], p['num']) in CORE_TERMINALS]
    pts += [(short_net(p['net']), p) for p in pads if p['ref'] == 'J2501']          # SPK1 / SPK2
    # TTL header: three 1x18 strips side by side, signal J1601 (P1-P18), 5V J1602, GND J1603; same pin = same port
    port = {p['num']: port_name(p['net']) for p in pads if p['ref'] == 'J1601'}
    for ref, suffix in (('J1601', 'TTL'), ('J1602', '5V'), ('J1603', 'GND')):
        pts += [('%s %s' % (port[p['num']], suffix), p) for p in pads if p['ref'] == ref]
    # 2x5 IDC headers for the satellite boards, named after the ports they carry
    for ref in ('J1001', 'J601', 'J701'):
        hdr = [p for p in pads if p['ref'] == ref]
        ports = sorted(int(port_name(p['net'])[1:]) for p in hdr if re.fullmatch(r'P\d+', port_name(p['net'])))
        for p in hdr:
            pts.append(('IDC P%d-P%d pin %s (%s)' % (ports[0], ports[-1], p['num'], port_name(p['net'])), p))
    return pts


def output_port(pads, net):
    """Port that switches an output: drain net -> MOSFET gate -> series resistor -> P<n>."""
    q = next(p for p in pads if p['ref'].startswith('Q') and p['func'] == 'D' and p['net'] == net)
    gate = next(p['net'] for p in pads if p['ref'] == q['ref'] and p['func'] == 'G')
    for r in pads:
        if r['ref'].startswith('R') and r['net'] == gate:
            other = next(o for o in pads if o['ref'] == r['ref'] and o['num'] != r['num'])
            if re.fullmatch(r'P\d+', short_net(other['net'])):
                return short_net(other['net'])
    return '?'


def power_points(pads):
    pts = [(CORE_TERMINALS[(p['ref'], p['num'])], p) for p in pads if (p['ref'], p['num']) in CORE_TERMINALS]
    for ref in sorted({p['ref'] for p in pads if p['value'] == 'Screw_Terminal_01x03'}):
        term = sorted((p for p in pads if p['ref'] == ref), key=lambda p: p['num'])
        outs = [output_port(pads, p['net']) for p in term if short_net(p['net']) != 'VCC']
        for p in term:
            if short_net(p['net']) == 'VCC':
                pts.append(('VCC (+) %s/%s' % tuple(outs), p))
            else:
                pts.append((output_port(pads, p['net']) + ' OUT', p))
    # J2101: P18 header for a Button Addon (GND, +5V, P18)
    header = {'1': 'P18 GND', '2': 'P18 5V', '3': 'P18 TTL'}
    pts += [(header[p['num']], p) for p in pads if p['ref'] == 'J2101']
    return pts


def addon_points(pads):
    header = {'1': 'OUT (P17/P18)', '2': '+5V', '3': 'GND'}
    pts = [(header[p['num']], p) for p in pads if p['ref'] == 'J1']
    # button row: the plated holes (terminal / pin header); the bare pads below them are the same nets
    row = sorted((p for p in pads if p['ref'] != 'J1' and p['ref'].startswith('J') and p['drill'] > 0),
                 key=lambda p: p['x'])
    for i, p in enumerate(row):
        n = short_net(p['net'])
        pts.append(('Button ' + n[1:] if n.startswith('B') else 'COM ' + ('left' if i == 0 else 'right'), p))
    return pts


def shield_points(pads):
    pts = []
    for p in pads:
        if p['ref'] == 'J401':
            pts.append(('POW ~' + p['num'], p))
        elif p['ref'] == 'J501':
            pts.append(('DCC ' + p['num'], p))
        elif p['ref'] == 'J301':
            pts.append((peer_function(pads, p['net'], 'U301'), p))     # SPK1 / SPK2 of the DFPlayer
        elif p['ref'] == 'A201':
            pts.append(('Nano ' + p['func'].replace('~{RESET}', 'RESET'), p))
    return pts


# Extra labels (yellow, so they differ from the real silkscreen) where the board has no readable
# silkscreen for a wiring point. Each label: (text, x_mm, y_mm, size_mm) from the board's top-left corner.
def iocore_labels(pts):
    pos = {n: (x, y) for n, x, y in pts}
    groups = [('SPK', ['SPK1', 'SPK2'], ['SPK1', 'SPK2']),
              ('LINK IN', ['LINK IN 1', 'LINK IN 2'], ['~', '~']),
              ('LINK OUT', ['LINK OUT TX', 'LINK OUT +5V'], ['TX', '+5V']),
              ('DCC', ['DCC A', 'DCC B'], ['A', 'B']),
              ('POW', ['POW ~1', 'POW ~2'], ['~', '~'])]
    out = []
    for title, names, short in groups:
        xs = [pos[n][0] for n in names]
        out.append((title, sum(xs) / len(xs), 1.25, 1.2))
        out += [(s, pos[n][0], 2.85, 0.85) for n, s in zip(names, short)]
    return out


def nx_labels(pts):
    return [(n[0] + n[-1], x - 2.1, y, 0.8) for n, x, y in pts]           # C1..C8, R1..R8, left of the strip


def shield_labels(pts):
    short = {'D0/RX': 'RX0', 'D1/TX': 'TX1', 'RESET': 'RST'}
    out = []
    for n, x, y in pts:
        if n.startswith('Nano '):
            f = n[5:]
            out.append((short.get(f, f), x, y + 1.5 if y < 11 else y - 1.5, 0.75))
    return out


no_labels = lambda pts: []

BOARDS = [
    dict(name='IO-Core-Basic', title='IO-Core Basic', pcb='hardware/IO-Core/IO-Core-Basic.kicad_pcb',
         points=basic_points, labels=no_labels),
    dict(name='Power-Core', title='Power-Core', pcb='hardware/Power-Core/Power-Core.kicad_pcb',
         points=power_points, labels=no_labels),
    dict(name='Core-Power-Shield', title='Core Power Shield (Nano)',
         pcb='hardware/Core_Power_Shield/Core_Power_Shield.kicad_pcb', points=shield_points, labels=shield_labels),
    dict(name='Button-Addon', title='IO-Core Button Addon',
         pcb='hardware/IO-Core Button Addon/IO-Core-Button-Addon.kicad_pcb', points=addon_points, labels=no_labels),
    dict(name='Nx-Controller', title='NX connector board', pcb='hardware/Nx-Controller/Nx-Controller.kicad_pcb',
         points=nx_points, labels=nx_labels),
    # The prototype board (hardware/IO-Core-Power) is gone. The example diagrams (make_wiring.py) and the board
    # guide (make_board_overview.py) still use it, so it stays in the library from its last generated files.
    dict(name='IO-Core', title='IOcore board', pcb=None),
]


# ---------------------------------------------------------------------------
# Clean board SVG
# ---------------------------------------------------------------------------
# The clean SVG keeps the viewBox in mm but draws in integer 1/100 mm units inside a scale(.01) group,
# with relative path data: that keeps the files small.
_NUM = re.compile(r'-?\d+(?:\.\d+)?(?:[eE]-?\d+)?')


def fmt(v):
    s = '%.2f' % v
    s = s.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def cmm(v):
    """mm -> integer 1/100 mm."""
    return int(round(v * 100))


def parse_style(s):
    out = {}
    for part in (s or '').split(';'):
        if ':' in part:
            k, v = part.split(':', 1)
            out[k.strip()] = v.strip()
    return out


def simple_subpaths(d):
    """Split a path of absolute M/L/Z commands into [(points in 1/100 mm, closed)]; None for other commands."""
    if re.search(r'[^MLZ\d\s,.\-eE]', d):
        return None
    subs, cmd, nums = [], None, []
    for t in re.findall(r'[MLZ]|' + _NUM.pattern, d):
        if t in 'MLZ':
            cmd = t
            if t == 'Z' and subs:
                subs[-1][1] = True
            continue
        nums.append(float(t))
        if len(nums) == 2:
            pt = (cmm(nums[0]), cmm(nums[1]))
            nums = []
            if cmd == 'M':
                subs.append([[pt], False])
                cmd = 'L'          # implicit lineto after the first point
            elif subs:
                if pt != subs[-1][0][-1]:
                    subs[-1][0].append(pt)
    return subs


def simplify(pts, tol):
    """Ramer-Douglas-Peucker on a point list."""
    if len(pts) < 3:
        return pts
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy)
    best, idx = -1.0, 0
    for i in range(1, len(pts) - 1):
        px, py = pts[i]
        d = abs(dy * (px - x0) - dx * (py - y0)) / n if n else math.hypot(px - x0, py - y0)
        if d > best:
            best, idx = d, i
    if best <= tol:
        return [pts[0], pts[-1]]
    return simplify(pts[:idx + 1], tol)[:-1] + simplify(pts[idx:], tol)


def rel_path(subs):
    """[(points, closed)] -> compact relative path data."""
    out = []
    for pts, closed in subs:
        s = 'M%d %d' % pts[0]
        if len(pts) > 1:
            s += 'l' + ' '.join('%d %d' % (b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
        out.append(s + ('z' if closed else ''))
    return ''.join(out).replace(' -', '-')


def element_points(tag, el):
    if tag == 'circle':
        cx, cy, r = (float(el.get(a)) for a in ('cx', 'cy', 'r'))
        return [(cx - r, cy - r), (cx + r, cy + r)]
    d = el.get('d') or el.get('points') or ''
    if tag != 'path' or not re.search(r'[Aa]', d):
        nums = [float(v) for v in _NUM.findall(d)]
        return list(zip(nums[0::2], nums[1::2]))
    # path with arcs (KiCad writes absolute M / L / A): sample every arc, so its bulge counts too
    pts = []
    for cmd, args in re.findall(r'([MLAZ])([^MLAZ]*)', d):
        nums = [float(v) for v in _NUM.findall(args)]
        if cmd == 'A':
            for i in range(0, len(nums) - 6, 7):
                pts += arc_points(pts[-1], *nums[i:i + 7])
        else:
            pts += list(zip(nums[0::2], nums[1::2]))
    return pts


def arc_points(p0, rx, ry, rot, large, sweep, x1, y1, n=16):
    """Points on an SVG arc from p0 to (x1, y1) (circular arcs only, as KiCad writes them)."""
    x0, y0 = p0
    r = max(rx, 1e-9)
    mx, my = (x0 - x1) / 2, (y0 - y1) / 2
    d2 = mx * mx + my * my
    r = max(r, math.sqrt(d2))
    k = math.sqrt(max(r * r - d2, 0) / d2) if d2 else 0
    if bool(large) == bool(sweep):
        k = -k
    cx, cy = (x0 + x1) / 2 + k * my, (y0 + y1) / 2 - k * mx
    a0, a1 = math.atan2(y0 - cy, x0 - cx), math.atan2(y1 - cy, x1 - cx)
    da = a1 - a0
    if sweep and da < 0:
        da += 2 * math.pi
    elif not sweep and da > 0:
        da -= 2 * math.pi
    return [(cx + r * math.cos(a0 + da * i / n), cy + r * math.sin(a0 + da * i / n)) for i in range(1, n + 1)]


def clean_svg(src, dst, bbox, pads, labels=()):
    tree = ET.parse(src)
    ns = '{http://www.w3.org/2000/svg}'
    leaves = []

    def walk(el, style, transforms):
        st = dict(style)
        st.update(parse_style(el.get('style')))
        for a in ('fill', 'stroke', 'stroke-width'):
            if el.get(a) is not None:
                st[a] = el.get(a)
        tr = list(transforms)
        t = el.get('transform')
        if t and re.sub(r'[\s,]', '', t) not in ('translate(00)scale(11)',):
            tr.append(t)
        tag = el.tag.replace(ns, '')
        if tag in ('title', 'desc', 'text', 'metadata'):   # KiCad's <text> is invisible (opacity 0)
            return
        if tag in ('path', 'circle', 'polyline', 'polygon'):
            leaves.append((tag, el, st, tr))
        for c in el:
            walk(c, st, tr)

    walk(tree.getroot(), {}, [])

    def layer_of(st):
        stroke, fill = st.get('stroke', 'none'), st.get('fill', 'none')
        colour = stroke if stroke != 'none' else fill
        return LAYER_COLOURS.get(colour.upper()), stroke != 'none', fill != 'none'

    # board outline in SVG coordinates -> offset between SVG and PCB coordinates
    edge_pts = []
    for tag, el, st, tr in leaves:
        if layer_of(st)[0] == 'edge':
            edge_pts += element_points(tag, el)
    ex0, ey0 = min(p[0] for p in edge_pts), min(p[1] for p in edge_pts)
    offx, offy = bbox[0] - ex0, bbox[1] - ey0
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]

    def outside(pts):
        return bool(pts) and (max(p[0] for p in pts) < ex0 or min(p[0] for p in pts) > ex0 + w or
                              max(p[1] for p in pts) < ey0 or min(p[1] for p in pts) > ey0 + h)

    strokes = {}                       # (layer, width) -> [(points, closed)], merged into one path
    shapes = {'silk': [], 'mask': []}  # filled shapes and anything special
    for tag, el, st, tr in leaves:
        layer, stroked, filled = layer_of(st)
        if layer not in ('silk', 'mask'):
            continue
        if not tr and outside(element_points(tag, el)):
            continue
        sw = cmm(float(st.get('stroke-width', '0.1')))
        if tr:   # not seen in KiCad 8 exports, kept for safety: original units inside scale(100)
            shapes[layer].append('<g transform="scale(100) %s"><%s %s/></g>' % (
                ' '.join(tr), tag, ' '.join('%s="%s"' % (k, v) for k, v in el.attrib.items() if k != 'style')))
            continue
        if tag == 'circle':
            c = '<circle cx="%d" cy="%d" r="%d"%s/>' % (
                cmm(float(el.get('cx'))), cmm(float(el.get('cy'))), cmm(float(el.get('r'))),
                '' if filled else ' fill="none" stroke="C" stroke-width="%d"' % sw)
            shapes[layer].append(c)
            continue
        d = el.get('d') if tag == 'path' else 'M' + el.get('points') + ('Z' if tag == 'polygon' else '')
        subs = simple_subpaths(d)
        if subs is None:      # curves or arcs: keep as they are, only in 1/100 mm
            val = _NUM.sub(lambda m: str(cmm(float(m.group(0)))), d)
            shapes[layer].append('<path d="%s"%s/>' % (val, '' if filled else ' fill="none" stroke="C" stroke-width="%d"' % sw))
            continue
        if stroked and not filled:
            lst = strokes.setdefault((layer, sw), [])
            for pts, closed in subs:
                if lst and not closed and not lst[-1][1] and lst[-1][0][-1] == pts[0]:
                    lst[-1][0].extend(pts[1:])
                else:
                    lst.append((list(pts), closed))
        else:
            subs = [(simplify(p + [p[0]], 2)[:-1] if c else simplify(p, 2), c) for p, c in subs]
            rule = ' fill-rule="evenodd"' if 'evenodd' in st.get('fill-rule', '') else ''
            extra = ' stroke="C" stroke-width="%d"' % sw if stroked else ''
            shapes[layer].append('<path d="%s"%s%s/>' % (rel_path(subs), rule, extra))

    def merged(layer):
        return ['<path d="%s" fill="none" stroke="C" stroke-width="%d"/>' % (
            rel_path([(simplify(p, 1), c) for p, c in subs]), sw)
            for (lay, sw), subs in strokes.items() if lay == layer]

    holes = []
    for p in pads:
        x, y = p['x'] - offx, p['y'] - offy
        if p['drill'] > 0 and ex0 < x < ex0 + w and ey0 < y < ey0 + h:
            holes.append('<circle cx="%d" cy="%d" r="%d"/>' % (cmm(x), cmm(y), cmm(p['drill'] / 2)))

    def layer_group(layer, colour):
        return ['<g fill="%s">' % colour] + [s.replace('"C"', '"%s"' % colour) for s in shapes[layer] + merged(layer)] + ['</g>']

    parts = (['<svg xmlns="http://www.w3.org/2000/svg" width="%smm" height="%smm" viewBox="%s %s %s %s">' % (
                 fmt(w), fmt(h), fmt(ex0), fmt(ey0), fmt(w), fmt(h)),
              '<rect x="%s" y="%s" width="%s" height="%s" rx="1" fill="%s" stroke="%s" stroke-width="0.3"/>' % (
                  fmt(ex0), fmt(ey0), fmt(w), fmt(h), BOARD_GREEN, BOARD_EDGE),
              '<g transform="scale(.01)" stroke-linecap="round" stroke-linejoin="round">']
             + layer_group('mask', GOLD) + ['<g fill="%s">' % HOLE] + holes + ['</g>']
             + layer_group('silk', SILK) + ['</g>'])
    if labels:
        parts.append('<g font-family="Arial,Helvetica,sans-serif" font-weight="bold" text-anchor="middle" fill="%s">' % LABEL)
        for text, x, y, size in labels:
            bw, bh = len(text) * size * 0.62 + 0.35, size * 1.2
            parts.append('<rect x="%s" y="%s" width="%s" height="%s" rx="0.3" fill="%s" fill-opacity="0.85"/>' % (
                fmt(ex0 + x - bw / 2), fmt(ey0 + y - bh / 2), fmt(bw), fmt(bh), BOARD_EDGE))
            parts.append('<text x="%s" y="%s" font-size="%s">%s</text>' % (
                fmt(ex0 + x), fmt(ey0 + y + size * 0.36), fmt(size), escape(text)))
        parts.append('</g>')
    parts.append('</svg>')
    svg = '\n'.join(parts) + '\n'
    with open(dst, 'w', encoding='utf-8', newline='\n') as f:
        f.write(svg)
    return svg


# ---------------------------------------------------------------------------
# Component shapes: one drawing list -> draw.io stencil (+ SVG preview)
# ---------------------------------------------------------------------------
INK = '#343a40'
STUB = 20         # length of a pin stub (px)
PIN_FONT = 10


class Shape:
    """A component drawn with a few primitives; pins get named connection points."""

    def __init__(self, title, w, h, note=None):
        self.title, self.w, self.h, self.note = title, w, h, note
        self.ops = []         # drawing primitives
        self.pins = []        # (name, x, y)

    # primitives -------------------------------------------------------
    def rect(self, x, y, w, h, fill='none', stroke=INK, sw=1, r=0, dash=False):
        self.ops.append(('rect', x, y, w, h, fill, stroke, sw, r, dash))

    def line(self, pts, stroke=INK, sw=1, fill='none', close=False):
        self.ops.append(('poly', pts, fill, stroke, sw, close))

    def circle(self, cx, cy, r, fill='none', stroke=INK, sw=1):
        self.ops.append(('ellipse', cx, cy, r, fill, stroke, sw))

    def text(self, x, y, s, size=PIN_FONT, align='left', valign='middle', colour='#212529', bold=False):
        self.ops.append(('text', x, y, s, size, align, valign, colour, bold))

    # helpers ----------------------------------------------------------
    def body(self, x0, y0, x1, y1, dash=False):
        self.rect(x0, y0, x1 - x0, y1 - y0, fill='#f8f9fa', stroke=INK, sw=1.2, r=6, dash=dash)

    def pin(self, name, side, pos, label=None, colour=INK, sw=1.5):
        """side: L/R/T/B; pos: y (L/R) or x (T/B). The connection point is at the outer end of the stub."""
        lab = name if label is None else label
        if side == 'L':
            self.line([(0, pos), (STUB, pos)], colour, sw)
            self.circle(2.5, pos, 2.5, fill=colour, stroke=colour)
            self.text(STUB + 4, pos, lab)
            self.pins.append((name, 0, pos))
        elif side == 'R':
            self.line([(self.w - STUB, pos), (self.w, pos)], colour, sw)
            self.circle(self.w - 2.5, pos, 2.5, fill=colour, stroke=colour)
            self.text(self.w - STUB - 4, pos, lab, align='right')
            self.pins.append((name, self.w, pos))
        elif side == 'T':
            self.line([(pos, 0), (pos, STUB)], colour, sw)
            self.circle(pos, 2.5, 2.5, fill=colour, stroke=colour)
            self.text(pos, STUB + 3, lab, align='center', valign='top')
            self.pins.append((name, pos, 0))
        else:
            self.line([(pos, self.h - STUB), (pos, self.h)], colour, sw)
            self.circle(pos, self.h - 2.5, 2.5, fill=colour, stroke=colour)
            self.text(pos, self.h - STUB - 3, lab, align='center', valign='bottom')
            self.pins.append((name, pos, self.h))

    def mirrored(self, title=None):
        """A left-right mirrored copy (text stays readable), e.g. a turnout with the points on the right."""
        m = Shape(title or self.title, self.w, self.h, self.note)
        W = self.w
        flip = {'left': 'right', 'right': 'left', 'center': 'center'}
        for op in self.ops:
            k = op[0]
            if k == 'rect':
                m.ops.append((k, W - op[1] - op[3]) + op[2:])
            elif k == 'poly':
                m.ops.append((k, [(W - x, y) for x, y in op[1]]) + op[2:])
            elif k == 'ellipse':
                m.ops.append((k, W - op[1]) + op[2:])
            else:
                m.ops.append((k, W - op[1], op[2], op[3], op[4], flip[op[5]]) + op[6:])
        m.pins = [(n, W - x, y) for n, x, y in self.pins]
        return m

    # output -------------------------------------------------------------
    def stencil(self):
        x = ['<shape name="%s" w="%s" h="%s" aspect="fixed" strokewidth="inherit">' % (
            escape(self.title, {'"': '&quot;'}), self.w, self.h)]
        x.append('<connections>')
        for name, px, py in self.pins:
            x.append('<constraint x="%s" y="%s" perimeter="0" name="%s"/>' % (
                round(px / self.w, 4), round(py / self.h, 4), escape(name, {'"': '&quot;'})))
        x.append('</connections><background></background><foreground>')
        for op in self.ops:
            kind = op[0]
            if kind == 'text':
                _, tx, ty, s, size, align, valign, colour, bold = op
                x.append('<fontcolor color="%s"/><fontsize size="%s"/><fontstyle style="%d"/>' % (colour, size, 1 if bold else 0))
                x.append('<text str="%s" x="%s" y="%s" align="%s" valign="%s"/>' % (
                    escape(s, {'"': '&quot;'}), tx, ty, align, valign))
                continue
            fill, stroke, sw = (op[5], op[6], op[7]) if kind == 'rect' else (op[2], op[3], op[4]) if kind == 'poly' \
                else (op[4], op[5], op[6])
            dash = kind == 'rect' and op[9]
            x.append('<strokecolor color="%s"/><strokewidth width="%s"/><dashed dashed="%d"/>' % (
                stroke if stroke != 'none' else '#000000', sw, 1 if dash else 0))
            if fill != 'none':
                x.append('<fillcolor color="%s"/>' % fill)
            if kind == 'rect':
                _, rx, ry, rw, rh, *_ = op
                r = op[8]
                if r:
                    x.append('<roundrect x="%s" y="%s" w="%s" h="%s" arcsize="%s"/>' % (rx, ry, rw, rh, round(100.0 * r / min(rw, rh), 2)))
                else:
                    x.append('<rect x="%s" y="%s" w="%s" h="%s"/>' % (rx, ry, rw, rh))
            elif kind == 'ellipse':
                _, cx, cy, r, *_ = op
                x.append('<ellipse x="%s" y="%s" w="%s" h="%s"/>' % (cx - r, cy - r, 2 * r, 2 * r))
            else:
                pts, close = op[1], op[5]
                x.append('<path><move x="%s" y="%s"/>' % pts[0] + ''.join('<line x="%s" y="%s"/>' % p for p in pts[1:]) +
                         ('<close/>' if close else '') + '</path>')
            if fill != 'none' and stroke != 'none':
                x.append('<fillstroke/>')
            elif fill != 'none':
                x.append('<fill/>')
            else:
                x.append('<stroke/>')
        x.append('</foreground></shape>')
        return ''.join(x)

    def preview_svg(self):
        m = 30
        out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="%d %d %d %d" '
               'font-family="Helvetica,Arial,sans-serif">' % (
                   (self.w + 2 * m) * 2, (self.h + 2 * m) * 2, -m, -m, self.w + 2 * m, self.h + 2 * m),
               '<rect x="%d" y="%d" width="%d" height="%d" fill="white"/>' % (-m, -m, self.w + 2 * m, self.h + 2 * m),
               '<text x="%s" y="-6" text-anchor="middle" font-size="12" font-weight="bold">%s</text>' % (
                   self.w / 2, escape(self.title))]
        for op in self.ops:
            kind = op[0]
            if kind == 'rect':
                _, rx, ry, rw, rh, fill, stroke, sw, r, dash = op
                out.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" stroke="%s" stroke-width="%s"%s/>' % (
                    rx, ry, rw, rh, r, fill, stroke, sw, ' stroke-dasharray="3 3"' if dash else ''))
            elif kind == 'ellipse':
                _, cx, cy, r, fill, stroke, sw = op
                out.append('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="%s"/>' % (cx, cy, r, fill, stroke, sw))
            elif kind == 'poly':
                _, pts, fill, stroke, sw, close = op
                out.append('<%s points="%s" fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>' % (
                    'polygon' if close else 'polyline', ' '.join('%s,%s' % p for p in pts), fill, stroke, sw))
            else:
                _, tx, ty, s, size, align, valign, colour, bold = op
                anchor = {'left': 'start', 'center': 'middle', 'right': 'end'}[align]
                base = {'top': 'hanging', 'middle': 'central', 'bottom': 'auto'}[valign]
                out.append('<text x="%s" y="%s" font-size="%s" text-anchor="%s" dominant-baseline="%s" fill="%s"%s>%s</text>' % (
                    tx, ty, size, anchor, base, colour, ' font-weight="bold"' if bold else '', escape(s)))
        for name, px, py in self.pins:
            out.append('<circle cx="%s" cy="%s" r="4" fill="none" stroke="#1971c2"/>' % (px, py))
        out.append('</svg>')
        return '\n'.join(out)


# icon helpers ---------------------------------------------------------------
def motor_icon(s, cx, cy, r=14, label='M'):
    s.circle(cx, cy, r, fill='#ffffff', stroke=INK, sw=1.5)
    s.text(cx, cy, label, size=13, align='center', bold=True)


def resistor_icon(s, x, y, w=24, h=9):
    s.rect(x, y - h / 2, w, h, fill='#ffffff', stroke=INK, sw=1.3)


def led_icon(s, x, y, colour='#e03131'):
    """LED symbol pointing right, anode at x, cathode at x+16."""
    s.line([(x, y - 7), (x + 12, y), (x, y + 7)], stroke=INK, sw=1.2, fill=colour, close=True)
    s.line([(x + 12, y - 7), (x + 12, y + 7)], stroke=INK, sw=1.6)
    for dx in (3, 8):
        s.line([(x + dx, y - 9), (x + dx + 5, y - 15)], stroke=INK, sw=1)
        s.line([(x + dx + 5, y - 15), (x + dx + 2, y - 14), (x + dx + 4, y - 12)], stroke=INK, sw=1, fill=INK, close=True)


def switch_icon(s, x0, x1, y, push=False):
    """Open contact between x0 and x1 on height y."""
    s.circle(x0, y, 2, fill='#ffffff', stroke=INK)
    s.circle(x1, y, 2, fill='#ffffff', stroke=INK)
    if push:
        s.line([(x0 - 2, y - 9), (x1 + 2, y - 9)], stroke=INK, sw=1.5)
        s.line([((x0 + x1) / 2, y - 9), ((x0 + x1) / 2, y - 18)], stroke=INK, sw=1.5)
        s.line([((x0 + x1) / 2 - 6, y - 18), ((x0 + x1) / 2 + 6, y - 18)], stroke=INK, sw=1.5)
    else:
        s.line([(x0 + 2, y), (x1 - 2, y - 10)], stroke=INK, sw=1.5)


def wire_to_icon(s, pts, sw=1):
    s.line(pts, stroke='#868e96', sw=sw)


def relay_module(n):
    """5 V relay module (blue SRD-05VDC-SL-C boards with optocouplers), n = 1, 2, 4 or 8 channels.

    Left: the input header in board order (GND, IN1..INn, VCC) and, on the 4- and 8-channel boards, the
    JD-VCC / VCC / GND jumper header. Right: one NO / COM / NC screw terminal per channel (COM in the middle,
    as on the board). The 1-channel board is labelled IN / NO / COM / NC without numbers, like its silkscreen.
    """
    jd = n >= 4
    num = lambda i: '' if n == 1 else str(i)
    h = 80 * n
    note = ('Most boards are active low: IN low = relay on. Relay coils take about 70 mA each from VCC.'
            + (' Jumper on JD-VCC-VCC: the coils run from VCC. Remove it and feed the coils on JD-VCC/GND'
               ' for full optocoupler isolation; VCC then only feeds the optocoupler inputs.' if jd else ''))
    s = Shape('Relay module %d-channel (5 V)' % n, 240, h, note)
    s.body(20, 0, 220, h)
    # input header
    s.pin('GND', 'L', 20)
    for i in range(1, n + 1):
        s.pin('IN' + num(i), 'L', 20 + 20 * i)
    vcc = 20 * (n + 2)
    s.pin('VCC', 'L', vcc)
    if jd:
        y = vcc + 40
        s.pin('JD-VCC', 'L', y)
        s.pin('VCC (JD header)', 'L', y + 20, 'VCC')
        s.pin('GND (JD header)', 'L', y + 40, 'GND')
        s.rect(68, y - 6, 9, 32, fill=INK, stroke=INK, sw=1, r=3)      # jumper on JD-VCC - VCC
        s.text(80, y + 10, 'jumper', size=8, colour='#868e96')
    # one relay per channel: coil and change-over contact, drawn in rest position (COM on NC)
    for i in range(1, n + 1):
        y0 = 80 * (i - 1) + 20
        s.rect(96, y0 + 6, 16, 28, fill='#ffffff', stroke=INK, sw=1.2)
        s.line([(96, y0 + 10), (112, y0 + 30)], sw=1)
        s.text(104, y0 + 46, 'K%d' % i, size=8, align='center', colour='#868e96')
        wire_to_icon(s, [(184, y0), (146, y0), (146, y0 + 10)])
        wire_to_icon(s, [(184, y0 + 40), (146, y0 + 40), (146, y0 + 30)])
        wire_to_icon(s, [(184, y0 + 20), (172, y0 + 20)])
        s.circle(146, y0 + 12, 2, fill='#ffffff')
        s.circle(146, y0 + 28, 2, fill='#ffffff')
        s.line([(172, y0 + 20), (148, y0 + 29)], sw=1.5)
        s.circle(172, y0 + 20, 2, fill=INK)
        s.pin('NO' + num(i), 'R', y0)
        s.pin('COM' + num(i), 'R', y0 + 20)
        s.pin('NC' + num(i), 'R', y0 + 40)
    return s


RAIL = '#495057'
FROG = '#f08c00'
GAP = '#e03131'


def turnout(hand, wired_left=False):
    """Electrofrog turnout as track plan: points on the left, straight route to the right.

    A = the stock rail of the straight side, B = the stock rail of the diverging side, Frog = the frog.
    The inner rails from the points to the gaps (orange) have the frog polarity; red = insulated gaps.
    Left-hand is the right-hand one mirrored top-bottom. wired_left: all three feeders end on the left side
    (A, B, frog from top to bottom), for wiring diagrams; the frog wire runs under the track.
    """
    W, H = 270, (165 if wired_left else 150)
    fy = (lambda y: y) if hand == 'right' else (lambda y: H - y)
    P = lambda pts: [(x, fy(y)) for x, y in pts]
    k = 55.0 / 170          # slope of the diverging route
    div_out = lambda x: 70 + k * (x - 70)
    div_in = lambda x: 50 + k * (x - 70)
    note = ('Electrofrog: cut both inner rails after the frog (insulated joiners, red). Feed A and B like the plain '
            'track. The frog must get the polarity of A or B with the turnout: a relay contact (COM = frog, '
            'NO/NC = A/B) or the switch of a stall motor. Orange = rails with frog polarity.')
    s = Shape('Turnout %s-hand (electrofrog)%s' % (hand, ' wired left' if wired_left else ''), W, H, note)
    # sleepers: long ones under both routes
    for x in range(26, 241, 11):
        top, bot = 44, max(76, div_out(x) + 6)
        s.line(P([(x, top), (x, bot)]), stroke='#dee2e6', sw=3)
    # stock rails
    s.line(P([(20, 50), (240, 50)]), stroke=RAIL, sw=3)
    s.line(P([(20, 70), (70, 70), (240, div_out(240))]), stroke=RAIL, sw=3)
    # inner rails with frog polarity (blades, closure rails, frog) up to the gaps
    gx = 186
    s.line(P([(78, 68), (gx - 3, 70)]), stroke=FROG, sw=3)
    s.line(P([(72, 52), (gx - 3, div_in(gx - 3))]), stroke=FROG, sw=3)
    # exit rails after the gaps
    s.line(P([(gx + 3, 70), (240, 70)]), stroke=RAIL, sw=3)
    s.line(P([(gx + 3, div_in(gx + 3)), (240, div_in(240))]), stroke=RAIL, sw=3)
    # insulated gaps
    for y in (70, div_in(gx)):
        s.line(P([(gx - 1, y - 5), (gx - 1, y + 5)]), stroke=GAP, sw=2)
        s.line(P([(gx + 1, y - 5), (gx + 1, y + 5)]), stroke=GAP, sw=2)
    # feeders: A up from the straight stock rail, B down from the diverging stock rail, frog out to the right
    top_side, bot_side = ('T', 'B') if hand == 'right' else ('B', 'T')
    xf = 70 + 20 / k                       # where the inner rails cross
    if wired_left:
        s.line([(STUB, 20), (30, 20), (30, 50)], sw=1.5)
        s.circle(30, 50, 3, fill=INK, stroke=INK)
        s.pin('A', 'L', 20, 'A')
        s.line([(STUB, 135), (40, 135), (40, 70)], sw=1.5)
        s.circle(40, 70, 3, fill=INK, stroke=INK)
        s.pin('B', 'L', 135, 'B')
        s.line([(STUB, 150), (xf, 150), (xf, 70)], stroke=FROG, sw=1.5)
        s.circle(xf, 70, 3.5, fill=FROG, stroke=INK)
        s.pin('Frog', 'L', 150, '', colour=FROG)
        s.text(STUB + 26, 158, 'frog', size=PIN_FONT, colour=FROG, bold=True)
        return s
    s.line(P([(30, 20), (30, 50)]), sw=1.5)
    s.circle(30, fy(50), 3, fill=INK, stroke=INK)
    s.pin('A', top_side, 30, '')
    s.text(36, fy(12), 'A (straight side)', size=PIN_FONT)
    s.line(P([(40, 70), (40, 130)]), sw=1.5)
    s.circle(40, fy(70), 3, fill=INK, stroke=INK)
    s.pin('B', bot_side, 40, '')
    s.text(46, fy(138), 'B (diverging side)', size=PIN_FONT)
    yf = 84
    s.line(P([(xf, 70), (W - STUB, yf)]), stroke=FROG, sw=1.5)
    s.circle(xf, fy(70), 3.5, fill=FROG, stroke=INK)
    s.pin('Frog', 'R', fy(yf), '', colour=FROG)
    s.text(W - 4, fy(yf) + (-9 if hand == 'right' else 9), 'frog', size=PIN_FONT, align='right', colour=FROG, bold=True)
    return s


LAMP = {'red': '#e03131', 'yellow': '#fab005', 'green': '#2f9e44', 'white': '#f8f9fa'}


def light_signal(title, lamps, note, head):
    """Light signal with a common + and one wire per lamp.

    lamps: (pin name, label, colour, (cx, cy)) - the lamp positions inside the head.
    head: (x, y, w, h) of the black signal screen. The mast runs down from the head.
    """
    h = max(20 * (len(lamps) + 2), head[1] + head[3] + 40)
    s = Shape(title, 200, h, note)
    s.body(20, 0, 200, h)
    hx, hy, hw, hh = head
    s.line([(hx + hw / 2, hy + hh), (hx + hw / 2, h - 8)], stroke='#868e96', sw=4)
    s.line([(hx + hw / 2 - 14, h - 8), (hx + hw / 2 + 14, h - 8)], stroke='#868e96', sw=3)
    s.rect(hx, hy, hw, hh, fill='#212529', stroke=INK, sw=1.2, r=8)
    s.pin('+', 'L', 20, '+ (common)', '#e03131')
    for i, (name, label, colour, (cx, cy)) in enumerate(lamps):
        s.circle(cx, cy, 6.5, fill=LAMP[colour], stroke='#000000', sw=1)
        s.pin(name, 'L', 40 + 20 * i, label)
    return s


SIGNAL_NOTE = ('IOcore outputs switch to GND: use a signal with a common + (common anode) and one wire per lamp. '
               'LEDs without a built-in resistor need one per lamp. ')


def components():
    out = []

    # Servo: cable on the right (signal / +5V / GND, standard colours)
    s = Shape('Servo', 160, 80, 'Wire colours: orange = signal, red = +5V, brown = GND')
    s.body(0, 0, 140, 80)
    s.rect(14, 22, 56, 36, fill='#adb5bd', stroke=INK, sw=1.2, r=3)
    s.circle(56, 40, 9, fill='#ffffff', stroke=INK, sw=1.2)
    s.rect(52, 14, 8, 30, fill='#ffffff', stroke=INK, sw=1.2, r=3)
    s.pin('SIG', 'R', 20, 'SIG (orange)', '#f08c00', 3)
    s.pin('+5V', 'R', 40, '+5V (red)', '#e03131', 3)
    s.pin('GND', 'R', 60, 'GND (brown)', '#8b5a2b', 3)
    out.append(s)

    # Stall motor (MTB MP1, Tortoise, Cobalt)
    s = Shape('Stall motor (MP1)', 140, 60, 'Polarity sets the direction')
    s.body(20, 0, 120, 60)
    motor_icon(s, 70, 30)
    s.text(70, 52, 'stall', size=9, align='center', colour='#495057')
    s.pin('M1', 'L', 30, '1')
    s.pin('M2', 'R', 30, '2')
    out.append(s)

    # Coil (solenoid) turnout motor
    s = Shape('Coil turnout motor', 180, 80)
    s.body(20, 0, 160, 80)
    for y in (20, 60):
        for i in range(4):
            s.line([(56 + 8 * i, y), (58 + 8 * i, y - 6), (62 + 8 * i, y - 6), (64 + 8 * i, y)], sw=1.4)
        wire_to_icon(s, [(36, y), (56, y)])
        wire_to_icon(s, [(88, y), (100, y), (100, 40)])
    wire_to_icon(s, [(100, 40), (126, 40)])
    s.text(72, 30, 'coil A', size=8, align='center', colour='#495057')
    s.text(72, 70, 'coil B', size=8, align='center', colour='#495057')
    s.pin('A', 'L', 20)
    s.pin('B', 'L', 60)
    s.pin('COM', 'R', 40)
    out.append(s)

    # Same coil motor with all three wires on the left in the order of a Power-Core terminal (OUT, VCC, OUT)
    s = Shape('Coil turnout motor (wired left)', 160, 80,
              'COM on VCC (+), coil A and coil B each on an OUT. Set both outputs to pulse in the program.')
    s.body(20, 0, 160, 80)
    for y in (12, 68):
        for i in range(4):
            s.line([(80 + 8 * i, y), (82 + 8 * i, y - 6), (86 + 8 * i, y - 6), (88 + 8 * i, y)], sw=1.4)
        wire_to_icon(s, [(56, y), (80, y)])
        wire_to_icon(s, [(112, y), (130, y), (130, 40)])
    wire_to_icon(s, [(56, 40), (130, 40)])
    s.text(96, 26, 'coil A', size=8, align='center', colour='#495057')
    s.text(96, 56, 'coil B', size=8, align='center', colour='#495057')
    s.pin('A', 'L', 12)
    s.pin('COM', 'L', 40)
    s.pin('B', 'L', 68)
    out.append(s)

    # Bistable (latching) relay with two coils and two change-over contacts, like one half of a Viessmann 5552
    s = Shape('Bistable relay (2 coils, 2 change-over)', 260, 180,
              'Latching relay: a short pulse on coil A or coil B flips it, and it stays there without power. '
              'Coil COM on VCC (+), coil A and coil B each on an OUT (set to pulse). A Viessmann 5552 holds two '
              'of these; check its manual for the terminal numbers and the coil voltage. The contacts are '
              'isolated from the coils: frog polarity, track sections or polarity reversal for a stall motor.')
    s.body(20, 0, 240, 180)
    for y in (12, 68):                                             # coils A and B, common in the middle
        s.rect(70, y - 8, 30, 16, fill='#ffffff', stroke=INK, sw=1.2)
        s.line([(70, y + 8), (100, y - 8)], sw=1)
        wire_to_icon(s, [(52, y), (70, y)])
        wire_to_icon(s, [(100, y), (112, y), (112, 40)])
    wire_to_icon(s, [(52, 40), (112, 40)])
    s.text(85, 26, 'coil A', size=8, align='center', colour='#495057')
    s.text(85, 82, 'coil B', size=8, align='center', colour='#495057')
    s.line([(140, 20), (140, 125)], stroke='#868e96', sw=1)       # mechanical link to the contacts
    s.text(136, 100, 'latch', size=8, align='right', colour='#868e96')
    s.pin('A', 'L', 12, 'A')
    s.pin('COM', 'L', 40, 'COM')
    s.pin('B', 'L', 68, 'B')
    for k, y0 in ((1, 20), (2, 100)):                             # contacts in position B (COM on NC)
        wire_to_icon(s, [(204, y0), (166, y0), (166, y0 + 10)])
        wire_to_icon(s, [(204, y0 + 40), (166, y0 + 40), (166, y0 + 30)])
        wire_to_icon(s, [(204, y0 + 20), (192, y0 + 20)])
        s.circle(166, y0 + 12, 2, fill='#ffffff')
        s.circle(166, y0 + 28, 2, fill='#ffffff')
        s.line([(192, y0 + 20), (168, y0 + 29)], sw=1.5)
        s.circle(192, y0 + 20, 2, fill=INK)
        s.line([(140, y0 + 25), (178, y0 + 25)], stroke='#868e96', sw=1)
        s.pin('NO%d' % k, 'R', y0)
        s.pin('COM%d' % k, 'R', y0 + 20)
        s.pin('NC%d' % k, 'R', y0 + 40)
    s.text(130, 172, 'drawn in position B', size=8, align='center', colour='#868e96')
    out.append(s)

    # 5 V relay modules (blue SRD-05VDC-SL-C boards): 1, 2, 4 and 8 channels
    out += [relay_module(n) for n in (1, 2, 4, 8)]

    # Turnouts (electrofrog): stock rails A and B and the frog
    out += [turnout('right'), turnout('left')]

    # Light signals: common + and one wire per lamp
    out.append(light_signal('Signal NL (3 lamps)', [
        ('green', 'green', 'green', (150, 28)),
        ('yellow', 'yellow', 'yellow', (150, 48)),
        ('red', 'red', 'red', (150, 68))],
        SIGNAL_NOTE + 'Red is always at the bottom; on older signals yellow is at the top and green in the middle.',
        (136, 14, 28, 68)))
    out.append(light_signal('Main signal DE Hp0/Hp1 (red/green)', [
        ('red', 'red', 'red', (160, 54)),
        ('green', 'green', 'green', (146, 30))],
        SIGNAL_NOTE + 'Hp 0 = red, Hp 1 = green. A signal with two red lamps: wire both reds to the red output.',
        (132, 14, 42, 56)))
    out.append(light_signal('Distant signal DE Vr (2 yellow, 2 green)', [
        ('Y1', 'Y1 yellow, top', 'yellow', (164, 26)),
        ('G1', 'G1 green, top', 'green', (164, 44)),
        ('Y2', 'Y2 yellow, bottom', 'yellow', (144, 66)),
        ('G2', 'G2 green, bottom', 'green', (144, 84))],
        SIGNAL_NOTE + 'Two lamps rising to the right: Vr 0 = Y1 + Y2 (expect stop), Vr 1 = G1 + G2 (expect '
        'proceed), Vr 2 = G1 + Y2 (expect slow). The lamp positions are drawn schematic.',
        (132, 12, 46, 86)))
    out.append(light_signal('Signal 2 lamps (green, yellow)', [
        ('green', 'green', 'green', (150, 30)),
        ('yellow', 'yellow', 'yellow', (150, 52))],
        SIGNAL_NOTE + 'For example a distant signal: yellow = expect stop, green = expect proceed.',
        (136, 14, 28, 52)))
    out.append(light_signal('Signal 4 lamps (green, yellow, white, red)', [
        ('green', 'green', 'green', (150, 28)),
        ('yellow', 'yellow', 'yellow', (150, 48)),
        ('white', 'white', 'white', (150, 68)),
        ('red', 'red', 'red', (150, 88))],
        SIGNAL_NOTE + 'The IOcore lamp order: A green, B yellow, C white, D red.',
        (136, 14, 28, 88)))

    # RGBW LED strip (12 V, common +)
    s = Shape('RGBW LED strip (12 V)', 200, 120, 'Common + (12 V strips): + to VCC (+), R/G/B/W to four PWM outputs')
    s.body(20, 0, 200, 120)
    s.rect(110, 44, 76, 22, fill='#ffffff', stroke=INK, sw=1.2, r=2)
    for i, c in enumerate(('#e03131', '#2f9e44', '#1971c2', '#f8f9fa')):
        s.rect(115 + 18 * i, 49, 12, 12, fill=c, stroke=INK, sw=0.8)
    for i, (n, lab) in enumerate((('+', '+ (12 V)'), ('R', 'R'), ('G', 'G'), ('B', 'B'), ('W', 'W'))):
        s.pin(n, 'L', 20 + 20 * i, lab)
    out.append(s)

    # Rotary switch with 4 positions
    s = Shape('Rotary switch (4 positions)', 140, 120, 'C = common (to GND); 1-4 = the positions')
    s.body(0, 0, 120, 120)
    s.circle(50, 60, 3, fill=INK)
    for i in range(4):
        y = 20 + 20 * i
        s.circle(80, y + 20, 2, fill='#ffffff')
        wire_to_icon(s, [(82, y + 20), (100, y + 20)])
    s.line([(50, 60), (78, 41)], sw=1.5)
    wire_to_icon(s, [(20, 60), (47, 60)])
    s.pin('C', 'L', 60, 'C')
    for i in range(4):
        s.pin(str(i + 1), 'R', 40 + 20 * i, str(i + 1))
    out.append(s)

    # DFPlayer Mini
    s = Shape('DFPlayer Mini', 180, 100, 'Put 1 kOhm in series with RX')
    s.body(20, 0, 160, 100)
    s.line([(76, 30), (98, 30), (104, 36), (104, 64), (76, 64)], stroke=INK, sw=1.2, fill='#dee2e6', close=True)
    s.text(90, 47, 'SD', size=9, align='center', colour='#495057', bold=True)
    s.text(90, 88, '1k in RX', size=8, align='center', colour='#868e96')
    s.pin('VCC', 'L', 20)
    s.pin('RX', 'L', 40)
    s.pin('TX', 'L', 60)
    s.pin('GND', 'L', 80)
    s.pin('SPK1', 'R', 20)
    s.pin('SPK2', 'R', 40)
    out.append(s)

    # Speaker
    s = Shape('Speaker', 100, 60)
    s.body(20, 0, 100, 60)
    s.rect(46, 22, 10, 16, fill='#ffffff', stroke=INK, sw=1.2)
    s.line([(56, 22), (72, 10), (72, 50), (56, 38)], stroke=INK, sw=1.2, fill='#ffffff', close=True)
    s.pin('SPK1', 'L', 20, '1')
    s.pin('SPK2', 'L', 40, '2')
    out.append(s)

    # Pololu DRV8874 single brushed DC motor driver carrier
    s = Shape('H-bridge DRV8874 (Pololu)', 200, 140, 'nSLEEP high = awake (pulled low on the carrier); PMODE high = IN/IN mode')
    s.body(20, 0, 180, 140)
    s.text(100, 52, 'DRV8874', size=11, align='center', bold=True)
    s.text(100, 112, 'nSLEEP high = on', size=8, align='center', colour='#868e96')
    s.text(100, 124, 'PMODE high = IN/IN', size=8, align='center', colour='#868e96')
    for i, n in enumerate(('IN1', 'IN2', 'nSLEEP', 'PMODE', 'GND')):
        s.pin(n if n != 'GND' else 'GND (logic)', 'L', 20 + 20 * i, n)
    for i, n in enumerate(('VM', 'GND', 'OUT1', 'OUT2')):
        s.pin(n, 'R', 20 + 20 * i)
    out.append(s)

    # DRV8871 motor driver board: two inputs, no sleep or mode pins
    s = Shape('Motor driver DRV8871', 200, 100, 'IN1 / IN2 PWM: forward, reverse, both low = coast, both high = '
              'brake. VM 6.5-45 V, current limit set on the board.')
    s.body(20, 0, 180, 100)
    s.text(100, 52, 'DRV8871', size=11, align='center', bold=True)
    for i, n in enumerate(('IN1', 'IN2', 'GND')):
        s.pin(n if n != 'GND' else 'GND (logic)', 'L', 20 + 20 * i, n)
    for i, n in enumerate(('VM', 'GND', 'OUT1', 'OUT2')):
        s.pin(n, 'R', 20 + 20 * i)
    out.append(s)

    # DC motor
    s = Shape('DC motor', 140, 60)
    s.body(20, 0, 120, 60)
    motor_icon(s, 70, 30)
    s.pin('M1', 'L', 30, '1')
    s.pin('M2', 'R', 30, '2')
    out.append(s)

    # LED with series resistor
    s = Shape('LED + resistor', 160, 40)
    s.body(20, 0, 140, 40)
    wire_to_icon(s, [(36, 20), (52, 20)])
    resistor_icon(s, 52, 20)
    s.text(64, 32, 'R', size=8, align='center', colour='#868e96')
    wire_to_icon(s, [(76, 20), (88, 20)])
    led_icon(s, 88, 22)
    wire_to_icon(s, [(100, 22), (124, 22), (124, 20)])
    s.pin('+', 'L', 20, '+')
    s.pin('-', 'R', 20, '−')
    out.append(s)

    # LED strip
    s = Shape('LED strip', 160, 60)
    s.body(20, 0, 140, 60)
    s.rect(52, 22, 72, 16, fill='#ffffff', stroke=INK, sw=1.2, r=2)
    for i in range(4):
        s.rect(56 + 17 * i, 26, 9, 8, fill='#ffd43b', stroke=INK, sw=0.8)
    s.pin('+', 'L', 20, '+')
    s.pin('-', 'L', 40, '−')
    out.append(s)

    # Push button
    s = Shape('Push button', 120, 40)
    s.body(20, 0, 100, 40)
    wire_to_icon(s, [(24, 26), (46, 26)])
    wire_to_icon(s, [(74, 26), (96, 26)])
    switch_icon(s, 48, 72, 26, push=True)
    s.pin('1', 'L', 20, '')
    s.pin('2', 'R', 20, '')
    out.append(s)

    # Toggle switch (SPDT)
    s = Shape('Toggle switch', 120, 60)
    s.body(20, 0, 100, 60)
    s.circle(46, 30, 2, fill='#ffffff')
    s.circle(74, 20, 2, fill='#ffffff')
    s.circle(74, 40, 2, fill='#ffffff')
    s.line([(48, 29), (72, 21)], sw=1.5)
    wire_to_icon(s, [(36, 30), (44, 30)])
    wire_to_icon(s, [(76, 20), (82, 20)])
    wire_to_icon(s, [(76, 40), (82, 40)])
    s.pin('COM', 'L', 30, 'C')
    s.pin('1', 'R', 20, '1')
    s.pin('2', 'R', 40, '2')
    out.append(s)

    # Potentiometer
    s = Shape('Potentiometer', 140, 60)
    s.body(20, 0, 120, 60)
    s.rect(52, 26, 36, 10, fill='#ffffff', stroke=INK, sw=1.3)
    s.line([(70, 14), (70, 25)], sw=1.3)
    s.line([(66, 20), (70, 26), (74, 20)], sw=1, fill=INK, close=True)
    s.pin('VCC', 'L', 20, '+')
    s.pin('GND', 'L', 40, '−')
    s.pin('W', 'R', 30, 'W')
    out.append(s)

    # Joystick module
    s = Shape('Joystick module', 160, 120)
    s.body(20, 0, 160, 120)
    s.circle(115, 60, 22, fill='#ffffff', stroke=INK, sw=1.2)
    s.circle(115, 60, 8, fill='#adb5bd', stroke=INK, sw=1.2)
    s.line([(115, 34), (115, 44)], sw=1)
    s.line([(115, 76), (115, 86)], sw=1)
    s.line([(89, 60), (99, 60)], sw=1)
    s.line([(131, 60), (141, 60)], sw=1)
    for i, n in enumerate(('GND', 'VCC', 'VRx', 'VRy', 'SW')):
        s.pin(n, 'L', 20 + 20 * i, n if n != 'VCC' else 'VCC (+5V)')
    out.append(s)

    # Occupancy detector (generic)
    s = Shape('Occupancy detector', 180, 80, 'Generic detector: output pulls low / goes high when occupied')
    s.body(20, 0, 180, 80)
    s.line([(110, 30), (160, 30)], stroke='#868e96', sw=2)
    s.line([(110, 50), (160, 50)], stroke='#868e96', sw=2)
    s.rect(122, 33, 26, 14, fill='#4dabf7', stroke=INK, sw=1, r=3)
    s.pin('OUT', 'L', 20)
    s.pin('GND', 'L', 40)
    s.pin('V+', 'L', 60)
    out.append(s)

    # Reed switch
    s = Shape('Reed switch', 120, 40)
    s.body(20, 0, 100, 40)
    s.rect(40, 12, 40, 16, fill='#e7f5ff', stroke=INK, sw=1, r=8)
    s.line([(28, 20), (58, 20)], sw=1.3)
    s.line([(62, 23), (92, 23)], sw=1.3)
    s.pin('1', 'L', 20, '')
    s.pin('2', 'R', 20, '')
    out.append(s)

    # LDR
    s = Shape('LDR', 120, 40)
    s.body(20, 0, 100, 40)
    wire_to_icon(s, [(24, 22), (48, 22)])
    wire_to_icon(s, [(72, 22), (96, 22)])
    s.circle(60, 22, 14, fill='#ffffff', stroke=INK, sw=1)
    resistor_icon(s, 50, 22, 20, 7)
    for dx in (0, 7):
        s.line([(38 + dx, 3), (46 + dx, 10)], sw=1)
        s.line([(46 + dx, 10), (42 + dx, 9), (45 + dx, 6)], sw=1, fill=INK, close=True)
    s.pin('1', 'L', 20, '')
    s.pin('2', 'R', 20, '')
    out.append(s)

    # 12 V DC power supply
    s = Shape('12 V DC power supply', 140, 60)
    s.body(0, 0, 120, 60)
    s.text(52, 24, '12 V', size=13, align='center', bold=True)
    s.line([(40, 40), (64, 40)], sw=1.5)
    for i in range(3):
        s.line([(40 + 9 * i, 45), (46 + 9 * i, 45)], sw=1.5)
    s.pin('+', 'R', 20, '+')
    s.pin('-', 'R', 40, '−')
    out.append(s)

    # DCC track / command station
    s = Shape('DCC (track / command station)', 140, 60)
    s.body(0, 0, 120, 60)
    s.text(48, 30, 'DCC', size=13, align='center', bold=True)
    s.line([(70, 18), (70, 42)], stroke='#868e96', sw=2)
    s.line([(84, 18), (84, 42)], stroke='#868e96', sw=2)
    for y in (22, 30, 38):
        s.line([(66, y), (88, y)], stroke='#868e96', sw=1.5)
    s.pin('J', 'R', 20)
    s.pin('K', 'R', 40)
    out.append(s)

    # ULN2803 coil driver
    s = Shape('ULN2803 coil driver', 180, 200, 'COM to + of the coil supply (flyback diodes)')
    s.body(20, 0, 160, 200)
    s.text(90, 186, 'ULN2803', size=11, align='center', bold=True)
    for i in range(8):
        s.pin('IN%d' % (i + 1), 'L', 20 + 20 * i)
        s.pin('OUT%d' % (i + 1), 'R', 20 + 20 * i)
        s.line([(80, 20 + 20 * i), (64, 20 + 20 * i - 5), (64, 20 + 20 * i + 5)], sw=1, fill='#ffffff', close=True)
        s.circle(82, 20 + 20 * i, 2, fill='#ffffff', sw=1)
    s.pin('GND', 'L', 180)
    s.pin('COM', 'R', 180)
    out.append(s)

    # Resistor-ladder button board (placeholder)
    s = Shape('Button ladder (PCB coming)', 180, 80, 'Placeholder until the button-ladder PCB exists')
    s.body(20, 0, 180, 80, dash=True)
    for i in range(4):
        s.rect(80 + 22 * i, 30, 14, 14, fill='#ffffff', stroke=INK, sw=1, r=2)
        s.circle(87 + 22 * i, 37, 4, fill='#adb5bd', stroke=INK, sw=0.8)
    s.text(110, 62, 'PCB coming', size=8, align='center', colour='#868e96')
    s.pin('OUT', 'L', 20)
    s.pin('GND', 'L', 40)
    out.append(s)

    # Servo with the cable on the left, for parts to the right of a board (IO-Core Basic header)
    servo = next(x for x in out if x.title == 'Servo')
    out.append(servo.mirrored('Servo (cable left)'))

    # Push button standing up: narrow, so a row of them fits the 2.54 mm pad pitch of the Button Addon
    s = Shape('Push button (vertical)', 24, 80)
    s.line([(12, 20), (12, 32)], sw=1.2)
    s.line([(12, 48), (12, 60)], sw=1.2)
    s.circle(12, 32, 1.8, fill='#ffffff', stroke=INK, sw=1.2)
    s.circle(12, 48, 1.8, fill='#ffffff', stroke=INK, sw=1.2)
    s.line([(5, 28), (5, 52)], sw=1.6)                 # the plate that closes the contacts
    s.line([(1, 40), (5, 40)], sw=1.2)                 # push rod
    s.line([(1, 35), (1, 45)], sw=1.6)
    s.pin('1', 'T', 12, '')
    s.pin('2', 'B', 12, '')
    out.append(s)

    # LED for the IO-Core Basic: every port has a 330 ohm series resistor on the board, so only the LED
    s = Shape('LED (resistor on the board)', 100, 40,
              'IO-Core Basic: + on TTL, - on GND; the board has a 330 ohm resistor on every port (about 9 mA)')
    s.body(20, 0, 100, 40)
    wire_to_icon(s, [(24, 12), (44, 12)])
    led_icon(s, 44, 12)
    wire_to_icon(s, [(56, 12), (80, 12), (80, 28), (24, 28)])
    s.pin('+', 'L', 12, '')
    s.pin('-', 'L', 28, '')
    s.text(11, 5, '+', size=9, align='center')
    s.text(11, 35, '−', size=9, align='center')
    out.append(s)
    return out


def compress(xml):
    """Same as draw.io Graph.compress: deflateRaw(encodeURIComponent(xml)) -> base64."""
    data = urllib.parse.quote(xml, safe="-_.!~*'()").encode('ascii')
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    return base64.b64encode(c.compress(data) + c.flush()).decode('ascii')


COMPONENT_STYLE = ('shape=stencil(%s);html=1;whiteSpace=wrap;aspect=fixed;fillColor=#f8f9fa;strokeColor=#343a40;'
                   'fontColor=#212529;fontStyle=1;fontSize=12;verticalLabelPosition=top;verticalAlign=bottom;'
                   'labelPosition=center;align=center;')


def cell_model(cells):
    return '<mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>%s</root></mxGraphModel>' % ''.join(cells)


def vertex(cid, value, style, x, y, w, h, tooltip=None):
    v = escape(value, {'"': '&quot;'})
    if tooltip:
        return ('<UserObject label="%s" tooltip="%s" id="%s"><mxCell style="%s" vertex="1" parent="1">'
                '<mxGeometry x="%s" y="%s" width="%s" height="%s" as="geometry"/></mxCell></UserObject>') % (
            v, escape(tooltip, {'"': '&quot;'}), cid, style, x, y, w, h)
    return ('<mxCell id="%s" value="%s" style="%s" vertex="1" parent="1">'
            '<mxGeometry x="%s" y="%s" width="%s" height="%s" as="geometry"/></mxCell>') % (cid, v, style, x, y, w, h)


# ---------------------------------------------------------------------------
def board_files(b):
    """Read the PCB, write boards/<name>-clean.svg and -pins.csv; return (w_mm, h_mm, points, clean svg)."""
    bbox, is_rect, pads = read_pcb(os.path.join(REPO, b['pcb']))
    if not is_rect:
        print('note: %s outline is not a single rectangle; the bounding box is drawn' % b['name'])
    w_mm, h_mm = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pts = []
    for name, p in b['points'](pads):
        x, y = p['x'] - bbox[0], p['y'] - bbox[1]
        pts.append((name, round(x, 3), round(y, 3), round(x / w_mm, 4), round(y / h_mm, 4)))
    pts.sort(key=lambda r: (r[2], r[1]))
    labels = b['labels']([(r[0], r[1], r[2]) for r in pts])
    svg = clean_svg(os.path.join(BOARD_DIR, b['name'] + '.svg'),
                    os.path.join(BOARD_DIR, b['name'] + '-clean.svg'), bbox, pads, labels)
    with open(os.path.join(BOARD_DIR, b['name'] + '-pins.csv'), 'w', encoding='utf-8', newline='') as f:
        wr = csv.writer(f, lineterminator='\n')
        wr.writerow(['name', 'x_mm', 'y_mm', 'fx', 'fy'])
        wr.writerows(pts)
    return w_mm, h_mm, pts, svg



def main():
    preview = None
    if '--preview' in sys.argv:
        preview = sys.argv[sys.argv.index('--preview') + 1]
        os.makedirs(preview, exist_ok=True)

    lib = []
    board_info = {}
    for b in BOARDS:
        if b['pcb'] is None:   # frozen board: reuse the files made when its PCB still existed
            with open(os.path.join(BOARD_DIR, b['name'] + '-pins.csv'), encoding='utf-8') as f:
                pts = [(r['name'], float(r['x_mm']), float(r['y_mm']), float(r['fx']), float(r['fy']))
                       for r in csv.DictReader(f)]
            svg = open(os.path.join(BOARD_DIR, b['name'] + '-clean.svg'), encoding='utf-8').read()
            w_mm, h_mm = (float(v) for v in re.search(r'width="([\d.]+)mm" height="([\d.]+)mm"', svg).groups())
        else:
            w_mm, h_mm, pts, svg = board_files(b)
        W, H = round(w_mm * PX_PER_MM), round(h_mm * PX_PER_MM)
        b64 = base64.b64encode(svg.encode('utf-8')).decode('ascii')
        points = ','.join('[%s,%s,0]' % (r[3], r[4]) for r in pts)
        style = ('shape=image;html=1;verticalLabelPosition=bottom;verticalAlign=top;labelBackgroundColor=none;'
                 'imageAspect=0;aspect=fixed;fontStyle=1;image=data:image/svg+xml,%s;points=[%s];' % (b64, points))
        lib.append(dict(xml=cell_model([vertex('2', b['title'], style, 0, 0, W, H)]), w=W, h=H,
                        title=b['title'], aspect='fixed'))
        board_info[b['name']] = dict(style=style, w=W, h=H, pts={r[0]: (r[3], r[4]) for r in pts})
        print('%-22s %5.1f x %5.1f mm  %4d x %4d px  %3d points  svg %d kB%s' % (
            b['name'], w_mm, h_mm, W, H, len(pts), len(svg) // 1024, '  (frozen)' if b['pcb'] is None else ''))

    comps = components()
    comp_style = {}
    for s in comps:
        style = COMPONENT_STYLE % compress(s.stencil())
        comp_style[s.title] = (style, s)
        lib.append(dict(xml=cell_model([vertex('2', s.title, style, 0, 0, s.w, s.h, tooltip=s.note)]),
                        w=s.w, h=s.h, title=s.title, aspect='fixed'))
        if preview:
            fn = re.sub(r'[^A-Za-z0-9]+', '_', s.title).strip('_') + '.svg'
            with open(os.path.join(preview, fn), 'w', encoding='utf-8') as f:
                f.write(s.preview_svg())

    with open(os.path.join(HERE, 'iocore-library.xml'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('<mxlibrary>' + escape(json.dumps(lib, indent=None, ensure_ascii=False)) + '</mxlibrary>\n')
    print('library: %d shapes' % len(lib))

    # --- test diagram: a servo on P1 -------------------------------------
    io = board_info['IO-Core-Basic']
    servo_style, servo = comp_style['Servo']
    bx, by = 200, 40
    sx, sy = 0, 460
    pin_y = {n: py for n, px, py in servo.pins}
    wires = [('SIG', 'P1 TTL', '#f08c00', 170), ('+5V', 'P1 5V', '#e03131', 180), ('GND', 'P1 GND', '#8b5a2b', 190)]
    cells = [vertex('board', 'IO-Core Basic', io['style'], bx, by, io['w'], io['h']),
             vertex('servo', 'Servo (turnout 1)', servo_style, sx, sy, servo.w, servo.h, tooltip=servo.note)]
    for i, (spin, bpin, colour, xv) in enumerate(wires):
        fx, fy = io['pts'][bpin]
        ty = by + fy * io['h']
        sy_abs = sy + pin_y[spin]
        style = ('endArrow=none;html=1;rounded=0;strokeWidth=2;strokeColor=%s;'
                 'exitX=1;exitY=%s;exitDx=0;exitDy=0;exitPerimeter=0;'
                 'entryX=%s;entryY=%s;entryDx=0;entryDy=0;entryPerimeter=0;' % (
                     colour, round(pin_y[spin] / servo.h, 4), fx, fy))
        cells.append(('<mxCell id="w%d" style="%s" edge="1" parent="1" source="servo" target="board">'
                      '<mxGeometry relative="1" as="geometry"><Array as="points">'
                      '<mxPoint x="%s" y="%s"/><mxPoint x="%s" y="%s"/></Array></mxGeometry></mxCell>') % (
            i, style, xv, sy_abs, xv, round(ty, 2)))
    model = cell_model(cells).replace('<mxGraphModel>', '<mxGraphModel grid="1" gridSize="10" guides="1" '
                                      'connect="1" arrows="1" page="1" pageScale="1" pageWidth="850" pageHeight="1100">')
    with open(os.path.join(HERE, 'test-servo.drawio'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('<mxfile compressed="false"><diagram id="test-servo" name="Servo on P1">%s</diagram></mxfile>\n' % model)
    print('test diagram written')


if __name__ == '__main__':
    main()
