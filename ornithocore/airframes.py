"""Lishu-FlapSim v1.5 Airframe Template Zoo (Original Commercial Templates + Open Validation References).

Note: Third-party airframe names listed under `open_validation_benchmark` (e.g., SmartBird, DelFly,
E-Flap, RoboFalcon, JT-fly) are trademarks or academic project names of their respective owners
and are cited solely for open academic benchmarking (no affiliation or endorsement).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AirframeTemplate:
    id: str
    name: str
    category: str             # "original_commercial" | "open_validation_benchmark"
    architecture: str         # "4-wing_tandem" | "2-wing_glider" | "crossflow_coanda_manta"
    mass_g: float
    span_mm: float
    wingbeat_hz: float
    cruise_speed_mps: float | None
    aspect_ratio: float
    is_resonant_spring: bool
    ref_measured_power_W: float | None
    source_citation: str


AIRFRAME_ZOO: dict[str, AirframeTemplate] = {
    # --- Original Lishu Commercial Airframes (Free to bundle & commercialize) ---
    "lishu_dragonfly": AirframeTemplate(
        id="lishu_dragonfly", name="Lishu-Dragonfly Plan A+ (4-Wing Tandem)",
        category="original_commercial", architecture="4-wing_tandem",
        mass_g=642.0, span_mm=1164.0, wingbeat_hz=10.2, cruise_speed_mps=4.2,
        aspect_ratio=6.0, is_resonant_spring=True, ref_measured_power_W=None,
        source_citation="Lishu Technologies Original (DWG-01, 500 Hz MuJoCo 13/13 PASS)",
    ),
    "lishu_swift": AirframeTemplate(
        id="lishu_swift", name="Lishu-Swift v1.1 (2-Wing Flapping-Gliding)",
        category="original_commercial", architecture="2-wing_glider",
        mass_g=580.0, span_mm=1316.0, wingbeat_hz=5.5, cruise_speed_mps=8.0,
        aspect_ratio=5.9, is_resonant_spring=True, ref_measured_power_W=None,
        source_citation="Lishu Technologies Original (DWG-02, 500 Hz MuJoCo 4/4 PASS + GRIFFIN Perch)",
    ),
    "lishu_manta": AirframeTemplate(
        id="lishu_manta", name="Lishu-Manta v1.5 (Conceptual Cross-Flow Coanda + Wave)",
        category="original_commercial", architecture="crossflow_coanda_manta",
        mass_g=1450.0, span_mm=1600.0, wingbeat_hz=0.0, cruise_speed_mps=7.0,
        aspect_ratio=3.05, is_resonant_spring=False, ref_measured_power_W=None,
        source_citation="Lishu Technologies Original Concept (DWG-03, Literature-aligned Kummer&Dang/Askari laws)",
    ),
    # --- Open Real-World Validation Benchmarks (Strictly for public accuracy validation!) ---
    "ref_smartbird": AirframeTemplate(
        id="ref_smartbird", name="SmartBird-Class Resonant Bird (Open Benchmark)",
        category="open_validation_benchmark", architecture="2-wing_glider",
        mass_g=480.0, span_mm=2000.0, wingbeat_hz=2.0, cruise_speed_mps=4.7,
        aspect_ratio=5.5, is_resonant_spring=True, ref_measured_power_W=18.0,
        source_citation="Zenodo 25057327 (2026 Global Ornithopter Survey)",
    ),
    "ref_eflap": AirframeTemplate(
        id="ref_eflap", name="E-Flap 1.5m High-Payload Ornithopter (GRIFFIN)",
        category="open_validation_benchmark", architecture="2-wing_glider",
        mass_g=510.0, span_mm=1500.0, wingbeat_hz=5.5, cruise_speed_mps=5.63,
        aspect_ratio=5.14, is_resonant_spring=False, ref_measured_power_W=50.0,
        source_citation="GRVC Seville IEEE RA-L / Zenodo 3929702 & 25057327",
    ),
    "ref_robofalcon": AirframeTemplate(
        id="ref_robofalcon", name="RoboFalcon 1.2m Avian Ornithopter",
        category="open_validation_benchmark", architecture="2-wing_glider",
        mass_g=600.0, span_mm=1200.0, wingbeat_hz=3.0, cruise_speed_mps=8.0,
        aspect_ratio=5.0, is_resonant_spring=False, ref_measured_power_W=50.0,
        source_citation="Zenodo 25057327 (2026 Global Ornithopter Survey)",
    ),
    "ref_jtfly": AirframeTemplate(
        id="ref_jtfly", name="JT-fly 35g Micro Flapper",
        category="open_validation_benchmark", architecture="4-wing_tandem",
        mass_g=35.4, span_mm=330.0, wingbeat_hz=20.9, cruise_speed_mps=5.0,
        aspect_ratio=4.6, is_resonant_spring=False, ref_measured_power_W=7.46,
        source_citation="Zenodo 25057327 (2026 Global Ornithopter Survey)",
    ),
    "ref_delfly_nimble": AirframeTemplate(
        id="ref_delfly_nimble", name="DelFly Nimble 28.2g Tailless Hoverer",
        category="open_validation_benchmark", architecture="4-wing_tandem",
        mass_g=28.2, span_mm=330.0, wingbeat_hz=17.0, cruise_speed_mps=None,
        aspect_ratio=4.5, is_resonant_spring=False, ref_measured_power_W=6.5,
        source_citation="Karasik et al. Science 2018 (TU Delft MAVLab)",
    ),
}


def list_airframes() -> list[AirframeTemplate]:
    return list(AIRFRAME_ZOO.values())
