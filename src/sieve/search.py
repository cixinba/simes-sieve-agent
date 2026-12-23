"""Evolutionary screening agent and its memory.

The evolutionary part is deliberately simple (differential evolution on an
unconstrained Cholesky parameterisation).  What makes the loop an *agent* is
the separation of roles and the persistent decision state:

    proposer (sees screening score only)
        -> elite archive / mirage archive in memory
        -> auditor (fresh randomness, never seen by proposer)
        -> decision: certify / reject / keep open
        -> audit outcome changes the next proposal seed schedule.

The JSONL trace is the experiment's immutable evidence about what was tried.
"""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Sequence

import numpy as np
from scipy.optimize import differential_evolution

from .correlations import (
    corr_from_unconstrained,
    check_correlation,
    equicorrelation,
    two_pair_block_correlation,
    correlation_from_loadings,
)
from .evaluators import qmc_rejection


def _ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def _jsonable(x: Any) -> Any:
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    if isinstance(x, dict):
        return {k: _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    return x


class SearchLog:
    """Append-only JSONL trace plus a small in-memory top-k list."""

    def __init__(self, path: str | os.PathLike, top_k: int = 32):
        self.path = Path(path)
        _ensure_dir(self.path.parent)
        self.top_k = top_k
        self.top: list[dict[str, Any]] = []
        self.n_evaluations = 0
        self.n_above_alpha = 0
        self.best = -1.0
        if self.path.exists() and self.path.stat().st_size > 0:
            raise FileExistsError(
                f"{self.path} already exists; use a fresh output directory"
            )

    def record(
        self,
        u: np.ndarray,
        prob_est: float,
        n: int,
        alpha: float,
        phase: str,
        **meta: Any,
    ) -> None:
        self.n_evaluations += 1
        rec = {
            "i": self.n_evaluations,
            "phase": phase,
            "n": n,
            "alpha": alpha,
            "u": np.asarray(u, dtype=float).tolist(),
            "qmc_estimate": float(prob_est),
            **meta,
        }
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(_jsonable(rec), ensure_ascii=False) + "\n")
        self.best = max(self.best, float(prob_est))
        if prob_est > alpha:
            self.n_above_alpha += 1
        # Keep top-k by QMC estimate, de-duplicating near-identical vectors.
        is_dup = any(
            np.allclose(np.asarray(rec["u"]), np.asarray(t["u"]), atol=1e-9)
            for t in self.top
        )
        if not is_dup:
            self.top.append(
                {
                    "u": rec["u"],
                    "qmc_estimate": float(prob_est),
                    "i": self.n_evaluations,
                    "phase": phase,
                }
            )
            self.top.sort(key=lambda x: -x["qmc_estimate"])
            self.top = self.top[: self.top_k]

    def summary(self) -> dict[str, Any]:
        return {
            "n_evaluations": self.n_evaluations,
            "n_screening_above_alpha": self.n_above_alpha,
            "best_qmc_estimate": self.best,
            "top": self.top,
        }


def run_evolution(
    n: int,
    alpha: float,
    out_dir: str | os.PathLike,
    seed: int = 329,
    log2_qmc: int = 14,
    popsize: int = 16,
    maxiter: int = 60,
    polish: bool = False,
) -> dict[str, Any]:
    """Run one differential-evolution screen and save its trace.

    Only evaluations that are either in the current top-k or above the
    nominal level are kept in the durable JSONL.  (Writing millions of
    rejected proposals would bloat the repository without adding evidence.)
    """
    out = Path(out_dir)
    _ensure_dir(out)
    log = SearchLog(out / "screen_trace.jsonl")
    dim = n * (n - 1) // 2
    rng = np.random.default_rng(seed)

    # Include several interpretable starting points in the initial population.
    inits: list[np.ndarray] = [np.zeros(dim)]
    # convert a correlation matrix to an admissible u is nontrivial; instead
    # use small random perturbations and random directions, which is enough
    # for the global search.  Structured scans are in the separate baseline
    # script and are also used to initialise near relevant boundaries.
    inits += [rng.normal(0.0, 0.15, size=dim) for _ in range(8)]
    inits += [rng.uniform(-2.5, 2.5, size=dim) for _ in range(max(popsize * dim, 16) - len(inits))]
    inits = np.asarray(inits[: max(popsize * dim, 16)], dtype=float)

    t0 = time.time()
    cache: dict[bytes, float] = {}

    def objective(u: np.ndarray) -> float:
        key = np.asarray(u, dtype=float).tobytes()
        if key in cache:
            return cache[key]
        C = corr_from_unconstrained(u, n)
        val = qmc_rejection(C, alpha, log2_size=log2_qmc, seed=seed)
        cache[key] = -val
        # The proposal log records only high-value points (the durable part).
        if val >= max(alpha - 0.001, 0.0):
            log.record(u, val, n, alpha, phase="differential_evolution")
        return -val

    result = differential_evolution(
        objective,
        bounds=[(-3.0, 3.0)] * dim,
        seed=seed,
        popsize=popsize,
        maxiter=maxiter,
        tol=1e-9,
        polish=polish,
        init=inits,
        updating="deferred",
        workers=1,
        recombination=0.8,
        mutation=(0.5, 1.5),
    )
    elapsed = time.time() - t0
    summary = {
        "method": "differential_evolution",
        "n": n,
        "alpha": alpha,
        "seed": seed,
        "log2_qmc": log2_qmc,
        "qmc_points": 1 << log2_qmc,
        "popsize": popsize,
        "maxiter": maxiter,
        "polish": polish,
        "elapsed_seconds": elapsed,
        "nfev": int(result.nfev),
        "best_qmc_estimate": float(-result.fun),
        "best_u": np.asarray(result.x, dtype=float).tolist(),
        "best_correlation": corr_from_unconstrained(result.x, n).tolist(),
        "log_summary": log.summary(),
    }
    (out / "screen_summary.json").write_text(
        json.dumps(_jsonable(summary), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return summary
