"""Step 0: check the environment on a new machine.

Prints Python and package versions, confirms the config loads, and tests the archive connection
and whether credentials are found (without printing them).

    python scripts/s00_check_env.py
"""

import importlib
import sys

from darkcomp.config import load_columns, load_settings
from darkcomp.io import archive

PACKAGES = ["numpy", "scipy", "pandas", "pyarrow", "astropy", "astroquery", "matplotlib", "emcee", "yaml", "pytest"]


def main() -> None:
    print(f"python {sys.version.split()[0]}")
    for p in PACKAGES:
        m = importlib.import_module(p)
        print(f"  {p:<11} {getattr(m, '__version__', '?')}")
    settings, _ = load_settings(), load_columns()
    print("config: settings.yaml and columns.yaml load")
    try:
        n = len(archive.list_tables(settings, settings["archive"]["schema"]))
        print(f"archive: reachable, {n} tables in {settings['archive']['schema']}")
    except Exception as exc:  # report, do not crash: the archive is often busy
        print(f"archive: NOT reachable ({type(exc).__name__}: {exc})")
    try:
        print("archive login:", "OK" if archive.login(settings) else "no credentials found (anonymous)")
    except Exception as exc:
        print(f"archive login: FAILED ({type(exc).__name__})")


if __name__ == "__main__":
    main()
