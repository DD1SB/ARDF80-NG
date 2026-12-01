#!/usr/bin/env python3
"""Export native copper reviews and close-ups; no manufacturing plots."""
import argparse
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--output',type=Path,default=ROOT/'build/m7b/review')
a=ap.parse_args();out=a.output.resolve()
assert not out.is_relative_to(ROOT/'reference')
out.mkdir(parents=True,exist_ok=True)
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
    ('audio-power-closeup','Phasing / reference / audio / LDO',(0,101,40,146)),
    ('charger-protection-closeup','USB / TP4056 / DW01A / FS8205A',(0,124,40,160)),
    ('control-feeds-closeup','New AF and reference feeds beside frozen clocks',(23,47,40,111))]:
    x1,y1,x2,y2=bounds
    crop=(int(x1/40*front.width),int(y1/160*front.height),int(x2/40*front.width),int(y2/160*front.height))
    f=front.crop(crop);b=back.crop(crop)
    canvas=Image.new('RGB',(f.width+b.width+48,f.height+76),'white');d=ImageDraw.Draw(canvas)
    heading=title+' / M7B complete routing review'
    heading_font=font
    while heading_font.getlength(heading)>canvas.width-24:
        heading_font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',heading_font.size-1)
    d.text((12,8),heading,font=heading_font,fill='black')
    d.text((12,38),'F.Cu + F.Fab',font=font,fill='black');d.text((f.width+36,38),'B.Cu protected return',font=font,fill='black')
    canvas.paste(f,(12,72));canvas.paste(b,(f.width+36,72));canvas.save(out/(name+'.png'))
print('Copper PDFs/SVGs/PNGs and three close-ups exported; no fabrication output.')

# Highlight actual native copper domains; this is an annotated review, not artwork.
import pcbnew as p
b=p.LoadBoard(board)
raw='/01 Power/BATT_RAW_N';protected='/BATT_PROT_N'
plus='/01 Power/BATT_PROT_P';switch='/01 Power/BATT_SW'
colors={raw:'#c62424',protected:'#1766b2',plus:'#bb7b00',switch:'#8934aa'}
scale=front.width/40
crop=(0,int(114/160*front.height),front.width,front.height)
canvas=Image.new('RGB',(2*front.width+48,int(46*scale)+110),'white')
d=ImageDraw.Draw(canvas)
d.text((12,8),'M7B ground-domain review / red = RAW negative; blue = protected',font=font,fill='black')
d.text((12,38),'Gold = cell positive; violet = switched positive. All pours blue-domain.',font=font,fill='black')
for layer,base,ox in [(p.F_Cu,front,12),(p.B_Cu,back,front.width+36)]:
    im=base.crop(crop).convert('RGB');draw=ImageDraw.Draw(im)
    def pixel(v):return ((p.ToMM(v.x)-100)*scale,(p.ToMM(v.y)-214)*scale)
    for t in b.GetTracks():
        if t.GetNetname() not in colors or not t.IsOnLayer(layer):continue
        color=colors[t.GetNetname()]
        if isinstance(t,p.PCB_VIA):
            x,y=pixel(t.GetPosition());r=p.ToMM(t.GetWidth(layer))*scale/2
            draw.ellipse((x-r,y-r,x+r,y+r),outline=color,width=3)
        else:draw.line([pixel(t.GetStart()),pixel(t.GetEnd())],fill=color,width=max(2,round(p.ToMM(t.GetWidth())*scale)))
    for fp in b.GetFootprints():
        for q in fp.Pads():
            if not q.IsOnLayer(layer) or q.GetNetname() not in colors:continue
            x,y=pixel(q.GetPosition());r=5
            draw.ellipse((x-r,y-r,x+r,y+r),outline=colors[q.GetNetname()],width=3)
    canvas.paste(im,(ox,100))
    d.text((ox,72),b.GetLayerName(layer),font=font,fill='black')
canvas.save(out/'ground-domain-review.png')
