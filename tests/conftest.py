"""Shared test helpers: a synthetic, roughly Gaia-like scan pattern."""

import numpy as np
import pytest

from darkcomp.datatypes import EpochData


def make_epochs(n=120, seed=0, t_span=(-2.9, 2.6), sigma=0.1):
    """Synthetic EpochData. t spans about the DR4 baseline around J2017.5; psi is uniform;
    the AL parallax factor is the projection of a simple annual parallax ellipse."""
    rng = np.random.default_rng(seed)
    t = np.sort(rng.uniform(*t_span, n))
    psi = rng.uniform(0, 2 * np.pi, n)
    plx_factor = np.sin(2 * np.pi * t) * np.sin(psi) + 0.5 * np.cos(2 * np.pi * t) * np.cos(psi)
    return EpochData(
        source_id=1,
        t=t,
        w=np.zeros(n),
        sigma_w=np.full(n, sigma),
        psi=psi,
        plx_factor=plx_factor,
        transit_id=np.arange(n, dtype=np.int64),
        ccd=np.full(n, -1),
        used_by_agis=np.ones(n, bool),
        used_by_nss=np.ones(n, bool),
        ra0=150.0,
        dec0=30.0,
        mode="transit",
    )


@pytest.fixture
def epochs():
    return make_epochs()
