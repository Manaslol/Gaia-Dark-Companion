"""Thiele-Innes constants <-> Campbell elements.

Implements PROJECT_SPEC.md section 5.2 (Gaia convention; whether it matches the
DR4 catalogue exactly is checked by the Step 5 reproduction test):

    A = a0 ( cos w cos W - sin w sin W cos i)
    B = a0 ( cos w sin W + sin w cos W cos i)
    F = a0 (-sin w cos W - cos w sin W cos i)
    G = a0 (-sin w sin W + cos w cos W cos i)

with w = argument of periastron (omega), W = longitude of the ascending node
(Omega). The photocentre displacement is dalpha* = B X + G Y, ddelta = A X + F Y.

Inverse (section 5.2):

    u = (A^2 + B^2 + F^2 + G^2) / 2,  v = A G - B F
    a0^2 = u + sqrt(u^2 - v^2),      cos i = v / a0^2
    w + W = atan2(B - F, A + G),     w - W = atan2(-B - F, A - G)

Astrometry alone cannot separate (w, W) from (w + pi, W + pi). `ti_to_campbell`
returns the branch with W in [0, pi) and w in [0, 2 pi). At i = 0 or 180 deg only
w + W (or w - W) is defined; the other combination comes back as atan2(0, 0) = 0.
Angles are in radians; a0 has the unit of A, B, F, G (mas in the package).
"""

from __future__ import annotations

import numpy as np


def campbell_to_ti(a0, i, omega, Omega) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return (A, B, F, G) from a0, inclination i, omega, Omega (radians)."""
    a0, i, omega, Omega = (np.asarray(x, dtype=float) for x in (a0, i, omega, Omega))
    cw, sw = np.cos(omega), np.sin(omega)
    cW, sW = np.cos(Omega), np.sin(Omega)
    ci = np.cos(i)
    A = a0 * (cw * cW - sw * sW * ci)
    B = a0 * (cw * sW + sw * cW * ci)
    F = a0 * (-sw * cW - cw * sW * ci)
    G = a0 * (-sw * sW + cw * cW * ci)
    return A, B, F, G


def ti_to_campbell(A, B, F, G) -> dict:
    """Return {'a0', 'inc', 'omega', 'Omega'} (radians) for one branch, see module doc."""
    A, B, F, G = (np.asarray(x, dtype=float) for x in (A, B, F, G))
    u = 0.5 * (A * A + B * B + F * F + G * G)
    v = A * G - B * F
    a0_sq = u + np.sqrt(np.clip(u * u - v * v, 0.0, None))
    a0 = np.sqrt(a0_sq)
    with np.errstate(invalid="ignore", divide="ignore"):
        cos_i = np.clip(v / a0_sq, -1.0, 1.0)
    inc = np.arccos(cos_i)

    s = np.arctan2(B - F, A + G)  # omega + Omega
    d = np.arctan2(-B - F, A - G)  # omega - Omega
    omega = 0.5 * (s + d)
    Omega = 0.5 * (s - d)

    # Choose the branch Omega in [0, pi); shifting Omega by pi shifts omega by pi.
    shift = np.floor(Omega / np.pi)
    Omega = Omega - shift * np.pi
    omega = np.mod(omega - shift * np.pi, 2.0 * np.pi)
    return {"a0": a0, "inc": inc, "omega": omega, "Omega": Omega}
