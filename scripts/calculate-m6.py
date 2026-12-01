#!/usr/bin/env python3
"""Deterministic corrected M6 fit, interference and mass arithmetic.
No antenna RF or ergonomic performance claims. Reads native-derived CAD boxes.
"""
import json,math,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def overlap(a,b):return all(a[i]<b[i+3] and a[i+3]>b[i] for i in range(3))
def calculate():
 c=json.loads((ROOT/'mechanical/m6-envelope.json').read_text());b,case,cell,loop=(c[k] for k in ['board','case','battery','loop'])
 w,h=b['width'],b['height'];r=loop['clear_inner_diameter']/2
 env=re.search(r'component_envelopes = (.*);',(ROOT/'mechanical/m6-parameters.scad').read_text()).group(1);env=json.loads(env)
 cellbox=[-cell['diameter']/2,cell['centre'][1]-cell['length']/2,cell['centre'][2]-cell['diameter']/2,cell['diameter']/2,cell['centre'][1]+cell['length']/2,cell['centre'][2]+cell['diameter']/2]
 cradle=[-12,cell['centre'][1]-34.75,2.6,12,cell['centre'][1]+34.75,14]
 blocked=[];cradleblocked=[];roof=case['front_z']-case['wall'];backfloor=case['rear_z']+case['wall']
 for ref,a,size,dnp in env:
  if dnp:continue
  q=a+[a[i]+size[i] for i in range(3)]
  if overlap(q,cellbox):blocked.append(ref)
  if overlap(q,cradle):cradleblocked.append(ref)
  assert q[2]>=backfloor and q[5]<=roof,(ref,'case height')
 assert not blocked,('Cell/component collision',blocked)
 assert not cradleblocked,('Cradle/component collision',cradleblocked)
 axes=[]
 for ref in ['RV1','RV3']:
  pot=c['controls'][ref];x,y=pot['board_xy'];axes.append([x-w/2+pot['body_front_offset'],h/2-y,pot['shaft_axis_z']])
 assert abs(axes[0][0]-axes[1][0])<1e-9 and abs(axes[0][2]-axes[1][2])<1e-9
 spacing=abs(axes[0][1]-axes[1][1]);assert spacing>=26
 top=cell['centre'][2]+cell['diameter']/2;bottom=cell['centre'][2]-cell['diameter']/2
 compressed=bottom-c['ntc']['component_height_allowance'];assert 2.5<compressed<2.7
 alternatives=[]
 for W,H in [(35,170),(38,164),(40,160)]:
  CW,CH=W+7,H+8
  alternatives.append({'pcb_mm':[W,H],'area_mm2':W*H,'case_xy_mm':[CW,CH],
   'loop_corner_clearance_mm':r-math.hypot(CW/2,CH/2),'assessment':'Envelope comparison only;40x160 is the populated/DRC-verified selection.'})
 knob_rad=max(math.hypot(44,q[1]+9) for q in axes)
 jack_y=h/2-c['connectors']['J7'][1];usb_y=h/2-c['connectors']['J1'][1]
 headphone_clear=r-math.hypot(49,abs(jack_y)+5)
 usb_clear=r-math.hypot(case['width']/2+28,abs(usb_y)+6)
 assert headphone_clear>8 and usb_clear>10
 corner_clear=r-math.hypot(case['width']/2,case['height']/2);assert corner_clear>15
 masses=[('cell',47,[0,-35.5,12.9]),('pcb',22,[0,0,-.8]),('controls_knobs',28,[25,39,12.5]),('other_components',17,[0,-8,1]),('case_foil_wires',70,[0,0,6]),('frame_windings',90,[0,0,0])]
 total=sum(v for _,v,_ in masses);com=[sum(m*q[i] for _,m,q in masses)/total for i in range(3)]
 result={'classification':'CONFIRMED BY CAD: nominal geometry arithmetic; DESIGN ASSUMPTION: bodies/materials/mass; TO BE VERIFIED ON PHYSICAL PROTOTYPE: grip/thermal/RF',
 'rejected_board_mm':[90,100],'board_mm':[w,h,b['thickness']],'case_mm':[case['width'],case['height'],case['front_z']-case['rear_z']],
 'alternative_envelope_comparison':alternatives,'case_corner_to_loop_inner_clearance_mm':corner_clear,
 'board_to_case_internal_side_clearance_mm':[(case['width']-2*case['wall']-w)/2,(case['height']-2*case['wall']-h)/2],
 'rotary_body_front_axes_cad_xyz_mm':axes,'shaft_direction':'+X, ONE narrow primary control face; +Z adjacent thumb face',
 'pot_body_diameter_mm':17,'pot_body_depths_mm':[9.5,11.5],'body_to_body_vertical_clearance_mm':spacing-17,
 'knob_diameter_mm':18,'knob_edge_to_edge_clearance_mm':spacing-18,'shaft_tip_x_mm':40,'knob_envelope_x_mm':[32,44],
 'pot_body_to_inner_roof_mm':roof-(12.5+8.5),'pot_body_front_to_inner_control_wall_mm':case['width']/2-case['wall']-20,
 'pot_panel_hole_mm':8.5,'pot_exposed_thread_mm':20+6.5-(case['width']/2-1),
 'knob_to_loop_radial_clearance_mm':r-knob_rad,'headphone_plug_to_loop_clearance_mm':headphone_clear,'usb_plug_to_loop_clearance_mm':usb_clear,
 'fork_to_pcb_edge_clearance_mm':case['width']/2-w/2,
 'usb_shroud_to_lower_fork_z_clearance_mm':9-5.7,
 'headphone_shroud_to_lower_fork_y_clearance_mm':abs(jack_y)-5-70,
 'bottom_facing_usb_rejected':'28mm plug would cross the frame: bottom84+28=112mm >104mm clear radius; lower-right exit selected',
 'battery_centre_cad_xyz_mm':cell['centre'],'cell_envelope_mm':[cell['diameter'],cell['length']],
 'cell_bottom_above_FCu_mm':bottom,'cell_top_to_inner_front_wall_mm':roof-top,
 'smd_to_cradle_floor_min_mm':2.6-1.8,'back_smd_to_inner_rear_wall_min_mm':-b['thickness']-1.8-backfloor,
 'ntc_thermal_pad_compressed_mm':compressed,'ntc_pad_nominal_compression_percent':100*(1-compressed/c['ntc']['insulating_pad_uncompressed']),
 'cell_component_collisions':blocked,'cradle_component_collisions':cradleblocked,
 'rough_mass_g':total,'mass_assumptions_g':{k:m for k,m,_ in masses},'rough_centre_of_mass_cad_xyz_mm':com,
 'natural_grip_region_cad_y_mm':[-55,20],'ergonomics':'Dimensional sanity only. Same-hand tuning/level and offset momentarybutton need a printed mockup, including youth/small hands.',
 'loop_lead_design_limit_mm':55,'e_input_lead_design_limit_mm':20,'vr_harness_design_limit_mm':25,
 'mean_w1_diameter_mm':loop['mean_diameter'],'shield_gap_degrees':loop['shield_gap_mm']/loop['foil_radius']*180/math.pi,
 'groove_stack_width_mm':9*loop['groove_pitch']+loop['groove_width'],'groove_wire_clearance_mm':loop['groove_width']-loop['wire_finished_diameter_max'],
 'unchanged_m5_current_ma_estimates':{'normal':17.225,'sense_pressed':18.964,'upper':36.405},
 'runtime_18650_hours_75_percent_capacity':{'normal':2250/17.225,'sense_pressed':2250/18.964,'upper':2250/36.405},
 'layer_decision':'Two layers; five local backsideLDO/bypass parts, otherwise substantially continuous future protected B.Cu ground. NO copper implemented.'}
 assert result['pot_exposed_thread_mm']>=4 and result['pot_body_to_inner_roof_mm']>=2
 return result
if __name__=='__main__':print(json.dumps(calculate(),indent=2))
