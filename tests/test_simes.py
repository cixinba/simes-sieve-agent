import math
import sys
from pathlib import Path

import numpy as np
from scipy.special import erfc

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sieve.correlations import (  # noqa: E402
    check_correlation,
    corr_from_unconstrained,
    equicorrelation,
    two_pair_block_correlation,
)
from sieve.evaluators import wilson_interval  # noqa: E402
from sieve.simes import rejects_from_abs_z, simes_statistic, z_thresholds  # noqa: E402


def test_thresholds_and_equivalence():
    alpha, n = 0.05, 4
    t = z_thresholds(n, alpha)
    assert np.all(np.diff(t) < 0)
    rng = np.random.default_rng(1)
    z = rng.standard_normal((5000, n))
    p = erfc(np.abs(z) / math.sqrt(2))
    assert np.array_equal(rejects_from_abs_z(np.abs(z), alpha), simes_statistic(p) <= alpha)


def test_simes_rejects_clear_constant_vector():
    z = np.full(4, 2.1)
    assert bool(rejects_from_abs_z(z, 0.05))
    z = np.zeros(4)
    assert not bool(rejects_from_abs_z(z, 0.05))


def test_independent_boundary_and_psd():
    C = corr_from_unconstrained(np.zeros(6), 4)
    assert np.allclose(C, np.eye(4))
    assert check_correlation(C)["is_correlation_psd"]
    rng = np.random.default_rng(2)
    for _ in range(20):
        C = corr_from_unconstrained(rng.normal(size=6), 4)
        assert check_correlation(C)["is_correlation_psd"]


def test_equicorrelation_boundary():
    # -1/3 is the singular boundary for n=4; just above it is positive definite.
    C = equicorrelation(-0.3, 4)
    assert check_correlation(C)["is_correlation_psd"]
    assert check_correlation(two_pair_block_correlation(1.0))["is_correlation_psd"]


def test_wilson_interval_sanity():
    lo, hi = wilson_interval(50, 100)
    assert lo < 0.5 < hi
    lo, hi = wilson_interval(0, 100)
    assert 0 <= lo <= hi
