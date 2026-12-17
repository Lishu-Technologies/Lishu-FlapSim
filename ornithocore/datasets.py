"""Runtime dataset resolver & Zenodo fetcher for Lishu-OrnithoCore open validation benchmarks.

External experimental datasets (including CC-BY-SA-4.0 wind-tunnel data) are NOT bundled inside
the Lishu-OrnithoCore Python package. Users download them directly from Zenodo at runtime via:
    ornithocore fetch-data
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import urllib.request


ZENODO_RECORDS = {
    "Z1_GRIFFIN_Ornithopter_Perching": {
        "record_id": "3929702",
        "doi": "10.5281/zenodo.3929702",
        "license": "CC-BY-4.0",
        "files": None,  # fetch all small files
    },
    "Z2_CENER_Unsteady_Airfoil_WT": {
        "record_id": "1135424",
        "doi": "10.5281/zenodo.1135424",
        "license": "CC-BY-SA-4.0",
        "files": ["data_ASCI.zip"],
    },
    "Z3_Ornithopter_Global_Survey_2026": {
        "record_id": "25057327",
        "doi": "10.5281/zenodo.25057327",
        "license": "CC-BY-4.0",
        "files": ["Survey_data.zip"],
    },
    "Z4_Ornithopter_Crosswind": {
        "record_id": "5016498",
        "doi": "10.5281/zenodo.5016498",
        "license": "CC0-1.0",
        "files": ["OrnithopterData.mat"],
    },
}


def default_cache_dir() -> Path:
    env = os.environ.get("ORNITHOCORE_DATA_DIR") or os.environ.get("FLAPSIM_DATA_DIR")
    if env:
        return Path(env)
    return Path.home() / ".cache" / "lishu-ornithocore" / "datasets"


def resolve_dataset_root(explicit_dir: str | Path | None = None) -> Path:
    """Locate downloaded open benchmark datasets cleanly with zero hardcoded machine paths."""
    candidates: list[Path] = []
    if explicit_dir:
        candidates.append(Path(explicit_dir))
    env = os.environ.get("ORNITHOCORE_DATA_DIR") or os.environ.get("FLAPSIM_DATA_DIR")
    if env:
        candidates.append(Path(env))
    candidates.append(default_cache_dir())
    candidates.append(Path.home() / ".cache" / "lishu-flapsim" / "datasets")
    cwd = Path.cwd()
    candidates.append(cwd / "external_datasets")
    candidates.append(cwd.parent / "Lishu_FlapSim_Benchmarks" / "external_datasets")
    pkg_root = Path(__file__).resolve().parent.parent
    candidates.append(pkg_root / "external_datasets")
    candidates.append(pkg_root.parent / "Lishu_FlapSim_Benchmarks" / "external_datasets")
    # Archived sibling layout support
    candidates.append(pkg_root.parent / "02_外部真实风洞与真机验真台架" / "external_datasets")

    for c in candidates:
        if (c / "Z2_CENER_Unsteady_Airfoil_WT" / "data_ASCI.zip").exists() or (
            c / "Z3_Ornithopter_Global_Survey_2026" / "Survey_data.zip"
        ).exists():
            return c
    return default_cache_dir()


def fetch_zenodo_benchmarks(dest_dir: str | Path | None = None, only: list[str] | None = None) -> Path:
    """Download open validation datasets directly from Zenodo (respecting upstream licenses)."""
    root = Path(dest_dir) if dest_dir else default_cache_dir()
    root.mkdir(parents=True, exist_ok=True)
    print(f"Downloading open Zenodo validation datasets into: {root}")
    print("Note: Upstream dataset licenses apply independently (CC-BY-4.0 / CC-BY-SA-4.0 / CC0-1.0).")

    for name, spec in ZENODO_RECORDS.items():
        if only and name not in only:
            continue
        sub = root / name
        sub.mkdir(parents=True, exist_ok=True)
        api_url = f"https://zenodo.org/api/records/{spec['record_id']}"
        print(f"\n[{name}] DOI {spec['doi']} ({spec['license']})")
        req = urllib.request.Request(api_url, headers={"User-Agent": "Lishu-OrnithoCore/2.1"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            meta = json.loads(resp.read().decode("utf-8"))
        (sub / "_metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")

        wanted = set(spec["files"]) if spec["files"] else None
        for fobj in meta.get("files", []):
            fname = fobj["key"]
            if wanted is not None and fname not in wanted:
                continue
            target = sub / fname
            if target.exists() and target.stat().st_size == int(fobj.get("size", -1)):
                print(f"  [SKIP] {fname} (already cached, {target.stat().st_size / 1e6:.2f} MB)")
                continue
            dl_url = fobj["links"]["self"]
            print(f"  [GET ] {fname} ({int(fobj.get('size', 0)) / 1e6:.2f} MB) ...")
            urllib.request.urlretrieve(dl_url, str(target))
            print(f"  [OK  ] Saved -> {target}")

    print(f"\nDone. Run `ornithocore validate --data-dir \"{root}\"` to execute open benchmarks.")
    return root
