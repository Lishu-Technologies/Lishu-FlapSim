"""Lishu-FlapSim Community Edition v2.0 (AGPL-3.0 / Commercial Dual-License)."""
from flapsim.acoustics_2d import compute_curle_acoustics_2d, demo_tandem_phase_stealth, iec_a_weighting_db
from flapsim.airframes import AIRFRAME_ZOO, AirframeTemplate, list_airframes
from flapsim.core_2d import (
    eval_airfoil_dynamic_stall_v15,
    predict_ornithopter_power_and_lift_v15,
)
from flapsim.datasets import fetch_zenodo_benchmarks, resolve_dataset_root
from flapsim.fsi_2d import AeroelasticWingSpec2D, BidirectionalFSIWing2D, sweep_spar_gj_2d

__version__ = "2.0.0"
__edition__ = "community-agpl"
__all__ = [
    "eval_airfoil_dynamic_stall_v15",
    "predict_ornithopter_power_and_lift_v15",
    "AeroelasticWingSpec2D",
    "BidirectionalFSIWing2D",
    "sweep_spar_gj_2d",
    "iec_a_weighting_db",
    "compute_curle_acoustics_2d",
    "demo_tandem_phase_stealth",
    "AIRFRAME_ZOO",
    "AirframeTemplate",
    "list_airframes",
    "fetch_zenodo_benchmarks",
    "resolve_dataset_root",
]
