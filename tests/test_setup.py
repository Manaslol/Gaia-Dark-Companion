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


def test_ci_workflow_is_valid_yaml():
    # regression: an unquoted ': ' in a step name made GitHub reject the workflow (run 48963529771)
    import yaml

    from darkcomp.config import REPO_ROOT

    wf = yaml.safe_load((REPO_ROOT / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8"))
    steps = wf["jobs"]["pytest"]["steps"]
    assert any("pytest" in s.get("run", "") for s in steps)
