"""Command-Line Interface for Lishu-OrnithoCore Community Edition v2.1 (`ornithocore`)."""
from __future__ import annotations

import argparse
import json

from ornithocore.acoustics_2d import demo_tandem_phase_acoustics
from ornithocore.airframes import list_airframes
from ornithocore.core_2d import predict_ornithopter_power_and_lift_v15
from ornithocore.datasets import fetch_zenodo_benchmarks
from ornithocore.fsi_2d import sweep_spar_gj_2d
from ornithocore.validate import run_community_validations


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="ornithocore",
        description="Lishu-OrnithoCore Community v2.1 (AGPL-3.0): Causal 2D Dynamic Stall, FSI, Curle Acoustics & Design Auditor",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("zoo", help="List reference ornithopter airframes and open validation benchmarks")

    p_aud = sub.add_parser("audit-airframe", help="Physics-complete lift, electrical power & resonant spring auditor")
    p_aud.add_argument("--mass", type=float, required=True, help="Total mass in grams")
    p_aud.add_argument("--span", type=float, required=True, help="Total wingspan in mm")
    p_aud.add_argument("--hz", type=float, required=True, help="Flapping frequency in Hz")
    p_aud.add_argument("--speed", type=float, default=None, help="Forward cruise speed in m/s (omit for hover)")
    p_aud.add_argument("--ar", type=float, default=5.1, help="Wing aspect ratio (default: 5.1)")
    p_aud.add_argument("--resonant", action="store_true", help="Enable tuned torsion spring inertial recovery")

    p_fsi = sub.add_parser("fsi-sweep", help="2D causal aeroelastic spar-GJ sweep & torsional flutter check")
    p_fsi.add_argument("--span", type=float, default=0.80, help="Wingspan in meters (default: 0.80)")
    p_fsi.add_argument("--chord", type=float, default=0.13, help="Mean chord in meters (default: 0.13)")
    p_fsi.add_argument("--hz", type=float, default=8.0, help="Flapping frequency in Hz (default: 8.0)")
    p_fsi.add_argument("--speed", type=float, default=6.5, help="Cruise speed in m/s (default: 6.5)")

    p_ac = sub.add_parser("acoustics-demo", help="500 Hz Curle dipole tandem phase-cancellation loading acoustics demo")
    p_ac.add_argument("--hz", type=float, default=10.0, help="Flapping frequency in Hz (default: 10.0)")

    p_fetch = sub.add_parser("fetch-data", help="Download open Zenodo wind-tunnel & ornithopter validation datasets")
    p_fetch.add_argument("--dest", type=str, default=None, help="Target directory (default: ~/.cache/lishu-ornithocore/datasets)")

    p_val = sub.add_parser("validate", help="Run open validation (80 in-sample + 350 blind held-out WT + 71/28 airframes)")
    p_val.add_argument("--out", type=str, default="./ornithocore_community_acceptance.json", help="Output JSON path")
    p_val.add_argument("--data-dir", type=str, default=None, help="Path to downloaded Zenodo datasets directory")

    args = parser.parse_args()
    if args.cmd == "zoo":
        print(f"{'ID':18s} | {'Category':25s} | {'Mass(g)':>7s} | {'Span(mm)':>8s} | {'Hz':>5s} | Name")
        print("-" * 102)
        for a in list_airframes():
            print(f"{a.id:18s} | {a.category:25s} | {a.mass_g:7.1f} | {a.span_mm:8.0f} | {a.wingbeat_hz:5.1f} | {a.name}")
    elif args.cmd == "audit-airframe":
        res = predict_ornithopter_power_and_lift_v15(
            mass_g=args.mass, span_mm=args.span, f_hz=args.hz,
            speed_mps=args.speed, aspect_ratio=args.ar, is_resonant_spring=args.resonant,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
    elif args.cmd == "fsi-sweep":
        print(json.dumps(sweep_spar_gj_2d(span_m=args.span, chord_m=args.chord, f_hz=args.hz, v_cruise_mps=args.speed), indent=2, ensure_ascii=False))
    elif args.cmd == "acoustics-demo":
        print(json.dumps(demo_tandem_phase_acoustics(f_hz=args.hz), indent=2, ensure_ascii=False))
    elif args.cmd == "fetch-data":
        fetch_zenodo_benchmarks(dest_dir=args.dest)
    elif args.cmd == "validate":
        run_community_validations(save_json_path=args.out, data_dir=args.data_dir)


if __name__ == "__main__":
    main()
