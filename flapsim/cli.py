"""Command-Line Interface for Lishu-FlapSim Community Edition (`flapsim`)."""
from __future__ import annotations

import argparse
import json

from flapsim.airframes import list_airframes
from flapsim.core_2d import predict_ornithopter_power_and_lift_v15
from flapsim.datasets import fetch_zenodo_benchmarks
from flapsim.validate import run_community_validations


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="flapsim",
        description="Lishu-FlapSim Community v1.5 (AGPL-3.0): Causal 2D Dynamic Stall & Ornithopter Design Auditor",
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

    p_fetch = sub.add_parser("fetch-data", help="Download open Zenodo wind-tunnel & ornithopter validation datasets")
    p_fetch.add_argument("--dest", type=str, default=None, help="Target directory (default: ~/.cache/lishu-flapsim/datasets)")

    p_val = sub.add_parser("validate", help="Run open validation (80 in-sample + 350 blind held-out WT + 71/28 airframes)")
    p_val.add_argument("--out", type=str, default="./flapsim_community_acceptance.json", help="Output JSON path")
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
    elif args.cmd == "fetch-data":
        fetch_zenodo_benchmarks(dest_dir=args.dest)
    elif args.cmd == "validate":
        run_community_validations(save_json_path=args.out, data_dir=args.data_dir)


if __name__ == "__main__":
    main()
