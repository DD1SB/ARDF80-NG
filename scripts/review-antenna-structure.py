#!/usr/bin/env python3
"""Exact normal-section polygon properties for selected LiYY hoop and references.

Local homogeneous-section comparisons, not FEA or measured PETG stiffness.
Bonded composite action is assumed; cable/foil stiffness is not credited.
"""
import argparse,json,math,importlib.util
from pathlib import Path
from antenna_fdm import load,profiles
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/validation/antenna-structural'
def rect(x0,z0,x1,z1):return [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
def terms(p,sign=1):
 a=mx=mz=ir=iz=0
 for u,v in zip(p,p[1:]+p[:1]):
  x,z=u;y,w=v;c=x*w-y*z
  a+=c/2;mx+=(x+y)*c/6;mz+=(z+w)*c/6;ir+=(z*z+z*w+w*w)*c/12;iz+=(x*x+x*y+y*y)*c/12
 if a<0:a,mx,mz,ir,iz=[-n for n in (a,mx,mz,ir,iz)]
 return [n*sign for n in (a,mx,mz,ir,iz)]
def properties(polys):
 a,mx,mz,ir,iz=[sum(t[k] for t in [terms(p,s) for p,s in polys]) for k in range(5)];x,z=mx/a,mz/a
 return {'area_mm2':a,'centroid_r_mm':x,'centroid_z_mm':z,'I_r_out_of_plane_mm4':ir-a*z*z,'I_z_in_plane_mm4':iz-a*x*x}
def clip_x(p,xmax):
 out=[]
 for a,b in zip(p,p[1:]+p[:1]):
  if a[0]<=xmax:out.append(a)
  if (a[0]<=xmax)!=(b[0]<=xmax):
   f=(xmax-a[0])/(b[0]-a[0]);out.append((xmax,a[1]+f*(b[1]-a[1])))
 return out

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--verify-exports',action='store_true');args=ap.parse_args()
 c=load();carrier,lid,lips,_=profiles(c);fallback=json.loads((OUT/'individual-CuL-section-properties.json').read_bytes())['concepts']
 # Exact 15deg original section: r104..110 core, open relief104..108, outer flanges110..114.
 old=[(rect(104,-9,110,9),1),(rect(104,-7,108,7),-1),(rect(110,-9,114,-7.5),1),(rect(110,7.5,114,9),1)]
 for i in range(10):old.append((clip_x([(109.8+.4*math.cos(j*math.pi/6),(i-4.5)*1.2+.4*math.sin(j*math.pi/6)) for j in range(12)],110),-1))
 new=properties([(p,1) for p in [carrier,lid,*lips]]);cp=properties([(carrier,1)]);lp=properties([(p,1) for p in [lid,*lips]])
 ref=properties([(rect(104,-9,114,9),1)]);original=properties(old)
 records=[{'name':'Original 10 x18 gross envelope (not actual material)',**ref},{'name':'Original native normal C-section; excludes local ribs/ears',**original},{'name':'Rejected 19.1 x3.2 plate',**fallback[0]},{'name':'71517 individual-CuL bonded carrier/lid fallback',**fallback[2]},{'name':'Selected 10 x17 bonded LiYY carrier/lid',**new}]
 for p in records:p['I_r_relative_to_71517']=p['I_r_out_of_plane_mm4']/fallback[2]['I_r_out_of_plane_mm4'];p['I_z_relative_to_71517']=p['I_z_in_plane_mm4']/fallback[2]['I_z_in_plane_mm4']
 result={'method':'Signed polygon area and second-moment integration; normal section15deg; full bonded load transfer; common longitudinal effective E; no measured stiffness','references':records,'carrier_alone':cp,'lid_alone':lp,'sliding_parts_I_r_mm4':cp['I_r_out_of_plane_mm4']+lp['I_r_out_of_plane_mm4'],'normal_profiles_mm':{'carrier':carrier,'lid':lid,'lips':lips},'original_signed_polygons_mm':old}
 OUT.mkdir(parents=True,exist_ok=True);(OUT/'section-properties.json').write_text(json.dumps(result,indent=2)+'\n')
 spec=importlib.util.spec_from_file_location('verify',ROOT/'scripts/verify-antenna-build-view.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
 volumes={};mesh_polys=[]
 if args.verify_exports:
  spec2=importlib.util.spec_from_file_location('draw',ROOT/'scripts/draw-antenna-fdm.py');d=importlib.util.module_from_spec(spec2);spec2.loader.exec_module(d)
 for name in ['frame','insulating-cover']:
  ts=v.triangles(ROOT/'build/antenna-reva-print'/(name+'.stl'))
  det=lambda a,b,c:a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
  volumes[name+'_cm3']=abs(sum(det(*t) for t in ts)/6)/1000
  if args.verify_exports:
   # Cut the actual faceted STL with a normal radial plane away from local
   # features and facet vertices. Restore each part's assembly Z coordinate.
   angle=math.radians(15.4);cs,sn=math.cos(angle),math.sin(angle)
   transformed=[[(x*cs+y*sn,z+c['frame_bottom_z_mm'] if name=='frame' else c['frame_bottom_z_mm']+c['assembled_height_mm']-z,-x*sn+y*cs) for x,y,z in t] for t in ts]
   loops=[p for p in d.slice_mesh(transformed,0) if min(x for x,z in p)>90]
   assert loops,'No positive-radius normal mesh section'
   mesh_polys.extend((p,-1 if sum(d.inside(p[0],q) for q in loops if q is not p)%2 else 1) for p in loops)
 volumes['assembled_plastic_cm3']=sum(volumes.values())
 audit={'actual_closed_mesh_volumes':volumes,'section_properties':new,'status':'Nominal geometry, not measured mass/stiffness; assembly requires effective bonded overlap joints.'}
 if args.verify_exports:
  actual=properties(mesh_polys)
  # A section through a 1-degree chord is slightly narrower than its ideal
  # radial profile; I_z scales with radial width cubed. Allow 0.02 percent.
  for k in ['area_mm2','I_r_out_of_plane_mm4','I_z_in_plane_mm4']:assert abs(actual[k]/new[k]-1)<.0002,(k,actual[k],new[k])
  audit.update(actual_STL_normal_section=actual,section_plane_deg=15.4,maximum_relative_error_allowed=.0002,mesh_section_matches_profile=True)
 (OUT/'mesh-section-audit.json').write_text(json.dumps(audit,indent=2)+'\n')
 print(json.dumps({'selected':new,'volume_cm3':volumes},indent=2))
if __name__=='__main__':main()
