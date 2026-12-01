#!/usr/bin/env python3
"""Generate the selected LiYY carrier profiles, cable path and native J4 leads.

All positions in mm; physical frame geometry is emitted from this one JSON.
Core colours/packing and supplier tolerance are deliberately not invented.
"""
import csv
import json
import math
import re
import subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def write_changed(path,text):
 if not path.exists() or path.read_text()!=text:path.write_text(text)
def published_revision(engineering_id):
    """Resolve a development baseline in the sanitized public history."""
    revisions = json.loads((ROOT / "docs/engineering-revisions.json").read_text())
    return revisions[engineering_id]

def load():return json.loads((ROOT/'mechanical/antenna-fdm.json').read_text())
def polar(r,a):return (r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
def world(r,t,a,z):
 x,y=polar(r,a);dx,dy=polar(t,a+90);return [x+dx,y+dy,z]
def length(points,closed=False):return sum(math.dist(p,q) for p,q in zip(points,points[1:]+points[:1] if closed else points[1:]))
def bezier(p,count=30):return [[sum(math.comb(3,i)*(1-t)**(3-i)*t**i*p[i][k] for i in range(4)) for k in range(3)] for j in range(count+1) for t in [j/count]]
def profiles(c):
 ri,ro,z=c['frame_inner_radius_mm'],c['frame_outer_radius_mm'],c['frame_bottom_z_mm'];h=c['carrier_height_mm'];e=c['edge_chamfer_mm'];r=c['cable_centre_radius_mm'];v=c['channel_width_mm']/2;floor=z+c['base_floor_mm'];top=z+h
 carrier=[[ri+e,z],[ro-e,z],[ro,z+e],[ro,top],[r+v,top],[r+v,floor+v],[r,floor],[r-v,floor+v],[r-v,top],[ri,top],[ri,z+e]]
 lid=[[ri,top],[ro,top],[ro,top+c['lid_thickness_mm']-e],[ro-e,top+c['lid_thickness_mm']],[ri+e,top+c['lid_thickness_mm']],[ri,top+c['lid_thickness_mm']-e]]
 gap,lt,ld=c['lid_bond_gap_mm'],c['lid_lip_thickness_mm'],c['lid_lip_depth_mm']
 lips=[[[r-v+gap,top-ld],[r-v+gap+lt,top-ld],[r-v+gap+lt,top],[r-v+gap,top]],[[r+v-gap-lt,top-ld],[r+v-gap,top-ld],[r+v-gap,top],[r+v-gap-lt,top]]]
 foil=[[ri+e,top+c['lid_thickness_mm']],[ro-e,top+c['lid_thickness_mm']],[ro,top+c['lid_thickness_mm']-e],[ro,z+e],[ro-e,z],[ri+e,z]]
 return carrier,lid,lips,foil
def foil_polygon(p,t):
 normals=[]
 for a,b in zip(p,p[1:]):
  dx,dz=b[0]-a[0],b[1]-a[1];n=math.hypot(dx,dz);normals.append((-dz/n,dx/n))
 out=[]
 for i,a in enumerate(p):
  n=normals[0] if i==0 else normals[-1] if i==len(p)-1 else ((normals[i-1][0]+normals[i][0])/(1+sum(x*y for x,y in zip(normals[i-1],normals[i]))),(normals[i-1][1]+normals[i][1])/(1+sum(x*y for x,y in zip(normals[i-1],normals[i]))))
  out.append([a[0]+t*n[0],a[1]+t*n[1]])
 return p+out[::-1]

def data(c):
 from antenna_entry import routing
 cable,branches,_=routing(c)
 original=subprocess.check_output(['git','show',published_revision(c['original_frame_baseline'])+':mechanical/winding-leads.scad'],cwd=ROOT,text=True)
 old=json.loads(re.search(r'winding_lead_paths = (.*);',original)[1]);leads=[]
 # Preserve native J4 pin anchors, route all seven outputs inside the case.
 for i,p in enumerate(old):
  end=[-10.4,72.0-2.6*(i//2),1.0 if i%2==0 else 5.0]
  leads.append([p[0]]+bezier([p[0],[-4.0,p[0][1],p[0][2]],[-7.5,end[1],end[2]],end])[1:])
 return cable,leads

def entry_data(c):
 from antenna_entry import routing,at_y
 cable,branches,review=routing(c)
 # Narrow insulated shield tab at the LEFT inner-wall cable opening.
 b=branches[1];tab_i=min(range(len(b)),key=lambda i:abs(math.hypot(*b[i][:2])-104.8))
 tab=[*b[tab_i][:2],c['frame_bottom_z_mm']+c['assembled_height_mm']+.05]
 tail=[ [x,y,z+4.0] for x,y,z in b[tab_i:] if y>=81.4 ]
 target=tail[-1]
 _,leads=data(c)
 shield=bezier([leads[6][-1],[-10.2,71,9.8],[-10.0,77.5,15.0],target])
 shield+=tail[-2::-1]
 shield+=[[tab[0],tab[1],tab[2]-1],tab]
 # Cable-entry cutters and curved saddle centrelines; exact same fillet XY.
 ports=[p[:-1] for p in branches]
 saddles=[[[at_y(c,75+j*9/80,side),75+j*9/80] for j in range(81)] for side in [1,-1]]
 return branches,review,tab,shield,saddles

def export():
 c=load();carrier,lid,lips,foil=profiles(c);cable,leads=data(c);branches,entry_review,tab,shield,saddles=entry_data(c);z=c['frame_bottom_z_mm'];top=z+c['carrier_height_mm']
 values={'fdm_od_r':114,'fdm_id_r':104,'fdm_bottom':z,'fdm_carrier_top':top,'fdm_cover_top':z+c['assembled_height_mm'],
 'fdm_carrier_profile':carrier,'fdm_lid_profile':lid,'fdm_lip_profiles':lips,'fdm_foil_profile':foil,
 'fdm_foil_polygon':foil_polygon(foil,c['foil_preview_thickness_mm']),'fdm_cable_path':cable,'fdm_cable_d':c['cable_nominal_od_mm'],'fdm_cable_max_d':c['cable_fit_envelope_max_od_mm'],'fdm_cable_r':c['cable_centre_radius_mm'],
 'fdm_cable_z':z+c['base_floor_mm']+c['cable_nominal_od_mm']/math.sqrt(2),'fdm_channel_w':c['channel_width_mm'],'fdm_base_t':c['base_floor_mm'],
 'fdm_cover_t':c['lid_thickness_mm'],'fdm_lip_d':c['lid_lip_depth_mm'],'fdm_lip_t':c['lid_lip_thickness_mm'],'fdm_bond_gap':c['lid_bond_gap_mm'],
 'fdm_foil_t':c['foil_preview_thickness_mm'],'fdm_keeper_w':c['lid_keeper_tangent_width_mm'],'fdm_keeper_z':c['lid_keeper_bottom_z_mm'],'fdm_keeper_angles':c['lid_keeper_angles_deg'],
 'fdm_entry_paths':branches,'fdm_entry_width':c['entry_port_width_mm'],'fdm_entry_floor':c['entry_port_floor_z_mm'],
 'fdm_shield_tab':tab,'fdm_shield_tab_angle':math.degrees(math.atan2(tab[1],tab[0])),'fdm_shield_return_path':shield,
 'fdm_saddle_paths':saddles,'fdm_saddle_apex_z':c['entry_nominal_centre_z_mm']-c['cable_nominal_od_mm']/math.sqrt(2),
 'fdm_splice_PCB_origin':c['splice_PCB_reserve_mm']['origin'],'fdm_splice_PCB_size':c['splice_PCB_reserve_mm']['size'],
 'fdm_cassette_origin':c['splice_cassette_base_mm']['origin'],'fdm_cassette_size':c['splice_cassette_base_mm']['size'],
 'fdm_partition_origin':c['splice_partition_mm']['origin'],'fdm_partition_size':c['splice_partition_mm']['size'],
 'fdm_cassette_fastener_y':c['cassette_cover_fastener_y_mm'],'fdm_cover_fasteners':c['cassette_cover_fasteners_mm'],'fdm_saddle_fastener_z':c['cassette_clamp_fastener_z_mm'],
 'fdm_mount_head_d':c['mount_head_access_d_mm'],'fdm_mount_top':c['mount_boss_top_z_mm'],'fdm_splice_t':c['splice_thickness_mm']}
 write_changed(ROOT/'mechanical/antenna-fdm-parameters.scad','// GENERATED by scripts/antenna_fdm.py; selected LiYY architecture.\n'+'\n'.join(k+' = '+json.dumps(v,separators=(',',':'))+';' for k,v in values.items())+'\n')
 colors=[[.84,.22,.06]]*2+[[.04,.30,.9]]*2+[[.56,.14,.73]]*2+[[.1,.55,.48]]
 write_changed(ROOT/'mechanical/winding-leads.scad','// GENERATED internal LiYY splice outputs; native J4 pin anchors unchanged.\n// Colours identify WINDINGS in the guide, not purchased cable core colours.\nwinding_lead_colors = '+json.dumps(colors)+';\nwinding_lead_paths = '+json.dumps(leads,separators=(',',':'))+';\n')
 report={'architecture':c['winding_material'],'cable_centreline_diameter_mm':2*c['cable_centre_radius_mm'],'nominal_cable_od_mm':c['cable_nominal_od_mm'],'cable_fit_max_od_mm':c['cable_fit_envelope_max_od_mm'],'manufacturer_tolerance':'NOT SPECIFIED; supplier/article pending; 6.5 is design allowance','one_open_cable_path':True,'cable_end_A_mm':cable[0],'cable_end_B_mm':cable[-1],'cable_path_length_mm':length(cable),'circular_circumference_mm':2*math.pi*c['cable_centre_radius_mm'],'output_lead_lengths_mm':[length(p) for p in leads],'winding_counts':c['winding_counts'],'profiles_mm':{'carrier':carrier,'lid':lid,'lips':lips,'foil_outer_surface':foil},'upper_entry':entry_review,'shield_return_tab_mm':tab,'external_splice_box':False,'shield_gap_mm':6,'shield_gap_deg':90,'notes':'Cable path is CAD-derived centreline estimate, not a production cut length; RF and printed fit unmeasured.'}
 out=ROOT/'docs/validation/antenna-fdm';out.mkdir(parents=True,exist_ok=True);(out/'geometry.json').write_text(json.dumps(report,indent=2)+'\n')
 with (ROOT/'docs/ANTENNA_REVA_BUILD_DATA.csv').open('w',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['element','turns','logical_cores','polarity','connector_pins','position','CAD_path_length_mm','service_allowance_mm','final_cut_length_mm','status','notes'])
  w.writerow(['LiYY cable',1,'1..10','A -> B common circulation','Seven links INSIDE main enclosure','D219.6 major circle plus paired R30 inward entry bends',f'{length(cable):.2f}','TBD','TBD','SELECTED ARCHITECTURE; DESIGN ASSUMPTION OD6.1','10 x 0.14 mm2 unshielded; supplier/article and OD tolerance pending; one physical pass forms 6/1/3 electrical turns'])
  for name,cores,n,pins,pol in [('W1','1..6',6,'J4.1/J4.2','A1 dot/B6 finish'),('W_RX','7',1,'J4.3/J4.4','A7/B7; no required polarity'),('W_VR','8..10',3,'J4.5/J4.6','A8 dot/B10 finish')]:w.writerow([name,n,cores,pol,pins,'Within same LiYY cable','TBD','TBD','TBD','CONFIRMED BY FROZEN REV-A DESIGN','Physical core positions/colours not selected; no independent grooves'])
  w.writerow(['Shield',0,'', 'Single return','J4.7 only','External foil; 6 mm gap at90','TBD','TBD','TBD','TO BE FINALIZED BEFORE PRODUCTION BUILD','NEVER BRIDGE SHIELD GAP; foil material/thickness/adhesive TBD'])
  w.writerow(['E antenna',0,'','E field input','J9.1/J9.2','Unchanged 20-22 cm whip','TBD','TBD','TBD','DESIGN ASSUMPTION','Required for V/R; material/base/feed cut length not frozen'])
  for i,p in enumerate(leads):w.writerow(['Output lead '+str(i+1),0,'','W1 dot/W1 finish/RX1/RX2/VR dot/VR finish/shield'.split('/')[i],'J4.'+str(i+1),'Internal splice PCB reserve -> native J4',f'{length(p):.2f}',3,'TBD','CAD-DERIVED ESTIMATE; DESIGN ASSUMPTION ALLOWANCE','Not measured cut length; final conductor/insulation and dressed routing TBD'])
  w.writerow(['Spare',0,'','NC','J4.8','Unused','','','','CONFIRMED BY FROZEN REV-A DESIGN','Leave unwired'])
 print('Generated direct upper-enclosure LiYY route; D219.6 major circle; jacket path %.2f mm'%length(cable))
if __name__=='__main__':export()
