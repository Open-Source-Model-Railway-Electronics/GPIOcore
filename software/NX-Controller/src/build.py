#!/usr/bin/env python3
"""
Build the NX-Controller firmware and put the hex in <repo>/installer-files/NX-Controller.hex (only when the build
succeeds; the rest of installer-files/ is left alone).

    python src/build.py            (from software/NX-Controller, or from anywhere)

Compiles in a temporary folder that is removed afterwards: nothing is left in the source folder.
Needs arduino-cli on PATH (or ARDUINO_CLI=<path to arduino-cli>).
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FQBN = "arduino:avr:nano"

SKETCH_DIR = Path(__file__).resolve().parent.parent      # software/NX-Controller
REPO_ROOT = SKETCH_DIR.parent.parent                     # the IOcore repository
STAGE_DIR = REPO_ROOT / "installer-files"
HEX_NAME = "NX-Controller.hex"


def find_arduino_cli():
    exe = os.environ.get("ARDUINO_CLI") or shutil.which("arduino-cli")
    if not exe:
        sys.exit("[FAIL] arduino-cli not found: put it on PATH or set ARDUINO_CLI")
    return exe


def build():
    cli = find_arduino_cli()
    print(f"[INFO] Building {SKETCH_DIR.name} ({FQBN})")
    out_dir = Path(tempfile.mkdtemp(prefix="nx_fw_"))
    try:
        code = subprocess.run([cli, "compile", "-b", FQBN, "--output-dir", str(out_dir), str(SKETCH_DIR)]).returncode
        if code != 0:
            sys.exit("[FAIL] BUILD FAILED!!!")
        hex_file = out_dir / f"{SKETCH_DIR.name}.ino.hex"      # the one without bootloader (for avrdude -D)
        if not hex_file.is_file():
            sys.exit(f"[FAIL] no hex file made: {hex_file}")
        STAGE_DIR.mkdir(exist_ok=True)
        target = STAGE_DIR / HEX_NAME
        shutil.copy2(hex_file, target)
        print(f"[OK] BUILD SUCCESS!!! -> {target}")
        return target
    finally:
        shutil.rmtree(out_dir, ignore_errors=True)


if __name__ == "__main__":
    build()
    (SKETCH_DIR / HEX_NAME).unlink(missing_ok=True)       # where older versions of this script put it
