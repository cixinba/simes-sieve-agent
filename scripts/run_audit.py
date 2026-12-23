#!/usr/bin/env python3
"""Independently audit screened leads and write results/audit_n4.json."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sieve.correlations import corr_from_unconstrained, check_correlation  # noqa: E402
from sieve.audit import audit_candidate  # noqa: E402
from sieve.evaluators import iid_rejection  # noqa: E402


def load_leads(search_dir: Path):
    summary = json.loads((search_dir / "screen_summary.json").read_text(encoding="utf-8"))
    top = summary["log_summary"]["top"]
    # De-duplicate by u and keep the highest screening values.
    leads = []
    seen = set()
    for item in top:
        key = tuple(np.round(np.asarray(item["u"], dtype=float), 12))
        if key in seen:
            continue
        seen.add(key)
        leads.append(item)
    return summary, leads


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--search-dir", type=Path, default=ROOT / "results" / "search_n4")
    ap.add_argument("--out", type=Path, default=ROOT / "results" / "audit_n4.json")
    ap.add_argument("--n-audit", type=int, default=2_000_000)
    ap.add_argument("--n-top", type=int, default=4)
    ap.add_argument("--n-top-samples", type=int, default=8_000_000)
    ap.add_argument("--alpha", type=float, default=0.05)
    args = ap.parse_args()

    summary, leads = load_leads(args.search_dir)
    n = int(summary["n"])
    alpha = args.alpha
    records = []
    for i, item in enumerate(leads[:24]):
        u = np.asarray(item["u"], dtype=float)
        C = corr_from_unconstrained(u, n)
        ns = args.n_top_samples if i < args.n_top else args.n_audit
        aud = audit_candidate(C, alpha, n_samples=ns, seed=910_000 + 37 * i)
        records.append(
            {
                "rank_by_screen": i + 1,
                "u": u.tolist(),
                "correlation": C.tolist(),
                "screening_qmc_estimate": item["qmc_estimate"],
                "audit": aud,
            }
        )
        print(
            i + 1,
            "screen",
            round(item["qmc_estimate"], 6),
            "audit",
            round(aud.get("estimate", float("nan")), 6),
            "verdict",
            aud.get("verdict"),
            flush=True,
        )

    # A fixed reference point: independence, where equality P(reject)=alpha is known.
    C0 = np.eye(n)
    ref = iid_rejection(C0, alpha, n_samples=4_000_000, seed=700_003)
    ref["psd_check"] = check_correlation(C0)
    payload = {
        "n": n,
        "alpha": alpha,
        "search_summary": {
            "best_qmc_estimate": summary["best_qmc_estimate"],
            "nfev": summary["nfev"],
            "seed": summary["seed"],
            "qmc_points": summary["qmc_points"],
            "log_summary": summary["log_summary"],
        },
        "leads_audited": records,
        "reference_independence": ref,
        "notes": [
            "Audit samples use fresh independent pseudo-random numbers, not the Sobol normals used for screening.",
            "Wilson 95% intervals account for sampling noise but not for the fact that these candidates were selected from the screen; that selection is precisely why apparent leads can vanish.",
            "No audit result is a mathematical proof of P(reject) <= alpha; insufficient evidence of a violation is not a proof of the conjecture.",
        ],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print("wrote", args.out)


if __name__ == "__main__":
    main()
