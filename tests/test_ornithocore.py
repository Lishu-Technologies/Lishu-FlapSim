"""Automated pytest verification suite for Lishu-OrnithoCore Community v2.1."""

from __future__ import annotations

import numpy as np

from ornithocore import (
    AIRFRAME_ZOO,
    EXCLUDED_ACOUSTIC_SOURCES,
    AeroelasticWingSpec2D,
    BidirectionalFSIWing2D,
    compute_curle_acoustics_2d,
    demo_tandem_phase_acoustics,
    demo_tandem_phase_stealth,
    eval_airfoil_dynamic_stall_v15,
    iec_a_weighting_db,
    list_airframes,
    predict_ornithopter_power_and_lift_v15,
    sweep_spar_gj_2d,
)


def test_airframe_zoo_and_auditor():
    names = list_airframes()
    assert len(names) >= 3
    assert len(AIRFRAME_ZOO) == len(names)

    res = predict_ornithopter_power_and_lift_v15(
        mass_g=250.0,
        span_mm=652.0,
        f_hz=6.2,
        speed_mps=7.5,
        is_resonant_spring=True,
    )
    assert isinstance(res, dict)
    numeric_vals = [v for v in res.values() if isinstance(v, (int, float))]
    assert any(v > 0 for v in numeric_vals)


def test_causal_dynamic_stall_hysteresis():
    t = np.linspace(0.0, 1.0, 250)
    alpha_deg = 10.0 + 12.0 * np.sin(2.0 * np.pi * 2.0 * t)
    cl = eval_airfoil_dynamic_stall_v15(t, alpha_deg, f_osc_hz=2.0)
    assert len(cl) == len(t)
    assert np.all(np.isfinite(cl))
    assert float(np.max(np.abs(cl))) > 0.5


def test_bidirectional_fsi_and_spar_sweep():
    spec = AeroelasticWingSpec2D(span_m=0.80, chord_m=0.13)
    wing = BidirectionalFSIWing2D(spec)
    assert wing is not None

    sweep = sweep_spar_gj_2d(span_m=0.80, chord_m=0.13, f_hz=8.0, v_cruise_mps=6.5)
    assert isinstance(sweep, list)
    assert len(sweep) >= 3
    assert any(row["flutter_detected"] for row in sweep)


def test_curle_acoustics_honest_scope_and_a_weighting():
    a_1k = float(iec_a_weighting_db(np.array([1000.0]))[0])
    assert abs(a_1k) < 0.05

    t = np.linspace(0.0, 0.5, 250, endpoint=False)
    fz = 2.5 + 1.2 * np.sin(2.0 * np.pi * 10.0 * t)
    fx = 0.4 * np.cos(2.0 * np.pi * 10.0 * t)
    ac = compute_curle_acoustics_2d(fz, fx, dt=0.002)
    assert isinstance(ac, dict)
    assert ac["loading_oaspl_1m_db"] > 40.0
    # Broadband aero floor prevents unphysical negative-dBA artifacts at 1 m
    assert ac["aero_total_est_1m_dba"] > 20.0
    assert ac["excluded_sources"] == EXCLUDED_ACOUSTIC_SOURCES

    demo = demo_tandem_phase_acoustics(f_hz=10.0)
    assert demo == demo_tandem_phase_stealth(f_hz=10.0)
    assert demo["loading_oaspl_reduction_90_vs_0_db"] > 4.0
    assert demo["ripple_reduction_180_vs_0_pct"] > 60.0
