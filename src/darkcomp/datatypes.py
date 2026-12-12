"""Data contracts shared across the package (PROJECT_SPEC.md section 6.3).

Kept outside io/ so that the pure maths in orbit/ and mass/ does not import the
archive layer. io/epoch.py (Step 4) builds EpochData from raw DataLink files.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

_ARRAY_FIELDS = (
    "t", "w", "sigma_w", "psi", "plx_factor", "transit_id", "ccd", "used_by_agis", "used_by_nss",
)


@dataclass(frozen=True)
class EpochData:
    source_id: int
    t: np.ndarray  # Julian yr since J2017.5 TCB, shape (N,)
    w: np.ndarray  # mas, AL position relative to (ra0, dec0)
    sigma_w: np.ndarray  # mas, catalogue AL uncertainty
    psi: np.ndarray  # rad, scan angle
    plx_factor: np.ndarray  # AL parallax factor
    transit_id: np.ndarray  # int64
    ccd: np.ndarray  # int, -1 if transit-averaged
    used_by_agis: np.ndarray  # bool
    used_by_nss: np.ndarray  # bool, from nss_epoch_flags (all True if unknown)
    ra0: float  # deg
    dec0: float  # deg
    mode: str  # "ccd" or "transit"

    def __post_init__(self):
        n = len(self.t)
        bad = [f for f in _ARRAY_FIELDS if np.shape(getattr(self, f)) != (n,)]
        if bad:
            raise ValueError(f"EpochData arrays must all have shape ({n},): {bad}")
        if self.mode not in ("ccd", "transit"):
            raise ValueError(f"mode must be 'ccd' or 'transit', got {self.mode!r}")

    @property
    def n_obs(self) -> int:
        return len(self.t)
