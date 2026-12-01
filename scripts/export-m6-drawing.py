#!/usr/bin/env python3
"""Dimensioned views of the corrected M6 central hand grip and single control face."""
import html,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];c=json.loads((ROOT/'mechanical/m6-envelope.json').read_text());parts=[]
s=1.7;cx,cy=235,465
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="760" viewBox="0 0 1000 760">','<rect width="1000" height="760" fill="white"/>','<style>text{font-family:sans-serif;fill:#263238;font-size:13px}.title{font-size:19px}</style>']
def text(x,y,t,cls=''):parts.append(f'<text x="{x}" y="{y}" class="{cls}">{html.escape(t)}</text>')
def rect(x,y,w,h,fill,stroke='#263238',dash=''):parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="1.3" stroke-dasharray="{dash}"/>')
def circle(x,y,r,fill,stroke='#263238'):parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}"/>')
def line(x,y,X,Y,col='#263238',wide=1.3):parts.append(f'<path d="M{x},{y} L{X},{Y}" stroke="{col}" stroke-width="{wide}" fill="none"/>')
text(30,30,'ARDF80-NG / corrected M6: the central body is the hand grip','title')
text(30,54,'Rejected:90x100 PCB /98x108x56 case. Selected:40x160 PCB /47x168x33 case. No routing.')
loop,case,b,cell=[c[k] for k in ['loop','case','board','battery']]
circle(cx,cy,114*s,'#e2e8f0');circle(cx,cy,104*s,'white');circle(cx,cy,109.8*s,'none','#266745');circle(cx,cy,111.2*s,'none','#a56b37')
line(cx-5,cy-111.2*s,cx+5,cy-111.2*s,'white',9)
rect(cx-23.5*s,cy-84*s,47*s,168*s,'#eef2f6')
rect(cx-20*s,cy-80*s,40*s,160*s,'#d5e9df','#266745')
rect(cx-12*s,cy-(cell['centre'][1]+34.75)*s,24*s,69.5*s,'none','#326d39','5 3')
rect(cx-23*s,cy-20*s,46*s,75*s,'none','#907544','4 4')
for x,y in b['holes']:circle(cx+(x-20)*s,cy-(80-y)*s,1.6*s,'white')
for i,ref in enumerate(['RV1','RV3']):
 y=80-c['controls'][ref]['board_xy'][1]
 rect(cx+10.5*s,cy-(y+8.5)*s,9.5*s,17*s,'#9aa5af')
 rect(cx+32*s,cy-(y+9)*s,12*s,18*s,'#53606e')
 text(cx+46*s,cy-y*s+4,'frequency' if i==0 else 'attenuation / level')
x,y,z=c['controls']['SW2']['panel_centre'];circle(cx+x*s,cy-y*s,5*s,'#eed499');text(cx-84,cy-y*s-12,'V/R thumb face')
for t in [-1,1]:
 for q in [-1,1]:line(cx+q*20*s,cy-t*66*s,cx+q*44.16*s,cy-t*94.7*s,'#48596e',7)
line(cx+12*s,cy-84*s,cx+12*s,cy-294*s,'#bf8000',3);text(cx+29,95,'210mm flexible E-whip assumption')
jy=80-c['connectors']['J7'][1];uy=80-c['connectors']['J1'][1]
rect(cx-49*s,cy-(jy+5)*s,25.5*s,10*s,'#86b594');text(cx-122,cy-jy*s+26,'headphones left/lower')
rect(cx+23*s,cy-(uy+6)*s,28*s,12*s,'#86b594');text(cx+52*s,cy-uy*s+4,'USB right/lower')
for name,xy in c['alignment'].items():
 if not isinstance(xy,list):continue
 px=cx+(xy[0]-20)*s;py=cy-(80-xy[1])*s;circle(px,py,2.5*s,'none','#bb3847');text(px-28,py-6,name)
text(35,692,'Loop-plane viewXY: frameOD228 / winding mean219.6 / case-to-loop corner gap16.9mm.')
text(35,715,'Dashed green:longitudinal cell above low-profile parts. Brown dashed:provisional grip region.')
# Normal view of the PRIMARY control face, looking along-X: Z across, Y up.
fx,fy=640,425;fs=2
text(525,90,'ONE primary control face (+X)','title')
text(525,114,'Both axes parallel +X; sameZ12.5 line;26mm vertical pitch.')
rect(fx-16.5*fs,fy-84*fs,33*fs,168*fs,'#eef2f6')
axisx=fx+(12.5-9.5)*fs
line(axisx,fy-70*fs,axisx,fy-10*fs,'#aeb5be')
for y,label in [(52,'FREQUENCY'),(26,'ATTENUATION / LEVEL')]:circle(axisx,fy-y*fs,9*fs,'#53606e');text(fx+42,fy-y*fs+4,label)
text(735,238,'6mm18-tooth shafts /20mm projection')
text(735,263,'18mm knobs /8mm edge clearance')
text(735,288,'M7 nuts fix both pots to the panel')
text(525,624,'V/R is on the adjacent broad thumb face;25mm secured harness.')
text(525,648,'Grip cross-section47x33; cell service through removable cover/hatch.')
text(525,672,'Physical mockup must verify reach, comfort and cable behaviour.')
parts.append('</svg>');(ROOT/'mechanical/m6-overview.svg').write_text('\n'.join(parts)+'\n')
