"""Fitting along-scan data.

Step 2 provides only weighted least squares, PROJECT_SPEC.md section 5.4:

    W = diag(1/sigma^2),  theta = (X^T W X)^-1 X^T W w,  Cov = (X^T W X)^-1
    chi2 = sum(((w - X theta) / sigma)^2)

solved on the whitened system (rows divided by sigma). fit_single (Step 4) and the
variable-projection orbit search with MCMC (section 5.6, Step 5) are added later.
"""

from __future__ import annotations

import numpy as np


def wls(X: np.ndarray, w: np.ndarray, sigma: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
    """Return (theta, cov, chi2).

    theta is the least-squares (minimum-norm if rank deficient) solution. cov is built
    from the SVD of the whitened matrix without any singular-value cutoff, so a
    degenerate direction shows up as an infinite variance instead of being hidden.
    """
    sigma = np.asarray(sigma, dtype=float)
    Xw = X / sigma[:, None]
    yw = np.asarray(w, dtype=float) / sigma
    theta, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    _, s, Vt = np.linalg.svd(Xw, full_matrices=False)
    with np.errstate(divide="ignore"):
        inv_s2 = 1.0 / s**2
    if np.all(np.isfinite(inv_s2)):
        cov = (Vt.T * inv_s2) @ Vt
    else:
        cov = np.full((X.shape[1], X.shape[1]), np.inf)
    r = yw - Xw @ theta
    return theta, cov, float(r @ r)
