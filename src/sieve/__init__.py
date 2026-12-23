"""SIEVE: a small, reproducible falsification agent for the Simes conjecture.

The package deliberately keeps the mathematical definitions, proposal
mechanisms, screening evaluator and independent auditor in separate modules.
That separation is the main defence against an optimizer fooling itself:
proposals are generated with one random source, then re-tested with fresh
randomness before any conclusion is allowed.
"""

from .simes import (
    z_thresholds,
    rejects_from_abs_z,
    rejection_probability_mc_form,
    simes_statistic,
    two_pair_block_probability,
)
from .correlations import (
    cholesky_from_unconstrained,
    corr_from_unconstrained,
    equicorrelation,
    two_pair_block_correlation,
    correlation_from_loadings,
    check_correlation,
)

__all__ = [
    "z_thresholds",
    "rejects_from_abs_z",
    "rejection_probability_mc_form",
    "simes_statistic",
    "two_pair_block_probability",
    "cholesky_from_unconstrained",
    "corr_from_unconstrained",
    "equicorrelation",
    "two_pair_block_correlation",
    "correlation_from_loadings",
    "check_correlation",
]

__version__ = "0.1.0"
