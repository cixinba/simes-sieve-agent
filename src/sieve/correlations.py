"""Correlation-matrix parameterisations used by SIEVE.

Every positive definite correlation matrix has a unique Cholesky factor
L with positive diagonal and unit row norms.  Writing row i (below the
diagonal) as v_i in R^i with ||v_i|| < 1 and diagonal sqrt(1-||v_i||^2)
allows an unconstrained search: for u in R^i put

    r = tanh(||u||),   v = r * u / ||u||   (v = 0 when u = 0).

The map is smooth away from the origin and covers every positive definite
correlation matrix.  Boundary (singular) matrices are handled separately by
equality-case tests; for search we do not need them.
"""

from __future__ import annotations

import math
from typing import Iterable, Sequence

import numpy as np


def _row_from_unconstrained(u: np.ndarray) -> tuple[np.ndarray, float]:
    d = float(np.linalg.norm(u))
    if d == 0.0:
        return np.zeros_like(u, dtype=float), 1.0
    r = math.tanh(d)
    return r * np.asarray(u, dtype=float) / d, 1.0 / math.cosh(d)


def cholesky_from_unconstrained(u: np.ndarray, n: int) -> np.ndarray:
    """Map u (length n(n-1)/2) to a unit-row-norm lower-triangular factor."""
    u = np.asarray(u, dtype=float).reshape(-1)
    expected = n * (n - 1) // 2
    if u.size != expected:
        raise ValueError(f"expected {expected} parameters, got {u.size}")
    L = np.zeros((n, n), dtype=float)
    L[0, 0] = 1.0
    offset = 0
    for i in range(1, n):
        v, diag = _row_from_unconstrained(u[offset : offset + i])
        L[i, :i] = v
        L[i, i] = diag
        offset += i
    return L


def corr_from_unconstrained(u: np.ndarray, n: int) -> np.ndarray:
    """Map unconstrained parameters to a positive definite correlation matrix."""
    L = cholesky_from_unconstrained(u, n)
    return L @ L.T


def equicorrelation(rho: float, n: int) -> np.ndarray:
    if n < 1:
        raise ValueError("n must be positive")
    C = np.full((n, n), float(rho))
    np.fill_diagonal(C, 1.0)
    return C


def two_pair_block_correlation(rho_within: float = 1.0, n: int = 4) -> np.ndarray:
    """Two equal blocks, independent across blocks.

    rho_within=1 gives the singular equality case diag(J_2, J_2).
    """
    if n != 4:
        raise ValueError("this helper is written for n=4")
    C = np.eye(4)
    C[0, 1] = C[1, 0] = rho_within
    C[2, 3] = C[3, 2] = rho_within
    return C


def correlation_from_loadings(loadings: Sequence[float]) -> np.ndarray:
    """One-factor correlation matrix diag(1-a_i^2) + a a^T."""
    a = np.asarray(loadings, dtype=float)
    if np.any(np.abs(a) >= 1.0):
        raise ValueError("loadings must have absolute value < 1")
    C = np.diag(1.0 - a**2) + np.outer(a, a)
    return C


def random_correlation(rng: np.random.Generator, n: int) -> np.ndarray:
    """A random positive definite correlation matrix (not claimed uniform).

    The entries come from an unconstrained Cholesky draw with a moderate
    scale.  This is a stress-test distribution for the feasibility region,
    not a Haar-uniform sampler.
    """
    u = rng.standard_normal(n * (n - 1) // 2) * 0.7
    return corr_from_unconstrained(u, n)


def check_correlation(C: np.ndarray, tol: float = 1e-9) -> dict:
    """Return numerical sanity facts about a candidate correlation matrix."""
    C = np.asarray(C, dtype=float)
    eig = np.linalg.eigvalsh(C)
    return {
        "shape": list(C.shape),
        "symmetric_error": float(np.max(np.abs(C - C.T))),
        "diag_error": float(np.max(np.abs(np.diag(C) - 1.0))),
        "min_eigenvalue": float(eig.min()),
        "max_eigenvalue": float(eig.max()),
        "is_correlation_psd": bool(
            C.ndim == 2
            and C.shape[0] == C.shape[1]
            and np.max(np.abs(C - C.T)) <= tol
            and np.max(np.abs(np.diag(C) - 1.0)) <= tol
            and eig.min() >= -tol
        ),
    }
