#!/usr/bin/env python3
"""Render fixed-camera Rev-A build previews; never write design/fabrication files.

Requires OpenSCAD with an offscreen OpenGL context and Pillow. The local
OpenSCAD fallback is the same one used for the existing Rev-A reviews.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "mechanical/receiver-envelope.scad"
OUT = ROOT / "docs/validation/antenna-build-view"


def environment(executable, display=None):
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
    if display is not None:
        env["DISPLAY"] = display
    return env


def font(size, bold=False):
    suffix = "-Bold" if bold else ""
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{suffix}.ttf", size)


def annotate(raw, target, title, lines, inset=None):
    im = Image.open(raw).convert("RGB")
    top, bottom = 92, 155
    canvas = Image.new("RGB", (im.width, im.height + top + bottom), "white")
    canvas.paste(im, (0, top))
    d = ImageDraw.Draw(canvas)
    d.text((30, 16), title, font=font(28, True), fill="#17212b")
    d.text((30, 55), "Rev-A FDM redesign | build preview only | dimensions in mm", font=font(18), fill="#46525c")
    d.text((30, canvas.height-bottom+12), "LiYY 10 x 0.14 mm2, UNSHIELDED | one cable pass | W1 / RX / VR = 6 / 1 / 3 cores", font=font(20, True), fill="#875b13")
    for i, line in enumerate(lines):
        d.text((30, canvas.height-bottom+52+26*i), line, font=font(18), fill="#17212b")
    if inset:
        small = Image.open(inset).convert("RGB")
        small.thumbnail((550, 375))
        x, y = canvas.width-small.width-20, top+15
        canvas.paste(small, (x, y))
        d.rectangle((x, y, x+small.width, y+small.height), outline="#17212b", width=2)
        d.rectangle((x, y+small.height, x+small.width, y+small.height+32), fill="white")
        d.text((x+8, y+small.height+5), "Gap detail: 6 mm at 90 deg", font=font(17, True), fill="#17212b")
    canvas.save(target)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--openscad", default=shutil.which("openscad") or "openscad")
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--display", help="Optional working X display for offscreen OpenGL")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    work = ROOT / "build/antenna-build-view"
    work.mkdir(parents=True, exist_ok=True)
    base = {"view": "antenna_build", "show_build_cover": False, "build_cached_frame": True, "build_cutaway": False}
    views = [
      ("A-normal", "A | Slender faceted hoop: closed carrier / insulating lid / gapped foil", "0,0,10,55,0,20,760",
       base | {"show_build_cover":True,"show_shield":True,"show_windings":False,"show_build_leads":False,"show_winding_labels":False,"build_frame_alpha":1,"build_cover_alpha":1},
       ["228 mm OD; normal 10 mm radial x 17 mm assembled height. Original narrow / deep design language.","45 degree facets replace unsupported curved surfaces. Carrier and lid print separately, flat, with zero support.","One 6 mm foil gap at90; paired jacket entry into MAIN enclosure. Toolpath and physical qualification pending."]),
      ("B-all-windings", "B | Transparent / cutaway: ONE actual LiYY cable path", "0,0,10,55,0,20,800",
       base | {"show_build_cover":True,"build_cutaway":True},
       ["Cable centreline D219.6; nominal OD6.1 target; single top-open V cradle, 6.8 wide / 3.4 deep.","Ten cores inside the jacket form 6 / 1 / 3 turns after seven series links. Core packing / colours not invented.","Install and inspect cable before bonding lid. Transparent overlays are never exported as printable geometry."]),
      ("C-w1", "C | W1: six series-aiding CORES within the same cable", "0,0,10,40,0,20,800",base|{"show_wrx":False,"show_wvr":False,"show_build_shield_lead":False},
       ["A1 dot -> J4.1; B6 -> J4.2. Links B1-A2, B2-A3, B3-A4, B4-A5, B5-A6.","One jacketed physical pass; six electrical turns. This view does not assert internal core positions or colours.","W1 and W_VR copy A-to-B circulation; CW viewed from +Z is the drawing convention."]),
      ("D-wrx", "D | W_RX: one isolated CORE, same physical cable loop", "0,0,10,40,0,20,800",base|{"show_w1":False,"show_wvr":False,"show_build_shield_lead":False},
       ["A7 -> J4.3; B7 -> J4.4. No series links; no required polarity.","Floating / DC-biased receiver coupling winding; do not ground either end.","No G7 groove: the former separate CuL groove geometry is historical fallback only."]),
      ("E-wvr", "E | W_VR: three series-aiding CORES, same cable loop", "0,0,10,40,0,20,800",base|{"show_w1":False,"show_wrx":False,"show_build_shield_lead":False},
       ["A8 dot -> J4.5; B10 -> J4.6. Links B8-A9 and B9-A10; same circulation as W1.","Auxiliary magnetic injection of the separate E-antenna signal; the E whip / active V/R stage remain required.","Swap completed J4.5/.6 endpoints if front/rear sense is reversed, then repeat RV4 alignment."]),
      ("F-cross-section", "F | True normal section: V cradle / structural lid / convex foil faces", "15,11,0,0,0,0,120",
       base | {"show_section_view":True,"show_build_cover":True,"show_shield":True},
       ["Normal section at15 degrees: 10 radial x17 high; 1.6 floor; 0.8 outer wall / 2.4 inner wall.","6.8-wide opening; 3.4-deep 45-degree V; nominal cable OD6.1 with centreline D219.6.","Lid 2.0; lips 1.2 x2.0; bond clearance0.2. Fit-envelope OD<=6.5 is an assumption, not supplier tolerance."]),
      ("G-lead-exit", "G | Direct upper-interface jacket entry; all seven links inside MAIN enclosure", "0,88,10,55,0,20,230",
       base | {"build_detail":"exit","show_build_cover":False,"show_build_body":True,"show_winding_labels":False},
       ["Both intact jackets follow R30 bends into the upper end; stripping stations A/B lie inside the main enclosure.","Internal 14 x11 PCB reserve, removable twin V saddle / strap and insulating partition below the E input.","Colours identify winding groups in this guide, not final cable colours. One shield return at J4.7; .8 NC."]),
      ("H-shield", "H | Faceted external electrostatic shield: DO NOT BRIDGE GAP", "0,0,10,55,0,0,760",
       base | {"show_build_frame":False,"show_build_cover":False,"show_windings":False,"show_shield":True,"show_build_leads":False},
       ["Accessible convex top / outside / underside foil path; shield remains separate from unshielded LiYY.","Single 6 mm gap through every foil face at90; sole insulated return follows the left upper-entry path -> J4.7 ONLY.","No connection through fasteners or TP4 enclosure foil. Actual foil thickness / adhesive remain TBD."]),
      ("I-carrier-print", "I | Carrier print: flat lower face DOWN, cradle OPEN UP", "0,0,8,45,0,20,760",{"view":"frame","build_view":False},
       ["Carrier true print bounds 228 x228 x15 mm, includes integrated mounting gussets and two OPEN upper cable mouths.","No winding roofs / enclosed cable tunnel. Functional cradle and shield surfaces require no support.","Standard A2 M3 DIN7991 heads flush before cable; mating axes / Z3 plane preserved."]),
      ("J-cover-print", "J | Lid print: foil face DOWN; locating lips and keepers UP", "0,0,4,45,0,20,760",{"view":"antenna_cover","build_view":False},
       ["Lid print bounds 228 x228 x7.35 mm. 0.8 corner facets expand upward at45 degrees from the bed.","2.0 plate; 1.2 x2.0 overlap lips; loose cable keepers; no fragile snaps or long bridges.","Bond after placement and electrical checks; measured cable / print fit and adhesive qualification pending."]),
      ("K-assembly", "K | Complete receiver assembly with selected slender LiYY antenna", "0,95,10,55,0,20,1150",
       {"view":"assembly","show_front_lid":True,"show_rear_hatch":True,"show_components":False},
       ["Body roll / controls / PCB / E-whip unchanged; new upper jacket entry; frame centreline D219.6, OD228.","17 mm assembled frame gives approximately0.70 nominal foil-to-whip clearance; physical fit required.","Both jackets / seven links in main enclosure. Separate E antenna remains required at J9; no external splice box."])
    ]
    views += [
      ("L-internal-splice", "L | MAIN enclosure cutaway: splice PCB / twin jacket restraint / E-input partition", "-2,72,10,65,0,90,150",
       base|{"build_detail":"internal","show_winding_labels":False},
       ["PCB reserve 14 x11 x1.6; projection <=1.2. Case wall/lower receiver board cut away to expose service space.","Both jackets end at Y70; strip and fan out inside. Common nonconductive strap must hold EACH jacket.","Partition top Z15.7; J9 courtyard starts Z16.7. Keep high-impedance E feed ABOVE partition."]),
      ("M-service-removal", "M | Service demonstration: cables / splice cartridge FIXED; body removed sideways", "0,90,10,55,0,-70,1000",
       base|{"build_detail":"service","show_front_lid":False,"show_components":False,"show_winding_labels":False},
       ["Release two front-accessible cartridge screws, remove service lid -X25; unplug J4 / J9 and harnesses.","Remove FOUR fork parts before moving main body +X30. Both cable bends and splice cartridge stay fixed.","Ordinary battery, CT1 and E-feed service remain accessible. Real connectors / fasteners require dry fit."]),
      ("N-splice-cassette-print", "N | Internal splice cartridge: flat backplate DOWN, partition grows UP", "-9,10,8,55,0,20,115", {"view":"splice_cassette","build_view":False},
       ["Separate print; 1.6 backplate / 1.2 partition, 1.0 locating rails. No snap hooks or unsupported roof.","Standard A2 M3 DIN7991 screws: cover x6 / saddle x8; DIN934 full nuts2.4; local nut seats.","Dedicated splice PCB is a reserved envelope, not a change to the receiver PCB."]),
      ("O-saddle-print", "O | Twin jacket saddle: flat base DOWN, curved V cradles OPEN UP", "13,4,5,55,0,20,110", {"view":"entry_saddle","build_view":False},
       ["True bend-normal V profiles and strap slots unchanged. Local 0.8 front-edge relief gives J4 service gap1.0.","Reversed M3 socket head /1.1 bearing web;45-degree tool channel. 2mm L-key clearance>=0.4; no new supports.","Strain test each jacket separately; do not crush PVC. Actual fastener / print fit to qualify on prototype."])
    ]

    def render(item):
        name, title, camera, flags, lines = item
        raw = work / (name + ".png")
        # All guides use OpenCSG with the audited physical frame mesh; only
        # the separate cover/foil and section projection need CSG evaluation.
        mode = "--preview"
        cmd = [args.openscad, mode, "--projection=o", "--colorscheme=Tomorrow", "--imgsize=1600,1200", "--camera="+camera]
        for key, val in flags.items():
            cmd += ["-D", key+"="+json.dumps(val)]
        cmd += ["-o", str(raw), str(SOURCE)]
        result = subprocess.run(cmd, env=environment(args.openscad,args.display), text=True, capture_output=True)
        log = result.stdout + result.stderr
        (work / (name+".log")).write_text(log)
        warnings = re.findall(r"^WARNING:.*$", log, re.M)
        expected = name in ("A-normal","K-assembly") and all("may not be a valid 2-manifold" in w for w in warnings)
        if result.returncode or "ERROR:" in log or (warnings and not expected):
            raise RuntimeError(name+"\n"+log)
        print("Rendered", name, flush=True)
        return item, raw, cmd

    # Dependency: the shield inset must exist before composing H's image.
    inset_flags = base | {"show_build_frame": False, "show_build_cover": False,
                          "show_windings": False, "show_shield": True,
                          "show_winding_labels": False, "show_build_leads": False}
    inset_item = ("shield-gap-inset", "", "0,110,11,55,0,0,74", inset_flags, [])
    inset_result = render(inset_item)
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(render, views))
    records = []
    for (name, title, camera, flags, lines), raw, cmd in results:
        target = OUT / (name+".png")
        annotate(raw, target, title, lines, inset_result[1] if name=="H-shield" else None)
        records.append({"file": str(target.relative_to(ROOT)), "camera": camera,
                        "flags": flags, "command": cmd,
                        "mode": "OpenCSG preview with audited physical frame STL",
                        "warnings": re.findall(r"^WARNING:.*$", (work/(name+".log")).read_text(), re.M),
                        "sha256": hashlib.sha256(target.read_bytes()).hexdigest()})
    inputs = [SOURCE, ROOT/"mechanical/antenna-build-view.scad", ROOT/"mechanical/antenna-entry.scad", ROOT/"mechanical/m6-parameters.scad", ROOT/"mechanical/winding-leads.scad", ROOT/"mechanical/antenna-fdm-parameters.scad", ROOT/"build/antenna-reva-print/frame.stl"]
    (OUT/"renders.json").write_text(json.dumps({"renderer": subprocess.check_output([args.openscad, "--version"], env=environment(args.openscad), stderr=subprocess.STDOUT, text=True).strip(),
        "mode": "OpenCSG previews; audited frame STL cache; build mode rejects ordinary STL export", "projection": "orthographic",
        "input_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
        "display": args.display or os.environ.get("DISPLAY"), "images": records}, indent=2)+"\n")
    print("Saved",len(records),"annotated build images to", OUT, flush=True)


if __name__ == "__main__":
    main()
