"""Lishu-OrnithoCore Community Validation Runner (Open Benchmarks: Suite 1A/1B + Suite 2).

Scientific Rigor Standards:
  - Suite 1A (In-Sample Calibration, 80 runs): Glasgow NACA 0015 + NREL NACA 4415.
  - Suite 1B (Strictly Frozen Blind Held-Out, 350 runs across 4 UNSEEN airfoils):
    Glasgow NACA 0030, CENER NACA 64418, NREL LS(1)-0417MOD, NREL S809 vs Quasi-Steady BEM.
  - Suite 2 (In-Sample Calibrated Pure-Geometry Scaling Law, ZERO platform-name peeking):
    71/28 real built ornithopters (Zenodo 25057327) with mass-stratified audit.

Note: 3D 500 Hz MuJoCo closed-loop verification (Suite 3) and 6-DOF Cross-Flow Coanda Manta
control verification (Suite 4) are part of the closed-source `Lishu-OrnithoCore Pro` edition.
"""
from __future__ import annotations

import io
import json
from pathlib import Path
import time
import zipfile

import numpy as np
import pandas as pd

from ornithocore.core_2d import (
    eval_airfoil_dynamic_stall_v15,
    predict_ornithopter_power_and_lift_v15,
)
from ornithocore.datasets import resolve_dataset_root


def _r2_rmse(yt: np.ndarray, yp: np.ndarray) -> tuple[float, float]:
    m = np.isfinite(yt) & np.isfinite(yp)
    yt, yp = yt[m], yp[m]
    ss_res = float(np.sum((yt - yp) ** 2))
    ss_tot = float(np.sum((yt - np.mean(yt)) ** 2) + 1e-12)
    return 1.0 - ss_res / ss_tot, float(np.sqrt(ss_res / max(len(yt), 1)))


def _loop_area(aoa: np.ndarray, cl: np.ndarray) -> float:
    return float(0.5 * abs(np.sum(aoa[:-1] * cl[1:] - aoa[1:] * cl[:-1])))


def _eval_wt_group(zf: zipfile.ZipFile, prefix: str, cl0: float, slope: float, stall_deg: float, max_runs: int | None, step_us: list[float]) -> dict:
    files = sorted([n for n in zf.namelist() if n.startswith(prefix) and not n.endswith("/")])
    recs_gk, recs_qs = [], []
    for fn in files:
        try:
            df = pd.read_csv(io.StringIO(zf.read(fn).decode("utf-8", errors="ignore")), sep=r"\s+", comment="#")
            if not {"Time", "AoA", "Cl"}.issubset(df.columns):
                continue
            t = pd.to_numeric(df["Time"], errors="coerce").to_numpy()
            aoa = pd.to_numeric(df["AoA"], errors="coerce").to_numpy()
            cl = pd.to_numeric(df["Cl"], errors="coerce").to_numpy()
            v = np.isfinite(t) & np.isfinite(aoa) & np.isfinite(cl)
            t, aoa, cl = t[v], aoa[v], cl[v]
            if len(t) < 40 or (np.max(aoa) - np.min(aoa)) < 10.0 or (t[-1] - t[0]) < 0.15 or np.max(aoa) > 35.0:
                continue
            ac = aoa - np.mean(aoa)
            f_osc = max(0.3, (np.sum(np.diff(np.sign(ac)) != 0) / 2.0) / max(t[-1] - t[0], 1e-3))
            ts = time.perf_counter()
            pred = eval_airfoil_dynamic_stall_v15(t, aoa, cl0=cl0, cl_slope=slope, aoa_stall_deg=stall_deg, f_osc_hz=f_osc)
            step_us.append((time.perf_counter() - ts) * 1e6 / len(t))
            a_rad = np.radians(aoa)
            qs = np.where(np.abs(aoa) <= stall_deg, cl0 + slope * np.sin(a_rad), 1.15 * np.sin(2.0 * a_rad))
            r2, rmse = _r2_rmse(cl, pred)
            r2q, rmseq = _r2_rmse(cl, qs)
            atr = _loop_area(aoa, cl)
            if np.isfinite(r2) and atr > 0.5:
                recs_gk.append((r2, rmse, _loop_area(aoa, pred) / atr))
                recs_qs.append((r2q, rmseq))
                if max_runs is not None and len(recs_gk) >= max_runs:
                    break
        except Exception:
            continue
    a_gk = np.array(recs_gk)
    a_qs = np.array(recs_qs)
    return {
        "runs": len(recs_gk),
        "gk_median_R2": round(float(np.median(a_gk[:, 0])), 4),
        "gk_median_RMSE": round(float(np.median(a_gk[:, 1])), 4),
        "gk_hysteresis_ratio": round(float(np.median(a_gk[:, 2])), 3),
        "qs_bem_median_R2": round(float(np.median(a_qs[:, 0])), 4),
        "qs_bem_median_RMSE": round(float(np.median(a_qs[:, 1])), 4),
        "r2_gain_vs_qs_bem": round(float(np.median(a_gk[:, 0]) - np.median(a_qs[:, 0])), 4),
    }


def validate_suite1_wind_tunnel(data_dir: Path) -> dict:
    """Suite 1: In-Sample Calibration (80 runs) + Strictly Frozen Blind Held-Out (4 unseen airfoils, 350 runs)."""
    z2_path = data_dir / "Z2_CENER_Unsteady_Airfoil_WT" / "data_ASCI.zip"
    if not z2_path.exists():
        return {"status": "SKIPPED_RUN_FETCH_DATA", "hint": "Run `ornithocore fetch-data` to download Zenodo datasets.", "pass": False}

    step_us: list[float] = []
    in_sample = {}
    held_out = {}
    with zipfile.ZipFile(z2_path) as zf:
        for lab, prefix, cl0, slope, stall_deg in [
            ("GLASGOW_NACA0015", "data_ASCI/GLASGOW/NACA0015/", 0.00, 5.7, 13.5),
            ("NREL_NACA4415",    "data_ASCI/NREL/NACA4415/",    0.44, 5.5, 14.0),
        ]:
            in_sample[lab] = _eval_wt_group(zf, prefix, cl0, slope, stall_deg, max_runs=40, step_us=step_us)

        for lab, prefix, cl0 in [
            ("GLASGOW_NACA0030",  "data_ASCI/GLASGOW/NACA0030/",  0.00),
            ("CENER_NACA64418",   "data_ASCI/CENER/NACA64418/",   0.35),
            ("NREL_LS1_0417MOD",  "data_ASCI/NREL/LS(1)0417MOD/", 0.40),
            ("NREL_S809",         "data_ASCI/NREL/S809/",         0.14),
        ]:
            held_out[lab] = _eval_wt_group(zf, prefix, cl0, 5.6, 14.0, max_runs=None, step_us=step_us)

    ho_runs = sum(v["runs"] for v in held_out.values())
    ho_beats_qs = all(v["r2_gain_vs_qs_bem"] > 0.25 for v in held_out.values())
    ho_all_positive = all(v["gk_median_R2"] > 0.30 for v in held_out.values())
    ok = (
        in_sample["GLASGOW_NACA0015"]["gk_median_R2"] >= 0.95
        and in_sample["NREL_NACA4415"]["gk_median_R2"] >= 0.55
        and in_sample["NREL_NACA4415"]["r2_gain_vs_qs_bem"] >= 0.50
        and ho_runs >= 300
        and ho_beats_qs
        and ho_all_positive
    )
    return {
        "in_sample_calibration_80runs": in_sample,
        "blind_held_out_unseen_airfoils": held_out,
        "blind_held_out_total_runs": ho_runs,
        "per_step_us": round(float(np.mean(step_us)), 2),
        "pass": bool(ok),
    }


def validate_suite2_built_ornithopters(data_dir: Path) -> dict:
    """Suite 2: Pure Geometry-Only Power & Lift Scaling (ZERO platform-name peeking) + Mass-Stratified Audit."""
    z3_path = data_dir / "Z3_Ornithopter_Global_Survey_2026" / "Survey_data.zip"
    if not z3_path.exists():
        return {"status": "SKIPPED_RUN_FETCH_DATA", "hint": "Run `ornithocore fetch-data` to download Zenodo datasets.", "pass": False}
    with zipfile.ZipFile(z3_path) as zf:
        df = pd.read_csv(io.BytesIO(zf.read("Survey_data/configuration_observations.csv")))
    for c in ["mass_g", "span_mm", "wingbeat_hz", "speed_m_s", "power_W"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    vf = df.dropna(subset=["mass_g", "span_mm", "wingbeat_hz"])
    vf = vf[(vf["mass_g"] >= 0.5) & (vf["span_mm"] >= 40.0) & (vf["wingbeat_hz"] >= 1.0)]
    w_all, l_all, pm_all, pp_all, m_all = [], [], [], [], []
    for _, r in vf.iterrows():
        res = predict_ornithopter_power_and_lift_v15(
            mass_g=float(r["mass_g"]), span_mm=float(r["span_mm"]), f_hz=float(r["wingbeat_hz"]),
            speed_mps=float(r["speed_m_s"]) if np.isfinite(r["speed_m_s"]) else None,
            is_resonant_spring=False,
        )
        w_all.append(res["weight_N"])
        l_all.append(res["lift_capacity_N"])
        if np.isfinite(r["power_W"]) and float(r["power_W"]) > 0.2:
            pm_all.append(float(r["power_W"]))
            pp_all.append(res["P_electrical_total_W"])
            m_all.append(float(r["mass_g"]))

    r2_l, _ = _r2_rmse(np.log10(np.array(w_all)), np.log10(np.array(l_all)))
    pm_a, pp_a, m_a = np.array(pm_all), np.array(pp_all), np.array(m_all)
    r2_p, _ = _r2_rmse(np.log10(pm_a), np.log10(pp_a))
    rat = pp_a / pm_a
    w2x = float(np.mean((rat >= 0.5) & (rat <= 2.0)) * 100.0)

    strata = {}
    for lab, lo, hi in [("micro_0_50g", 0.0, 50.0), ("mid_50_250g", 50.0, 250.0), ("large_250_1500g", 250.0, 1500.0)]:
        msk = (m_a >= lo) & (m_a < hi)
        if np.any(msk):
            rb = rat[msk]
            strata[lab] = {
                "n": int(np.sum(msk)),
                "within_2x_pct": round(float(np.mean((rb >= 0.5) & (rb <= 2.0)) * 100.0), 1),
                "median_pred_over_meas": round(float(np.median(rb)), 2),
            }

    return {
        "evaluation_type": "in_sample_calibrated_pure_geometry_no_name_peeking",
        "n_lift": len(w_all),
        "lift_log10_R2": round(r2_l, 4),
        "n_power": len(pm_all),
        "power_log10_R2": round(r2_p, 4),
        "power_within_2x_pct": round(w2x, 1),
        "mass_stratified_audit": strata,
        "pass": bool((r2_l >= 0.70) and (r2_p >= 0.85) and (w2x >= 85.0)),
    }


def run_community_validations(save_json_path: str | None = None, data_dir: str | Path | None = None) -> dict:
    t0 = time.perf_counter()
    droot = resolve_dataset_root(data_dir)
    print("=" * 88)
    print("  LISHU-ORNITHOCORE v2.1 COMMUNITY · OPEN BENCHMARK & BLIND HELD-OUT VALIDATION")
    print(f"  Dataset root: {droot}")
    print("=" * 88)

    s1 = validate_suite1_wind_tunnel(droot)
    if s1.get("status"):
        print(f"[Suite 1: Real Wind-Tunnel Dynamic Stall]   {s1['status']} ({s1['hint']})")
    else:
        ins = s1["in_sample_calibration_80runs"]
        ho = s1["blind_held_out_unseen_airfoils"]
        print(f"[Suite 1A: In-Sample Calibration (80 runs)] PASS={s1['pass']} | NACA0015 R2={ins['GLASGOW_NACA0015']['gk_median_R2']} | NACA4415 R2={ins['NREL_NACA4415']['gk_median_R2']} (vs QS {ins['NREL_NACA4415']['qs_bem_median_R2']}) | {s1['per_step_us']} us/step")
        print(f"[Suite 1B: BLIND HELD-OUT ({s1['blind_held_out_total_runs']} runs, 4 unseen airfoils)]")
        for k, v in ho.items():
            print(f"    {k:18s} (n={v['runs']:3d}) | GK R2={v['gk_median_R2']:+.4f} (hyst={v['gk_hysteresis_ratio']:.3f}) vs QS_BEM R2={v['qs_bem_median_R2']:+.4f} (gain={v['r2_gain_vs_qs_bem']:+.4f})")

    s2 = validate_suite2_built_ornithopters(droot)
    if s2.get("status"):
        print(f"[Suite 2: Global Built Ornithopters]        {s2['status']} ({s2['hint']})")
    else:
        print(f"[Suite 2: Built Ornithopters (Pure Geom)]   PASS={s2['pass']} | Lift LogR2={s2['lift_log10_R2']} (n={s2['n_lift']}) | Power LogR2={s2['power_log10_R2']} ({s2['power_within_2x_pct']}% within 2x, n={s2['n_power']})")

    all_ok = all(x.get("pass", False) for x in (s1, s2))
    res = {
        "edition": "community-agpl",
        "version": "2.1.0",
        "all_pass": bool(all_ok),
        "suite1_wind_tunnel_dynamic_stall": s1,
        "suite2_global_built_ornithopters": s2,
        "total_runtime_s": round(time.perf_counter() - t0, 2),
    }
    if save_json_path:
        def _json_default(o):
            if isinstance(o, np.bool_):
                return bool(o)
            if isinstance(o, np.floating):
                return float(o)
            if isinstance(o, np.integer):
                return int(o)
            raise TypeError(f"Object of type {o.__class__.__name__} is not JSON serializable")
        out_p = Path(save_json_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        with out_p.open("w", encoding="utf-8") as f:
            json.dump(res, f, indent=2, ensure_ascii=False, default=_json_default)
        print(f"\nSaved validation report -> {out_p.resolve()} ({res['total_runtime_s']}s)")
    print(f"\n>>> COMMUNITY VALIDATION: {'ALL PASS' if all_ok else 'CHECK DETAILS'} <<<")
    return res
