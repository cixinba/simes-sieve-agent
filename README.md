# 人工智能与数学课程作业：SIEVE —— 面向 Simes 猜想的两侧高斯检验反例搜索智能体

> 一次**反证优先（falsification-first）**的计算探索：把“寻找反例”和“相信反例”分开。
> 本仓库是《人工智能与数学》课程作业项目。研究对象是 AIM 开放问题库中的
> [Problem 329: Simes error control for two-sided Gaussian tests](https://github.com/MColbrook/AIM/blob/main/problems/329-two-sided-gaussian-simes.md)。
> **重要说明：我们没有解决整个猜想。** 本仓库没有把数值证据冒充证明；它交付的是一个可复现的智能体、一个精确的“可检验假设”的表述、可问责的阴性结果，以及对一个经典相等类的独立核验。

**GitHub 仓库：** <https://github.com/cixinba/simes-sieve-agent>

## 1. 一句话版本

对任意 \(n\times n\) 相关矩阵 \(\Sigma\)（对角元为 1），令
\(Z\sim N_n(0,\Sigma)\)，\(P_i=2\Phi(-|Z_i|)\)，并令
\(S_n=\min_{1\le k\le n} nP_{(k)}/k\)。公开猜想是
\(\Pr(S_n\le\alpha)\le\alpha\) 对所有 \(n,\Sigma,\alpha\in(0,1)\) 成立。

本项目设计并实现了 **SIEVE**（**S**imes **I**nequality **E**xploration &
**V**erification **E**ngine）：它是一个 6 维相关矩阵空间上的进化搜索
“提议者”与一个使用**完全独立随机数**的“审计者”组成的闭环智能体。
我们在 \(n=4,\alpha=0.05\) 上：

- 让 SIEVE 进行了 3 个随机种子、共 **17,568 次目标函数评估**；
- 筛选阶段确实出现了 **1,881 个大于 0.05 的点估计**（最高 0.05127），
  但经过独立样本复核，**没有一个**通过“95% Wilson 区间整体高于 0.05”的违例门槛；
- 一个在 200 万样本审计下点为 0.050015 的边缘候选，在 **1 亿**新样本下回落到
  **0.04988**（SE \(2.18\times10^{-5}\)），说明它只是选择噪声；
- 同时，我们用初等排序计算严格证明了 \(n=4\) 的“两组各含两个完全重复
  \(p\) 值”的相等类 \(\Pr(S_4\le\alpha)=\alpha\)，并用 300 万次模拟交叉检查。

因此：**没有找到可声称的反例；没有证明原猜想。** 但仓库给出了一个可复现的
“如何不被优化器骗到”的完整案例，以及开放问题当前边界的可检验记录。

## 2. 交付物

| 交付物 | 位置 |
| --- | --- |
| 中文作业报告（含方法、结果、局限、复现） | [`docs/report.md`](docs/report.md) · [`docs/SIEVE_作业报告.docx`](docs/SIEVE_作业报告.docx) · [`PDF`](docs/SIEVE_作业报告.pdf) |
| 可运行智能体与工具 | [`src/sieve/`](src/sieve/) |
| 运行脚本 | [`scripts/`](scripts/) |
| 固化结果（JSON） | [`results/`](results/) |
| 单元测试 | [`tests/`](tests/) |
| 图片 | [`results/figures/`](results/figures/) |

报告中的四条主线：

1. **数学问题**：Simes 全局零假设检验在任意相关、两侧 Gaussian 零分布下是否水平有效。
2. **所用智能体**：SIEVE；模块、状态、闭环协议与伪代码。
3. **数学结果与方法**：阈值化恒等式、Cholesky 参数化、随机化 QMC 筛选、独立 IID+Wilson 审计、两块重复相等类的精确证明；以及完整的阴性/边缘/复核记录。
4. **代码与上传**：仓库可直接 `pip install -e .`，全部结果可由固定种子复现。

## 3. 快速开始

```bash
# Python 3.10+；作者环境为 Python 3.12、NumPy 2.5、SciPy 1.18
python -m venv .venv
# Windows: .venv\Scripts\activate        Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pip install -e .

# 1) 单元测试
pytest -q

# 2) 运行一个搜索种子（约 8 秒，CPU）
python scripts/run_search.py --n 4 --alpha 0.05 --seed 329 --out results/search_n4 --force

# 3) 用全新随机数审计前 24 个筛选候选（约 1 分钟）
python scripts/run_audit.py --search-dir results/search_n4 --out results/audit_n4.json

# 4) 结构基准、核验、作图
python scripts/run_baselines.py
python scripts/verify_claims.py
python scripts/make_figures.py
```

三个种子（329/330/331）的完整运行和聚合：

```bash
python scripts/run_search.py --seed 330 --out results/search_n4_seed330 --force
python scripts/run_search.py --seed 331 --out results/search_n4_seed331 --force
python scripts/run_audit.py --search-dir results/search_n4_seed330 --out results/audit_n4_seed330.json
python scripts/run_audit.py --search-dir results/search_n4_seed331 --out results/audit_n4_seed331.json
python scripts/summarize_multiseed.py
```

> 为节省 GitHub 体积，仓库不包含 `.deps/`。上表所有 JSON 均由这些脚本生成并已提交。

## 4. 关键结果速览

\(n=4,\alpha=0.05\)。完整表见 [`results/multiseed_summary.json`](results/multiseed_summary.json)。

| 搜索种子 | DE 目标函数评估 | 筛选值最高 | 最高筛选候选的独立审计 | 该种子 24 个审计中的最高 |
| ---: | ---: | ---: | ---: | ---: |
| 329 | 5,856 | 0.051270 | 0.049804 (8M) | 0.049947 |
| 330 | 5,856 | 0.051086 | 0.049213 (8M) | 0.049871 |
| 331 | 5,856 | 0.051147 | 0.049591 (8M) | 0.050015\(^\dagger\) |

\(^\dagger\) 唯一高于 0.05 的审计点估计来自种子 331 的第 19 名候选；它是
200 万样本下 0.050015（95% Wilson 区间 [0.049714, 0.050318]），
不是统计认证的违例。1200 万独立样本仍为 0.050015，但 **1 亿**新样本
得到 **0.049878**，标准误 \(2.18\times 10^{-5}\)，相对 0.05 的 z 值为 **-5.62**。
详见 [`results/marginal_100m.json`](results/marginal_100m.json) 和图
[`fig_marginal_power.png`](results/figures/fig_marginal_power.png)。

![筛选与独立审计](results/figures/fig_audit.png)

筛选使用差分进化反复查看同一个 Sobol 点集；它会“记住”随机波动。
审计使用从未参与提议的独立 PRNG 样本，因此筛选超过名义水平的 1,881 次
记录并没有变成反例。这是本项目最重要的方法论结果。

## 5. 智能体 SIEVE 不是什么、是什么

- **不是**调用某个通用大模型“写一段证明”的包装器，也不是 Moonshine 的复刻。
- **是**一个领域专用、可检验的提议—审计智能体：它有状态（记忆带、精英/
  幻影 archive、策略计数）、有行动（在相关矩阵空间中变异/重组）、有反馈
  （QMC 筛选分 vs 独立 IID 审计）、有停止规则。
- 设计上借鉴了 AlphaEvolve 的“候选程序—评价器—进化”和
  Moonshine 的“持久项目记忆—工具验证—多重记录”思想，但本仓库的实现完全
  独立、依赖极少、无需 API key。

```text
             ┌──────────── 记忆：search_n4/screen_trace.jsonl ────────────┐
             │  精英候选 / 幻影候选 / 每个种子的最佳值 / 是否通过审计     │
             └───────────────────────┬───────────────────────────────────┘
                                     │
  Sobol 点集（固定、被重复使用）       ▼
  ┌────────────────────┐     ┌─────────────────────┐
  │ 筛选评价器 qmc     │◀────│ 提议者 DE           │
  │ 16384 个点         │     │ 6 维 Cholesky 参数  │
  └─────────┬──────────┘     └──────────┬──────────┘
            │ 只把高于阈值的候选记入日志 │
            └──────────────┬────────────┘
                           ▼
              ┌─────────────────────────┐
              │ 审计者：全新 IID 样本   │
              │ 2M–8M 样本、Wilson 区间 │
              └───────────┬─────────────┘
                          ▼
          certify？ ── 通过则需精确证书；本仓库尚未出现
                          │
                  否：幻影档案 + 更大样本？
```

## 6. 仓库结构

```text
simes-sieve-agent/                    ← GitHub 仓库名
├── README.md
├── LICENSE
├── CITATION.cff
├── requirements.txt
├── pyproject.toml
├── .gitignore
├── src/sieve/
│   ├── simes.py             Simes 统计量、阈值恒等式、两块相等类
│   ├── correlations.py      无约束参数 → SPD 相关矩阵；PSD 检查
│   ├── evaluators.py        Sobol QMC 筛选；IID + Wilson 审计
│   ├── audit.py             审计裁决规则
│   └── search.py            DE 提议者、JSONL 记忆、运行摘要
├── scripts/                 运行/复核/作图脚本
├── results/                 固化 JSON 与图
├── tests/                   pytest 单元测试
├── docs/
│   ├── report.md            中文主报告
│   └── SIEVE_作业报告.docx / .pdf
└── references/              关键文献快照与声明（见下）
```

## 7. 结果边界（请一定读）

- **未解决。** 我们既没有证明猜想对所有 \(n,\Sigma,\alpha\) 成立，也没有找到一个
  通过独立验证的反例。本项目不是 2026 年那篇部分进展论文的替代品；恰恰相反，
  它是针对其仍开放的 \(n=4,\alpha=0.05\) 区域做的一次独立的、可审计的尝试。
- **数值不等于证明。** 一个随机化审计最多说明“在此样本量下没有看到违例”；
  反过来，如果在某候选上 Wilson 区间整体高于 \(\alpha\)，下一步仍然需要
  严格的有理/区间算术证书，而不能直接宣称反例。
- **搜索空间是 4×4 相关矩阵的一个连续子集，通过 Cholesky 参数化覆盖**
  （严格说是所有正定相关矩阵；奇异边界由单独的相等类讨论处理）。
- **\(\alpha\) 只取了 0.05，维度主力是 \(n=4\)**；结构化基线补充扫描了若干
  \(n=4\) 的等相相关矩阵与随机正定相关矩阵。我们**没有**检验全部 \(n\) 或全部 \(\alpha\)。
- **QMC 点集被 DE 重复使用，会产生选择偏差**；因此文中的“筛选超过 0.05”
  只作为“可见候选”，绝不当成证据。反例的判定权只在独立审计者手里。

## 8. 引用与致谢

如果这个仓库对你有帮助，请引用 `CITATION.cff`，并优先引用下面这些原始数学文献：

- Z. Chi, A. Ramdas, R. Wang. *Multiple testing under negative dependence.* Bernoulli 31(2), 2025. [DOI](https://doi.org/10.3150/24-BEJ1768) · [arXiv:2212.09706](https://arxiv.org/abs/2212.09706)
- S. K. Sarkar. *On controlling the false discovery rate in multiple testing of the means of correlated normals against two-sided alternatives.* [arXiv:2304.05261](https://arxiv.org/abs/2304.05261)
- X. Zhang. *Exact Simes inequalities for two-sided Gaussian tests.* [arXiv:2611.02513](https://arxiv.org/abs/2611.02513)（2026-11-02；部分结果，不是全解）
- E. Dobriban. *The Benjamini–Hochberg procedure can fail to control the FDR for correlated two-sided Gaussian tests.* [arXiv:2607.12208](https://arxiv.org/abs/2607.12208)（非零备择；不解决全零 Simes 问题）
- AIM 开放问题库：[Problem 329](https://github.com/MColbrook/AIM/blob/main/problems/329-two-sided-gaussian-simes.md)

本项目的智能体是课程设计的一部分，不声称是 AlphaEvolve 或 Moonshine 的官方实现。
详见 [`docs/report.md`](docs/report.md) 的“文献状态”与“诚实声明”。

若要重新生成 Word 报告，可执行 `pip install -r requirements-docs.txt` 后运行
`python scripts/build_report_docx.py`。

## 9. License

代码与文本采用 MIT License；见 [`LICENSE`](LICENSE)。
