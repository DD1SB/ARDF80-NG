#!/usr/bin/env python3
"""Check the frozen Rev-A fabrication package and public engineering models."""

from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "hardware/fabrication/rev-a"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_hashes(manifest, base):
    for line in manifest.read_text().splitlines():
        expected, name = line.split("  ", 1)
        require(digest(base / name) == expected, f"Hash mismatch for {name}")


def rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def check_fabrication():
    reports = PACKAGE / "reports"
    verify_hashes(reports / "source.sha256", ROOT)
    verify_hashes(reports / "release.sha256", PACKAGE)
    manifest = json.loads((reports / "release-manifest.json").read_text())
    board = ROOT / "hardware/kicad/ardf80-ng.kicad_pcb"
    require(digest(board) == manifest["native_source_sha256"], "PCB differs from fabrication source")
    for item in manifest["files"]:
        path = PACKAGE / item["path"]
        require(path.stat().st_size == item["bytes"] and digest(path) == item["sha256"], item["path"])

    archive_manifest = json.loads((reports / "gerber-archive-manifest.json").read_text())
    archive_path = ROOT / archive_manifest["archive"]
    require(digest(archive_path) == archive_manifest["sha256"], "Gerber archive hash mismatch")
    with zipfile.ZipFile(archive_path) as archive:
        names = [entry["name"] for entry in archive_manifest["files"]]
        require(len(names) == 9 and Counter(archive.namelist()) == Counter(names), "Gerber archive contents")
        for name in names:
            folder = "drill" if name.endswith(".drl") else "gerbers"
            require(archive.read(name) == (PACKAGE / folder / name).read_bytes(), name)

    for name in ("BOM_REVA.csv", "BOM_PROCUREMENT_REVA.csv"):
        require(digest(ROOT / "hardware" / name) == digest(PACKAGE / "bom" / name), name)
    bom = rows(PACKAGE / "bom/BOM_REVA.csv")
    procurement = rows(PACKAGE / "bom/BOM_PROCUREMENT_REVA.csv")
    ordered = Counter(ref.strip() for line in procurement for ref in line["References"].split(","))
    require(ordered == Counter(row["Reference"] for row in bom), "Procurement reference coverage")
    fitted = [row for row in bom if row["Fitted"] == "YES" and row["OnBoard"] == "YES"]
    for file, parts in (("positions-all-fitted.csv", fitted),
                        ("CPL-SMT.csv", [row for row in fitted if row["AssemblyClass"].startswith("A ")])):
        require(Counter(row["Reference"] for row in rows(PACKAGE / "position" / file))
                == Counter(row["Reference"] for row in parts), file)
    print("Rev-A source, fabrication hashes, nine archive members, BOMs and placements verified.")


def check_calculations():
    # The published calculation scripts contain their own electrical assertions.
    # Record their stdout in a temporary directory to keep the checkout clean.
    with tempfile.TemporaryDirectory() as work:
        for stage in (2, 3, 4, 5):
            out = Path(work) / f"m{stage}.json"
            cmd = [sys.executable, str(ROOT / f"scripts/calculate-m{stage}.py")]
            if stage == 5:
                subprocess.run([*cmd, "--output", str(out)], check=True, stdout=subprocess.DEVNULL)
            else:
                with out.open("w") as stream:
                    subprocess.run(cmd, check=True, stdout=stream)
            require(bool(json.loads(out.read_text())), f"Empty M{stage} calculation")
            print(f"M{stage} calculation assertions passed.")


if __name__ == "__main__":
    check_fabrication()
    check_calculations()
