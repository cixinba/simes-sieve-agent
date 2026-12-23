"""Independent audit of candidates proposed by the search agent."""

from __future__ import annotations

from typing import Any

import numpy as np

from .correlations import check_correlation
from .evaluators import iid_rejection


def audit_candidate(
    C: np.ndarray,
    alpha: float,
    n_samples: int,
    seed: int,
) -> dict[str, Any]:
    """Audit a candidate with fresh IID sampling.

    A candidate is called a *certified statistical violation* only when the
    entire 95% Wilson interval lies above alpha.  This is deliberately strict;
    a point estimate above alpha is not enough.  A strict mathematical
    refutation would require an exact rational/interval certificate, which is
    a separate step not implemented here.
    """
    info = check_correlation(C)
    out: dict[str, Any] = {"psd_check": info}
    if not info["is_correlation_psd"]:
        out["verdict"] = "INVALID_NOT_A_CORRELATION_MATRIX"
        return out
    est = iid_rejection(C, alpha, n_samples=n_samples, seed=seed)
    out.update(est)
    if est["certified_above_alpha_by_wilson95"]:
        out["verdict"] = "STATISTICAL_VIOLATION_NEEDS_EXACT_CERTIFICATE"
    elif est["above_alpha"]:
        out["verdict"] = "INCONCLUSIVE_POINT_ESTIMATE_ABOVE_ALPHA"
    else:
        out["verdict"] = "FAILS_TO_CERTIFY_VIOLATION"
    return out
