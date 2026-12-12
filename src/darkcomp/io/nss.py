"""NSS orbit tables: ADQL builders and decoding of the correlation vector.

The correlation matrix of an NSS solution is stored as the upper triangle in column-major order
(Gaia DR3 data model 20.6.1, `corr_vec`; DR4 data model 25.10.12, `correlations`):

    M[0,1] = C[0],  M[0,2] = C[1],  M[1,2] = C[2],  M[0,3] = C[3], ...   i.e.  C[j(j-1)/2 + i] = M[i,j], i < j

The parameter order is per solution type (columns.yaml `dr3_corr_order`). `bit_index` has a leading 1
followed by one bit per parameter, the first parameter being the most significant; unfitted parameters
have NaN correlations. The covariance of any subset of parameters is cov_ij = rho_ij sigma_i sigma_j.
Archive column names come from columns.yaml; this module is the only place that knows them for NSS tables.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

SID_MAX = 12 * 4**12 * 2**35  # exclusive upper bound of source_id (HEALPix level 12 index * 2^35)


def decode_corr(corr_vec, n: int) -> np.ndarray:
    """(n, n) correlation matrix from the column-major upper triangle (unit diagonal, NaN kept)."""
    c = np.asarray(corr_vec, dtype=float)
    m = n * (n - 1) // 2
    if c.size < m:
        raise ValueError(f"correlation vector has {c.size} entries, need {m} for n = {n}")
    M = np.eye(n)
    j, i = np.triu_indices(n, 1)[1], np.triu_indices(n, 1)[0]
    M[i, j] = c[j * (j - 1) // 2 + i]
    M[j, i] = M[i, j]
    return M


def encode_corr(M: np.ndarray, size: int | None = None) -> np.ndarray:
    """Inverse of decode_corr, padded with NaN to `size` (tests and simulations)."""
    n = M.shape[0]
    out = np.full(size or n * (n - 1) // 2, np.nan)
    i, j = np.triu_indices(n, 1)
    out[j * (j - 1) // 2 + i] = M[i, j]
    return out


def fitted_mask(bit_index: int, n: int) -> np.ndarray:
    """Boolean mask of fitted parameters, first parameter = most significant bit below the leading 1."""
    bit_index = int(bit_index)
    if bit_index >> n != 1:
        raise ValueError(f"bit_index {bit_index} does not have a leading 1 at bit {n}")
    return np.array([(bit_index >> (n - 1 - k)) & 1 == 1 for k in range(n)])


def _orbit_cols(cols: dict, release: str) -> dict:
    return cols[f"{release}_nss_two_body_orbit"]


def orbit_covariance(row, params: list[str], cols: dict, release: str = "dr3") -> tuple[np.ndarray, np.ndarray]:
    """Mean vector and covariance of `params` (columns.yaml keys, e.g. ['parallax', 'a_ti', ..., 'period'])
    for one row of nss_two_body_orbit, in archive units. Raises if a parameter was not fitted."""
    oc = _orbit_cols(cols, release)
    order = cols[f"{release}_corr_order"][row[oc["solution_type"]]]
    n = len(order)
    names = [oc[p] for p in params]
    idx = [order.index(nm) for nm in names]
    fitted = fitted_mask(row[oc["bit_index"]], n)
    if not all(fitted[idx]):
        raise ValueError(f"source {row[oc['source_id']]}: not all of {params} were fitted")
    rho = decode_corr(row[oc["correlations"]], n)[np.ix_(idx, idx)]
    mean = np.array([row[nm] for nm in names], dtype=float)
    sig = np.array([row[oc[p + "_error"]] for p in params], dtype=float)
    cov = rho * np.outer(sig, sig)
    return mean, cov


def dr3_orbit_query(settings: dict, cols: dict, *, g_max: float | None = None,
                    sid_range: tuple[int, int] | None = None, source_ids=None,
                    with_correlations: bool = True) -> str:
    """ADQL for DR3 astrometric orbits joined with G and BP-RP; restrict by G, a source_id range, or ids."""
    oc, gc = cols["dr3_nss_two_body_orbit"], cols["dr3_gaia_source"]
    schema = settings["archive"]["dr3_schema"]
    skip = set() if with_correlations else {"correlations"}
    sel = [f"o.{v}" for k, v in oc.items() if k not in skip]
    sel += [f"g.{gc['g']}", f"g.{gc['bp_rp']}"]
    types = ", ".join(f"'{t}'" for t in cols["dr3_astrometric_orbit_types"])
    where = [f"o.{oc['solution_type']} IN ({types})"]
    if g_max is not None:
        where.append(f"g.{gc['g']} < {g_max}")
    if sid_range is not None:
        lo, hi = sid_range
        # the range on both tables lets the archive use its source_id index on gaia_source
        where.append(f"o.{oc['source_id']} >= {lo} AND o.{oc['source_id']} < {hi}")
        where.append(f"g.{gc['source_id']} >= {lo} AND g.{gc['source_id']} < {hi}")
    if source_ids is not None:
        where.append(f"o.{oc['source_id']} IN ({', '.join(str(int(s)) for s in source_ids)})")
    return (f"SELECT {', '.join(sel)}\nFROM {schema}.nss_two_body_orbit AS o\n"
            f"JOIN {schema}.gaia_source AS g ON g.{gc['source_id']} = o.{oc['source_id']}\n"
            f"WHERE {' AND '.join(where)}")


def sid_chunks(n: int) -> list[tuple[int, int]]:
    """Split [0, SID_MAX) into n contiguous source_id ranges (= sky regions)."""
    edges = [k * SID_MAX // n for k in range(n + 1)]
    return list(zip(edges[:-1], edges[1:]))


def correlations_to_array(series: pd.Series) -> pd.Series:
    """Archive correlation arrays as float64 numpy arrays (masked entries -> NaN)."""
    return series.map(lambda v: np.ma.filled(np.ma.asarray(v, dtype=float), np.nan))
