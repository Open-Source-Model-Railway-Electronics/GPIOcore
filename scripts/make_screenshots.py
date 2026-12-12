"""The screenshots in docs/images, made by the program itself (dark theme, English, Expert level).

    python scripts/make_screenshots.py <IOcoreGUI.exe> [names...]

Each shot opens an example board file offline (Configure mode) or opens a menu or dialog, and saves the
picture with --screenshot / --part / --crop (see main.cpp). The program uses its own fresh settings for this,
your own settings stay as they are. Qt's bin folder must be on PATH. Annotated pictures (gui-elements, the
open drop-down lists) are made by hand and are not in this list.
"""
import subprocess, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exe = sys.argv[1]
ex = os.path.join(ROOT, "software", "IOcore-Configurator", "examples")
out = os.path.join(ROOT, "docs", "images")
only = set(sys.argv[2:])
BASE = ["--lang", "en", "--theme", "dark", "--level", "expert", "--size", "1680x900"]
def f(name): return os.path.join(ex, name + ".json")
SHOTS = {
  # name: (open file or None, extra args)
  "follow-input":        ("joystick-motor-servo", ["--part", "inputs", "--tab", "inputs", "--select", "0", "--crop", "0,0,500,500"]),
  "PWM":                 ("joystick-motor-servo", ["--part", "outputs", "--select", "0", "--crop", "0,0,500,400"]),
  "servo-explained":     ("servo-decoder-8-unifrog", ["--part", "outputs", "--select", "0", "--crop", "0,0,500,640"]),
  "detector-explained":  ("block-signals-3-colour", ["--part", "inputs", "--tab", "inputs", "--select", "0", "--crop", "0,0,500,300"]),
  "blockSignals_explained": ("block-signals-3-colour", ["--part", "outputs", "--select", "0", "--crop", "0,0,500,665"]),
  "analogInputs":        ("ladder-16-routes-a6-a7", ["--part", "inputs", "--tab", "inputs", "--select", "0", "--crop", "0,0,500,575"]),
  "joystick-canvas":     ("joystick-motor-servo", ["--tab", "inputs", "--select", "0", "--crop", "512,150,650,205"]),
  "routes_explained":    ("routes-demo", ["--tab", "inputs", "--select", "2", "--crop", "0,105,1170,765"]),
  "inputs_explained_2":  ("routes-demo", ["--tab", "inputs", "--select", "0", "--crop", "0,105,1170,765"]),
  "TX-link-output":      ("controller-board-link", ["--select", "0", "--crop", "508,105,1172,765"]),
  "TX-link-route":       ("controller-board-link", ["--tab", "inputs", "--select", "0", "--crop", "0,105,1170,765"]),
  # servo-output.png was made when this example still had DCC inputs; it has none now (import them), so the input side is empty
  "servo-output":        ("servo-decoder-8-unifrog", ["--select", "0", "--crop", "0,0,1680,872"]),
  "route-input":         ("routes-demo", ["--tab", "inputs", "--select", "2", "--crop", "0,0,1680,872"]),
  "signal-output":       ("routes-demo", ["--select", "4", "--crop", "0,0,1680,872"]),
  "File":                (None, ["--part", "menu:File"]),
  "Board":               (None, ["--part", "menu:Board"]),
  "view":                (None, ["--part", "menu:View"]),
  "board-settings":      ("routes-demo", ["--part", "dialog", "--action", "Board settings"]),
  "update-firmware":     (None, ["--part", "dialog", "--action", "Flash firmware"]),
}
for name, (file, extra) in SHOTS.items():
    if only and name not in only: continue
    args = [exe] + BASE + (["--open", f(file)] if file else []) + ["--screenshot", os.path.join(out, name + ".png")] + extra
    r = subprocess.run(args, timeout=60)
    print(name, r.returncode)
