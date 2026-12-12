"""Along-scan observation model: design matrix and predicted w.

Implements PROJECT_SPEC.md section 5.3:

    w_k = da*0 sin psi + dd0 cos psi + plx f_k + mua* t sin psi + mud t cos psi
          + (B X + G Y) sin psi + (A X + F Y) cos psi

    theta = [da*0, dd0, plx, mua*, mud, A, B, F, G]
    x_k   = [sin psi, cos psi, f_k, t sin psi, t cos psi, X cos psi, X sin psi, Y cos psi, Y sin psi]

The single-star model is the first 5 columns. The sign and orientation of psi are
confirmed by the Step 4 (five-parameter) and Step 5 (orbit) reproduction tests.

For P -> infinity the orbit columns become constant / linear in t and the matrix is
rank deficient; `condition_number` measures that so a caller can flag it against a
threshold from settings.yaml. Nothing here raises on degenerate input.
"""

from __future__ import annotations

import numpy as np

from darkcomp.datatypes import EpochData
from darkcomp.orbit.kepler import kepler_xy

SINGLE_PARAMS = ("ra_offset", "dec_offset", "parallax", "pmra", "pmdec")
ORBIT_PARAMS = SINGLE_PARAMS + ("A", "B", "F", "G")


def design_matrix(ep: EpochData, P=None, e=None, Tp=None) -> np.ndarray:
    """(N, 5) single-star matrix if P is None, else (N, 9) with the orbit columns."""
    sp, cp = np.sin(ep.psi), np.cos(ep.psi)
    t = ep.t
    cols = [sp, cp, ep.plx_factor, t * sp, t * cp]
    if P is not None:
        if e is None or Tp is None:
            raise ValueError("P, e and Tp must be given together")
        X, Y = kepler_xy(t, P, e, Tp)
        cols += [X * cp, X * sp, Y * cp, Y * sp]
    return np.column_stack(cols)


def predict_w(ep: EpochData, theta, P=None, e=None, Tp=None) -> np.ndarray:
    """Model along-scan positions (mas) for parameters theta (order as above)."""
    return design_matrix(ep, P, e, Tp) @ np.asarray(theta, dtype=float)


def condition_number(X: np.ndarray, sigma: np.ndarray) -> float:
    """2-norm condition number of the whitened design matrix X / sigma (inf if singular)."""
    s = np.linalg.svd(X / np.asarray(sigma)[:, None], compute_uv=False)
    return float(s[0] / s[-1]) if s[-1] > 0 else float("inf")
