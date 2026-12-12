"""Kepler's equation and the reduced orbit coordinates X, Y.

Implements PROJECT_SPEC.md section 5.1:

    M = 2 pi (t - Tp) / P
    M = E - e sin E          (solved for E by vectorised Newton iteration)
    X = cos E - e
    Y = sqrt(1 - e^2) sin E

Times t, Tp and the period P share one unit (Julian years since J2017.5 inside
the package, section 4). All functions are pure.
"""

from __future__ import annotations

import numpy as np

# Numerical constants fixed by spec section 5.1 (not science thresholds).
KEPLER_TOL = 1e-12  # stop when |dE| < KEPLER_TOL
KEPLER_MAX_ITER = 50
HIGH_E_START = 0.8  # for e > HIGH_E_START start Newton at E0 = pi

TWO_PI = 2.0 * np.pi


def solve_kepler(M: np.ndarray, e: float | np.ndarray) -> np.ndarray:
    """Solve M = E - e sin E for the eccentric anomaly E (radians).

    M is wrapped into [0, 2 pi) first, so the returned E is also in [0, 2 pi).
    `e` may be a scalar or an array that broadcasts against M.
    Raises ValueError for e outside [0, 1) and RuntimeError if Newton does not
    converge in KEPLER_MAX_ITER steps (never expected for e < 1).
    """
    M = np.mod(np.asarray(M, dtype=float), TWO_PI)
    e = np.asarray(e, dtype=float)
    if np.any(~np.isfinite(e)) or np.any(e < 0.0) or np.any(e >= 1.0):
        raise ValueError("eccentricity must satisfy 0 <= e < 1")
    M, e = np.broadcast_arrays(M, e)

    E = np.where(e > HIGH_E_START, np.pi, M + e * np.sin(M))
    for _ in range(KEPLER_MAX_ITER):
        dE = (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
        E = E - dE
        if np.all(np.abs(dE) < KEPLER_TOL):
            return E
    raise RuntimeError("Kepler solver did not converge")


def mean_anomaly(t: np.ndarray, P: float, Tp: float) -> np.ndarray:
    """M = 2 pi (t - Tp) / P, not wrapped."""
    return TWO_PI * (np.asarray(t, dtype=float) - Tp) / P


def kepler_xy(t: np.ndarray, P: float, e: float, Tp: float) -> tuple[np.ndarray, np.ndarray]:
    """Reduced orbit coordinates X = cos E - e, Y = sqrt(1 - e^2) sin E at times t."""
    E = solve_kepler(mean_anomaly(t, P, Tp), e)
    X = np.cos(E) - e
    Y = np.sqrt(1.0 - e * e) * np.sin(E)
    return X, Y
