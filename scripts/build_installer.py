#!/usr/bin/env python3
"""
Build the Windows installer from what is in installer-files/ now:

    python scripts/build_installer.py            the version from software/*/CMakeLists.txt
    python scripts/build_installer.py 0.3.1      another version

Needs Inno Setup (ISCC.exe on PATH, ISCC=<path>, or the default install folder) and installer/IOcore.iss.
Makes IOcore-v<version>-setup.exe in release/ (older setups there are removed): release/ holds only what is
published on GitHub. It builds
nothing else: run the firmware, GUI and board scripts first (scripts/build.py runs them all).
The installer puts installer-files/ in Program Files\\IOcore, except installer-files/hardware/: that goes to
Documents\\IOcore\\Hardware.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent       # the repository (this file is in scripts/)
STAGE_DIR = ROOT / "installer-files"           # everything that goes into the setup (not in git)
RELEASE_DIR = ROOT / "release"                   # the product: the setup.exe, what release.py publishes
REPO = "IOcore"                  # the product name (the local folder may still have another name)


def project_version():
    """The version in software/*/CMakeLists.txt (release.py writes it there), or None."""
    for p in sorted(ROOT.glob("software/*/CMakeLists.txt")):
        m = re.search(r"project\(\s*\w+\s+VERSION\s+(\d+(?:\.\d+)*)", p.read_text(encoding="utf-8"))
        if m:
            return m.group(1)
    return None


def find_iscc():
    """Inno Setup compiler, or None."""
    for p in (os.environ.get("ISCC"), shutil.which("ISCC"),
              r"C:\Program Files\Inno Setup 7\ISCC.exe", r"C:\Program Files (x86)\Inno Setup 7\ISCC.exe",
              r"C:\Program Files\Inno Setup 6\ISCC.exe", r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"):
        if p and Path(p).is_file():
            return p
    return None


def make_setup(version=None):
    """installer/<REPO>.iss -> <REPO>-v<version>-setup.exe in release/; None without Inno Setup or script."""
    iss = ROOT / "installer" / f"{REPO}.iss"
    iscc = find_iscc()
    version = version or project_version()
    if not iss.is_file() or not iscc or not version:
        return None
    if not (STAGE_DIR / f"{REPO}GUI.exe").is_file():
        sys.exit(f"[FAIL] installer-files/{REPO}GUI.exe is missing: build the GUI first")
    RELEASE_DIR.mkdir(exist_ok=True)
    for old in RELEASE_DIR.glob(f"{REPO}-v*-setup.exe"):
        try:
            old.unlink()
        except PermissionError:
            sys.exit(f"[FAIL] {old.name} is in use: close it and try again")
    with tempfile.TemporaryDirectory() as tmp:   # outside Dropbox: it locks a file that is being written
        res = subprocess.run([iscc, "-Q", f"-DAppVersion={version}", f"-DSourceDir={STAGE_DIR}",
                              f"-DOutputDir={tmp}", str(iss)], cwd=ROOT)
        if res.returncode != 0:
            sys.exit("[FAIL] Inno Setup could not build the installer")
        for made in Path(tmp).glob("*-setup.exe"):
            return Path(shutil.copy2(made, RELEASE_DIR / made.name))
    return None


if __name__ == "__main__":
    setup = make_setup(sys.argv[1].lstrip("vV") if len(sys.argv) > 1 else None)
    if not setup:
        sys.exit("[FAIL] no installer: Inno Setup, installer/IOcore.iss or the version is missing")
    print(f"[OK] installer: {setup.name}")
