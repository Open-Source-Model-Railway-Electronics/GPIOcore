"""The IOcore board with labels for everything you connect: docs/images/iocore-board.svg.

    python docs/wiring/make_board_overview.py

Uses the board picture made by make_library.py (boards/IO-Core-clean.svg) and the pad list
(boards/IO-Core-pins.csv). Part positions that are not wiring pads (USB, buttons, sockets) are in PARTS below,
in mm from the top-left corner of the board; update them when the board layout changes.
"""
import csv
import os
import re
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD_SVG = os.path.join(HERE, 'boards', 'IO-Core-clean.svg')
PINS_CSV = os.path.join(HERE, 'boards', 'IO-Core-pins.csv')
OUT = os.path.join(HERE, '..', 'images', 'iocore-board.svg')

S = 8                        # px per mm
BX, BY = 360, 250            # top-left corner of the board on the canvas
W, H = 1520, 1020            # canvas

# category colours: border of the label and the highlight on the board
POWER, SIGNAL, OUTPUT, HEADER, OTHER = '#e03131', '#1971c2', '#e8590c', '#2f9e44', '#7048e8'

# parts that are not wiring pads, from the KiCad board (mm from the top-left corner)
PARTS = {
    'USB': (13.7, 5.8), 'RESET': (41.3, 5.0), 'CONFIG': (50.5, 5.0), 'BT': (34.4, 9.4), 'ICSP': (2.4, 36.6),
    'JP': (32.6, 51.6), 'DFPLAYER': (55.6, 23.0),
}


def pads():
    with open(PINS_CSV, encoding='utf-8') as f:
        return {r['name']: (float(r['x_mm']), float(r['y_mm'])) for r in csv.DictReader(f)}


def px(p):
    return BX + p[0] * S, BY + p[1] * S


def board_inner():
    """The board picture as a nested <svg>, so the file has no outside references (GitHub shows it as <img>)."""
    src = open(BOARD_SVG, encoding='utf-8').read()
    m = re.search(r'<svg[^>]*viewBox="([^"]+)"[^>]*>(.*)</svg>', src, re.S)
    vb, body = m.group(1), m.group(2)
    w, h = [float(v) for v in vb.split()[2:]]
    return '<svg x="%g" y="%g" width="%g" height="%g" viewBox="%s">%s</svg>' % (BX, BY, w * S, h * S, vb, body)


class Canvas:
    def __init__(self):
        self.parts = []

    def add(self, s):
        self.parts.append(s)

    def zone(self, x0, y0, x1, y1, colour):
        """A highlight around a group of pads (mm)."""
        a, b = px((x0, y0)), px((x1, y1))
        self.add('<rect x="%g" y="%g" width="%g" height="%g" rx="6" fill="none" stroke="%s" stroke-width="3" '
                 'stroke-dasharray="8 4"/>' % (a[0], a[1], b[0] - a[0], b[1] - a[1], colour))

    def label(self, x, y, w, title, lines, colour, to=None, anchor=None):
        """A label box at (x, y) px, width w, with a leader line from 'anchor' (a side point) to 'to' (px)."""
        h = 26 + 18 * len(lines)
        self.add('<rect x="%g" y="%g" width="%g" height="%g" rx="8" fill="#ffffff" stroke="%s" stroke-width="2"/>'
                 % (x, y, w, h, colour))
        self.add('<text x="%g" y="%g" class="t" fill="%s">%s</text>' % (x + 10, y + 19, colour, escape(title)))
        for i, line in enumerate(lines):
            self.add('<text x="%g" y="%g" class="s">%s</text>' % (x + 10, y + 38 + 18 * i, escape(line)))
        if to:
            ax, ay = anchor or (x + w / 2, y + h if to[1] > y + h else y)   # the side that faces the point
            self.add('<path d="M%g %g L%g %g" stroke="%s" stroke-width="2" fill="none"/>' % (ax, ay, to[0], to[1], colour))
            self.add('<circle cx="%g" cy="%g" r="5" fill="%s" stroke="#ffffff" stroke-width="1.5"/>' % (to[0], to[1], colour))
        return h

    def svg(self):
        head = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
                'font-family="Segoe UI, Helvetica, Arial, sans-serif">\n'
                '<style>.t{font-size:16px;font-weight:bold}.s{font-size:13.5px;fill:#343a40}'
                '.h{font-size:26px;font-weight:bold;fill:#212529}.n{font-size:14px;fill:#868e96}</style>\n'
                '<rect width="100%%" height="100%%" fill="#ffffff"/>\n' % (W, H, W, H))
        return head + '\n'.join(self.parts) + '\n</svg>\n'


def main():
    p = pads()
    c = Canvas()
    c.add('<text x="20" y="40" class="h">IOcore board: what goes where</text>')
    c.add('<text x="20" y="64" class="n">Top view. Colours: red = power, blue = signals and data, '
          'orange = amplified outputs, green = pin headers, purple = other.</text>')
    c.add(board_inner())

    # highlights on the board
    c.zone(56.2, 3.2, 91.8, 10.6, SIGNAL)          # top terminal block
    c.zone(47.3, 52.6, 91.6, 69.9, OUTPUT)         # amplified outputs
    c.zone(9.3, 64.6, 49.7, 73.8, HEADER)          # pin header rows

    # top row: the terminals, left to right as on the board
    top = [('SPK1', 'SPK2', 'SPK', ['Speaker, 4–8 Ω'], OTHER),
           ('LINK IN 1', 'LINK IN 2', 'LINK IN', ['From the previous', 'board'], SIGNAL),
           ('LINK OUT TX', 'LINK OUT +5V', 'LINK OUT', ['To the next board'], SIGNAL),
           ('DCC A', 'DCC B', 'DCC', ['Track or command', 'station, max 19 V'], SIGNAL),
           ('POW ~1', 'POW ~2', 'POW', ['Power in, any polarity:', '12–18 V DC or 10–14 V AC'], POWER)]
    x = 690
    for a, b, title, lines, col in top:
        pa, pb = px(p[a]), px(p[b])
        to = ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2)
        w = 150 if title != 'POW' else 194
        c.label(x, 92, w, title, lines, col, to)
        x += w + 8

    # second row on the left: USB and the two buttons
    c.label(120, 150, 170, 'USB', ['To the PC: set up and', 'flash firmware'], SIGNAL, px(PARTS['USB']))
    c.label(302, 150, 150, 'RESET', ['Restarts the board'], OTHER, px(PARTS['RESET']))
    c.label(464, 150, 170, 'CONFIG', ['Hold 2 s: set servos', 'with your throttle'], OTHER, px(PARTS['CONFIG']))

    # left column
    c.label(20, 300, 300, 'Bluetooth socket', ['For an HC-05 module (ZS-040 pinout):',
                                                'set up the board without a cable.',
                                                'While a module is in, LINK IN does not work.'],
            OTHER, px(PARTS['BT']), anchor=(320, 340))
    c.label(20, 450, 300, 'ICSP', ['Only to burn the bootloader.',
                                   'Not needed for normal use.'], OTHER, px(PARTS['ICSP']), anchor=(320, 476))
    c.label(20, 570, 300, 'EEPROM jumpers JP201 / JP202', ['Leave them open.',
                                                           'Solder them closed only for',
                                                           'an NX controller (routes memory);',
                                                           'then P15 and P16 are not free.'],
            OTHER, px(PARTS['JP']), anchor=(320, 614))

    # right column
    c.label(1190, 300, 310, 'DFPlayer Mini', ['MP3 player for the Sound effect output.',
                                              'Put the micro SD card in here,',
                                              'files in the folder MP3.'],
            OTHER, px(PARTS['DFPLAYER']), anchor=(1190, 340))
    c.label(1190, 520, 310, 'Amplified outputs P1–P16', ['OUT Pn switches to GND (up to 1 A).',
                                                         'VCC (+) is the + for the load:',
                                                         'connect it between VCC (+) and OUT.',
                                                         'Lamps, LED strips, coils, signals.',
                                                         'Two outputs share one VCC (+).'],
            OUTPUT, px((91.6, 61.0)), anchor=(1190, 580))

    # bottom row
    c.label(150, 900, 420, 'Pin headers P1–P18: three rows', ['TTL = the signal of each port (5 V logic)',
                                                               '5V = power for servos and modules',
                                                               'GND = ground',
                                                               'Servos, buttons, sensors, relay modules.'],
            HEADER, px((22.0, 73.8)))
    c.label(590, 900, 300, 'P17 / P18 (A6 / A7)', ['Inputs only: buttons, a joystick,',
                                                    'a resistor ladder. No OUT terminal.'],
            HEADER, px((47.9, 69.2)))
    c.label(910, 900, 400, 'Outputs at power-up', ['Every output is off until the board has',
                                                    'started. Each OUT has a flyback diode,',
                                                    'so coils and relays need no extra diode.'],
            OUTPUT)

    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(c.svg())
    print(os.path.relpath(OUT, os.path.join(HERE, '..', '..')))


if __name__ == '__main__':
    main()
