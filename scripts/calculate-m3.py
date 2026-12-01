#!/usr/bin/env python3
"""Conditional LC/tuning/tolerance and exhaustive Johnson-divider checks for M3.

MACOM V6 typical C/V table, per junction, interpolated at 1..3 V.
The +/-10% curve scaling and 12..20 pF effective parasitics are assumptions,
not manufacturer limits. This is not an oscillator/noise/stability simulation.
"""
import argparse
import itertools
import json
import math
from pathlib import Path

CV = [(0,69.45),(1,47.47),(2,36.55),(3,28.57),(4,21.73)]
L_UH = 1.8
UPPER_PF, LOWER_PF, BLOCK_PF = 27., 220., 100.
PARASITIC_PF = 18.  # buffer loading + transistor + PCB, effective fitted term
HIGH_MHZ, LOW_MHZ = 14.480, 14.000


def junction_pf(v):
    for (va, ca), (vb, cb) in zip(CV, CV[1:]):
        if va <= v <= vb:
            return ca + (cb-ca)*(v-va)/(vb-va)
    raise ValueError(f'Bias outside model: {v}')


def series(a,b):
    return a*b/(a+b)


def tuning_pf(v, scale=1., block=BLOCK_PF):
    return series(block, junction_pf(v)*scale/2)


def required_pf(f_mhz,l_uh=L_UH):
    return 1e6/((2*math.pi*f_mhz)**2*l_uh)


def frequency_mhz(c_pf,l_uh=L_UH):
    return 1000/(2*math.pi*math.sqrt(l_uh*c_pf))


def bisect(fn,target,lo,hi):
    assert fn(lo) >= target >= fn(hi), (target,fn(lo),fn(hi))
    for _ in range(60):
        mid=(lo+hi)/2
        if fn(mid)>target: lo=mid
        else: hi=mid
    return (lo+hi)/2


def align(rail=2.99,l=L_UH,upper=UPPER_PF,lower=LOWER_PF,block=BLOCK_PF,
          scale=1.,parasitic=PARASITIC_PF,track=10000.,floor=4700.,spanmax=20000.,
          residual=0.):
    # End resistance is allowed at both pot limits, conservatively 500 ohm.
    def voltages(span):
        total=track+floor+span
        return rail*(floor+span+residual)/total,rail*(total-residual)/total
    def cap(v): return tuning_pf(v,scale,block)
    delta=required_pf(LOW_MHZ,l)-required_pf(HIGH_MHZ,l)
    def span_delta(span):
        low,high=voltages(span)
        return cap(low)-cap(high)
    if not span_delta(0)>=delta>=span_delta(spanmax):
        raise AssertionError(('span not adjustable',delta,span_delta(0),span_delta(spanmax)))
    span=bisect(span_delta,delta,0.,spanmax)
    vlo,vhi=voltages(span)
    trim=required_pf(HIGH_MHZ,l)-series(upper,lower)-parasitic-cap(vhi)
    assert 5.5<=trim<=65, ('trim out of range',trim)
    return trim,span,vlo,vhi


def johnson():
    cycles=[]
    for initial in itertools.product((0,1),repeat=2):
        s1,s0=initial; states=[]
        for _ in range(4):
            states.append(f'{s1}{s0}')
            s1,s0=s0,1-s1
        assert (s1,s0)==initial and len(set(states))==4
        assert all(sum(a!=b for a,b in zip(states[n],states[(n+1)%4]))==1 for n in range(4))
        cycles.append({'initial':''.join(map(str,initial)), 'cycle':states})
    assert cycles[0]['cycle']==['00','01','11','10']
    return cycles


def calculate():
    trim,span,vlo,vhi=align()
    fixed=series(UPPER_PF,LOWER_PF)+PARASITIC_PF+trim
    law=[]
    for i in range(9):
        angle=i/8; v=vlo+angle*(vhi-vlo)
        f=frequency_mhz(fixed+tuning_pf(v))
        law.append({'rotation_fraction_cw':angle,'tuning_v':v,'master_mhz':f,'receive_mhz':f/4})
    assert abs(law[0]['master_mhz']-LOW_MHZ)<1e-9
    assert abs(law[-1]['master_mhz']-HIGH_MHZ)<1e-9
    assert all(a['master_mhz']<b['master_mhz'] for a,b in zip(law,law[1:]))
    corners=[]
    # 2048 conditional corners; unbounded C/V shape or transistor loading is NOT covered.
    for l,up,down,block,scale,par,rail,track,floor,spanmax,residual in itertools.product(
        [L_UH*.98,L_UH*1.02],[UPPER_PF*.98,UPPER_PF*1.02],
        [LOWER_PF*.98,LOWER_PF*1.02],[BLOCK_PF*.98,BLOCK_PF*1.02],
        [.9,1.1],[12.,20.],[2.94,3.04],[8000.,12000.],
        [4700*.99,4700*1.01],[18000.,22000.],[0.,500.]):
        corners.append(align(rail,l,up,down,block,scale,par,track,floor,spanmax,residual))
    def sensitivity(v):
        step=1e-4
        return (frequency_mhz(fixed+tuning_pf(v+step))-
                frequency_mhz(fixed+tuning_pf(v-step)))/(2*step)*1e6/4
    max_f=HIGH_MHZ*1e6
    # Feedback RC: minimum 1% R, 2% C; earliest departure from valid level.
    tau_min_ns=470*.99*10*.98e-3
    hold_delay_ns=min(tau_min_ns*(-math.log(1-.8/3.045)),tau_min_ns*math.log(2.65/2.0))
    assert hold_delay_ns>1.
    return {
        'classification':'CONFIRMED arithmetic; DESIGN ASSUMPTION: typical C/V shape, curve scaling, effective parasitics and current. No measured performance.',
        'l_uh':L_UH,'feedback_upper_pf':UPPER_PF,'feedback_lower_pf':LOWER_PF,
        'feedback_series_pf':series(UPPER_PF,LOWER_PF),'dc_block_pf':BLOCK_PF,
        'effective_parasitic_pf_assumed':PARASITIC_PF,
        'required_total_pf':{str(f):required_pf(f) for f in (14.,14.24,14.48)},
        'required_capacitance_swing_pf':required_pf(14.)-required_pf(14.48),
        'nominal_alignment':{'trim_pf':trim,'span_r_ohm':span,'bias_low_v':vlo,'bias_high_v':vhi,
                             'junction_low_pf':junction_pf(vlo),'junction_high_pf':junction_pf(vhi),
                             'effective_tuning_low_pf':tuning_pf(vlo),'effective_tuning_high_pf':tuning_pf(vhi)},
        'tuning_law':law,
        'conditional_corners':{'count':len(corners),'all_alignable':True,
            'trim_pf':[min(c[0] for c in corners),max(c[0] for c in corners)],
            'span_ohm':[min(c[1] for c in corners),max(c[1] for c in corners)],
            'low_bias_v':[min(c[2] for c in corners),max(c[2] for c in corners)],
            'warning':'Not a guaranteed production envelope: +/-10% below 3V C/V scaling and 12..20pF parasitic range need hardware qualification.'},
        'receive_hz_per_tuning_volt':[sensitivity(vlo),sensitivity(vhi)],
        'johnson_startup_cycles':johnson(),
        'select_mhz':[LOW_MHZ/4,HIGH_MHZ/4],
        'decoded_state_ns':[1e3/HIGH_MHZ,1e3/LOW_MHZ],
        'feedback_rc_earliest_threshold_delay_ns':hold_delay_ns,
        'feedback_setup_margin_ns_conservative':1e9/max_f-(8.5+2.5+2.2*470*1.01*20*1.02e-3),
        'dynamic_current_ma_typical_estimate':{
            'buffer_internal':15.4e-12*3*max_f*1000,
            'buffer_load_12pf':12e-12*3*max_f*1000,
            'divider_internal_two_clock_inputs':2*19.1e-12*3*max_f*1000,
            'divider_outputs_assumed_40pf_total':40e-12*3*(max_f/4)*1000},
        'm3_total_current_ma_design_allowance':[5,10],
        'tuning_filter_hz_unloaded':1/(2*math.pi*10000*1e-6),
        'sources':{'varactor':'https://cdn.macom.com/datasheets/MAVR-000400%20Series.pdf',
                   'divider':'https://assets.nexperia.com/documents/data-sheet/74LVC74A.pdf',
                   'buffer':'https://assets.nexperia.com/documents/data-sheet/74LVC1G14.pdf'}
    }


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    data=json.dumps(calculate(),indent=2)+'\n'
    if args.output:
        root=Path(__file__).resolve().parents[1]
        if args.output.resolve().is_relative_to(root/'reference'): raise ValueError('reference/ is immutable')
        args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(data)
    else: print(data,end='')


if __name__=='__main__': main()
