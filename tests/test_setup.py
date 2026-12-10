"""Step 0 acceptance: the package imports and the config files load in CI."""

from darkcomp import constants
from darkcomp.config import load_columns, load_settings


def test_package_imports():
    import darkcomp

    assert darkcomp.__version__


def test_settings_load_and_have_seed():
    s = load_settings()
    assert isinstance(s["seed"], int)
    assert s["time"]["jd_ref_tcb"] == constants.JD_J2017_5


def test_columns_load():
    c = load_columns()
    assert "dr4_epoch_astrometry" in c


def test_j2017_5_value():
    # spec section 4: J2017.5 = JD 2457936.875
    assert constants.JD_J2017_5 == 2457936.875
