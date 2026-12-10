"""Load config/settings.yaml and config/columns.yaml.

Plain dicts, no classes: every script calls load_settings() / load_columns() once and passes
the dicts down (spec section 0.7).
"""

from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = REPO_ROOT / "config"


def _load(name: str) -> dict:
    with open(CONFIG_DIR / name, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def load_settings() -> dict:
    return _load("settings.yaml")


def load_columns() -> dict:
    return _load("columns.yaml")


def repo_path(rel: str) -> Path:
    """Resolve a path from settings.yaml (relative to the repo root)."""
    return REPO_ROOT / rel
