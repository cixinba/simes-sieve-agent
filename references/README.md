# References and provenance

This folder records the sources used for the problem statement and for the
status discussion. The mathematical claims in the repository are all about
the explicitly stated Simes inequality; no result of a cited paper is claimed
as our own unless stated.

## Primary problem sources

1. Ziyu Chi, Aaditya Ramdas, Ruodu Wang. *Multiple testing under negative
   dependence.* Bernoulli 31(2), 2025, 1230–1255.
   DOI: 10.3150/24-BEJ1768. arXiv:2212.09706.
   - Eq. (13) and Remark 11 formulate the two-sided Gaussian Simes question.
2. Sanat K. Sarkar. *On controlling the false discovery rate in multiple
   testing of the means of correlated normals against two-sided alternatives.*
   arXiv:2304.05261 (2023). Section 1 independently describes the conjecture.
3. M. Colbrook et al. *AIM — Open Applied Problems*, Problem 329.
   https://github.com/MColbrook/AIM/blob/main/problems/329-two-sided-gaussian-simes.md
   Status on the problem page: OPEN, last checked 2026-09-18.

## Current partial progress (as checked on 2026-12-23)

4. Xianyang Zhang. *Exact Simes inequalities for two-sided Gaussian tests.*
   arXiv:2611.02513 (submitted 2026-11-02; 140 pages).
   - Proves covariance-uniform validity at sufficiently small levels for each
     fixed m; m=3 at alpha=0.05 via a computer-assisted proof; bounded-degree
     and slowly growing independent-block results.
   - Explicitly leaves the general fixed m / conventional alpha problem open.
   - The paper reports a computer-assisted certificate for the m=3, alpha=0.05
     step; we did not reproduce that certificate in this repository.
5. Edgar Dobriban. *The Benjamini–Hochberg procedure can fail to control the
   FDR for correlated two-sided Gaussian tests.* arXiv:2607.12208 (2026-07-13).
   - Concerns FDR with nonzero alternatives; the all-null Simes problem is not
     settled by this counterexample.

## Background references

6. Y. Benjamini, Y. Hochberg. *Controlling the false discovery rate: a
   practical and powerful approach to multiple testing.* JRSS B 57 (1995)
   289–300.
7. S. K. Sarkar. *Some probability inequalities for ordered MTP2 random
   variables: a proof of the Simes conjecture.* Annals of Statistics 26 (1998)
   494–504.
8. Y. Benjamini, D. Yekutieli. *The control of the false discovery rate in
   multiple testing under dependency.* Annals of Statistics 29 (2001)
   1165–1188.
9. R. J. Simes. *An improved Bonferroni procedure for multiple tests of
   significance.* Biometrika 73 (1986) 751–754.

## Agent-design context (not mathematical authority)

10. A. Novikov et al. *AlphaEvolve: a coding agent for scientific and
    algorithmic discovery.* 2025. https://deepmind.google/discover/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/
11. Xiaoyang Chen, Xiang Jiang et al. *Moonshine: an autonomous mathematical
    research agent centered on conjecture generation.* arXiv:2606.10806 (2026).
    https://github.com/DeepMathLLM/Moonshine

Access dates: 2026-12-23. Quoted status statements are the authors' claims and
are not independently certified by this project.
