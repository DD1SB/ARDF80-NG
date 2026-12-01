#!/usr/bin/env python3
"""Export the corrected M6 JSON constraints and native courtyards to OpenSCAD.
Read-only KiCad access; coordinates are PCB top-left +X right/+Y down, CAD +Y up.
"""
import json
from pathlib import Path
import pcbnew as p
ROOT=Path(__file__).resolve().parents[1]
def main():
 c=json.loads((ROOT/'mechanical/m6-envelope.json').read_text());b=p.LoadBoard(str(ROOT/'hardware/kicad/ardf80-ng.kicad_pcb'))
 w,h=c['board']['width'],c['board']['height'];ox,oy=c['board']['origin']
 def xy(q):return [q[0]-w/2,h/2-q[1]]
 values={'board_w':w,'board_h':h,'pcb_t':c['board']['thickness'],
 'case_w':c['case']['width'],'case_h':c['case']['height'],'front_z':c['case']['front_z'],'rear_z':c['case']['rear_z'],'wall':c['case']['wall'],
 'battery_d':c['battery']['diameter'],'battery_l':c['battery']['length'],'battery_c':c['battery']['centre'],'battery_bay':c['battery']['bay'],
 'loop_r':c['loop']['groove_radius'],'loop_inner_r':c['loop']['clear_inner_diameter']/2,'loop_outer_r':c['loop']['frame_outer_diameter']/2,
 'loop_depth':c['loop']['frame_depth'],'groove_pitch':c['loop']['groove_pitch'],'foil_r':c['loop']['foil_radius'],
 'foil_w':c['loop']['foil_width'],'foil_gap':c['loop']['shield_gap_mm'],'gap_angle':c['loop']['shield_gap_angle_deg'],'exit_angle':c['loop']['lead_exit_angle_deg'],
 'pot_axes':[[c['controls'][r]['board_xy'][0]-w/2+c['controls'][r]['body_front_offset'],h/2-c['controls'][r]['board_xy'][1],c['controls'][r]['shaft_axis_z']] for r in ['RV1','RV3']],
 'pot_depths':[9.5,11.5],'pot_names':['FREQUENCY','ATTENUATION / LEVEL'],
 'vr_c':c['controls']['SW2']['panel_centre'], 'vr_body_z':c['controls']['SW2']['body_bottom_z'],
 'align_xy':[xy(v) for v in c['alignment'].values() if isinstance(v,list)],
 'mount_xy':[xy(v) for v in c['board']['holes']],
 'jack_xy':xy(c['connectors']['J7']),'usb_xy':xy(c['connectors']['J1']),'power_xy':xy(c['connectors']['SW1']),
 'ntc_xy':xy(c['ntc']['board_xy'])}
 heights={'C':1.8,'R':.9,'D':1.6,'Q':1.2,'U':1.8,'J':11,'TP':0,'RT':.9,'RV':11,'CT':11,'SW':3.5,'L':2.5}
 envelopes=[]
 for fp in b.GetFootprints():
  ref=fp.GetReference()
  if ref.startswith('H') or ref in ('RV1','RV3','J7','J1','RT1','SW1'):continue
  back=fp.GetLayer()==p.B_Cu;layer=p.B_CrtYd if back else p.F_CrtYd
  q=[g.GetBoundingBox() for g in fp.GraphicalItems() if g.GetLayer()==layer]
  if not q:raise RuntimeError('Missing courtyard: '+ref)
  x1=min(p.ToMM(v.GetX()) for v in q)-ox-w/2;x2=max(p.ToMM(v.GetRight()) for v in q)-ox-w/2
  y1=oy+h/2-max(p.ToMM(v.GetBottom()) for v in q);y2=oy+h/2-min(p.ToMM(v.GetY()) for v in q)
  prefix=''.join(x for x in ref if x.isalpha());height=heights[prefix]
  if ref=='C47':height=5.4
  if ref=='J2':height=10
  z=-c['board']['thickness']-height if back else 0
  envelopes.append([ref,[x1,y1,z],[x2-x1,y2-y1,height],bool(fp.GetAttributes()&p.FP_DNP)])
 values['component_envelopes']=envelopes
 (ROOT/'mechanical/m6-parameters.scad').write_text('// Generated from JSON + native placement by export-m6-parameters.py.\n'+'\n'.join(f'{k} = {json.dumps(v)};' for k,v in values.items())+'\n')
 print(f'{len(envelopes)} native envelopes exported')
if __name__=='__main__':main()
