#!/usr/bin/env python3
"""M5 conditional DC/RF/direction/current calculations; stdlib, no measured data.

JFET: square-law self bias over independent datasheet IDSS / |VGS(off)| bounds.
RF: linear hybrid-pi / JFET nodal model including finite output resistance,
input/Miller capacitance, source follower, emitter rheostat and injection winding.
Parasitics, antenna effective height/capacitance and transistor small-signal
parameters at 3.56 MHz are assumptions, not production guarantees. See M5 report.
"""
import argparse
import cmath
import itertools
import importlib.util
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def jfet(idss, vp, rail=3., rs=1000.):
    lo, hi = 0., min(vp,rail)/rs
    for _ in range(70):
        i=(lo+hi)/2; vs=i*rs; vds=rail-vs; ov=vp-vs
        predicted=idss/vp**2*(ov**2 if vds>=ov else 2*ov*vds-vds**2)
        if i>predicted:hi=i
        else:lo=i
    current=(lo+hi)/2; vs=current*rs; vds=rail-vs
    gm=2*idss/vp**2*min(vp-vs,vds)
    gds=2*idss/vp**2*max(0.,vp-rail)
    return current,vs,gm,gds


def bias(idss=.012, vp=1.5, beta=280., vbe=.65, rail=3., setting=.5):
    ij, vs, gj, gd = jfet(idss, vp, rail)
    vlocal = rail
    for _ in range(30):
        ij, vs, gj, gd = jfet(idss,vp,vlocal)
        vth = vlocal * 22000 / 69000
        rth = 47000 * 22000 / 69000
        ib = max(0., (vth - vbe) / (rth + (beta + 1) * (68+1000*setting)))
        ic = beta * ib
        vb = vbe + (beta + 1) * ib * (68+1000*setting)
        divider_feed = (vlocal - vb) / 47000
        vbc=vlocal*2/3-(ic/beta)*(10000*20000/30000)
        vec=vbc-vbe
        demand = ij + ic*(1+1/beta) + divider_feed + (vlocal-vbc)/10000
        vlocal = rail - 47 * demand
    vd = vlocal
    return {'idss':idss,'vp':vp,'vbe':vbe,'rail':rail,'jfet_id_a': ij, 'jfet_source_v': vs, 'jfet_drain_v': vd,
            'jfet_vds_v': vd-vs, 'jfet_gm_s': gj, 'jfet_gds_s':gd,
            'jfet_saturation_margin_v': vd-vp,
            'bjt_ic_a': ic, 'bjt_base_v': vb, 'bjt_emitter_v': vb-vbe,
            'bjt_vce_v': vec-(vb-vbe), 'cascode_base_v':vbc, 'cascode_emitter_v':vec, 'cascode_vce_v':vlocal-vec, 'bjt_gm_s': ic/.02585,
            'local_supply_v': vlocal, 'total_pressed_a': demand, 'beta': beta, 'setting': setting}


def solve(matrix, vector):
    """Small complex Gaussian solver; no external scientific dependency."""
    a = [row[:] + [v] for row, v in zip(matrix, vector)]
    n = len(a)
    for i in range(n):
        pivot = max(range(i, n), key=lambda k: abs(a[k][i]))
        a[i], a[pivot] = a[pivot], a[i]
        require(abs(a[i][i]) > 1e-18, 'Singular RF model')
        v = a[i][i]
        a[i] = [x/v for x in a[i]]
        for k in range(n):
            if k != i:
                v = a[k][i]
                a[k] = [x-v*y for x, y in zip(a[k], a[i])]
    return [row[-1] for row in a]


def rf(point, travel, frequency=3.56e6, antenna_pf=5., height_m=.105,
       coupling=.8, cgs_pf=8., cgd_pf=3., cbc_pf=3., ro_bjt=50000., turns=3):
    # Nodes: whip, JFET gate/source/drain, Q4 base/emitter, Q5 collector/emitter/base.
    point = bias(point['idss'],point['vp'],point['beta'],point['vbe'],point['rail'],travel)
    n = 9
    a = [[0j]*n for _ in range(n)]
    b = [0j]*n
    w = 2*math.pi*frequency

    def adm(i, j, y):
        a[i][i] += y
        if j is not None:
            a[j][j] += y
            a[i][j] -= y
            a[j][i] -= y

    def gm(d, s, plus, minus, value):
        a[d][plus] += value
        a[d][minus] -= value
        a[s][plus] -= value
        a[s][minus] += value

    yant = 1j*w*antenna_pf*1e-12
    adm(0, None, yant + 1j*w*.23e-12)
    b[0] = yant * height_m  # Open-circuit E height times 1 V/m.
    adm(0, 1, 1/1000.)
    adm(1, None, 1/1e6)
    adm(1, 2, 1j*w*cgs_pf*1e-12)
    adm(1, 3, 1j*w*cgd_pf*1e-12)
    adm(2, None, 1/1000.)
    adm(3, None, 1e9)
    adm(3, 2, 1/100000. + point['jfet_gds_s'] + 1j*w*1e-12)
    gm(3, 2, 1, 2, point['jfet_gm_s'])
    adm(2, 4, 1j*w*10e-9)
    adm(4, None, 1/47000. + 1/22000.)
    adm(4, 5, point['bjt_gm_s']/point['beta'] + 1j*w*30e-12)
    adm(4, 7, 1j*w*cbc_pf*1e-12)
    adm(5, None, 1/(68+1000*travel))
    adm(7, 5, 1/ro_bjt)
    gm(7, 5, 4, 5, point['bjt_gm_s'])
    adm(8, None, 1/10000+1/20000+1j*w*100e-9)
    adm(8, 7, point['bjt_gm_s']/point['beta']+1j*w*30e-12)
    adm(8, 6, 1j*w*cbc_pf*1e-12)
    adm(6, 7, 1/ro_bjt)
    gm(6, 7, 8, 7, point['bjt_gm_s'])
    # M2/M4 weak-setting Q; ideal equivalent loss seen in W1's series model.
    loop_l = 22.5e-6
    mutual = coupling*loop_l*turns/6
    loop_q = 22.71488291244663
    loop_series_r = w*loop_l/loop_q
    vr_l = loop_l*(turns/6)**2
    zcoil = .5 + (w*mutual)**2/loop_series_r + 1j*w*vr_l*(1-coupling**2)
    adm(6, None, 1/zcoil)
    volts = solve(a, b)
    iwind = -volts[6]/zcoil  # incremental current J4.5 -> J4.6
    area = math.pi*(.220/2)**2
    # W1 dot=J4.1, W_VR dot=J4.5: same relative winding polarity.
    ratio = mutual*iwind*299792458/(6*area)
    return {'relative_e_to_h': abs(ratio), 'relative_phase_deg': math.degrees(cmath.phase(ratio)),
            'gate_v_per_vm': abs(volts[1]), 'source_v_per_vm': abs(volts[2]),
            'collector_v_per_vm': abs(volts[6]), 'iwind_a_per_vm': abs(iwind),
            'dc_driver_current_a':point['bjt_ic_a'], 'dc_jfet_vds_v':point['jfet_vds_v'],
            'dc_cascode_vce_v':point['cascode_vce_v'],
            'complex_ratio': ratio, 'injection_winding_impedance_ohm': [zcoil.real, zcoil.imag]}


def align(point, **kwargs):
    lo, hi = 0., 1.
    minimum = rf(point, 1., **kwargs)
    require(rf(point,0.,**kwargs)['relative_e_to_h']>1., 'Conditional maximum sense gain too low')
    require(minimum['relative_e_to_h'] < 1., 'Conditional sense balance cannot be reached')
    for _ in range(35):
        mid = (lo+hi)/2
        if rf(point, mid, **kwargs)['relative_e_to_h'] > 1:
            lo = mid
        else:
            hi = mid
    result = rf(point, (lo+hi)/2, **kwargs)
    result.pop('complex_ratio')
    return {'travel_for_equal_magnitude': (lo+hi)/2, **result}


def direction(amplitude, phase_deg, theta_deg):
    return abs(math.cos(math.radians(theta_deg)) +
               amplitude*cmath.exp(1j*math.radians(phase_deg)))


def inactive(contact_pf, q=22.71488291244663, f=3.56e6):
    # One open contact in series with conservative 10pF collector-to-ground.
    # Plus 1pF winding/lead-to-ground differential allowance, directly on W_VR.
    c = (contact_pf*10/(contact_pf+10) + 1.)*1e-12
    z = 1000 + 1/(1j*2*math.pi*f*c)
    y_primary = 1/(4*z)
    c_primary = y_primary.imag/(2*math.pi*f)
    cp = 1/((2*math.pi*f)**2*22.5e-6)
    r_primary = 2*math.pi*f*22.5e-6*q
    new_r = 1/(1/r_primary+y_primary.real)
    new_f = f/math.sqrt(1+c_primary/cp)
    return {'open_contact_pf_assumed': contact_pf,
            'total_effective_secondary_pf': c*1e12,
            'primary_added_pf': c_primary*1e12,
            'primary_added_parallel_r_ohm': 1/y_primary.real,
            'resonance_shift_hz': new_f-f,
            'loaded_q_with_added_loss': new_r/(2*math.pi*new_f*22.5e-6),
            'peak_loss_db': 20*math.log10(new_r/r_primary)}


def calculate():
    nominal = bias()
    inrush_max=3.045/(47*.99)
    inrush_power=3.045**2/(47*.99)
    require(inrush_max<.1, 'Momentary contact rated current exceeded at turn-on')
    require(inrush_power<.25, '1206 feed resistor rating exceeded at turn-on')

    points = [bias(*p) for p in itertools.product(
        [.005,.01,.02,.03], [.5,1.,2.,3.], [110.,200.,450.], [.55,.65,.8], [2.955,3.045], [0.,.5,1.])]
    require(min(p['jfet_vds_v'] for p in points) > .5,
            'JFET DC drain/source headroom failure in bounded model')
    require(min(p['bjt_vce_v'] for p in points) > .5, 'BJT DC headroom failure')
    ranges = {key: [min(p[key] for p in points), max(p[key] for p in points)]
              for key in nominal if key not in ('beta','setting','idss','vp','vbe','rail')}
    nominal_alignment = align(nominal)
    # A field builder minimizes rear audio, rather than measuring |E/H|.
    # Equal magnitude is the convenient sweep baseline, not the exact optimum
    # when there is phase error. Find the nominal rear minimum separately.
    lo, hi = 0., 1.
    for _ in range(40):
        left, right = (2*lo+hi)/3, (lo+2*hi)/3
        if abs(rf(nominal,left)['complex_ratio']-1) < abs(rf(nominal,right)['complex_ratio']-1):
            hi=right
        else:
            lo=left
    rear_setting=(lo+hi)/2
    rear_result=rf(nominal,rear_setting)
    ratio=rear_result.pop('complex_ratio')
    rear_result.update({'travel':rear_setting,'front_magnitude':abs(1+ratio),
                        'rear_magnitude':abs(-1+ratio),
                        'conditional_front_back_db':20*math.log10(abs(1+ratio)/abs(-1+ratio))})
    law = []
    for travel in [0.,.1,.25,.5,.75,1.]:
        item = rf(nominal, travel); item.pop('complex_ratio')
        law.append({'trimmer_travel':travel, **item})
    require(all(a['relative_e_to_h'] > b['relative_e_to_h'] for a,b in zip(law,law[1:])),
            'Nominal balance rheostat law must decrease injection monotonically')
    # Electrical spread plus a separately stated, bounded antenna/parasitic envelope.
    alignments = []
    for p in points[::3]:
        for cgs,cgd,cbc,ant,h,k in [(8.,3.,3.,5.,.105,.8),
                                   (12.,4.,6.,3.,.10,.7)]:
            alignments.append(align(p,cgs_pf=cgs,cgd_pf=cgd,cbc_pf=cbc,
                                    antenna_pf=ant,height_m=h,coupling=k))
    # 1 V/m illustrative pressed field: compare RF current/voltage excursions
    # with each aligned DC point. Real near fields and compression are not modeled.
    current_margin=min(a['dc_driver_current_a']/a['iwind_a_per_vm'] for a in alignments)
    jfet_margin=min(a['dc_jfet_vds_v']/a['source_v_per_vm'] for a in alignments)
    collector_margin=min(a['dc_cascode_vce_v']/a['collector_v_per_vm'] for a in alignments)
    require(min(current_margin,jfet_margin,collector_margin)>1.,
            '1V/m conditional pressed-field example exceeds a sense-stage bias margin')
    spec=importlib.util.spec_from_file_location('m5_audio_budget',ROOT/'scripts/calculate-m4.py')
    audio=importlib.util.module_from_spec(spec);spec.loader.exec_module(audio)
    w=2*math.pi*3.56e6; area=math.pi*.110**2
    # Open-circuit W_RX source before attenuation; M2 source-loss model.
    open_q=1/(1/150+w*22.5e-6/18000+w*22.5e-6/(200000*36))
    magnetic_open_v=w*6*area/299792458*open_q/6  # E=1V/m, ideal six:one pickup.
    combined_peak=2*magnetic_open_v  # Conservative matched constructive addition.
    stages,_,_,_=audio.channel(1000,0,.01)
    raw=combined_peak*audio.rf_control(0,.01)['rf_open_gain']*2*math.sqrt(2)/math.pi
    stage_peaks={name:abs(h)*raw for name,h in stages.items()}
    require(stage_peaks['iq']/2<1.2 and max(stage_peaks[n] for n in ('phase_i','phase_q','sum'))<.9
            and stage_peaks['driver']<.8,'Pressed main-path field example clips')
    pressed_budget={'field_v_per_m_assumed':1., 'setting':'maximum attenuation;1percent residual',
        'magnetic_w_rx_open_peak_v':magnetic_open_v, 'matched_constructive_total_peak_v':combined_peak,
        'stage_peak_v':stage_peaks, 'min_rf_sweep_current_ratio_dc_to_peak':current_margin,
        'min_rf_sweep_jfet_vds_to_source_peak':jfet_margin,
        'min_rf_sweep_cascode_vce_to_collector_peak':collector_margin,
        'scope':'Conditional plane-wave E/H and antenna model; not a receiver field-strength rating. Manual attenuation cannot prevent V/R-stage overload at arbitrarily larger E fields.'}
    direction_examples=[]
    for amp,phase in [(1.,0.),(.8,0.),(1.2,0.),(1.,10.),(1.,20.),(.8,20.)]:
        front,rear=direction(amp,phase,0),direction(amp,phase,180)
        direction_examples.append({'amplitude_ratio':amp,'phase_error_deg':phase,
            'front':front,'rear':rear,'front_back_db':None if rear<1e-12 else 20*math.log10(front/rear)})
    # Current allowances include existing divider/bias currents and dynamic clocks.
    normal_parts={'m1_battery_overhead_ma':.015,'m2_qsd_and_bias_ma':.30,
                  'm3_vfo_clock_ma':7.5,'m4_idle_ma':8.41,'audio_average_ma':1.0}
    upper_parts={'m1_battery_overhead_ma':.05,'m2_qsd_and_bias_ma':1.,
                 'm3_vfo_clock_ma':12.,'m4_idle_ma':12.,'audio_average_ma':4.6,
                 'm5_pressed_ma':max(p['total_pressed_a'] for p in points)*1000*1.2}
    normal=sum(normal_parts.values())
    aligned_dc=bias(setting=nominal_alignment['travel_for_equal_magnitude'])
    pressed=normal+aligned_dc['total_pressed_a']*1000
    upper=sum(upper_parts.values())
    runtime=[{'cell_mah':cap,'usable_fraction_assumed':.75,
              'normal_hours':cap*.75/normal,'continuously_pressed_hours':cap*.75/pressed,
              'upper_budget_hours':cap*.75/upper} for cap in [3000,5000]]
    inactive_cases=[inactive(c,q) for c,q in itertools.product([.2,2.],[22.71488291244663,27.75851448573009])]
    require(max(abs(x['resonance_shift_hz']) for x in inactive_cases)<20000,
            'Excessive conditional inactive detuning')
    require(min(x['peak_loss_db'] for x in inactive_cases)>-.15,'Excessive conditional inactive loss')
    return {'classification':'Conditional analytical design model; no measured RF/direction/runtime claim',
      'device_datasheet_bounds':{'MMBF4393LT1G_idss_ma':[5.,30.], 'MMBF4393LT1G_vp_v':[.5,3.],
        'MMBFJ202_rejected_reason':'|VGSoff| reaches4V; 3V rail cannot guarantee saturation with gate at0V'},
      'dc_model':'Shockley square law at25C and fixed assumed BJT VBE; not a manufacturer3V characterization',
      'switch_inrush':{'current_ma_max':inrush_max*1000, 'resistor_peak_w_max':inrush_power, 'contact_rating_ma':100, 'feed_resistor_rating_w':.25, 'nominal_charge_time_constant_ms':.47},
      'dc_sweep_count':len(points),'dc_nominal':nominal,'dc_ranges':ranges,
      'rf_model_assumptions':{'frequency_hz':3.56e6,'whip_length_m':[.20,.22],
        'height_m':[.10,.11],'whip_capacitance_pf':[3.,8.], 'w1_turns':6,'w_vr_turns':3,
        'mutual_nominal_uh':9.,'coupling_sweep':[.7,.8],
        'jfet_cgs_pf':[8.,12.], 'jfet_cgd_pf':[3.,4.],
        'bjt_cbc_pf':[3.,6.], 'bjt_ro_ohm':50000.,'jfet_ro_ohm':100000.,
        'notes':'Not guaranteed bounds at these operating points; assumed capacitances, BJT beta/VBE, effective height and coupling. JFET Ciss/Crss datasheet limits are specified at larger reverse gate voltages. Includes Miller/loading effects. Absolute E/H balance requires hardware.'},
      'nominal_alignment':nominal_alignment,'nominal_rear_minimum':rear_result,'nominal_aligned_dc':aligned_dc,'adjustment_law':law,
      'conditional_alignment_sweep':{'count':len(alignments),
        'travel_range':[min(a['travel_for_equal_magnitude'] for a in alignments),max(a['travel_for_equal_magnitude'] for a in alignments)],
        'phase_deg_range':[min(a['relative_phase_deg'] for a in alignments),max(a['relative_phase_deg'] for a in alignments)]},
      'direction_equation':'D(theta)=cos(theta)+a*exp(j*phi); winding reversal changes sign of a',
      'direction_examples':direction_examples,
      'nominal_direction_samples':[{'theta_deg':t,'magnitude':direction(1,0,t)} for t in range(0,361,30)],
      'pressed_integration_budget':pressed_budget,
      'inactive_loading':inactive_cases,
      'pressed_loading_bound':[{'collector_cap_pf_assumed':c,
         'primary_added_pf':c/4,
         'resonance_shift_hz':3.56e6*(1/math.sqrt(1+c*1e-12/4/(1/((2*math.pi*3.56e6)**2*22.5e-6)))-1),
         'loss_db_with_conservative_50k_output_r':20*math.log10(1/(1+(2*math.pi*3.56e6*22.5e-6*22.71488291244663)/200000))}
         for c in [3.,6.]],
      'trimmer_tolerance':'Required rheostat resistance is10..542ohm; a -10percent 1k track still reaches900ohm. Fixed68ohm/source1k are1percent; actual RF envelope requires hardware.',
      'current':{'normal_parts_ma':normal_parts,'normal_total_ma':normal,
        'm5_aligned_typical_ma':aligned_dc['total_pressed_a']*1000, 'pressed_total_ma':pressed,'upper_parts_ma':upper_parts,'upper_total_ma':upper,
        'ldo_iq_typ_ua':6.5,'ldo_loss_mw_at_3v7_normal':.7*(normal-.015),
        'audio_max_0v8_peak_average_output_supply_ma':(.8/111)*1000*2/math.pi,
        'note':'Design estimates, not guaranteed maxima. Linear LDO input current ~output current; no3/3.7 runtime multiplier.'},
      'runtime':runtime,'checks_passed':True}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'build/m5/calculations.json')
    args=parser.parse_args()
    require(not args.output.resolve().is_relative_to(ROOT/'reference'),'reference/ is immutable')
    data=calculate();args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps({k:data[k] for k in ['dc_ranges','nominal_alignment','conditional_alignment_sweep','current','runtime']},indent=2))
