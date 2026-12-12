"""Gaia archive access: TAP queries, schema discovery, DataLink downloads, login.

No physics here. This module and io/epoch.py are the only places allowed to name archive
tables or columns (spec section 0.2); names come from config/columns.yaml or are discovered
from TAP_SCHEMA, the archive's own description of itself.

Schema discovery uses the standard IVOA TAP_SCHEMA tables (TAP_SCHEMA.tables,
TAP_SCHEMA.columns), so it does not depend on any DR4 column name we have not confirmed.
"""

from __future__ import annotations

import os
import shutil
import time
from pathlib import Path

import pandas as pd


def get_gaia(settings: dict):
    """Return astroquery's Gaia TAP client (imported lazily so the maths tests never need it)."""
    from astroquery.gaia import Gaia

    return Gaia


def login(settings: dict) -> bool:
    """Log in if credentials are available outside the repo; return True if logged in.

    Order: env vars GAIA_USER / GAIA_PASSWORD, then the credentials file named in settings
    (two lines: user, password). Anonymous access works for schema queries and small
    DataLink requests (~50 sources, VERIFY).
    """
    gaia = get_gaia(settings)
    user, pwd = os.environ.get("GAIA_USER"), os.environ.get("GAIA_PASSWORD")
    if user and pwd:
        gaia.login(user=user, password=pwd)
        return True
    cred = Path(os.path.expanduser(settings["archive"]["credentials_file"]))
    if cred.is_file():
        gaia.login(credentials_file=str(cred))
        return True
    return False


def _is_transient(exc: Exception) -> bool:
    """Server busy (503) or a dropped connection: worth retrying. Timeouts and bad ADQL are not."""
    import requests

    if isinstance(exc, (requests.exceptions.ConnectionError, ConnectionError)):
        return True
    return isinstance(exc, requests.exceptions.HTTPError) and "503" in str(exc)


def run_query(settings: dict, adql: str, use_async: bool = True) -> pd.DataFrame:
    """Run an ADQL query and return a DataFrame. Async by default (large tables, spec 9.5).

    Retries transient failures (settings archive.query_retries, waits doubling from
    archive.retry_wait_s seconds)."""
    gaia = get_gaia(settings)
    retries = settings["archive"]["query_retries"]
    wait = settings["archive"]["retry_wait_s"]
    for attempt in range(retries + 1):
        try:
            job = gaia.launch_job_async(adql) if use_async else gaia.launch_job(adql)
            return job.get_results().to_pandas()
        except Exception as exc:  # noqa: BLE001 - re-raised unless transient
            if attempt == retries or not _is_transient(exc):
                raise
            time.sleep(wait * 2**attempt)


def list_schemas(settings: dict) -> pd.DataFrame:
    """All schemas the archive exposes, with descriptions (to confirm the DR4 prefix)."""
    return run_query(
        settings,
        "SELECT schema_name, description FROM TAP_SCHEMA.schemas ORDER BY schema_name",
        use_async=False,
    )


def list_tables(settings: dict, schema: str) -> pd.DataFrame:
    """Tables in one schema, with descriptions."""
    adql = (
        "SELECT table_name, description FROM TAP_SCHEMA.tables "
        f"WHERE schema_name = '{schema}' ORDER BY table_name"
    )
    return run_query(settings, adql, use_async=False)


def datalink_download(
    settings: dict,
    source_ids: list[int],
    retrieval_type: str,
    out_file: Path,
    data_release: str = "Gaia DR4",
) -> Path:
    """Download one DataLink product for a batch of sources and save the server's file untouched.

    retrieval_type: e.g. 'EPOCH_ASTROMETRY' or 'EPOCH_FLAGS_NSS' (strings confirmed in
    docs/schema_notes.md). The saved file is the raw archive response (usually a zip of
    VOTables); parsing it is io/epoch.py's job, so nothing is lost here.
    """
    gaia = get_gaia(settings)
    out_file = Path(out_file)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    # astroquery 0.4.12 ignores `output_file`: it writes datalink_output_<UTC time>.zip in the
    # current directory and returns that path, so we move the file to where we want it.
    _, written = gaia.load_data(
        ids=[int(s) for s in source_ids],
        data_release=data_release,
        retrieval_type=retrieval_type,
        data_structure="DATAMODEL_STANDARD",  # server: INDIVIDUAL is deprecated for DR4
        format="votable",
        dump_to_file=True,
        overwrite_output_file=True,
    )
    shutil.move(written, out_file)
    return out_file


def table_columns(settings: dict, full_table_name: str) -> pd.DataFrame:
    """Column name, datatype, unit, UCD and description for one table, e.g. 'gaiadr4.nss_masses'."""
    adql = (
        "SELECT column_name, datatype, unit, ucd, description FROM TAP_SCHEMA.columns "
        f"WHERE table_name = '{full_table_name}'"
    )
    return run_query(settings, adql, use_async=False)
