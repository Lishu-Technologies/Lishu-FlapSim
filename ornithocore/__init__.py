"""Lishu-OrnithoCore Community Edition v2.1 (AGPL-3.0 / Commercial Dual-License)."""
from ornithocore.acoustics_2d import (
    EXCLUDED_ACOUSTIC_SOURCES,
    compute_curle_acoustics_2d,
    demo_tandem_phase_acoustics,
    demo_tandem_phase_stealth,
    estimate_broadband_self_noise_dba,
    iec_a_weighting_db,
)
from ornithocore.airframes import AIRFRAME_ZOO, AirframeTemplate, list_airframes
from ornithocore.core_2d import (
    eval_airfoil_dynamic_stall_v15,
    predict_ornithopter_power_and_lift_v15,
)
from ornithocore.datasets import fetch_zenodo_benchmarks, resolve_dataset_root
from ornithocore.fsi_2d import AeroelasticWingSpec2D, BidirectionalFSIWing2D, sweep_spar_gj_2d

__version__ = "2.1.0"
__edition__ = "community-agpl"
__all__ = [
    "eval_airfoil_dynamic_stall_v15",
    "predict_ornithopter_power_and_lift_v15",
    "AeroelasticWingSpec2D",
    "BidirectionalFSIWing2D",
    "sweep_spar_gj_2d",
    "EXCLUDED_ACOUSTIC_SOURCES",
    "iec_a_weighting_db",
    "estimate_broadband_self_noise_dba",
    "compute_curle_acoustics_2d",
    "demo_tandem_phase_acoustics",
    "demo_tandem_phase_stealth",
    "AIRFRAME_ZOO",
    "AirframeTemplate",
    "list_airframes",
    "fetch_zenodo_benchmarks",
    "resolve_dataset_root",
]
