#!/usr/bin/env python3
"""Create report figures from saved experiment results (Matplotlib, Agg)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

plt.rcParams.update(
    {
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.dpi": 160,
        "savefig.bbox": "tight",
    }
)


def main() -> None:
    out = ROOT / "results" / "figures"
    out.mkdir(parents=True, exist_ok=True)
    audit = json.loads((ROOT / "results" / "audit_n4.json").read_text(encoding="utf-8"))
    leads = audit["leads_audited"]
    # Figure 1: screened vs audited.
    k = min(12, len(leads))
    screen = [x["screening_qmc_estimate"] for x in leads[:k]]
    aud = [x["audit"]["estimate"] for x in leads[:k]]
    lo = [x["audit"]["estimate"] - x["audit"]["wilson95_low"] for x in leads[:k]]
    hi = [x["audit"]["wilson95_high"] - x["audit"]["estimate"] for x in leads[:k]]
    x = np.arange(k)
    fig, ax = plt.subplots(figsize=(9.2, 4.0))
    ax.axhline(audit["alpha"], color="#b3261e", lw=1.4, ls="--", label="nominal level α = 0.05")
    ax.plot(x, screen, "o", color="#e08a1e", ms=6, label="screen: reused Sobol estimate")
    ax.errorbar(x, aud, yerr=[lo, hi], fmt="o", color="#1f5fa8", capsize=3, ms=4.5,
                label="audit: fresh IID estimate, 95% Wilson CI")
    ax.set_xticks(x)
    ax.set_xticklabels([str(i + 1) for i in x])
    ax.set_xlabel("candidate rank by screening estimate")
    ax.set_ylabel("estimated rejection probability")
    ax.set_title("SIEVE: apparent counterexamples dissolve under independent audit")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=3, fontsize=8, frameon=False)
    ax.grid(axis="y", alpha=0.25)
    fig.savefig(out / "fig_audit.png")
    plt.close(fig)

    # Figure 2: equicorrelation scan.
    base = json.loads((ROOT / "results" / "baselines.json").read_text(encoding="utf-8"))
    rho = [x["rho"] for x in base["equicorrelation"]]
    val = [x["qmc_estimate"] for x in base["equicorrelation"]]
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    ax.axhline(audit["alpha"], color="#b3261e", ls="--", lw=1.3, label="α")
    ax.plot(rho, val, "o-", color="#1f5fa8", ms=4, lw=1.5, label="SIEVE estimate (Sobol)")
    ax.set_xlabel(r"equicorrelation $\rho$ ($\rho>-1/3$ for $n=4$)")
    ax.set_ylabel("estimated rejection probability")
    ax.set_title("Equicorrelated four-test family: no excess over α")
    ax.legend(frameon=False)
    ax.grid(alpha=0.25)
    fig.savefig(out / "fig_equicorrelation.png")
    plt.close(fig)

    # Figure 3: histogram of random correlation matrices.
    vals = np.asarray(base["random_correlations"], dtype=float)
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.hist(vals, bins=26, color="#70a5d8", edgecolor="white")
    ax.axvline(audit["alpha"], color="#b3261e", ls="--", lw=1.4, label="α = 0.05")
    ax.set_xlabel("Sobol estimate of rejection probability")
    ax.set_ylabel("count of correlation matrices")
    ax.set_title("Random feasible correlation matrices (320 draws)")
    ax.legend(frameon=False)
    fig.savefig(out / "fig_random_hist.png")
    plt.close(fig)

    # Figure 4: sample-size follow-up of the one marginal reading (seed 331).
    p1 = ROOT / "results" / "marginal_recheck.json"
    p2 = ROOT / "results" / "marginal_100m.json"
    if p1.exists() and p2.exists():
        a = json.loads(p1.read_text(encoding="utf-8"))
        b = json.loads(p2.read_text(encoding="utf-8"))
        labels = ["2M (audit)", "12M (recheck)", "100M (follow-up)"]
        vals = [a["audit_2m"]["estimate"], a["recheck_12m"]["estimate"], b["estimate"]]
        lows = [a["audit_2m"]["wilson95_low"], a["recheck_12m"]["wilson95_low"],
                b["estimate"] - 1.959963984540054 * b["se"]]
        highs = [a["audit_2m"]["wilson95_high"], a["recheck_12m"]["wilson95_high"],
                 b["estimate"] + 1.959963984540054 * b["se"]]
        y = [0, 1, 2]
        fig, ax = plt.subplots(figsize=(6.4, 3.2))
        ax.axvline(0.05, color="#b3261e", ls="--", lw=1.3, label="α = 0.05")
        ax.errorbar(vals, y, xerr=[np.array(vals) - np.array(lows), np.array(highs) - np.array(vals)],
                    fmt="o", color="#1f5fa8", capsize=4)
        ax.set_yticks(y)
        ax.set_yticklabels(labels)
        ax.set_xlabel("estimated rejection probability")
        ax.set_title("A marginal lead disappears with a larger independent sample")
        ax.set_xlim(min(lows) - 0.00015, max(highs) + 0.00015)
        ax.legend(frameon=False, loc="lower left")
        fig.savefig(out / "fig_marginal_power.png")
        plt.close(fig)

    print("wrote figures to", out)


if __name__ == "__main__":
    main()
