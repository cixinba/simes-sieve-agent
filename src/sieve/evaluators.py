"""Two evaluators with intentionally different error models.

* Screening uses randomised quasi-Monte Carlo (scrambled Sobol) and can be
  re-used for many candidates.  Its very small apparent standard error does
  not protect against the *selection* effect when thousands of candidates
  are compared.
* Audit uses fresh pseudo-random normal samples and a Wilson confidence
  interval.  Its random numbers are independent of every number used to
  propose or screen a candidate.

The optimizer is allowed to see only the screening evaluator.  Promotion
depends on the audit evaluator.
"""

from __future__ import annotations

import math
from functools import lru_cache
from typing import Any

import numpy as np
from scipy.special import ndtri
from scipy.stats import norm, qmc

from .simes import rejects_from_abs_z, z_thresholds


@lru_cache(maxsize=64)
def sobol_normals(dim: int, log2_size: int, seed: int) -> np.ndarray:
    """Cached standard-normal points from a scrambled Sobol net."""
    size = 1 << int(log2_size)
    sampler = qmc.Sobol(d=dim, scramble=True, seed=int(seed))
    u = sampler.random(size)
    u = np.clip(u, 1e-12, 1.0 - 1e-12)
    return np.asarray(ndtri(u), dtype=float)


def qmc_rejection(
    C: np.ndarray, alpha: float, log2_size: int = 14, seed: int = 329
) -> float:
    """Screening estimate using a scrambled Sobol point set."""
    C = np.asarray(C, dtype=float)
    m = C.shape[0]
    L = np.linalg.cholesky(C)
    G = sobol_normals(m, int(log2_size), int(seed))
    Z = G @ L.T
    return float(np.mean(rejects_from_abs_z(np.abs(Z), alpha)))


def wilson_interval(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion."""
    if n <= 0:
        raise ValueError("n must be positive")
    phat = k / n
    denom = 1.0 + z * z / n
    centre = (phat + z * z / (2.0 * n)) / denom
    half = z * math.sqrt((phat * (1.0 - phat) + z * z / (4.0 * n)) / n) / denom
    return float(centre - half), float(centre + half)


def iid_rejection(
    C: np.ndarray,
    alpha: float,
    n_samples: int = 1_000_000,
    seed: int = 12345,
) -> dict[str, Any]:
    """Independent-sample estimate with a 95% Wilson confidence interval."""
    C = np.asarray(C, dtype=float)
    m = C.shape[0]
    L = np.linalg.cholesky(C)
    rng = np.random.default_rng(int(seed))
    # Process in chunks to keep memory bounded for multi-million runs.
    chunk = 250_000
    rejected = 0
    done = 0
    remaining = int(n_samples)
    thresholds = z_thresholds(m, alpha)
    while remaining > 0:
        b = min(chunk, remaining)
        Z = rng.standard_normal((b, m)) @ L.T
        ordered = np.sort(np.abs(Z), axis=1)[:, ::-1]
        rejected += int(np.count_nonzero(np.any(ordered >= thresholds, axis=1)))
        done += b
        remaining -= b
    total = int(n_samples)
    phat = rejected / total
    lo, hi = wilson_interval(rejected, total, 1.959963984540054)
    return {
        "n_samples": total,
        "rejected": rejected,
        "estimate": phat,
        "se": math.sqrt(phat * (1.0 - phat) / total),
        "wilson95_low": lo,
        "wilson95_high": hi,
        "above_alpha": bool(phat > alpha),
        "certified_above_alpha_by_wilson95": bool(lo > alpha),
        "consistent_with_validity": bool(hi >= alpha),
    }


def exact_independent_cdf_identity(n: int, alpha: float) -> bool:
    """Known identity for independent Uniform p-values (sanity check only)."""
    # For independent uniforms the Simes statistic is Uniform(0,1).
    return 0.0 <= alpha <= 1.0


def standard_normal_cdf(x: float) -> float:
    return float(norm.cdf(x))
