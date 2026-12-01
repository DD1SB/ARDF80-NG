#!/usr/bin/env python3
"""Same-scale OLD/NEW sections and real STL sections, never slicer toolpaths."""
import importlib.util,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from antenna_fdm import load,profiles
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/validation/antenna-fdm'
def font(n,bold=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',n)
def comparison(c):
 report=json.loads((ROOT/'docs/validation/antenna-structural/section-properties.json').read_text())
 im=Image.new('RGB',(1700,1050),'white');d=ImageDraw.Draw(im)
 d.text((30,15),'OLD / NEW — narrow, deep normal radial section',font=font(30,True),fill='#17212b')
 d.text((30,60),'Same scale, flat print datum. Separate lid shown in assembly orientation; no cable cores invented.',font=font(19),fill='#46525c')
 scale=20;bed=610
 def pt(panel,r,z):return panel+200+(r-100)*scale,bed-z*scale
 def poly(panel,p,col):d.polygon([pt(panel,*v) for v in p],fill=col)
 for panel,title in [(0,'OLD: 10 x 18 side-groove C section'),(850,'NEW: 10 x 17 LiYY carrier + bonded lid')]:
  d.text((panel+30,115),title,font=font(23,True),fill='#17212b')
  d.line([(panel+80,bed),(panel+720,bed)],fill='#17212b',width=2)
  d.text((panel+80,bed+8),'BED / carrier datum',font=font(17),fill='#17212b')
 old=report['original_signed_polygons_mm']
 for p,sign in old:poly(0,[(r,z+9) for r,z in p],'#7d8fa0' if sign==1 else 'white')
 carrier,lid,lips,foil=profiles(c)
 for p in [carrier]:poly(850,[(r,z-3) for r,z in p],'#7d8fa0')
 for p in [lid,*lips]:poly(850,[(r,z-3) for r,z in p],'#29a491')
 r,z=109.8,1.6+6.1/math.sqrt(2);x,y=pt(850,r,z);rr=3.05*scale
 d.ellipse((x-rr,y-rr,x+rr,y+rr),fill='#d7a64c',outline='#80570f',width=2)
 d.text((x-38,y-22),'LiYY',font=font(20,True),fill='#17212b');d.text((x-42,y+3),'6.1 OD',font=font(17),fill='#17212b')
 d.line([pt(850,r,z-3) for r,z in foil],fill='#b16e36',width=4)
 for x,y,txt,col in [(35,180,'Upper flange over empty air','#bd3225'),(35,217,'Side channels have roofs','#bd3225'),(885,180,'Lid printed foil-face DOWN','#148b7b'),(885,217,'Lips / keepers grow UP','#148b7b')]:d.text((x,y),txt,font=font(18,True),fill=col)
 # Dimension annotations, outside the section so the wall proportions stay visible.
 for panel,w,h in [(0,10,18),(850,10,17)]:
  x=panel+530;y0=bed-h*scale;d.line([(x,y0),(x,bed)],fill='#263746',width=2)
  for yy in [y0,bed]:d.line([(x-6,yy),(x+6,yy)],fill='#263746',width=2)
  d.text((x+10,(y0+bed)/2),f'{h} mm',font=font(19,True),fill='#17212b')
  d.text((panel+270,bed+40),'10 mm radial width',font=font(19,True),fill='#17212b')
 texts=[(30,690,'Old: continuous flange undersides and circular groove roofs need support.'),(30,726,'New: 1.6 floor, 45° V cradle, vertical walls; channel open throughout carrier height.'),(30,762,'Channel 6.8 wide; 3.4 V depth; outer wall 0.8 / inner wall 2.4. Lid 2.0, lips 1.2 x 2.0.'),(30,798,'Cable D219.6; frame OD228. Cable can be laid in and removed before the lid is bonded.'),(30,848,'Bonded section I_r = 3173.73 mm⁴; I_z = 1050.75 mm⁴; plastic area 93.96 mm².'),(30,884,'Versus 71517 fallback: out-of-plane 4.17x; in-plane 0.317x. Bond load transfer is required.'),(30,936,'ZERO SUPPORT BY GEOMETRY. Slicer toolpaths, printed fit, bond stiffness and RF remain unmeasured.')]
 for x,y,t in texts:d.text((x,y),t,font=font(20,y>=848),fill='#17212b' if y<936 else '#b02e21')
 im.save(OUT/'old-new-section.png');im.save(ROOT/'docs/validation/antenna-structural/section-comparison.png')
def slice_mesh(triangles,z):
    edges=set()
    for tri in triangles:
        pts=[]
        for a,b in zip(tri,(tri[1],tri[2],tri[0])):
            # Adjacent triangles visit shared edges in opposite directions.
            # Canonicalize before interpolation to prevent rounding ties from
            # creating artificial one-micrometre gaps in closed contours.
            a,b=sorted((a,b))
            if (a[2]<z<b[2]) or (b[2]<z<a[2]):
                f=(z-a[2])/(b[2]-a[2]);pts.append(tuple(round(a[k]+f*(b[k]-a[k]),6) for k in (0,1)))
        if len(pts)==2 and pts[0]!=pts[1]:edges.add(tuple(sorted(pts)))
    adjacent={}
    for a,b in edges:
        adjacent.setdefault(a,set()).add(b);adjacent.setdefault(b,set()).add(a)
    assert all(len(v)==2 for v in adjacent.values()),'Nonclosed layer contours'
    loops=[];unseen=set(adjacent)
    while unseen:
        start=unseen.pop();loop=[start];previous=None;p=start
        while True:
            q=next(v for v in adjacent[p] if v!=previous)
            if q==start:break
            unseen.remove(q);loop.append(q);previous,p=p,q
        loops.append(loop)
    return loops


def inside(p,loop):
    x,y=p;hit=False
    for a,b in zip(loop,loop[1:]+loop[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:hit=not hit
    return hit


def layers():
 spec=importlib.util.spec_from_file_location('audit',ROOT/'scripts/verify-antenna-build-view.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
 sections=[('frame.stl',[(.1,'first'),(.6,'lower'),(7.5,'half'),(2.1,'tray-floor'),(4.0,'grooves'),(14.95,'upper')]),('insulating-cover.stl',[(.1,'cover-first'),(2.1,'cover-lips'),(7.30,'cover-upper')])]
 records=[]
 for filename,levels in sections:
  stl=ROOT/'build/antenna-reva-print'/filename;tris=v.triangles(stl)
  for z,name in levels:
   loops=slice_mesh(tris,z);im=Image.new('RGB',(1200,1300),'white');d=ImageDraw.Draw(im)
   d.text((30,15),f'Actual STL section: {name}, Z={z:.2f} mm above bed',font=font(25,True),fill='#17212b')
   d.text((30,57),'CAD section — NOT slicer toolpaths / NOT G-code',font=font(20),fill='#b82d21')
   pt=lambda p:(600+4*p[0],650-4*p[1]);d.rectangle((40,90,1160,1210),outline='#aab9c8',width=2)
   ordered=sorted(loops,key=lambda p:abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))),reverse=True)
   for i,loop in enumerate(ordered):
    depth=sum(inside(loop[0],parent) for parent in ordered[:i]);d.polygon([pt(p) for p in loop],fill='white' if depth%2 else '#637a8b')
   d.text((30,1240),'280 x 280 bed; centred 228 x 228 ring leaves 26 mm per side. SLICING PENDING.',font=font(20),fill='#17212b')
   im.save(OUT/f'layer-{name}.png')
   path=' '.join('M '+' L '.join(f'{x:.5f},{-y:.5f}' for x,y in loop)+' Z' for loop in loops)
   (OUT/f'layer-{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-140 -140 280 280"><title>CAD STL section {name} z={z}; not slicer output</title><path d="{path}" fill="#637a8b" fill-rule="evenodd"/></svg>\n')
   records.append({'name':name,'source_stl':str(stl.relative_to(ROOT)),'height_above_bed_mm':z,'closed_contours':len(loops),'png':f'layer-{name}.png','svg':f'layer-{name}.svg'})
 (OUT/'layer-sections.json').write_text(json.dumps({'slicer_validation':'PENDING; geometric STL sections only','sections':records},indent=2)+'\n')
def main():
 OUT.mkdir(parents=True,exist_ok=True);comparison(load());layers();print('Generated OLD/NEW sections and nine actual STL sections; slicing pending.')
if __name__=='__main__':main()
