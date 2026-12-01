#!/usr/bin/env python3
"""Limited ngspice transient check of the M3 analog oscillator and buffer input.

Uses the attributed Nexperia BJT model and MACOM typical small-signal C/V.
Two constant capacitors model the varactor junctions at each chosen DC bias.
No nonlinear varactor, logic ICC, phase noise, temperature drift or antenna
coupling model: this is a startup/loading check, not hardware qualification.
Native schematics and reference/ are never written. Requires ngspice >=42.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import subprocess

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('m3calc',ROOT/'scripts/calculate-m3.py')
calc=importlib.util.module_from_spec(spec);spec.loader.exec_module(calc)


def simulate(folder,tag,trim,bias,loss=15,beta=280,supply=3,settled=False):
    path = ROOT / 'scripts/models/bc847b.lib'
    if not path.is_file():
        raise SystemExit('Install the BC847B model locally as described in reference/README.md.')
    model, changes = re.subn(r'(?i)\bBF\s*=\s*280(?:\.0*)?(?=[\s)])',
                             f'BF={beta}', path.read_text())
    if changes != 1:
        raise ValueError('Expected one nominal BF=280 in the handbook model.')
    junc=calc.junction_pf(bias)
    step,stop,start=('2n','3m','2.5m') if settled else ('.5n','60u','50u')
    net=f'''* ARDF80-NG M3; limited small-signal-CV transient; {tag}
VCC supply 0 {supply}
R19 supply quiet 10
C20 quiet 0 10u
C21 quiet 0 100n
R20 quiet base 22k
R21 base 0 22k
C22 base 0 100n
XQ2 tank base emit BC847B
R22 emit 0 1k
L1 quiet lint 1.8u
Rloss lint tank {loss}
C23 tank emit 27p
C24 emit 0 220p
CT2 tank 0 {trim}p
Cpcb tank 0 3p
C25 tank anode 100p
R23 anode 0 100k
Vbias tune 0 {bias}
R24 tune cathode 100k
Cj1 anode cathode {junc}p
Cj2 0 cathode {junc}p
C26 tank ac 22p
R25 ac bufferin 470
R26 supply bufferin 130k
R27 bufferin 0 100k
C27 bufferin 0 10p
Cinput bufferin 0 5p
{model}
.ic v(tank)={supply+.001}
.control
tran {step} {stop} 0 {step}
meas tran tank_max MAX v(tank) from={start} to={stop}
meas tran tank_min MIN v(tank) from={start} to={stop}
meas tran input_max MAX v(bufferin) from={start} to={stop}
meas tran input_min MIN v(bufferin) from={start} to={stop}
let reverse1 = v(cathode)-v(anode)
meas tran reverse_1_min MIN reverse1 from={start} to={stop}
meas tran reverse_2_min MIN v(cathode) from={start} to={stop}
let current_demand = i(L1)+(v(quiet)-v(base))/22000
meas tran current_mean AVG current_demand from={start} to={stop}
meas tran rail_mean AVG v(quiet) from={start} to={stop}
meas tran period TRIG v(tank) VAL={supply} RISE=1 TD={start} TARG v(tank) VAL={supply} RISE=11 TD={start}
quit
.endc
.end
'''
    path=folder/(tag+'.cir');path.write_text(net)
    result=subprocess.run(['ngspice','-b',str(path)],capture_output=True,text=True,check=True)
    (folder/(tag+'.log')).write_text(result.stdout+result.stderr)
    measures={k:float(v) for k,v in re.findall(r'^([a-z_0-9]+)\s*=\s*([-+0-9.eE]+)',result.stdout,re.M)}
    assert 'period' in measures and measures['tank_max']-measures['tank_min']>.5, ('startup failed',tag,measures)
    measures['master_mhz']=10/measures.pop('period')/1e6
    measures['oscillator_ma']=measures.pop('current_mean')*1000
    measures.update(settled_3ms=settled,trim_pf=trim,bias_v=bias,assumed_loss_ohm=loss,model_beta=beta,supply_v=supply)
    return measures


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,default=ROOT/'build/m3/spice')
    args=p.parse_args();folder=args.output.resolve()
    if folder.is_relative_to(ROOT/'reference'): raise ValueError('reference/ is immutable')
    folder.mkdir(parents=True,exist_ok=True)
    # Hardware's two adjustments, expressed in the limited transient model.
    lo,hi=5.5,30.
    for i in range(12):
        trim=(lo+hi)/2
        r=simulate(folder,'align-high',trim,2.99)
        if r['master_mhz']>14.48: lo=trim
        else: hi=trim
    trim=(lo+hi)/2
    lo,hi=1.1,2.0
    for i in range(12):
        bias=(lo+hi)/2
        r=simulate(folder,'align-low',trim,bias)
        if r['master_mhz']<14: lo=bias
        else: hi=bias
    bias=(lo+hi)/2
    # Refine the same TWO controls after supply/base RC settling. No extra knob.
    for i in range(3):
        r=simulate(folder,'align-settled-high',trim,2.99,settled=True)
        if abs(r['master_mhz']-14.48)<.001: break
        trim+=2*calc.required_pf(14.48)*(r['master_mhz']/14.48-1)
    for i in range(3):
        r=simulate(folder,'align-settled-low',trim,bias,settled=True)
        if abs(r['master_mhz']-14.)<.001: break
        deriv=(calc.frequency_mhz(50+calc.tuning_pf(bias+.001))-
               calc.frequency_mhz(50+calc.tuning_pf(bias-.001)))/.002
        bias+=(14-r['master_mhz'])/deriv
    cases={}
    for tag,v,loss,beta,rail in [
        ('nominal-high',2.99,15,280,3),('nominal-low',bias,15,280,3),
        ('higher-q-high',2.99,5,280,3),('higher-q-low',bias,5,280,3),
        ('low-beta-low',bias,15,200,3),('high-beta-high',2.99,15,450,3),
        ('low-rail-low',bias*2.955/3,15,200,2.955),
        ('higher-loss-high',2.99,25,200,3),('higher-loss-low',bias*2.955/3,25,200,2.955)]:
        cases[tag]=simulate(folder,tag,trim,v,loss,beta,rail,settled=tag.startswith('nominal-'))
        assert cases[tag]['input_max']>1.71 and cases[tag]['input_min']<.88, ('Schmitt margin',tag,cases[tag])
        assert cases[tag]['reverse_1_min']>0 and cases[tag]['reverse_2_min']>0, ('reverse-bias margin',tag,cases[tag])
    for name,target in [('nominal-high',14.48),('nominal-low',14.)]:
        assert abs(cases[name]['master_mhz']-target)<.002
    version_output=subprocess.check_output(['ngspice','--version'],text=True)
    version=re.search(r'ngspice-(\d+)',version_output).group(1)
    result={'ngspice':version,'classification':'TO BE VERIFIED ON HARDWARE; typical BJT and constant small-signal varactor-C model only',
            'alignment_model':{'trim_pf':trim,'bias_low_v':bias,'bias_high_v':2.99},
            'cases':cases,'limits':'No nonlinear varactor, logic switching kickback, drift or RF interference model. Variation cases do not prove production limits.'}
    (folder/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__': main()
