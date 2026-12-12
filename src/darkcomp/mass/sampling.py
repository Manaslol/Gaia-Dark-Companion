"""Companion-mass posterior by sampling a Gaussian orbit solution.

Implements the Step 3 recipe (PROJECT_SPEC.md section 8, Step 3; maths of sections 5.2 and 5.7):
draw (plx, A, B, F, G, P) from the catalogue mean and covariance (correlations included),
convert each draw to a0 with the inverse Thiele-Innes relations (5.2), draw M1 from a normal
distribution, and solve f = (a0/plx)^3/P^2 = M2^3/(M1+M2)^2 for M2 (5.7). A dark companion
(flux ratio 0) is assumed, as in the mass function itself.

Draws with plx <= 0, M1 <= 0 or P <= 0 give M2 = NaN and are counted, never silently dropped.
"""

from __future__ import annotations

import numpy as np

from darkcomp.mass.mass_function import companion_mass, mass_function
from darkcomp.orbit.thiele_innes import ti_to_campbell

PARAMS = ("plx", "A", "B", "F", "G", "P")  # order of `mean` and `cov`; mas, mas x4, yr


def sample_m2(mean, cov, M1: float, M1_err: float, n: int, rng: np.random.Generator) -> dict:
    """Return draws {'plx', 'A', 'B', 'F', 'G', 'P', 'a0', 'inc', 'M1', 'f', 'M2'} (arrays of length n)."""
    mean = np.asarray(mean, dtype=float)
    cov = np.asarray(cov, dtype=float)
    if mean.shape != (len(PARAMS),) or cov.shape != (len(PARAMS),) * 2:
        raise ValueError(f"mean/cov must be ordered as {PARAMS}")
    x = rng.multivariate_normal(mean, cov, size=n, method="eigh")
    d = dict(zip(PARAMS, x.T))
    c = ti_to_campbell(d["A"], d["B"], d["F"], d["G"])
    d["a0"], d["inc"] = c["a0"], c["inc"]
    d["M1"] = rng.normal(M1, M1_err, n)
    ok = (d["plx"] > 0) & (d["P"] > 0)
    d["f"] = np.where(ok, mass_function(d["a0"], np.where(ok, d["plx"], 1.0), np.where(ok, d["P"], 1.0)), np.nan)
    d["M2"] = companion_mass(d["f"], d["M1"])
    return d


def summarize(x: np.ndarray) -> dict:
    """Median, 16th and 84th percentiles, half-width of the 68% interval, and NaN fraction."""
    x = np.asarray(x, dtype=float)
    good = x[np.isfinite(x)]
    lo, med, hi = np.percentile(good, [15.865525, 50, 84.134475])
    return {"median": med, "p16": lo, "p84": hi, "sigma": 0.5 * (hi - lo), "nan_frac": 1 - good.size / x.size}
