---
title: 'Lishu-OrnithoCore v2.1: A Causal Unsteady Aerodynamics, Aeroelastic FSI, and Curle Aeroacoustics Engine for Bio-Inspired Ornithopters'
tags:
  - Python
  - aerodynamics
  - ornithopter
  - fluid-structure interaction
  - aeroacoustics
  - dynamic stall
  - robotics
authors:
  - name: Shu Li
    affiliation: 1
    corresponding: true
affiliations:
  - name: Lishu Technologies
    index: 1
date: 17 December 2026
bibliography: paper.bib
---

# Summary

Bio-inspired flapping-wing micro air vehicles (ornithopters) operate in highly unsteady, low-Reynolds-number regimes dominated by leading-edge vortex (LEV) shedding, deep dynamic stall, torsional aeroelastic wing twist, and fluctuating aerodynamic loading noise. Designing or controlling ornithopters requires fast, strictly causal physical models that can audit lift, electrical power, spar flutter margins, and low-frequency loading acoustics without invoking hour-long 3D computational fluid dynamics (CFD) runs.

**Lishu-OrnithoCore v2.1** (Community Edition, formerly `Lishu-FlapSim`) is an open-source, pure-NumPy Python package implementing a real-time causal 2D Goman-Khrabrov dynamic stall solver (`~2.2 μs/step`), bidirectional 2D aeroelastic fluid-structure interaction (FSI) with spar torsional stiffness sweeps and flutter detection, 500 Hz Curle compact-dipole aerodynamic loading aeroacoustics with an explicit broadband wing self-noise floor and tandem phase-cancellation analysis, and a pure-geometry lift/power/resonant-spring airframe auditor spanning `0.5 g` to `2 kg` vehicles. Across **430 real wind-tunnel dynamic stall runs** (including **350 strictly blind held-out runs** across 4 unseen airfoil families) and **71 built real-world ornithopters**, Lishu-OrnithoCore v2.1 provides reproducible, zero-leakage aerodynamic and energetic validation out of the box.

# Statement of need

Researchers in bio-inspired robotics, flapping-wing control, and aerospace education face a sharp gap between oversimplified quasi-steady blade-element momentum (BEM) calculators—which fail catastrophically in deep stall (yielding negative $R^2$ on cambered and thick airfoils)—and high-fidelity Navier-Stokes CFD or coupled finite-element solvers that take hours per wingbeat and cannot be embedded inside real-time flight-control loops or rapid geometric design sweeps.

Existing open-source aerodynamic tools primarily target fixed-wing or rotary-wing craft (e.g., XFOIL [@drela1989xfoil] and OpenAeroStruct [@jasa2018openaerostruct]), leaving ornithopter developers without a unified, lightweight Python toolkit that combines:

1. **Strictly causal unsteady dynamic stall** suitable for real-time closed-loop simulation (`< 3 μs/step`) without non-causal future-looking smoothing;
2. **Coupled aeroelastic torsional FSI** to quantify how spar torsional stiffness ($GJ$) governs passive pitch compliance versus torsional flutter onset;
3. **Compact-dipole Curle loading aeroacoustics** at 500 Hz with honest source separation (distinguishing low-frequency aerodynamic loading cancellation from broadband self-noise and unmodeled mechanical drivetrain tones); and
4. **Automated blind validation** directly against public wind-tunnel dynamic stall datasets and real built ornithopter registries without bundling proprietary data.

# State of the field

Classical quasi-steady flapping models [@ellington1984aerodynamics; @sane2003aerodynamics] capture basic hover energetics but miss hysteresis and delayed stall separation under large angle-of-attack excursions. State-space dynamic stall formulations such as Goman-Khrabrov [@goman1994state] and Beddoes-Leishman [@leishman1989semi] provide tractable causal ODEs for flow attachment state, while acoustic predictions of low-Mach fluctuating aerodynamic loads rely on Curle's analogy [@curle1955influence] and Ffowcs Williams-Hawkings (FWH) formulations. Recent robotics benchmarks compile real ornithopter mass, wingspan, flapping frequency, and power budgets [@gerdes2012review], yet few open-source packages unify causal dynamic stall, bidirectional spar FSI, Curle loading aeroacoustics, and strict blind-airfoil validation in a single zero-heavy-dependency Python CLI and SDK.

# Software design and capabilities

Lishu-OrnithoCore v2.1 (`ornithocore`) is organized into five clean modules with both a Python API and a unified command-line interface (`ornithocore`):

- **`ornithocore.core_2d`:** Implements the causal 2D Goman-Khrabrov dynamic stall solver (`eval_airfoil_dynamic_stall_v15`) and the pure-geometry ornithopter lift, induced/profile/inertial power, and resonant spring auditor (`predict_ornithopter_power_and_lift_v15`).
- **`ornithocore.fsi_2d`:** Models bidirectional 2D aeroelastic wing torsion (`AeroelasticWingSpec2D`, `BidirectionalFSIWing2D`) and executes automated spar torsional stiffness ($GJ$) sweeps (`sweep_spar_gj_2d`) to detect flutter boundaries and passive twist behavior.
- **`ornithocore.acoustics_2d`:** Computes 500 Hz Curle compact-dipole aerodynamic loading pressure and linear OASPL (`compute_curle_acoustics_2d`), IEC 61672 A-weighting (`iec_a_weighting_db`), a BPM-scaled broadband aero self-noise floor (`estimate_broadband_self_noise_dba`), and tandem-wing phase cancellation (`demo_tandem_phase_acoustics`), while explicitly reporting excluded mechanical noise sources.
- **`ornithocore.airframes`:** Provides a reference zoo of built-in bio-inspired airframes (`AIRFRAME_ZOO`, `list_airframes`) for immediate exploration.
- **`ornithocore.datasets` & `ornithocore.validate`:** Downloads open Zenodo wind-tunnel and ornithopter datasets on demand (`ornithocore fetch-data`) and executes full zero-leakage validation (`ornithocore validate`).

# Empirical verification

Lishu-OrnithoCore v2.1 has been validated on two public empirical benchmarks without data leakage:

1. **430 real wind-tunnel dynamic stall runs (80 calibration + 350 strictly unseen blind runs):** On four completely held-out airfoil families where quasi-steady BEM yields poor or negative $R^2$, the open-source white-box Goman-Khrabrov kernel achieves $R^2 = +0.5891$ on Glasgow NACA 0030 (`218` blind runs, vs. `+0.2053` BEM), $R^2 = +0.7341$ on CENER NACA 64418 (`22` blind runs, vs. `-0.4541` BEM), $R^2 = +0.5668$ on NREL LS(1)-0417MOD (`60` blind runs, vs. `-2.3302` BEM), and $R^2 = +0.3416$ on thick laminar NREL S809 (`50` blind runs, vs. `-0.1216` BEM), alongside $R^2 = +0.9825$ on Glasgow NACA 0015.
2. **Global built ornithopter audit (`0.8 g – 1,000 g`, pure geometry only):** Across `71` built ornithopters, Lishu-OrnithoCore achieves $\log_{10} R^2 = 0.7414$ on lift-versus-weight and $\log_{10} R^2 = 0.8791$ on total electrical power (`n = 28`), predicting **89.3% (25/28)** of real aircraft within a factor of `2×` (`100.0%` in the `50–250 g` class).
3. **500 Hz Curle tandem loading cancellation:** Demonstrates that a `90°` tandem flapping phase lag reduces unweighted low-frequency Curle loading OASPL by **`-5.86 dB`** (`65.19 → 59.33 dB` at `1 m`), whereas a `180°` phase lag reduces vertical lift ripple by **`-70.8%`** (`2.662 → 0.778 N`), with broadband aerodynamic self-noise (`~32 dBA` at `1 m`) and unmodeled drivetrain acoustics explicitly separated.

Automated unit tests (`tests/test_ornithocore.py`) and GitHub Actions CI verify aerodynamic causality, FSI flutter sweeps, Curle acoustics scope, and airframe power scaling on every commit.

# Acknowledgements

The author acknowledges the open wind-tunnel dynamic stall and ornithopter benchmark contributors on Zenodo whose publicly archived measurements enable rigorous blind validation.

# References
