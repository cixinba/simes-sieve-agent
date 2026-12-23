#!/usr/bin/env python3
"""Run one SIEVE differential-evolution screen."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sieve.search import run_evolution  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=4)
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--seed", type=int, default=329)
    ap.add_argument("--log2-qmc", type=int, default=14)
    ap.add_argument("--popsize", type=int, default=16)
    ap.add_argument("--maxiter", type=int, default=60)
    ap.add_argument("--out", type=Path, default=ROOT / "results" / "search_n4")
    ap.add_argument("--force", action="store_true", help="remove an existing output directory")
    args = ap.parse_args()

    out = args.out
    if out.exists():
        if not args.force:
            raise SystemExit(f"{out} exists; pass --force or choose another --out")
        import shutil

        shutil.rmtree(out)

    summary = run_evolution(
        n=args.n,
        alpha=args.alpha,
        out_dir=out,
        seed=args.seed,
        log2_qmc=args.log2_qmc,
        popsize=args.popsize,
        maxiter=args.maxiter,
    )
    print(json.dumps(
        {k: v for k, v in summary.items() if k not in ("log_summary", "best_correlation")},
        ensure_ascii=False,
        indent=2,
    ))
    print("saved", out / "screen_summary.json")


if __name__ == "__main__":
    main()
