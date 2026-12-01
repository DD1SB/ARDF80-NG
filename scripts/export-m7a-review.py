#!/usr/bin/env python3
"""Export native copper reviews and close-ups; no manufacturing plots."""
import argparse
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--output',type=Path,default=ROOT/'build/m7a/review')
a=ap.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
assert not out.is_relative_to(ROOT/'reference')
board=str(ROOT/'hardware/kicad/ardf80-ng.kicad_pcb')
for name,layers in [('front-copper','F.Cu,F.Fab,Edge.Cuts'),('back-ground','B.Cu,Edge.Cuts')]:
    subprocess.run(['kicad-cli','pcb','export','svg',board,'--layers',layers,'--mode-single',
        '--fit-page-to-board','--exclude-drawing-sheet','--black-and-white','--output',str(out/(name+'.svg'))],check=True,capture_output=True)
    svg=out/(name+'.svg');svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
    subprocess.run(['kicad-cli','pcb','export','pdf',board,'--layers',layers,'--mode-single',
        '--black-and-white','--output',str(out/(name+'.pdf'))],check=True,capture_output=True)
    subprocess.run(['convert','-background','white','-density','500',str(out/(name+'.svg')),str(out/(name+'.png'))],check=True,capture_output=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
front=Image.open(out/'front-copper.png').convert('RGB');back=Image.open(out/'back-ground.png').convert('RGB')
for name,title,bounds in [
    ('loop-input-closeup','W1 / CT1 / loop connector',(0,0,40,35)),
    ('rf-qsd-closeup','RF attenuation / QSD / sampling capacitors',(0,35,40,62)),
    ('vfo-clock-closeup','Colpitts VFO / buffer / Johnson divider',(0,59,40,104)),
    ('e-antenna-vr-closeup','E-input / V-R driver / injection and J10',(0,0,40,58))]:
    x1,y1,x2,y2=bounds
    crop=(int(x1/40*front.width),int(y1/160*front.height),int(x2/40*front.width),int(y2/160*front.height))
    f=front.crop(crop);b=back.crop(crop)
    canvas=Image.new('RGB',(f.width+b.width+48,f.height+76),'white');d=ImageDraw.Draw(canvas)
    d.text((12,8),title+' / M7A partial layout',font=font,fill='black')
    d.text((12,38),'F.Cu + F.Fab',font=font,fill='black');d.text((f.width+36,38),'B.Cu protected return',font=font,fill='black')
    canvas.paste(f,(12,72));canvas.paste(b,(f.width+36,72));canvas.save(out/(name+'.png'))
print('Copper PDFs/SVGs/PNGs and four close-ups exported; no fabrication output.')
