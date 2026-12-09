"""Turn the generated .drawio diagrams into editable .drawio.svg files (a picture that keeps the diagram inside).

    python docs/wiring/export_svg.py [file.drawio ...]      (default: docs/wiring/examples/*.drawio)

Uses draw.io's own renderer: viewer-static.min.js from the draw.io VS Code extension (hediet.vscode-drawio),
run in headless Microsoft Edge. The SVG gets the diagram in its 'content' attribute, like a .drawio.svg saved
by draw.io itself, so VS Code and diagrams.net open it as a diagram and GitHub shows it as a picture.
"""
import base64
import glob
import html
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'


def viewer():
    found = sorted(glob.glob(os.path.expanduser(
        r'~\.vscode\extensions\hediet.vscode-drawio-*\drawio\src\main\webapp\js\viewer-static.min.js')))
    if not found:
        sys.exit('viewer-static.min.js not found: install the Draw.io Integration extension in VS Code')
    return found[-1]


PAGE = '''<!doctype html><html><head><meta charset="utf-8"></head><body>
<div id="c"></div><pre id="out">PENDING</pre>
<script charset="utf-8" src="file:///%s"></script>
<script>
var div = document.getElementById('c');
div.setAttribute('data-mxgraph', %s);
GraphViewer.createViewerForElement(div, function (v) {
  var svg = v.graph.getSvg('#ffffff', 1, 20);
  document.getElementById('out').textContent = mxUtils.getXml(svg);
});
</script></body></html>'''


def compressed(xml):
    """The diagram as draw.io stores it compressed: base64(raw deflate(encodeURIComponent(model))).
    Much smaller than the plain XML; draw.io and the VS Code extension open it as usual."""
    m = re.search(r'<diagram ([^>]*)>(.*)</diagram>', xml, re.S)
    attrs, model = m.group(1), m.group(2).strip()
    z = zlib.compressobj(9, zlib.DEFLATED, -15)
    data = z.compress(urllib.parse.quote(model, safe="-_.!~*'()").encode('ascii')) + z.flush()
    return '<mxfile><diagram %s>%s</diagram></mxfile>' % (attrs, base64.b64encode(data).decode('ascii'))


def export(src, js):
    xml = open(src, encoding='utf-8').read()
    cfg = json.dumps({'xml': xml, 'nav': False, 'toolbar': '', 'lightbox': False})
    with tempfile.TemporaryDirectory() as tmp:
        page = os.path.join(tmp, 'page.html')
        with open(page, 'w', encoding='utf-8') as f:
            f.write(PAGE % (js.replace('\\', '/'), json.dumps(cfg)))
        r = subprocess.run([EDGE, '--headless', '--disable-gpu', '--user-data-dir=' + os.path.join(tmp, 'profile'),
                            '--allow-file-access-from-files', '--virtual-time-budget=10000', '--dump-dom', 'file:///' + page.replace('\\', '/')],
                           capture_output=True, text=True, encoding='utf-8')
    m = re.search(r'<pre id="out">(.*?)</pre>', r.stdout, re.S)
    if not m or m.group(1) == 'PENDING':
        raise RuntimeError('no SVG for %s' % src)
    svg = html.unescape(m.group(1))
    content = html.escape(compressed(xml), quote=True)
    svg = re.sub(r'<svg ', '<svg content="%s" ' % content, svg, count=1)
    # one element per line: GitHub fails (HTTP 503) on a 300 kB file that is one single line
    svg = re.sub(r'>(<(?:/?g|/?defs|/?switch|/?clipPath|path|rect|image|ellipse|text)[ >/])', r'>\n\1', svg)
    # always white: in dark mode light-dark() would give a black page under black wires
    svg = re.sub(r'light-dark\(([^,()]+(?:\([^()]*\))?),[^()]*(?:\([^()]*\))?[^()]*\)', r'\1', svg)
    dst = src[:-len('.drawio')] + '.drawio.svg'
    with open(dst, 'w', encoding='utf-8', newline='\n') as f:
        f.write(svg + '\n')
    png(dst)
    return dst


def png(svg_file, scale=2):
    """A sharp PNG next to the SVG (scale x the drawing size): GitHub zooms a PNG far better than an SVG."""
    head = open(svg_file, encoding='utf-8').read(400000)
    w, h = [int(float(v)) for v in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', head).groups()]
    dst = os.path.abspath(svg_file[:-len('.drawio.svg')] + '.png')   # Edge writes relative paths elsewhere
    with tempfile.TemporaryDirectory() as tmp:
        page = os.path.join(tmp, 'png.html')
        with open(page, 'w', encoding='utf-8') as f:
            f.write('<!doctype html><html><body style="margin:0;background:#fff">'
                    '<img src="file:///%s" style="display:block;width:%dpx;height:%dpx"></body></html>'
                    % (os.path.abspath(svg_file).replace('\\', '/'), w, h))
        subprocess.run([EDGE, '--headless', '--disable-gpu', '--user-data-dir=' + os.path.join(tmp, 'profile'),
                        '--allow-file-access-from-files', '--hide-scrollbars',
                        '--force-device-scale-factor=%g' % scale, '--window-size=%d,%d' % (w, h),
                        '--virtual-time-budget=5000', '--screenshot=' + dst, 'file:///' + page.replace('\\', '/')],
                       capture_output=True)
    return dst


def main():
    js = viewer()
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(HERE, 'examples', '*.drawio')))
    for f in files:
        dst = export(f, js)
        print('%-60s %4d kB' % (os.path.relpath(dst, HERE), os.path.getsize(dst) // 1024))


if __name__ == '__main__':
    main()
