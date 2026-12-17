"""Lishu-OrnithoCore Community v2.1: Open 500 Hz Curle / FWH Compact-Dipole Aeroacoustics (Pure NumPy).

Computes:
  1. Exact unweighted Curle (1955) compact-dipole aerodynamic loading OASPL (dB re 20 uPa)
     from unsteady lift & thrust time derivatives:
         p'(t) = (1 / (4*pi*c0*R)) * (r_hat · dF/dt)
  2. Transparent IEC 61672-1 A-weighted loading-only component (explicitly noting that
     10-20 Hz fundamental loading tones are attenuated by 50-70 dB under A-weighting).
  3. Order-of-magnitude low-Re aerodynamic broadband trailing-edge/vortex self-noise floor
     (BPM U^5 scaling) so aero-only dBA never reports physically absurd negative-dBA artifacts.
  4. Explicit exclusion notice: brushless motor electromagnetic whine, gearbox mesh tones
     (1-8 kHz), and wing-membrane flutter slap are NOT modeled here.
"""

from __future__ import annotations

import math
import numpy as np

C0_MPS = 343.0
P_REF_PA = 20.0e-6

EXCLUDED_ACOUSTIC_SOURCES = [
    "brushless_motor_electromagnetic_whine",
    "gearbox_mesh_tones_1_8kHz",
    "wing_membrane_flutter_slap",
]


def iec_a_weighting_db(freq_hz: np.ndarray) -> np.ndarray:
    """Exact IEC 61672-1 A-weighting response in dB."""
    f = np.maximum(np.asarray(freq_hz, dtype=np.float64), 1.0)
    f2 = f * f
    num = (12194.0 ** 2) * (f2 ** 2)
    den = (
        (f2 + 20.6 ** 2)
        * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2))
        * (f2 + 12194.0 ** 2)
    )
    ra = num / np.maximum(den, 1e-30)
    return 20.0 * np.log10(np.maximum(ra, 1e-30)) + 2.00


def estimate_broadband_self_noise_dba(
    tip_speed_mps: float = 12.0,
    wing_area_m2: float = 0.16,
    observer_dist_m: float = 1.0,
) -> float:
    """Order-of-magnitude low-Re aerodynamic broadband trailing-edge/vortex self-noise (dBA)."""
    u = max(float(tip_speed_mps), 1.0)
    s = max(float(wing_area_m2), 1e-3)
    r = max(float(observer_dist_m), 0.1)
    return 32.0 + 50.0 * math.log10(u / 12.0) + 10.0 * math.log10(s / 0.16) - 20.0 * math.log10(r)


def compute_curle_acoustics_2d(
    fz_N: np.ndarray,
    fx_N: np.ndarray,
    dt: float = 0.002,
    observer_dist_m: float = 1.0,
    elevation_deg: float = 45.0,
    tip_speed_mps: float = 12.0,
    wing_area_m2: float = 0.16,
) -> dict:
    """Compute unweighted Curle loading OASPL (dB), loading-only dBA, and aero-total estimated dBA."""
    fz = np.asarray(fz_N, dtype=np.float64)
    fx = np.asarray(fx_N, dtype=np.float64)
    dfz_dt = np.gradient(fz, dt)
    dfx_dt = np.gradient(fx, dt)

    el = math.radians(elevation_deg)
    p_pa = (math.sin(el) * dfz_dt + math.cos(el) * dfx_dt) / (4.0 * math.pi * C0_MPS * max(observer_dist_m, 0.1))
    p_pa = p_pa - np.mean(p_pa)

    p_rms = float(np.sqrt(np.mean(p_pa ** 2)) + 1e-12)
    oaspl_db = float(20.0 * math.log10(p_rms / P_REF_PA))

    n = len(p_pa)
    win = np.hanning(n)
    win_norm = math.sqrt(float(np.mean(win ** 2)))
    spec = np.fft.rfft(p_pa * win) / (n * win_norm)
    freqs = np.fft.rfftfreq(n, d=dt)
    psd = np.abs(spec) ** 2
    if n > 2:
        psd[1:-1] *= 2.0
    a_w_lin = 10.0 ** (iec_a_weighting_db(freqs) / 10.0)
    p_rms_a = float(math.sqrt(max(float(np.sum(psd * a_w_lin)), 1e-24)))
    loading_only_dba = float(20.0 * math.log10(p_rms_a / P_REF_PA))

    bb_1m_dba = estimate_broadband_self_noise_dba(
        tip_speed_mps=tip_speed_mps,
        wing_area_m2=wing_area_m2,
        observer_dist_m=observer_dist_m,
    )
    aero_total_1m_dba = float(
        10.0 * math.log10(10.0 ** (loading_only_dba / 10.0) + 10.0 ** (bb_1m_dba / 10.0))
    )
    peak_hz = float(freqs[int(np.argmax(psd[1:])) + 1]) if len(freqs) > 2 else 0.0

    return {
        "observer_dist_m": observer_dist_m,
        "p_rms_pa": round(p_rms, 6),
        "loading_oaspl_1m_db": round(oaspl_db, 2),
        "loading_only_1m_dba": round(loading_only_dba, 2),
        "broadband_aero_est_1m_dba": round(bb_1m_dba, 2),
        "aero_total_est_1m_dba": round(aero_total_1m_dba, 2),
        "aero_total_est_10m_dba": round(aero_total_1m_dba - 20.0, 2),
        "peak_tone_hz": round(peak_hz, 2),
        "excluded_sources": list(EXCLUDED_ACOUSTIC_SOURCES),
        "scope_note": (
            "Aerodynamic loading (exact Curle dipole) + estimated broadband wing self-noise only; "
            "real geared ornithopter SPL is typically dominated by motor/gearbox tones (1-8 kHz)."
        ),
    }


def demo_tandem_phase_acoustics(f_hz: float = 10.0, dt: float = 0.002) -> dict:
    """Compare 0 deg (in-phase) vs 90 deg (2nd-harmonic cancellation) vs 180 deg (1st-harmonic cancellation)."""
    t = np.arange(500) * dt
    w = 2.0 * math.pi * f_hz
    fz_f = 2.2 + 1.8 * np.sin(w * t) + 0.55 * np.sin(2.0 * w * t + 0.4)
    fx_f = 0.4 + 0.5 * np.cos(2.0 * w * t)
    res = {}
    for ph_deg in (0, 90, 180):
        ph = math.radians(ph_deg)
        fz_h = 2.2 + 1.8 * np.sin(w * t - ph) + 0.55 * np.sin(2.0 * (w * t - ph) + 0.4)
        fx_h = 0.4 + 0.5 * np.cos(2.0 * (w * t - ph))
        ac = compute_curle_acoustics_2d(fz_f + fz_h, fx_f + fx_h, dt=dt, observer_dist_m=1.0)
        ac["lift_ripple_std_N"] = round(float(np.std(fz_f + fz_h)), 3)
        res[f"phase_{ph_deg}deg"] = ac
    res["loading_oaspl_reduction_90_vs_0_db"] = round(
        res["phase_0deg"]["loading_oaspl_1m_db"] - res["phase_90deg"]["loading_oaspl_1m_db"], 2
    )
    res["loading_oaspl_reduction_180_vs_0_db"] = round(
        res["phase_0deg"]["loading_oaspl_1m_db"] - res["phase_180deg"]["loading_oaspl_1m_db"], 2
    )
    res["ripple_reduction_180_vs_0_pct"] = round(
        100.0 * (1.0 - res["phase_180deg"]["lift_ripple_std_N"] / max(res["phase_0deg"]["lift_ripple_std_N"], 1e-6)), 1
    )
    return res


# Backward-compatible alias
demo_tandem_phase_stealth = demo_tandem_phase_acoustics
