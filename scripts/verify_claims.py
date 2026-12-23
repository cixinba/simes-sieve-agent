#!/usr/bin/env python3
"""Small exact/numerical checks that back the report's claims.

Outputs results/checks.json.  This is deliberately not a theorem prover:
it checks the finite arithmetic that is easy to get wrong (thresholds,
event equivalence, the two-pair block identity, PSD checks, and consistency
of the saved audit with a fresh, higher-precision re-evaluation).
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sieve.correlations import check_correlation, equicorrelation, two_pair_block_correlation  # noqa: E402
from sieve.evaluators import iid_rejection, wilson_interval  # noqa: E402
from sieve.simes import (  # noqa: E402
    rejects_from_abs_z,
    simes_statistic,
    two_pair_block_probability,
    z_thresholds,
)


def main() -> None:
    rng = np.random.default_rng(424242)
    alpha = 0.05
    n = 4
    checks: dict = {}

    th = z_thresholds(n, alpha)
    checks["thresholds_n4_alpha005"] = th.tolist()
    checks["threshold_definition_residuals"] = (
        np.array([math.erfc(float(t) / math.sqrt(2.0)) for t in th])
        - alpha * np.arange(1, n + 1) / n
    ).tolist()

    # Event equivalence on correlated Gaussian draws.
    C = equicorrelation(0.23, n)
    L = np.linalg.cholesky(C)
    Z = rng.standard_normal((200_000, n)) @ L.T
    abs_rej = rejects_from_abs_z(np.abs(Z), alpha)
    p = np.array([[math.erfc(abs(v) / math.sqrt(2.0)) for v in row] for row in Z])
    p_rej = simes_statistic(p) <= alpha
    checks["event_equivalence_n200k"] = {
        "n": 200_000,
        "n_disagreements": int(np.count_nonzero(abs_rej != p_rej)),
        "estimate_threshold_form": float(abs_rej.mean()),
        "estimate_p_form": float(p_rej.mean()),
    }

    # The two-pair block identity: P = alpha exactly.
    pv = two_pair_block_probability(alpha)
    # Direct simulation of U,U,V,V to check the implementation's sign/order.
    U = rng.random(3_000_000)
    V = rng.random(3_000_000)
    P = np.column_stack([U, U, V, V])
    sim = float(np.mean(simes_statistic(P) <= alpha))
    checks["two_pair_block"] = {
        "analytic_probability": pv,
        "mc_estimate": sim,
        "mc_n": 3_000_000,
        "mc_standard_error": math.sqrt(alpha * (1 - alpha) / 3_000_000),
        "correlation_is_singular_psd": check_correlation(two_pair_block_correlation(1.0))["is_correlation_psd"],
    }

    # Audit-independent recheck of the best QMC lead (from saved results, if present).
    audit_path = ROOT / "results" / "audit_n4.json"
    if audit_path.exists():
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        lead = audit["leads_audited"][0]
        Cbest = np.asarray(lead["correlation"], dtype=float)
        recheck = iid_rejection(Cbest, alpha, n_samples=4_000_000, seed=123_987_321)
        checks["best_lead_independent_recheck"] = {
            "screen_estimate": lead["screening_qmc_estimate"],
            "audit_estimate": lead["audit"].get("estimate"),
            "recheck_estimate": recheck["estimate"],
            "recheck_wilson95": [recheck["wilson95_low"], recheck["wilson95_high"]],
            "psd_check": check_correlation(Cbest),
        }
        checks["audit_verdict_counts_seed329"] = {}
        for rec in audit["leads_audited"]:
            v = rec["audit"].get("verdict")
            checks["audit_verdict_counts_seed329"][v] = checks["audit_verdict_counts_seed329"].get(v, 0) + 1
        # Aggregate all three seeds.
        agg = {}
        for path in ROOT.glob("results/audit_n4*.json"):
            for rec in json.loads(path.read_text(encoding="utf-8"))["leads_audited"]:
                v = rec["audit"].get("verdict")
                agg[v] = agg.get(v, 0) + 1
        checks["audit_verdict_counts_all_seeds"] = agg
        if (ROOT / "results" / "marginal_100m.json").exists():
            m100 = json.loads((ROOT / "results" / "marginal_100m.json").read_text(encoding="utf-8"))
            checks["marginal_lead_100m_followup"] = m100

    # Wilson interval self-check (known example from statistics textbooks).
    checks["wilson_example"] = list(wilson_interval(81, 263, 1.959963984540054))
    checks["independent_reference"] = iid_rejection(np.eye(n), alpha, n_samples=2_000_000, seed=999331)

    path = ROOT / "results" / "checks.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(checks, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(checks, ensure_ascii=False, indent=2))
    print("wrote", path)


if __name__ == "__main__":
    main()
