#!/usr/bin/env python3
"""Structured baseline scans (equicorrelation, random correlations, factors)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sieve.correlations import (  # noqa: E402
    correlation_from_loadings,
    equicorrelation,
    random_correlation,
)
from sieve.evaluators import qmc_rejection, iid_rejection  # noqa: E402


def main() -> None:
    alpha = 0.05
    n = 4
    rng = np.random.default_rng(20261223)
    out = {
        "n": n,
        "alpha": alpha,
        "qmc_all_estimates_use_held_out_seed_for_reporting": True,
        "equicorrelation": [],
        "random_correlations": [],
        "one_factor": [],
    }

    # Equicorrelation scan: rho > -1/(n-1) is the positive definite region.
    rhos = [-0.32, -0.25, -0.15, -0.05, 0.0, 0.05, 0.15, 0.3, 0.5, 0.7, 0.85, 0.95, 0.99]
    for i, rho in enumerate(rhos):
        C = equicorrelation(rho, n)
        est = qmc_rejection(C, alpha, log2_size=17, seed=800_000 + i)
        out["equicorrelation"].append({"rho": rho, "qmc_estimate": est})
        print("equi", rho, est, flush=True)

    # Random feasible correlation matrices through the unconstrained parameterisation.
    for i in range(320):
        C = random_correlation(rng, n)
        est = qmc_rejection(C, alpha, log2_size=18, seed=810_000 + i)
        out["random_correlations"].append(est)
    arr = np.asarray(out["random_correlations"])
    out["random_correlations_summary"] = {
        "count": int(arr.size),
        "mean": float(arr.mean()),
        "median": float(np.median(arr)),
        "min": float(arr.min()),
        "max": float(arr.max()),
        "q05": float(np.quantile(arr, 0.05)),
        "q95": float(np.quantile(arr, 0.95)),
        "count_above_alpha": int(np.sum(arr > alpha)),
    }

    # One-factor models.
    for i in range(160):
        a = rng.uniform(-0.95, 0.95, size=n)
        C = correlation_from_loadings(a)
        est = qmc_rejection(C, alpha, log2_size=18, seed=820_000 + i)
        out["one_factor"].append(est)
    arr2 = np.asarray(out["one_factor"])
    out["one_factor_summary"] = {
        "count": int(arr2.size),
        "mean": float(arr2.mean()),
        "max": float(arr2.max()),
        "count_above_alpha": int(np.sum(arr2 > alpha)),
    }
    out["equicorrelation_summary"] = {
        "max": max(x["qmc_estimate"] for x in out["equicorrelation"]),
        "max_rho": max(out["equicorrelation"], key=lambda x: x["qmc_estimate"])["rho"],
    }

    path = ROOT / "results" / "baselines.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: out[k] for k in out if k.endswith("summary")}, indent=2))
    print("wrote", path)


if __name__ == "__main__":
    main()
