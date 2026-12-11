#!/usr/bin/env python3
"""
Build the GUI for end users into <repo>/installer-files/:

    IOcoreGUI.exe       the configuration program (Release build) + the Qt files it needs
    iocore_fw_host.exe  the firmware compiled for the PC: the GUI's simulator runs it
    tools/avrdude/        the upload program the GUI uses to put the firmware on a Nano
    examples/             example board files
    presets/              the presets of the toolbar's Preset list (board files)
    sounds/               free CC0 sound effects for the DFPlayer (MP3/0001.mp3 ..., sounds.txt)

    python software/IOcore-Configurator/build.py         (scripts/build.py runs this and the other parts)

The GUI is built and deployed in a temporary folder that is removed afterwards. Only when that succeeded,
installer-files/ is updated: the files of the previous GUI build (listed in installer-files/.gui-files.txt) are removed and
the new ones copied in. The firmware hex files, bootloader/ and hardware/ in installer-files/ are not touched.
Qt is found in C:/Qt (newest 6.x with MinGW) or via QT_DIR=<...>/mingw_64.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

GUI_DIR = Path(__file__).resolve().parent                    # software/IOcore-Configurator
REPO_ROOT = GUI_DIR.parent.parent
STAGE_DIR = REPO_ROOT / "installer-files"
EXE = "IOcoreGUI.exe"
FW_HOST = "iocore_fw_host.exe"                             # must be next to EXE (Simulate mode)
MANIFEST = ".gui-files.txt"                                # in installer-files/: what this script put there


def fail(msg):
    sys.exit(f"[FAIL] {msg}")


def version_key(p):
    return [int(x) for x in re.findall(r"\d+", p.name)]


def find_qt():
    """(qt prefix e.g. C:/Qt/6.10.1/mingw_64, [extra PATH dirs: compiler, cmake, ninja])"""
    qt = os.environ.get("QT_DIR")
    root = Path(os.environ.get("QT_ROOT", "C:/Qt"))
    if not qt:
        kits = sorted(root.glob("6.*/mingw_64"), key=lambda p: version_key(p.parent))
        if not kits:
            fail(f"no Qt 6 MinGW kit found in {root} (set QT_DIR)")
        qt = kits[-1]
    qt = Path(qt)
    extra = [qt / "bin"]
    compilers = sorted(root.glob("Tools/mingw*_64/bin"), key=lambda p: version_key(p.parent))
    if compilers:
        extra.insert(0, compilers[-1])
    for tool in ("Tools/CMake_64/bin", "Tools/Ninja"):
        if (root / tool).is_dir():
            extra.append(root / tool)
    return qt, extra


def run(cmd, env):
    cmd = [str(c) for c in cmd]
    # Windows looks the program up in our own PATH, not in env's: resolve it here
    cmd[0] = shutil.which(cmd[0], path=env["PATH"]) or fail(f"{cmd[0]} not found")
    print("[RUN] " + " ".join(cmd), flush=True)
    if subprocess.run(cmd, env=env).returncode != 0:
        fail(f"{Path(str(cmd[0])).name} failed")


def replace_in_stage(stage):
    """Swap the previous GUI files in installer-files/ for the ones in stage."""
    STAGE_DIR.mkdir(exist_ok=True)
    manifest = STAGE_DIR / MANIFEST
    old = manifest.read_text(encoding="utf-8").splitlines() if manifest.is_file() else []
    for rel in old:
        f = STAGE_DIR / rel
        try:
            f.unlink(missing_ok=True)
        except PermissionError:
            fail(f"{f} is in use: close the program using it ({EXE}?) and try again")
    for rel in sorted({str(Path(r).parent) for r in old}, key=len, reverse=True):   # folders left empty
        d = STAGE_DIR / rel
        if rel != "." and d.is_dir() and not any(d.iterdir()):
            d.rmdir()
    new = sorted(p.relative_to(stage).as_posix() for p in stage.rglob("*") if p.is_file())
    shutil.copytree(stage, STAGE_DIR, dirs_exist_ok=True)
    manifest.write_text("\n".join(new) + "\n", encoding="utf-8")
    return len(new)


def build_gui():
    qt, extra = find_qt()
    env = dict(os.environ)
    env["PATH"] = os.pathsep.join(str(p) for p in extra) + os.pathsep + env.get("PATH", "")
    print(f"[INFO] Qt: {qt}", flush=True)
    work = Path(tempfile.mkdtemp(prefix="iocore_gui_"))
    build_dir, stage = work / "build", work / "stage"
    try:
        run(["cmake", "-S", GUI_DIR, "-B", build_dir, "-G", "Ninja",
             "-DCMAKE_BUILD_TYPE=Release", f"-DCMAKE_PREFIX_PATH={qt}"], env)
        run(["cmake", "--build", build_dir, "--target", "IOcoreGUI", "iocore_fw_host"], env)
        exe = build_dir / EXE
        if not exe.is_file():
            fail(f"{EXE} was not built")
        if not (build_dir / FW_HOST).is_file():
            fail(f"{FW_HOST} was not built")
        stage.mkdir()
        shutil.copy2(exe, stage / EXE)
        shutil.copy2(build_dir / FW_HOST, stage / FW_HOST)       # statically linked, no DLLs
        # Qt libraries, plugins, Qt's own translations and the MinGW runtime next to the exe.
        # Sound (Qt Multimedia): only the Windows Media Foundation plugin (MP3 / WAV), not FFmpeg
        run([qt / "bin" / "windeployqt.exe", "--release", "--no-opengl-sw", "--no-system-d3d-compiler",
             "--no-ffmpeg", "--exclude-plugins", "ffmpegmediaplugin",
             "--dir", stage, stage / EXE], env)
        for sub in ("tools", "examples", "presets", "sounds"):
            if (GUI_DIR / sub).is_dir():
                shutil.copytree(GUI_DIR / sub, stage / sub, ignore=shutil.ignore_patterns("*.py", "__pycache__"))
        n = replace_in_stage(stage)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f"[OK] GUI -> {STAGE_DIR / EXE} ({n} files)")


if __name__ == "__main__":
    build_gui()
