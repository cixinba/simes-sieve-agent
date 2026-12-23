"""The Simes global-null event for two-sided Gaussian p-values.

Mathematical setting
--------------------
Z ~ N_n(0, Sigma), Sigma_ii = 1, P_i = 2 * Phi(-|Z_i|).
Simes rejects at level alpha iff

    P_(k) <= k * alpha / n  for some k in {1,...,n},

where P_(1) <= ... <= P_(n).  Since P_i is a strictly decreasing function of
|Z_i|, this is exactly

    |Z|_(k) >= t_k,   t_k = Phi^{-1}(1 - k alpha / (2n)),

where |Z|_(1) >= ... >= |Z|_(n).  Thus the event depends only on absolute
values and on the joint law of the coordinates.
"""

from __future__ import annotations

from typing import Sequence

import numpy as np
from scipy.special import erfc, ndtri


def z_thresholds(n: int, alpha: float) -> np.ndarray:
    """Return t_1 > ... > t_n for the rank thresholds of the Simes event.

    The returned array has index k-1 equal to
    Phi^{-1}(1 - k*alpha/(2n)).
    """
    if n < 1:
        raise ValueError("n must be a positive integer")
    if not (0.0 < alpha < 1.0):
        raise ValueError("alpha must lie in (0, 1)")
    p = np.arange(1, n + 1, dtype=float) * alpha / n
    # p_(k) <= k alpha/n  <=>  |Z|_(k) >= Phi^{-1}(1 - k alpha/(2n)).
    thresholds = np.asarray(ndtri(1.0 - p / 2.0), dtype=float)
    if np.any(~np.isfinite(thresholds)):
        raise ValueError("threshold is not finite for these n, alpha")
    return thresholds


def rejects_from_abs_z(abs_z: np.ndarray, alpha: float) -> np.ndarray:
    """Vectorised Simes rejection indicator from absolute Gaussian statistics.

    Parameters
    ----------
    abs_z : ndarray of shape (..., n)
        Absolute values of the Gaussian test statistics.
    alpha : float

    Returns
    -------
    ndarray of bool, shape (...)
    """
    a = np.asarray(abs_z, dtype=float)
    if a.ndim == 0:
        raise ValueError("abs_z must have at least one dimension")
    n = a.shape[-1]
    thresholds = z_thresholds(n, alpha)
    # Largest |Z| is compared with t_1 (the strictest threshold); thresholds
    # decrease in k, so both sides are compared in the same decreasing order.
    ordered = np.sort(a, axis=-1)[..., ::-1]
    return np.any(ordered >= thresholds, axis=-1)


def simes_statistic(p: np.ndarray) -> np.ndarray:
    """Simes statistic min_k n * P_(k) / k along the last axis."""
    p = np.asarray(p, dtype=float)
    n = p.shape[-1]
    ordered = np.sort(p, axis=-1)
    return np.min(n * ordered / np.arange(1, n + 1), axis=-1)


def rejection_probability_mc_form(
    z: np.ndarray, alpha: float
) -> float:
    """Empirical rejection probability from a sample of Gaussian vectors."""
    z = np.asarray(z, dtype=float)
    p = erfc(np.abs(z) / np.sqrt(2.0))
    return float(np.mean(simes_statistic(p) <= alpha))


def two_pair_block_probability(alpha: float) -> float:
    """Exact rejection probability for Sigma = diag(J_2, J_2).

    In this singular correlation matrix the two-sided p-values are U,U,V,V
    with U,V independent Uniform(0,1).  Sorting gives

        S = min(2U, V) if U <= V,    min(2V, U) if V < U.

    The two symmetric regions each contribute alpha/2, so P(S <= alpha)=alpha.
    This is a closed-form example of the independent-copy equality case.
    """
    if not (0.0 < alpha < 1.0):
        raise ValueError("alpha must lie in (0, 1)")
    return float(alpha)


def independent_block_probability_from_simulation(
    group_sizes: Sequence[int], alpha: float, n_samples: int, seed: int
) -> float:
    """Monte Carlo rejection rate for independent groups of equal p-values.

    This is used only as a sanity check, not as a proof.  For an independent
    group of size w, all its p-values equal a single Uniform(0,1) draw.
    """
    sizes = [int(w) for w in group_sizes]
    if any(w < 1 for w in sizes):
        raise ValueError("group sizes must be positive")
    rng = np.random.default_rng(seed)
    u = rng.random((n_samples, len(sizes)))
    p = np.repeat(u, sizes, axis=1)
    return float(np.mean(simes_statistic(p) <= alpha))
