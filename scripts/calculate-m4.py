#!/usr/bin/env python3
"""M4 deterministic small-signal arithmetic; standard library only.

Not a sensitivity, field-strength or measured-performance model. Antenna
impedance and QSD duty-averaged resistance are the conditional M2 model.
Pot taper is a two-segment approximation to Bourns A2 (10% at half travel).
Ideal op amps / AC-grounded buffered reference; hardware qualification is
necessary for finite loop gain, parasitics, actual taper and RF feedthrough.
"""
import cmath
import importlib.util
import itertools
import json
import math
from pathlib import Path

spec = importlib.util.spec_from_file_location('m2', Path(__file__).with_name('calculate-m2.py'))
m2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m2)
M2 = m2.calculate()
spec3 = importlib.util.spec_from_file_location('m3', Path(__file__).with_name('calculate-m3.py'))
m3 = importlib.util.module_from_spec(spec3)
spec3.loader.exec_module(m3)
RS = M2['coupling']['damped_primary_r_ohm'] / 36
GAIN = 1 + 2 * 2200 / 442
RF = 47000
RI = 10000
PHASE_R = 15800
PHASE_C = 10e-9
HEAD_GAIN = 1 + 100000 / 2000
HEAD_LOAD = 64
HEAD_SERIES = 47


def lp(f, pole):
    return 1 / (1 + 1j * f / pole)


def db(value):
    return 20 * math.log10(max(abs(value), 1e-16))


def taper(x, residual=.001):
    """x=CCW quiet to CW loud; nominal 0.1%, audit up to 1% residual."""
    ideal = .2 * x if x <= .5 else .1 + 1.8 * (x - .5)
    return residual + (1 - 2 * residual) * ideal


def rf_control(x, residual=.001, track=10000):
    t = taper(x, residual)
    bottom, top = t * track, (1 - t) * track
    open_gain = bottom / (RS + track)
    rth = m2.parallel(bottom, top + RS, 200000)
    rbb = rth + 10  # two 5-ohm switches, 50% total duty per capacitor
    zq = (rth + 10) / (1 - 8 / math.pi**2) - rth
    input_r = top + m2.parallel(bottom, zq, 200000)
    xl = M2['coupling']['main_reactance_ohm']
    q = m2.parallel(M2['coupling']['unloaded_parallel_r_ohm'], 18000, 36 * input_r) / xl
    return {'cw_fraction': x, 'track_fraction': t, 'rf_open_gain': open_gain,
            'qsd_source_r_ohm': rth, 'qsd_node_r_ohm': rbb,
            'qsd_pole_hz': 1 / (2 * math.pi * rbb * 270e-9),
            'conditional_loop_q': q, 'conditional_rf_bandwidth_hz': 3.56e6 / q}


def phase_branch(f, highpass=False, factors=(1,)*6):
    """Exact ideal difference-amplifier nodal solution, differential input=1.

    factors: Rnegative,Rfeedback,Rpositive,Rreference,Cnegative,Cpositive.
    LP caps are feedback/reference; HP caps are in series with both inputs.
    """
    rn, rf, rp, rr = [PHASE_R * t for t in factors[:4]]
    cn, cp = [PHASE_C * t for t in factors[4:]]
    s = 2j * math.pi * f
    if highpass:
        zn, zp, zf, zr = rn + 1/(s*cn), rp + 1/(s*cp), rf, rr
    else:
        zn, zp, zf, zr = rn, rp, rf/(1+s*rf*cn), rr/(1+s*rr*cp)
    return .5 * ((1 + zf/zn) * zr/(zp+zr) + zf/zn)


def channel(f, x=1, residual=.001):
    control = rf_control(x, residual)
    hqsd = lp(f, control['qsd_pole_hz'])
    ilp, qhp = phase_branch(f), phase_branch(f, True)
    # M2 positive-frequency lower RF sideband has Q/I=-j; upper has +j.
    wanted, image = ilp - 1j*qhp, ilp + 1j*qhp
    hsum = -(RF/RI) * lp(f, 1/(2*math.pi*RF*1.8e-9))
    audio_hp = 1 - lp(f, 1/(2*math.pi*10000*47e-9))
    # Feedback return is AC coupled: DC gain one, audio gain 51.
    hhead = 1 + 50 * (1-lp(f, 1/(2*math.pi*2000*10e-6)))
    hload = HEAD_LOAD / (HEAD_LOAD+HEAD_SERIES+1/(2j*math.pi*f*100e-6))
    # AF wiper is high-Z; track resistance, hence HP pole, stays constant.
    stages = {'qsd': hqsd, 'iq': GAIN*hqsd,
              'phase_i': GAIN*hqsd*ilp, 'phase_q': GAIN*hqsd*qhp,
              'sum': GAIN*hqsd*wanted*hsum,
              'af_wiper': GAIN*hqsd*wanted*hsum*audio_hp*taper(x,residual),
              'driver': GAIN*hqsd*wanted*hsum*audio_hp*taper(x,residual)*hhead}
    return stages, stages['driver']*hload, image, wanted


def rejection(f, ilp=None, qhp=None):
    ilp = phase_branch(f) if ilp is None else ilp
    qhp = phase_branch(f, True) if qhp is None else qhp
    return db((ilp-1j*qhp)/(ilp+1j*qhp)) if abs(ilp+1j*qhp)>1e-14 else 300


def tolerance_audit():
    # All 4 resistor and 2 capacitor extreme combinations in EACH branch.
    factors = list(itertools.product(*([( .99,1.01)]*4+[(.98,1.02)]*2)))
    # Gain-setting bridges and summing weights use 0.1% fixed resistors.
    gmin = (1+2*2200*.999/(442*1.001))/1.001
    gmax = (1+2*2200*1.001/(442*.999))/.999
    pole = rf_control(1)['qsd_pole_hz']
    results = []
    for f in (700, 1000, 1400):
        i = [phase_branch(f, False, t)*g*lp(f,pole/c)
             for t,g,c in itertools.product(factors,(gmin,gmax),(.9,1.1))]
        q = [phase_branch(f, True, t)*g*lp(f,pole/c)
             for t,g,c in itertools.product(factors,(gmin,gmax),(.9,1.1))]
        minimum = min(rejection(f,a,b) for a in i for b in q)
        results.append({'frequency_hz':f,'worst_rejection_db':minimum,
                        'corner_combinations':len(i)*len(q)})
    assert min(t['worst_rejection_db'] for t in results) >= 10
    # Dense conservative envelope: branch gain +/-3% bounds actual R/gain
    # error; RC +/-3.02%; independent original sampling C +/-10%.
    minimum = 300
    # Full knob sweep includes the minimum sampling pole near half track.
    for pole in [rf_control(x/20)['qsd_pole_hz'] for x in range(21)]:
      for f in range(700,1401,10):
        for gi,gq,ti,tq,ci,cq in itertools.product((.97,1.03),(.97,1.03),
                                                 (.9702,1.0302),(.9702,1.0302),(.9,1.1),(.9,1.1)):
            a=gi*lp(f,1/(2*math.pi*PHASE_R*PHASE_C*ti))*lp(f,pole/ci)
            b=gq*(1-lp(f,1/(2*math.pi*PHASE_R*PHASE_C*tq)))*lp(f,pole/cq)
            minimum=min(minimum,rejection(f,a,b))
    assert minimum>=10
    return {'extreme_part_corners':results,'conservative_dense_envelope_min_db':minimum,
            'envelope_step_hz':10,'knob_sweep_step':.05,
            'assumptions':'Phasing R 1%, gain/weight R 0.1%, phasing C 2%, independent original sampling C 10%; ideal op amps; no unmeasured clock/coupling mismatch'}


def calculate():
    # Fixed lower RF sideband needs LO = carrier + positive beat frequency.
    # Reuse existing M3 alignment envelope without altering its source,
    # components, clock sequence or number of adjustments.
    m3.LOW_MHZ, m3.HIGH_MHZ = 14.004, 14.484
    aligned_clock=m3.calculate()
    beat_alignment={'selected_rf_sideband':'lower','nominal_beat_hz':1000,
                    'lo_mhz':[3.501,3.621],'master_mhz':[14.004,14.484],
                    'carrier_mhz_at_1khz_beat':[3.500,3.620],
                    'nominal_existing_adjustments':aligned_clock['nominal_alignment'],
                    'conditional_existing_tolerance_corners':aligned_clock['conditional_corners'],
                    'scope':'same unchanged M3 circuit and two controls; conditional typical-CV envelope, actual alignment requires hardware'}
    phase = []
    for f in (300,500,700,1000,1/(2*math.pi*PHASE_R*PHASE_C),1400,1800,2000,2500):
        a,b=phase_branch(f),phase_branch(f,True)
        phase.append({'frequency_hz':f,'relative_phase_deg':math.degrees(cmath.phase(b/a)),
                      'q_over_i_amplitude':abs(b/a),'rejection_db':rejection(f)})
    rows=[(10*10**(n/11999*4),0) for n in range(12000)]
    rows=[(f,abs(channel(f)[1])) for f,_ in rows]
    peak=max(rows,key=lambda row:row[1])
    response={}
    for d in (3,6):
        freqs=[f for f,a in rows if a>=peak[1]*10**(-d/20)]
        response[f'minus_{d}db_hz']=[freqs[0],freqs[-1]]
    def integrate(values):
        return sum((f2-f1)*(a1*a1+a2*a2)/2 for (f1,a1),(f2,a2) in zip(values,values[1:]))
    enbw=integrate(rows)/peak[1]**2
    image_rows=[]
    for f,_ in rows:
        _,total,image,wanted=channel(f)
        image_rows.append((f,abs(total*image/wanted)))
    image_enbw=integrate(image_rows)/peak[1]**2
    response.update({'peak_frequency_hz':peak[0],'peak_pre_integration_to_headphone_gain':peak[1],
                     'normalized_one_side_enbw_hz':enbw,
                     'normalized_image_enbw_hz':image_enbw,
                     'conditional_white_image_to_wanted_noise_ratio':image_enbw/enbw,
                     'conditional_image_noise_penalty_db':10*math.log10(1+image_enbw/enbw),
                     'gain_at_1khz_db':db(channel(1000)[1]),
                     'actual_raw_samples_to_headphone_gain_at_1khz_db':db(channel(1000)[1]/channel(1000)[0]['qsd']),
                     'at_hz_db_relative_peak':{str(f):db(channel(f)[1]/peak[1]) for f in (300,700,1000,1400,2000,2500)},
                     'qsd_pole_hz_weak':rf_control(1)['qsd_pole_hz'],
                     'sum_lowpass_hz':1/(2*math.pi*RF*1.8e-9),
                     'audio_highpass_hz':1/(2*math.pi*10000*47e-9)})
    controls=[]
    weak_rf=rf_control(1)['rf_open_gain'];weak_total=abs(channel(1000)[1])*weak_rf
    for x in (1,.9,.75,.5,.25,.1,.05,0):
        c=rf_control(x); stages,total,_,_=channel(1000,x)
        c.update({'rf_atten_db_1khz':-db(c['rf_open_gain']*abs(stages['qsd'])/(weak_rf*abs(channel(1000)[0]['qsd']))),
                  'af_atten_db':-db(taper(x)/taper(1)),
                  'total_atten_db_1khz':-db(c['rf_open_gain']*total/weak_total)})
        controls.append(c)
    assert all(a['total_atten_db_1khz']<b['total_atten_db_1khz'] for a,b in zip(controls,controls[1:]))
    # Verify dense law, including changing source resistance/integration pole.
    dense=[abs(channel(1000,n/1000)[1])*rf_control(n/1000)['rf_open_gain'] for n in range(1001)]
    assert all(a<b for a,b in zip(dense,dense[1:]))
    max_resid=rf_control(0,.01)['rf_open_gain']*abs(channel(1000,0,.01)[1])
    worst_weak=rf_control(1,.01)['rf_open_gain']*abs(channel(1000,1,.01)[1])
    budget=[]
    # RF is open-circuit one-turn winding peak voltage, not field strength.
    for name,x,rf_peak in [('weak',1,50e-6),('mid',.5,.004),('maximum attenuation',0,1.0)]:
        residual=.01 if x==0 else .001
        stages,total,_,_=channel(1000,x,residual)
        raw_unfiltered=rf_peak*rf_control(x,residual)['rf_open_gain']*2*math.sqrt(2)/math.pi
        volts={k:abs(h)*raw_unfiltered for k,h in stages.items()}
        # Inst stage output excursions are half the differential output.
        assert volts['iq']/2<1.2 and max(volts['phase_i'],volts['phase_q'],volts['sum'])<.9
        assert volts['driver']<.8
        budget.append({'setting':name,'cw_fraction':x,'w_rx_open_peak_v':rf_peak,
                       'residual_fraction':residual,'stage_peak_v':volts,
                       'headphone_pair_peak_v':abs(total)*raw_unfiltered})
    limits=[]
    for x in (1,.75,.5,.25,.1,0):
        residual=.01 if x==0 else .001
        stages,_,_,_=channel(1000,x,residual)
        a=rf_control(x,residual)['rf_open_gain']*2*math.sqrt(2)/math.pi
        limits.append({'cw_fraction':x,
                       'w_rx_open_peak_first_amp_limit_v':1.2/(abs(stages['iq'])*a/2),
                       'w_rx_open_peak_pre_af_limit_v':.9/(max(abs(stages[n]) for n in ('phase_i','phase_q','sum'))*a),
                       'w_rx_open_peak_headphone_limit_v':.8/(abs(stages['driver'])*a)})
    # Input referred DIFFERENTIAL first stage: two OPA inputs / shared Rg.
    k,t=1.380649e-23,300
    rbb=rf_control(1)['qsd_node_r_ohm']
    source=math.sqrt(4*k*t*2*rbb)
    voltage=math.sqrt(2)*8.5e-9
    current=math.sqrt(2)*.6e-15*rbb
    feedback=math.sqrt(4*k*t*(2*2200+4*2200**2/442))/GAIN
    noise={'qsd_source_thermal_nv_sqrt_hz':source*1e9,
           'opa_voltage_nv_sqrt_hz':voltage*1e9,'opa_current_nv_sqrt_hz':current*1e9,
           'feedback_nv_sqrt_hz':feedback*1e9,
           'first_stage_total_nv_sqrt_hz':math.sqrt(source**2+voltage**2+current**2+feedback**2)*1e9,
           'phase_opamp_conservative_referred_nv_sqrt_hz':60/GAIN,
           'phase_resistors_conservative_referred_nv_sqrt_hz':math.sqrt(4*k*t*4*PHASE_R)/GAIN*1e9,
           'scope':'300K, typical white-noise densities at 1kHz; excludes switched noise folding, 1/f and real antenna; not receiver NF'}
    driver_peak=.8
    hp_peak=driver_peak*HEAD_LOAD/(HEAD_LOAD+HEAD_SERIES)
    headphone={'capsules_ohm_each':32,'series_load_ohm':64,'series_isolation_ohm':47,
               'driver_design_peak_v':driver_peak,'driver_peak_current_ma':driver_peak/(64+47)*1000,
               'pair_power_mw':hp_peak**2/(2*64)*1000,'per_capsule_power_mw':hp_peak**2/(4*64)*1000,
               'coupling_pole_hz':1/(2*math.pi*(64+47)*100e-6),
               'qualification':'TS922 3V /32ohm manufacturer curves support this lighter load; 0.8Vpk is design allowance, not guaranteed distortion limit'}
    # RF harness capacitance reflected through the ASSUMED ideal 6:1 ratio.
    # This bounds direct LC detuning only, not a parasitic QSD RF simulation.
    cmain=1/((2*math.pi*3.56e6)**2*22.5e-6)
    stray=[{'effective_rx_stray_pf':c,
            'reflected_primary_pf':c/36,
            'resonance_shift_hz':3.56e6*(math.sqrt(cmain/(cmain+c*1e-12/36))-1)}
           for c in (0,20,100)]
    loading_corners=[rf_control(x/100,track=track)
                     for track in (8000,10000,12000) for x in range(101)]
    # DC errors are removed before high headphone AC gain. Include the
    # ungraded TS912's actual 12mV full-temperature offset limit (not 2mV).
    # OPA offset allowance adds its 5uV/C maximum drift over 100C to the
    # 150uV room-temperature maximum. This is an arithmetic allowance.
    dc_bound=4.7*(2*.012+.012+GAIN*2*.00065)+10.4*.005+.005
    assert dc_bound<.31
    return {'classification':'deterministic, conditional small-signal calculations; no measured performance claim',
            'iq_gain':GAIN,'phasing':phase,'tolerance':tolerance_audit(),'total_response':response,
            'beat_offset_alignment':beat_alignment,
            'attenuation':{'law':controls,'endpoint_range_db_with_max_1percent_residual':-db(max_resid/worst_weak),
                           'track_tolerance_percent':20,'taper_model':'piecewise-linear 10% midpoint; nominal 0.1% endpoint; maximum 1% audited',
                           'no_lc_detuning_in_resistive_model':True,
                           'conditional_loop_q_with_track_tolerance':[
                               min(c['conditional_loop_q'] for c in loading_corners),
                               max(c['conditional_loop_q'] for c in loading_corners)],
                           'effective_harness_stray_detuning':stray},
            'gain_budget':budget,'clipping_limits_at_1khz':limits,'noise':noise,'headphone':headphone,
            'dc_headroom':{'pre_af_offset_bound_v':dc_bound,
                           'pre_af_signal_allowance_peak_v':.9,
                           'headphone_dc_noise_gain':1,
                           'headphone_dc_error_bound_v':.005+100e-9*100000,
                           'scope':'conservative offset allowance: TS912 12mV, OPA2320 650uV including drift, TS922 5mV; includes 5mV bias/reference/mismatch allowance; bench verification required'},
            'current_ma':{'typical_quiescent':4*1.45+2*.2+2+.06+.15,
                          'design_allowance_quiescent':12,'tone_dependent_additional':3}}


if __name__=='__main__':
    print(json.dumps(calculate(),indent=2))
