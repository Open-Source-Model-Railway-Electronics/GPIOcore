#!/usr/bin/env python3
"""
Put the production files of the boards (Gerbers, BOM, CPL) in installer-files/hardware/ and tidy the KiCad folders:

    python scripts/releaseBoardsFiles.py                    every board in hardware/
    python scripts/releaseBoardsFiles.py Power-Core IO-Core one or more boards (folder name or .kicad_pcb name)
    python scripts/releaseBoardsFiles.py --list             the boards it knows

Per board (a folder in hardware/ with a .kicad_pcb):

1. Always: removes KiCad's footprint cache (fp-info-cache, ~4 MB per board in Dropbox; KiCad makes it again)
   and the log files of KiCad plugins (*.log).
2. Takes the files from the JLCPCB plugin (KiCad: JLCPCB Tools > Generate fabrication files), in
   hardware/<board>/jlcpcb/production_files/: GERBER-<name>.zip, BOM-<name>.csv and CPL-<name>.csv (the newest
   set). If they are older than the .kicad_pcb (more than STALE_SLACK_S: the plugin saves the board just after
   its export), the board is skipped: export again, or pass --stale-ok.
   Without plugin files the Gerbers and drill files are made with kicad-cli (no BOM / CPL then), unless
   installer-files/hardware/<pcb name>/ already holds a plugin export (a BOM): that is kept, never replaced by Gerbers only.
3. Replaces installer-files/hardware/<pcb name>/ with them. The rest of installer-files/ is left alone; a run over all boards
   also removes installer-files/hardware/<name>/ of boards that are no longer in hardware/ (renamed or removed).
4. Removes jlcpcb/gerber/ and jlcpcb/production_files/ from the board folder. jlcpcb/project.db stays: it holds
   the LCSC part numbers you chose in the plugin.

The installer copies installer-files/hardware/ to Documents\\IOcore\\Hardware.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent       # the repository (this file is in scripts/)
HARDWARE = ROOT / "hardware"
OUT_DIR = ROOT / "installer-files" / "hardware"
CACHES = ("fp-info-cache", "*.log")                 # KiCad makes the cache again; plugin logs are not needed
PLUGIN_OUTPUT = ("gerber", "production_files")      # in jlcpcb/; project.db is not output
STALE_SLACK_S = 120                                 # the plugin saves the .kicad_pcb a few seconds after its export


def boards():
    """{pcb stem: .kicad_pcb path} for every board folder in hardware/."""
    found = {}
    for pcb in sorted(HARDWARE.glob("*/*.kicad_pcb")):
        if "-backups" not in pcb.parent.name:
            found[pcb.stem] = pcb
    return found


def pick(names, known):
    """The boards asked for, by pcb name or folder name (case does not matter)."""
    if not names:
        return list(known.values())
    chosen = []
    for name in names:
        hits = [p for stem, p in known.items() if name.lower() in (stem.lower(), p.parent.name.lower())]
        if not hits:
            sys.exit(f"[FAIL] no board '{name}'. Known: {', '.join(known)}")
        chosen += hits
    return chosen


def find_kicad_cli():
    exe = os.environ.get("KICAD_CLI") or shutil.which("kicad-cli")
    if exe:
        return exe
    found = sorted(Path("C:/Program Files/KiCad").glob("*/bin/kicad-cli.exe"),
                   key=lambda p: [int(x) for x in p.parents[1].name.split(".") if x.isdigit()])
    return str(found[-1]) if found else None


def remove_caches(folder):
    freed = 0
    for pattern in CACHES:
        for f in folder.glob(pattern):
            if f.is_file():
                freed += f.stat().st_size
                f.unlink()
    return freed


def plugin_files(pcb):
    """[GERBER zip, BOM csv, CPL csv] of the newest set made by the JLCPCB plugin, or []."""
    prod = pcb.parent / "jlcpcb" / "production_files"
    zips = sorted(prod.glob("GERBER-*.zip"), key=lambda p: p.stat().st_mtime) if prod.is_dir() else []
    if not zips:
        return []
    name = zips[-1].stem[len("GERBER-"):]
    files = [zips[-1], prod / f"BOM-{name}.csv", prod / f"CPL-{name}.csv"]
    return [f for f in files if f.is_file()]


def kicad_gerbers(pcb, cli, out):
    """Gerbers + drill files with the board's own plot settings, zipped as GERBER-<pcb>.zip in out."""
    with tempfile.TemporaryDirectory() as tmp:
        for cmd in (["pcb", "export", "gerbers", "--board-plot-params", "--output", tmp + os.sep, str(pcb)],
                    ["pcb", "export", "drill", "--output", tmp + os.sep, str(pcb)]):
            res = subprocess.run([cli, *cmd], capture_output=True, text=True)
            if res.returncode != 0:
                raise RuntimeError(f"kicad-cli {' '.join(cmd[:3])}: {res.stderr.strip() or res.stdout.strip()}")
        if not any(Path(tmp).iterdir()):
            raise RuntimeError("kicad-cli made no files")
        return Path(shutil.make_archive(str(out / f"GERBER-{pcb.stem}"), "zip", root_dir=tmp))


def tidy_plugin_output(pcb):
    for sub in PLUGIN_OUTPUT:
        shutil.rmtree(pcb.parent / "jlcpcb" / sub, ignore_errors=True)


def release_board(pcb, cli, stale_ok):
    """True when installer-files/hardware/<pcb>/ is up to date."""
    label = pcb.parent.relative_to(HARDWARE).as_posix()
    freed = remove_caches(pcb.parent)
    if freed:
        print(f"[INFO] {label}: cache and logs removed ({freed / 1e6:.1f} MB)")
    files = plugin_files(pcb)
    target = OUT_DIR / pcb.stem
    if not files and list(target.glob("BOM-*.csv")):    # an earlier plugin export: never replace it by Gerbers only
        if not stale_ok and min(f.stat().st_mtime for f in target.iterdir()) < pcb.stat().st_mtime - STALE_SLACK_S:
            print(f"[FAIL] {label}: installer-files/hardware/{pcb.stem}/ is older than {pcb.name} and there is no new "
                  f"JLCPCB export: export again. Nothing changed for this board.")
            return False
        print(f"[OK] {label}: installer-files/hardware/{pcb.stem}/ is up to date (JLCPCB export), kept")
        return True
    if files and not stale_ok and min(f.stat().st_mtime for f in files) < pcb.stat().st_mtime - STALE_SLACK_S:
        print(f"[FAIL] {label}: the JLCPCB files are older than {pcb.name}: export them again "
              f"(or pass --stale-ok). Nothing changed for this board.")
        return False
    if not files and not cli:
        print(f"[FAIL] {label}: no JLCPCB plugin files and no kicad-cli to make Gerbers")
        return False

    with tempfile.TemporaryDirectory() as tmp:          # complete first, then swap
        stage = Path(tmp) / pcb.stem
        stage.mkdir()
        if files:
            for f in files:
                shutil.copy2(f, stage / f.name)
            what = ", ".join(f.name for f in files)
        else:
            try:
                what = kicad_gerbers(pcb, cli, stage).name + " (kicad-cli; no BOM / CPL)"
            except RuntimeError as e:
                print(f"[FAIL] {label}: {e}")
                return False
        shutil.rmtree(target, ignore_errors=True)
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copytree(stage, target)
    tidy_plugin_output(pcb)
    print(f"[OK] {label} -> installer-files/hardware/{pcb.stem}/: {what}")
    return True


def main():
    unknown = [a for a in sys.argv[1:] if a.startswith("-") and a not in ("--list", "--stale-ok")]
    if unknown:                                         # --help included: show the usage, do nothing
        sys.exit(__doc__)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    known = boards()
    if "--list" in sys.argv:
        for stem, pcb in known.items():
            print(f"{pcb.parent.name:24} {stem}")
        return
    chosen = pick(args, known)
    if not args and OUT_DIR.is_dir():                   # all boards: drop boards that no longer exist
        for old in OUT_DIR.iterdir():
            if old.is_dir() and old.name not in known:
                shutil.rmtree(old)
                print(f"[INFO] installer-files/hardware/{old.name}/ removed: no such board any more")
    cli = find_kicad_cli()
    results = [release_board(pcb, cli, "--stale-ok" in sys.argv) for pcb in chosen]
    failed = results.count(False)
    if failed:
        sys.exit(f"[FAIL] {failed} of {len(results)} board(s) not released")
    print(f"[OK] {len(results)} board(s) in {OUT_DIR}")


if __name__ == "__main__":
    main()
