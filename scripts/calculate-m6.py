#!/usr/bin/env python3
"""Deterministic M6 envelope arithmetic; no claims about ergonomics or antenna RF."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def calculate():
    c = json.loads((ROOT / 'mechanical/m6-envelope.json').read_text())
    b, case, cell, loop = (c[k] for k in ('board', 'case', 'battery', 'loop'))
    inner_w, inner_h = case['width']-2*case['wall'], case['height']-2*case['wall']
    corner = math.hypot(case['width']/2, case['height']/2)
    coil_clearance = loop['clear_inner_diameter']/2-corner
    cell_top = cell['centre'][2]+cell['diameter']/2
    cell_rear = cell['centre'][2]-cell['diameter']/2
    ntc_bottom = -b['thickness']-c['ntc']['component_height_allowance']
    compressed_pad = ntc_bottom-cell_top
    pad_compression = 1-compressed_pad/c['ntc']['insulating_pad_uncompressed']
    solder_bottom = -b['thickness']-c['ntc']['solder_tail_max_below_board']
    roof = case['front_z']-case['wall']
    pot_top = c['controls']['RV3']['shaft_axis_z']+17/2
    # PDF body front, bushing length and exterior nut seat (all nominal mm).
    rv3_body_front_y = b['height']/2-c['controls']['RV3']['board_xy'][1]+3.8
    thread_available = rv3_body_front_y+6.5-(case['height']/2-1)
    knobs = [[-23,68,12.5],[23,69.5,12.5]]
    knob_clearance = min(loop['clear_inner_diameter']/2-math.hypot(x,y+6)-9
                         for x,y,z in knobs)
    # A straight two-leg cable path from J4 via left strut to the exit comb.
    exit_xy = [loop['groove_radius']*math.cos(math.radians(loop['lead_exit_angle_deg'])),
               loop['groove_radius']*math.sin(math.radians(loop['lead_exit_angle_deg']))]
    cable_path = math.hypot(-40+49,34-35)+math.hypot(exit_xy[0]+49,exit_xy[1]-35)
    values = {
        'classification': 'CONFIRMED conditional geometry arithmetic; dimensions are DESIGN ASSUMPTIONS until physical fit',
        'board_mm': [b['width'],b['height'],b['thickness']],
        'case_mm': [case['width'],case['height'],case['front_z']-case['rear_z']],
        'board_to_case_internal_side_clearance_mm': [(inner_w-b['width'])/2,(inner_h-b['height'])/2],
        'case_corner_to_loop_inner_clearance_mm': coil_clearance,
        'knob_to_loop_radial_clearance_lower_bound_mm': knob_clearance,
        'knob_edge_to_edge_clearance_mm': 46-18,
        'cell_envelope_mm': [cell['diameter'],cell['length']],
        'cell_to_rear_wall_clearance_mm': cell_rear-(case['rear_z']+case['wall']),
        'cell_to_trimmed_tail_min_clearance_mm': solder_bottom-cell_top,
        'ntc_thermal_pad_compressed_mm': compressed_pad,
        'ntc_pad_nominal_compression_percent': 100*pad_compression,
        'attenuation_pot_to_internal_roof_mm': roof-pot_top,
        'attenuation_pot_exposed_thread_mm': thread_available,
        'loop_lead_geometric_path_mm': cable_path,
        'loop_lead_with_bend_slack_design_limit_mm': 80,
        'shield_gap_degrees': loop['shield_gap_mm']/loop['foil_radius']*180/math.pi,
        'groove_stack_width_mm': 9*loop['groove_pitch']+loop['groove_width'],
        'groove_wire_clearance_mm': loop['groove_width']-loop['wire_finished_diameter_max'],
        'mean_w1_diameter_mm': loop['mean_diameter'],
        'mass_model_assumptions_g': {'cell':47,'pcb':27,'components_controls':35,'frame_case_foil_wires':170},
        'rough_mass_g':279,
        'rough_centre_of_mass_z_mm': (47*(-13)+27*(-.8)+35*5+170*(-1))/279,
        'battery_comparison': {
            '18650': {'envelope_mm':[18.8,65.5],'cell_mass_g':47,'selected':True},
            '21700': {'envelope_mm':[21.7,70.5],'cell_mass_g_assumption':[70,75],
                      'selected':False,'extra_depth_mm':2.9,'extra_length_mm':5,
                      'note':'planning envelope only; not an alternative pack validated in this enclosure'},
        },
        'unchanged_m5_current_ma_estimates': {'normal':17.225,'sense_pressed':18.964,'upper':36.405},
        'runtime_18650_hours_75_percent_capacity': {'normal':2250/17.225,'sense_pressed':2250/18.964,'upper':2250/36.405},
        'layer_decision':'two layers, substantially continuous B.Cu protected-ground plane planned; no copper implemented',
    }
    assert inner_w>b['width'] and inner_h>b['height']
    assert coil_clearance>25 and knob_clearance>15
    assert values['cell_to_rear_wall_clearance_mm']>3
    assert values['cell_to_trimmed_tail_min_clearance_mm']>1
    assert .8<compressed_pad<1.3 and 10<100*pad_compression<40
    assert values['attenuation_pot_to_internal_roof_mm']>=3
    assert thread_available>=3
    assert cable_path+12<80
    assert values['groove_stack_width_mm']<14 and values['groove_wire_clearance_mm']>=.19
    return values


if __name__ == '__main__':
    print(json.dumps(calculate(),indent=2))
