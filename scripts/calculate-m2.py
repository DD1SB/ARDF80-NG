#!/usr/bin/env python3
"""M2 arithmetic and an ideal commutated, resistive-source loading estimate.

Only Python's standard library is required. This is NOT a sensitivity/noise
model. The real loop's harmonic impedances, coupling, losses, switch charge
injection and parasitics are deliberately outside this small model.
"""
import cmath
import json
import math


def parallel(*values):
    return 1 / sum(1 / value for value in values)


def resonance_cap_pf(l_uh, f_mhz):
    return 1e12 / ((2 * math.pi * f_mhz * 1e6) ** 2 * l_uh * 1e-6)


def ideal_loading(source_r, switch_r, cap_f, frequency):
    """Both mux banks: alternate I/Q differential pairs, reverse each at 180°.

    A selected differential pair has C/2 and two series switch resistances.
    Solve the periodic steady state, then Fourier-analyse input current and
    voltage. A *broadband resistive* Thevenin source is assumed here; this is
    a conditional estimate, not the measured impedance of a resonant antenna.
    """
    omega = 2 * math.pi * frequency
    period = 1 / frequency
    count = 1024
    dt = period / count
    tau = (source_r + 2 * switch_r) * cap_f / 2
    alpha = math.exp(-dt / tau)

    def step(states, index):
        phase = index // (count // 4)
        pair, sign = phase % 2, 1 if phase < 2 else -1
        time = index * dt
        excitation = (cmath.exp(1j * omega * (time + dt)) -
                      alpha * cmath.exp(1j * omega * time)) / (1 + 1j * omega * tau)
        states[pair] = alpha * states[pair] + sign * excitation.real
        return pair, sign

    initial = [0.0, 0.0]
    for index in range(count):
        step(initial, index)
    decay = math.exp(-period / (2 * tau))
    states = [value / (1 - decay) for value in initial]
    current = voltage = 0j
    for index in range(count):
        phase = index // (count // 4)
        pair, sign = phase % 2, 1 if phase < 2 else -1
        start = index * dt
        time = start + dt / 2
        half_alpha = math.exp(-dt / (2 * tau))
        half_excitation = (cmath.exp(1j * omega * time) -
                           half_alpha * cmath.exp(1j * omega * start)) / (1 + 1j * omega * tau)
        midpoint_state = half_alpha * states[pair] + sign * half_excitation.real
        e = math.cos(omega * time)
        i = (e - sign * midpoint_state) / (source_r + 2 * switch_r)
        v = e - source_r * i
        basis = cmath.exp(-1j * omega * time) * 2 / count
        current += i * basis
        voltage += v * basis
        step(states, index)
    impedance = voltage / current
    return {'rf_input_real_ohm': impedance.real,
            'rf_input_imag_ohm': impedance.imag,
            'model': 'ideal two-bank commutator; broadband resistive source; high-Z outputs'}


def calculate():
    l, f, qu = 22.5e-6, 3.56e6, 150.0
    ratio, damping, bias_r, ron, cap = 6.0, 18000.0, 100000.0, 5.0, 270e-9
    reactance = 2 * math.pi * f * l
    rp = qu * reactance
    primary_r = parallel(rp, damping)
    # Bias resistors give 200k differential load; no 50-ohm termination.
    source_r = parallel(primary_r / ratio**2, 2 * bias_r)
    rbb = source_r + 2 * ron  # each node: half source impedance / 50% duty
    loading = ideal_loading(source_r, ron, cap, f)
    # Independent carrier result in the large-C, resistive-source limit.
    # Quarter-cycle averaging reconstructs 8/pi^2 of the RF fundamental.
    loading['large_c_limit_real_ohm'] = (source_r + 2*ron)/(1 - 8/math.pi**2) - source_r
    assert abs(loading['rf_input_real_ohm'] / loading['large_c_limit_real_ohm'] - 1) < 1e-4
    estimated_ql = parallel(rp, damping, loading['rf_input_real_ohm'] * ratio**2) / reactance
    corners = []
    for l_uh in (18, 20, 22.5, 25, 27):
        corners.append({'l_uh': l_uh, 'capacitance_pf': {
            str(freq): resonance_cap_pf(l_uh, freq) for freq in (3.5, 3.56, 3.62)}})
    # Fixed capacitor +/-2%, trimmer guaranteed endpoints, stray 2..8pF.
    # Full required range fits even the narrowest range among these corners.
    guaranteed_min_total = 56 * 1.02 + 5.5 + 8
    guaranteed_max_total = 56 * .98 + 65 + 2
    needed = [resonance_cap_pf(l_uh, freq) for l_uh in (18, 27) for freq in (3.5, 3.62)]
    assert guaranteed_min_total < min(needed) and guaranteed_max_total > max(needed)
    return {
        'classification': 'deterministic calculations conditional on explicit antenna/model assumptions',
        'loop_assumptions': {'nominal_l_uh': 22.5, 'unloaded_q': qu, 'main_turns': 6,
                             'rx_turns': 1, 'ideal_coupling_k': 1, 'damping_ohm': damping},
        'resonance': corners,
        'tuning': {'fixed_pf': 56, 'fixed_tolerance_percent': 2, 'trimmer_pf': [5.5, 65],
                   'assumed_stray_pf': [2, 8], 'nominal_total_with_5pf_stray': [66.5, 126],
                   'conditional_worst_case_adjustable_interval_pf':
                       [guaranteed_min_total, guaranteed_max_total],
                   'nominal_22_5uh_frequency_range_mhz':
                       [1/(2*math.pi*math.sqrt(l*c*1e-12))/1e6 for c in (126, 66.5)]},
        'coupling': {'main_reactance_ohm': reactance, 'unloaded_parallel_r_ohm': rp,
                     'damped_primary_r_ohm': primary_r, 'q_before_qsd': primary_r/reactance,
                     'bandwidth_before_qsd_hz': f/(primary_r/reactance),
                     'rx_source_differential_r_ohm': source_r,
                     'conditional_qsd_loading': loading, 'conditional_loaded_q': estimated_ql,
                     'conditional_loaded_bandwidth_hz': f/estimated_ql},
        'baseband': {'duty_per_capacitor': .5, 'assumed_switch_r_ohm_each': ron,
                     'effective_source_r_ohm_per_output_differential_mode': rbb,
                     'differential_source_r_ohm_per_pair': 2*rbb,
                     'nominal_pole_hz': 1/(2*math.pi*rbb*cap),
                     'alternative_capacitors_pole_hz': {
                         str(c): 1/(2*math.pi*rbb*c*1e-9) for c in (220, 270, 330, 470)},
                     'coupling_assumption_sweep_pole_hz': {
                         str(k): 1/(2*math.pi*(parallel(k*k*primary_r/ratio**2,
                                                       2*bias_r)+2*ron)*cap)
                         for k in (.6, .8, 1)},
                     'switch_resistance_assumption_sweep_pole_hz': {
                         str(r): 1/(2*math.pi*(source_r+2*r)*cap) for r in (5, 10, 15)},
                     'common_mode_v': 1.5},
        'limits': 'No prediction of sensitivity, noise figure, image rejection or field strength.'}


if __name__ == '__main__':
    print(json.dumps(calculate(), indent=2))
