"""Step 2: Thiele-Innes <-> Campbell (spec 5.2), section 9 values and round trips to 1e-10."""

import numpy as np

from darkcomp.orbit.thiele_innes import campbell_to_ti, ti_to_campbell

DEG = np.pi / 180


def test_reference_values():
    # spec section 9: a0 = 1.56 mas, i = 60, omega = 30, Omega = 110 deg
    A, B, F, G = campbell_to_ti(1.56, 60 * DEG, 30 * DEG, 110 * DEG)
    np.testing.assert_allclose([A, B, F, G], [-0.828549, 1.136137, -0.367986, -0.963995], atol=5e-7)
    c = ti_to_campbell(A, B, F, G)
    np.testing.assert_allclose(c["a0"], 1.56, atol=1e-12)
    np.testing.assert_allclose(c["inc"] / DEG, 60.0, atol=1e-10)
    # Omega = 110 deg already lies in the returned branch [0, 180)
    np.testing.assert_allclose(c["omega"] / DEG, 30.0, atol=1e-10)
    np.testing.assert_allclose(c["Omega"] / DEG, 110.0, atol=1e-10)


def _random_elements(n, rng):
    a0 = rng.uniform(0.01, 50.0, n)
    inc = np.arccos(rng.uniform(-1, 1, n))
    omega = rng.uniform(0, 2 * np.pi, n)
    Omega = rng.uniform(0, 2 * np.pi, n)
    return a0, inc, omega, Omega


def test_round_trip_ti_space():
    # TI -> Campbell -> TI is exact for every orbit, including i near 0 and 180 deg
    rng = np.random.default_rng(1)
    a0, inc, omega, Omega = _random_elements(20000, rng)
    inc[:5] = [0.0, np.pi, 1e-9, np.pi - 1e-9, np.pi / 2]
    ti = campbell_to_ti(a0, inc, omega, Omega)
    c = ti_to_campbell(*ti)
    ti2 = campbell_to_ti(c["a0"], c["inc"], c["omega"], c["Omega"])
    for x, y in zip(ti, ti2):
        np.testing.assert_allclose(y, x, rtol=0, atol=1e-10 * a0.max())
    np.testing.assert_allclose(c["a0"], a0, rtol=1e-10)


def test_round_trip_campbell_space():
    # Campbell -> TI -> Campbell recovers the elements up to the (omega+pi, Omega+pi) branch,
    # away from i = 0, 180 deg where omega and Omega separate
    rng = np.random.default_rng(2)
    a0, inc, omega, Omega = _random_elements(20000, rng)
    inc = np.clip(inc, 1 * DEG, 179 * DEG)
    c = ti_to_campbell(*campbell_to_ti(a0, inc, omega, Omega))
    flipped = Omega >= np.pi
    exp_Omega = np.where(flipped, Omega - np.pi, Omega)
    exp_omega = np.mod(np.where(flipped, omega - np.pi, omega), 2 * np.pi)

    def ang_diff(x, y):
        return np.abs(np.angle(np.exp(1j * (x - y))))

    # angles lose precision as sin(i) -> 0; 1e-10 holds for i in [1, 179] deg
    assert np.max(np.abs(c["a0"] - a0) / a0) < 1e-10
    assert np.max(ang_diff(c["inc"], inc)) < 1e-10
    assert np.max(ang_diff(c["Omega"], exp_Omega)) < 1e-10
    assert np.max(ang_diff(c["omega"], exp_omega)) < 1e-10
    assert np.all((c["Omega"] >= 0) & (c["Omega"] < np.pi))
    assert np.all((c["omega"] >= 0) & (c["omega"] < 2 * np.pi))


def test_face_on_and_zero():
    # i = 0: a circle, A = G, B = -F; a0 recovered, i = 0
    A, B, F, G = campbell_to_ti(2.0, 0.0, 0.3, 1.0)
    c = ti_to_campbell(A, B, F, G)
    np.testing.assert_allclose([c["a0"], c["inc"]], [2.0, 0.0], atol=1e-7)
    # all-zero constants do not crash
    c0 = ti_to_campbell(0.0, 0.0, 0.0, 0.0)
    assert c0["a0"] == 0.0
