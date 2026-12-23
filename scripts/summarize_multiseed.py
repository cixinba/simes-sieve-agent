#!/usr/bin/env python3
"""Aggregate the three seeded search+audit runs into one compact table."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    rows = []
    for seed in (329, 330, 331):
        s = json.loads((ROOT / "results" / f"search_n4{'' if seed == 329 else '_seed' + str(seed)}" / "screen_summary.json").read_text(encoding="utf-8"))
        a = json.loads((ROOT / "results" / f"audit_n4{'' if seed == 329 else '_seed' + str(seed)}.json").read_text(encoding="utf-8"))
        leads = a["leads_audited"]
        audits = [x["audit"] for x in leads]
        rows.append(
            {
                "seed": seed,
                "nfev": s["nfev"],
                "logged_screening_evaluations": s["log_summary"]["n_evaluations"],
                "screening_above_alpha": s["log_summary"]["n_screening_above_alpha"],
                "best_screen_estimate": s["best_qmc_estimate"],
                "leads_audited": len(leads),
                "audit_min_estimate": min(x["estimate"] for x in audits),
                "audit_max_estimate": max(x["estimate"] for x in audits),
                "audit_certified_violations": sum(
                    1 for x in audits if x["verdict"] == "STATISTICAL_VIOLATION_NEEDS_EXACT_CERTIFICATE"
                ),
                "best_lead_screen": leads[0]["screening_qmc_estimate"],
                "best_lead_audit": leads[0]["audit"]["estimate"],
            }
        )
    out = {"seeds": rows}
    (ROOT / "results" / "multiseed_summary.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
