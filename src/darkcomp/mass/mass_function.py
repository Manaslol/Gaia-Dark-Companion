"""Astrometric mass function, companion mass, RV amplitude and photocentre size.

Implements PROJECT_SPEC.md:

  5.7  a1 [AU] = a0 [mas] / plx [mas];  f = a1^3 / P^2  (P in yr, f in Msun)
       f = M2^3 / (M1 + M2)^2, solved for M2 with brentq on [1e-6, 1e3] Msun
  5.8  a0 = (a / d) [q/(1+q) - eps/(1+eps)],  q = M2/M1,  a = ((M1+M2) P^2)^(1/3),
       a/d [mas] = a [AU] * plx
  5.9  K1 = 2 pi a1 sin i / (P sqrt(1 - e^2))  (AU/yr, x 4.740470 -> km/s)
  5.10 linear error propagation (sanity checks only):
       (sig_f/f)^2 = (3 sig_a0/a0)^2 + (3 sig_plx/plx)^2 + (2 sig_P/P)^2
       dM2/df = (M1+M2)^3 / (M2^2 (3 M1 + M2)),  dM2/dM1 = 2 M2 / (3 M1 + M2)

plx is always the binary solution's own parallax (spec section 10). All functions
are pure and broadcast over arrays.
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import brentq

from darkcomp.constants import AU_PER_YR_IN_KMS

# Root bracket for M2 in Msun, fixed by spec section 5.7. f outside
# [g(M2_LO), g(M2_HI)] has no root in the bracket and gives NaN.
M2_LO = 1e-6
M2_HI = 1e3


def mass_function(a0_mas, plx_mas, P_yr) -> np.ndarray:
    """f = (a0/plx)^3 / P^2 in Msun."""
    a1 = np.asarray(a0_mas, dtype=float) / np.asarray(plx_mas, dtype=float)
    return a1**3 / np.asarray(P_yr, dtype=float) ** 2


def _g(M2, M1, f):
    return M2**3 / (M1 + M2) ** 2 - f


def companion_mass(f, M1) -> np.ndarray:
    """M2 solving f = M2^3/(M1+M2)^2. NaN where f <= 0, M1 <= 0, input not finite,
    or the root lies outside [M2_LO, M2_HI]."""
    f, M1 = np.broadcast_arrays(np.asarray(f, dtype=float), np.asarray(M1, dtype=float))
    out = np.full(f.shape, np.nan)
    ok = np.isfinite(f) & np.isfinite(M1) & (f > 0) & (M1 > 0)
    ok &= (_g(M2_LO, M1, f) < 0) & (_g(M2_HI, M1, f) > 0)
    f_flat, M1_flat, out_flat = f.ravel(), M1.ravel(), out.reshape(-1)
    for k in np.flatnonzero(ok):
        out_flat[k] = brentq(_g, M2_LO, M2_HI, args=(M1_flat[k], f_flat[k]), xtol=1e-12, rtol=1e-12)
    return out_flat.reshape(f.shape)


def m2_posterior(samples_a0, samples_plx, samples_P, samples_M1) -> np.ndarray:
    """M2 for each joint sample (a0 mas, plx mas, P yr, M1 Msun)."""
    return companion_mass(mass_function(samples_a0, samples_plx, samples_P), samples_M1)


def k1_kms(a0_mas, plx_mas, P_yr, e, inc_rad) -> np.ndarray:
    """Semi-amplitude of the photocentre (= visible star if dark companion) RV, km/s."""
    a1 = np.asarray(a0_mas, dtype=float) / np.asarray(plx_mas, dtype=float)
    K_au_yr = 2 * np.pi * a1 * np.sin(inc_rad) / (np.asarray(P_yr, dtype=float) * np.sqrt(1 - np.asarray(e) ** 2))
    return K_au_yr * AU_PER_YR_IN_KMS


def photocentre_a0(M1, M2, P_yr, plx_mas, eps) -> np.ndarray:
    """Predicted photocentre semi-major axis in mas for flux ratio eps = F2/F1 (G band)."""
    M1, M2, eps = (np.asarray(x, dtype=float) for x in (M1, M2, eps))
    a_au = ((M1 + M2) * np.asarray(P_yr, dtype=float) ** 2) ** (1.0 / 3.0)
    q = M2 / M1
    return a_au * np.asarray(plx_mas, dtype=float) * (q / (1 + q) - eps / (1 + eps))


def mass_function_rel_error(a0, sig_a0, plx, sig_plx, P, sig_P) -> np.ndarray:
    """sigma_f / f from independent errors, section 5.10 (sanity checks only)."""
    return np.sqrt((3 * sig_a0 / a0) ** 2 + (3 * sig_plx / plx) ** 2 + (2 * sig_P / P) ** 2)


def m2_partials(M1, M2) -> tuple[np.ndarray, np.ndarray]:
    """(dM2/df, dM2/dM1) at fixed mass function, section 5.10."""
    M1, M2 = np.asarray(M1, dtype=float), np.asarray(M2, dtype=float)
    return (M1 + M2) ** 3 / (M2**2 * (3 * M1 + M2)), 2 * M2 / (3 * M1 + M2)
