"""Locate the raw UKPN data folder without hard-coding machine paths.

Resolution order:
1. Environment variable ``UKPN_DATA_DIR``.
2. ``ukpn_data_dir`` in ``configs/paths.yaml`` (git-ignored; see
   ``configs/paths.example.yaml``).
"""

import os
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
LOCAL_PATHS = REPO_ROOT / "configs" / "paths.yaml"


def ukpn_data_dir():
    value = os.environ.get("UKPN_DATA_DIR")
    if not value and LOCAL_PATHS.exists():
        with open(LOCAL_PATHS, encoding="utf-8") as f:
            value = (yaml.safe_load(f) or {}).get("ukpn_data_dir")
    if not value:
        raise RuntimeError(
            "UKPN data folder not set. Set UKPN_DATA_DIR or create "
            "configs/paths.yaml from configs/paths.example.yaml."
        )
    path = Path(value).expanduser()
    if not path.is_dir():
        raise FileNotFoundError(f"UKPN data folder does not exist: {path}")
    return path


def ukpn_file(name):
    path = ukpn_data_dir() / name
    if not path.is_file():
        raise FileNotFoundError(f"Missing UKPN file: {path}")
    return path
