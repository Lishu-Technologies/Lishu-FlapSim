"""Lishu-FlapSim Community Edition (AGPL-3.0 / Commercial Dual-License)."""
from flapsim.core_2d import (
    eval_airfoil_dynamic_stall_v15,
    predict_ornithopter_power_and_lift_v15,
)
from flapsim.airframes import AIRFRAME_ZOO, AirframeTemplate, list_airframes
from flapsim.datasets import fetch_zenodo_benchmarks, resolve_dataset_root

__version__ = "1.5.0"
__edition__ = "community-agpl"
__all__ = [
    "eval_airfoil_dynamic_stall_v15",
    "predict_ornithopter_power_and_lift_v15",
    "AIRFRAME_ZOO",
    "AirframeTemplate",
    "list_airframes",
    "fetch_zenodo_benchmarks",
    "resolve_dataset_root",
]
