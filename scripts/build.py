#!/usr/bin/env python3
"""
Build everything into installer-files/ (run from the repository root, or from anywhere):

    python scripts/build.py

Runs the scripts below one after the other and stops at the first that fails. Each script does one thing,
can be run on its own, and replaces only its own part of installer-files/ (installer-files/ is never emptied):

    software/*/src/build.py           a firmware (arduino-cli)        -> installer-files/<name>.hex (+ bootloader/)
    software/*/build.py               the GUI (Qt)                    -> installer-files/ (its files: .gui-files.txt)
    scripts/releaseBoardsFiles.py     Gerbers, BOM, CPL of the boards -> installer-files/hardware/<board>/
    scripts/build_installer.py        the installer (Inno Setup)      -> <repo>-v<version>-setup.exe in the root

Without Inno Setup the installer is skipped. The same file works in other repositories with this layout.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent       # the repository (this file is in scripts/)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_installer          # noqa: E402


def part_scripts():
    return (sorted(ROOT.glob("software/*/src/build.py")) + sorted(ROOT.glob("software/*/build.py"))
            + [p for p in [HERE / "releaseBoardsFiles.py"] if p.is_file()])


def build():
    scripts = part_scripts()
    if not scripts:
        sys.exit("[FAIL] no build scripts found (software/*/src/build.py, software/*/build.py)")
    for script in scripts:
        print(f"\n[INFO] === {script.relative_to(ROOT).as_posix()} ===", flush=True)
        if subprocess.run([sys.executable, "-B", str(script)], cwd=script.parent).returncode != 0:
            sys.exit(f"[FAIL] {script.relative_to(ROOT).as_posix()} failed")
    print("\n[INFO] === scripts/build_installer.py ===", flush=True)
    setup = build_installer.make_setup()
    print(f"\n[OK] BUILD READY in {build_installer.STAGE_DIR}"
          + (f"\n[OK] installer: {setup.name}" if setup else "\n[INFO] no installer (Inno Setup not found)"))


if __name__ == "__main__":
    build()
