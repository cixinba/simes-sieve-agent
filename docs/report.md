# 用反例搜索智能体 SIEVE 攻击一个未解决的统计猜想

### —— 两侧高斯 Simes 检验：一次可审计的计算探索

> 课程：《人工智能与数学》课程作业  
> 项目类型：自研领域智能体 + 开放数学猜想的计算研究  
> 代码与全部结果：见仓库根目录 `README.md` 与 `results/`  
> 核查日期：2026-12-23

**代码仓库：** <https://github.com/cixinba/simes-sieve-agent>

## 摘要

本项目研究 AIM 开放问题库中的第 329 号问题：**任意相关结构下，两侧高斯检验的 Simes 全局零假设检验是否总能把第一类错误控制在名义水平 \(\alpha\) 以内？**
这是一个标准的应用数学/数理统计问题，直接关系到高通量实验中的多重检验。

按照作业“设计一个智能体来攻击未解猜想”的要求，我们没有调用一个通用聊天模型来“生成证明”，而是设计并实现了一个领域专用的**反证优先智能体 SIEVE**（Simes Inequality Exploration & Verification Engine）。它的提议者用差分进化在 4 阶相关矩阵的 6 维连续空间里搜索高拒绝概率的协方差结构；它的审计者使用**完全独立于搜索过程的随机数**和 Wilson 置信区间，只有经过审计的结果才会进入结论。

得到的结论必须分成三层说清楚：

1. **可严格核验的数学内容**：证明了拒绝事件等价于四个绝对值阈值事件；用初等排序讨论了 \(n=4\) 中 \(\Sigma=\operatorname{diag}(J_2,J_2)\) 的“两组重复 \(p\) 值”相等类，给出闭式 \(\Pr(S_4\le\alpha)=\alpha\)，并用 300 万次模拟交叉检查；另用 20 万样本逐条核对了阈值形式与原始 Simes 形式，0 个不一致。
2. **系统性的计算证据**：3 个独立种子共 17,568 次目标函数评估；筛选阶段出现了 1,881 个高于 0.05 的点估计（最高 0.05127），但对 72 个顶尖候选做独立抽样复核后，没有一个构成统计上显著的违例。筛选阶段都是同一个 Sobol 点集被反复优化后产生的选择偏差。一个边缘候选在 1 亿新样本下为 0.04988（标准误 \(2.18\times10^{-5}\)）。
3. **没有做到的事**：没有给出完整证明，也没有找到严格反例；因此本报告**不宣称解决了 Simes 猜想**。我们交付的是一次诚实、可复现、可审计的“攻击记录”和一个发现自身假阳性并修正的智能体。

---

## 1. 研究的数学问题

### 1.1 猜想的精确陈述

设 \(n\ge1\)，\(\Sigma=(\sigma_{ij})\) 是任意 \(n\times n\) 实对称半正定矩阵，且 \(\sigma_{ii}=1\)。令

\[
Z=(Z_1,\dots,Z_n)\sim N_n(0,\Sigma),\qquad
P_i=2\Phi(-|Z_i|),\quad i=1,\dots,n,
\]

其中 \(\Phi\) 是标准正态分布函数。每个 \(P_i\) 是对零均值作**两侧**检验的 Gaussian \(p\) 值；在完全零假设下每个 \(P_i\) 都服从 Uniform\((0,1)\)。把次序统计量记为 \(P_{(1)}\le\dots\le P_{(n)}\)，并定义 Simes 统计量

\[
S_n=\min_{1\le k\le n}\,\frac{nP_{(k)}}{k}.
\]

**Simes 猜想（两侧 Gaussian、任意相关版本）**：是否对所有 \(n\)、所有上述 \(\Sigma\)、所有 \(\alpha\in(0,1)\) 都有

\[
\Pr\{S_n\le\alpha\}\le\alpha\quad ?
\]

等价地：拒绝“存在至少一个信号”的规则 \(P_{(k)}\le k\alpha/n\)，在全体原假设都为真时，错误拒绝的概率是否不超过名义水平 \(\alpha\)？原问题页面还指出，只需考虑正定相关矩阵；再用 \((1-\varepsilon)\Sigma+\varepsilon I_n\) 逼近可延拓到半正定矩阵。

### 1.2 为什么它是应用数学问题

这是**多重假设检验**的核心问题之一。基因表达、全基因组关联分析、传感器阵列、A/B 测试等场景同时在成千上万个原假设上做检验；Simes 检验和 Benjamini–Hochberg 步骤是控制错误发现率最常用的程序。实际数据的检验统计量通常相关，而且备择方向未知，所以要用两侧检验。若 \(\Pr(S_n\le\alpha)\le\alpha\) 对所有相关矩阵成立，则全零情形下的 Simes 水平可以免去对相关结构的保守修正；若存在反例，则常用的“直接用线性阈值”的做法需要重新审视。

对统计专业本科生而言，它把课堂里的正态分布、次序统计量、协方差矩阵、Monte Carlo 和多重检验串成了一条线；对《人工智能与数学》课程而言，它提供了一个反馈清楚、验证严格、但搜索极难的测试场。

### 1.3 文献状态（截至 2026-12-23 的公开资料）

- Chi、Ramdas、Wang 在 *Multiple testing under negative dependence*（Bernoulli，2025；arXiv:2212.09706）的式 (13) 与 Remark 11 中明确提出这个两侧 Gaussian Simes 猜想。
- Sarkar（arXiv:2304.05261）在引言中独立说明了该猜想的背景，并证明了**加权**版本的部分结果；这不是未加权 Simes 猜想的解。
- AIM 问题库第 [329 号](https://github.com/MColbrook/AIM/blob/main/problems/329-two-sided-gaussian-simes.md)将状态列为 `OPEN`（页面 last checked: 2026-09-18）。
- 2026-11-02，Zhang 的 140 页预印本 *Exact Simes inequalities for two-sided Gaussian tests*（arXiv:2611.02513）取得重要部分进展：对每个固定 \(m\)，证明了当 \(\alpha\) 足够小时对**所有**协方差成立；对 \(m=3\) 且 \(\alpha=0.05\) 给出计算机辅助证明；另证明固定相关邻居数、独立块大小缓慢增长等情形。该文摘要明确说一般固定 \(m\) 与通常 \(\alpha\) 的问题仍未解决；第三方评论 Pith Review 指出 \(m=3,\alpha=0.05\) 步骤的计算机证书没有随预印本附带，本项目也没有复现该证书。
- Dobriban（arXiv:2607.12208，2026-07）在**有非零信号**时给出 BH 的 FDR 反例；它不涉及“所有原假设都为真”的 Simes 问题。

因此，即使考虑上述最新进展，\(n=4\)、\(\alpha=0.05\) 的未加权情形仍是公开挑战。本文把它作为 SIEVE 的主要攻击目标。

---

## 2. 用的哪个智能体：SIEVE

### 2.1 设计立场

普通的“让大模型猜一个反例”有三个问题：模型可能对数值没有概念；生成器会挑对自己有利的样本；大模型产生的“证明”很难核查。SIEVE 的设计把**提议**、**审计**和**记忆**严格分开：

- **提议者**可以“不诚实”地利用任何搜索偏见：它会反复看同一批随机数、记住高分点、局部变异。
- **审计者**从没见过这些随机数；它用新的独立样本做假设检验，只对候选说“证据够不够强”。
- **控制器**记录每次筛选、审计和放行，任何结论都可以追溯到 JSON 行。

这不是通用 LLM 智能体；它是一个可复现的、程序化的“科学发现循环”的课程原型。设计灵感来自 AlphaEvolve 的“候选—自动评价器—进化”和 Moonshine 的“持久记忆—工具验证”思路，但代码完全独立，无需 API key。

### 2.2 体系结构

| 模块 | 作用 | 对应代码 |
| --- | --- | --- |
| 问题形式化 | 把 Simes 事件变成四个阈值事件，给出 \(p\) 值与 \(Z\) 两套等价表达 | `sieve/simes.py` |
| 候选表示 | 用 \(n(n-1)/2\) 维无约束参数 + Cholesky 行球参数化生成正定相关矩阵 | `sieve/correlations.py` |
| 筛选评价器 | 用固定 scrambled Sobol 点集估计拒绝概率（快，但和提议者共享随机性） | `sieve/evaluators.py: qmc_rejection` |
| 提议者 | 差分进化 (DE)：变异、交叉、选择；带种子与精英记忆 | `sieve/search.py` |
| 审计者 | 独立伪随机正态样本；Wilson 95% 区间；通过则升级 | `sieve/evaluators.py: iid_rejection`，`sieve/audit.py` |
| 记忆 | `screen_trace.jsonl` 追加式高分轨迹、每种子 top-32、汇总 JSON | `sieve/search.py: SearchLog` |

### 2.3 算法（一次典型回合）

```text
输入: n=4, alpha=0.05, Sobol 点数 2^14, DE 预算 5856 次/种子
对每个种子 s ∈ {329,330,331}:
  初始化 DE 种群：包含独立相关矩阵(θ=0)与随机可行参数
  for t = 1 .. T:
    提议者从筛选评价器获得 f(θ) 的 -估计值
      估计值 = fraction of 16384 个 Sobol 点使 Simes 拒绝
      若估计值 >= 0.049: 写入 screen_trace.jsonl（含 θ 和分数）
    用 DE 产生下一代（保留高估计值的候选）
  从记忆的 top 中按筛选值选 24 个候选
  对每个候选:
    用全新 IID 正态样本重新估计 (前4名各 8,000,000 样本，其余 2,000,000)
    计算 95% Wilson 区间
    若 区间下界 > 0.05: 标记为“需要严格证书的统计违例”
    否则: 登记为幻影候选（FAILS_TO_CERTIFY_VIOLATION）
输出: 审计记录、违例数、每种子最高值、图表
```

其中“需要严格证书”这个门槛故意定得很高：即使审计点估计超过 0.05，只要置信区间还包含 0.05，就不能放到结论里。

### 2.4 SIEVE 与普通“进化算法”的区别

普通进化算法只有一个适应度。SIEVE 有两个**信息隔离**的评价器：可见的筛选分与不可见的审计分。提议者只能优化前者；结论只根据后者。这个隔离在文献里通常叫 held-out evaluation，在科学发现智能体里对应“独立验证器”；它是一个小小的算法设计选择，却直接决定了本项目的中心现象：**筛选分数越高，越可能是过拟合了筛选随机数，而不是越接近反例。**

---

## 3. 用到的数学方法

### 3.1 把 Simes 统计量变成四个阈值事件

因为 \(P_i\) 是 \(|Z_i|\) 的严格减函数，\(P_{(k)}\le k\alpha/n\) 等价于第 \(k\) 大的 \(|Z_i|\) 超过

\[
t_k=\Phi^{-1}\!\left(1-\frac{k\alpha}{2n}\right).
\]

因此，对 \(n=4,\alpha=0.05\)，\(t_1>t_2>t_3>t_4\)（因为 \(k\alpha/(2n)\) 递增）为

\[
(2.4977054744,\ 2.2414027276,\ 2.0802784525,\ 1.9599639845).
\]

这些不是“四个独立检验的阈值”，而是同一个 Simes 事件的分层写法：

\[
S_4\le0.05 \Leftrightarrow \{\max_i|Z_i|\ge t_1\}\cup\{\text{至少2个}|Z_i|\ge t_2\}
\cup\{\text{至少3个}|Z_i|\ge t_3\}\cup\{\text{至少4个}|Z_i|\ge t_4\}.
\]

程序 `sieve.simes.rejects_from_abs_z` 直接实现该形式；`verify_claims.py` 在 20 万个相关 Gaussian 样本上同时计算原 Simes 统计量与阈值形式，结果为 **200,000 个样本中 0 个不一致**，两个估计均为 0.04916。这一步把后续所有评价都建立在同一个精确恒等式上，而且排除了“排序方向写反”“漏掉最大值阈值”之类的低级错误。

### 3.2 相关矩阵的无约束参数化

每个正定相关矩阵有唯一的 Cholesky 因子 \(L\)，对角元为正且每行范数为 1。把第 \(i\) 行严格下三角部分记为 \(v_i\in\mathbb{R}^i\)，则 \(\|v_i\|<1\)，对角元为 \(\sqrt{1-\|v_i\|^2}\)。令

\[
u\in\mathbb{R}^{n(n-1)/2},\qquad
r=\tanh\|u\|,\qquad v=r\,u/\|u\|\ (\|u\|>0),\quad v=0\ (u=0).
\]

把各 \(v_i\) 按行拼起来得到 \(L(u)\)，再令 \(\Sigma(u)=L(u)L(u)^\top\)。该映射覆盖所有正定相关矩阵，且无需处理边界约束；DE 直接在 \(\mathbb{R}^6\) 里用 `[-3,3]` 的 box。每个候选都检查对称性、对角元、最小特征值（`check_correlation`）。本报告指出的所有候选矩阵最小特征值均约为 0.72 或更大，确实在可行域内部。

### 3.3 有偏快筛与独立审计

**快筛**：用 2^14=16,384 个 scrambled Sobol 点生成 \(G\sim N(0,I_4)\)，对候选 \(C\) 算 \(G L_C^\top\)，直接数拒绝比例 \(\hat p_{\rm qmc}\)。这个估计对单个候选很便宜，但它被 DE 共享使用约 5,856 次；取最大值会把随机波动系统性地推高。这在统计上叫选择偏差或 optimizer's curse。

**审计**：对候选重新生成 \(N\) 个**新的**伪随机标准正态向量，算拒绝数 \(X\sim{\rm Binomial}(N,p)\)。采用 Wilson 得分区间（\(z=1.96\)）：

\[
\left(\hat p+\frac{z^2}{2N}\right)\left(1+\frac{z^2}{N}\right)^{-1}
\ \pm\ 
z\left(1+\frac{z^2}{N}\right)^{-1}
\sqrt{\left(\hat p(1-\hat p)+\frac{z^2}{4N}\right)\frac{1}{N}}.
\]

只有区间下界大于 \(\alpha\) 才升级为“统计违例（还需严格证书）”。即使用这个保守门槛，点估计高于 \(\alpha\) 的候选也会被记为“未定”，从而进入更大的样本复核。

### 3.4 两块重复相等类的闭式结果

**命题（\(n=4\) 的两组重复 \(p\) 值）**：令 \(\Sigma_0=\operatorname{diag}(J_2,J_2)\)，其中 \(J_2\) 是 2 阶全 1 方阵。则对任意 \(\alpha\in(0,1)\)，

\[
\Pr_{\Sigma_0}(S_4\le\alpha)=\alpha.
\]

**证明**：在 \(\Sigma_0\) 下，\((Z_1,Z_2,Z_3,Z_4)=(X,X,Y,Y)\)，其中 \(X,Y\) 为独立标准正态。两个两侧 \(p\) 值分别是 \(U=2\Phi(-|X|)\)、\(V=2\Phi(-|Y|)\)，独立同分布 Uniform\((0,1)\)，于是排序后的四个 \(p\) 值为 \(U,U,V,V\)（按大小重排）。若 \(U\le V\)，则 \(P_{(1)}=P_{(2)}=U\)，\(P_{(3)}=P_{(4)}=V\)，从而

\[
S_4=\min\{4U,2U,4V/3,V\}=\min(2U,V).
\]

若 \(V<U\)，对称地 \(S_4=\min(2V,U)\)。因此

\[
\Pr(S_4\le\alpha)
=2\Pr\bigl(U\le V,\ \min(2U,V)\le\alpha\bigr).
\]

在区域 \(U\le V\) 上，\(\{2U\le\alpha\}\cup\{V\le\alpha\}\) 的补集是 \(\alpha/2<U\le V,\ V>\alpha\)。于是该区域概率为

\[
\int_0^{\alpha/2}(1-u)\,du+\int_{\alpha/2}^{\alpha}(v-\alpha/2)\,dv
=\left(\frac\alpha2-\frac{\alpha^2}{8}\right)+\frac{\alpha^2}{8}
=\frac\alpha2.
\]

另一半对称也是 \(\alpha/2\)，相加得到 \(\alpha\)。证毕。

这个命题是 Zhang（2026）相等类定理的一个 \(n=4\) 特例的初等核验，不是新定理；我们把推导、代码和 300 万次模拟放在仓库里，是为了确保自己的“相等类直觉”没有把不等号方向或重复计数搞错。模拟估计 0.049958，标准误 \(1.26\times10^{-4}\)，与 0.05 相容。

### 3.5 为什么不能直接拿 QMC 最大值当反例

设固定随机点集下，对每个候选的 QMC 估计有随机误差 \(e(C)\)，我们又在 \(m\) 个候选里取最大值。即使每个候选都满足 \(\mathbb{E}[\hat p(C)]=p(C)\le\alpha\)，也有

\[
\mathbb{E}\left[\max_{1\le j\le m}\hat p(C_j)\right]
\ge \max_j p(C_j)+\text{选择造成的正偏差}.
\]

我们的三组种子分别出现了 696、544、641 个筛选点估计高于 0.05 的情况，但独立审计把它们全部拉回 \(\alpha\) 以下（或仅留下一个 0.050015 的点估计）。这正是一个“多个候选、共享噪声、取最大”的经典陷阱。

---

## 4. 结果

### 4.1 三种子搜索与审计

主实验固定 \(n=4,\alpha=0.05\)，每个种子使用 2^14 个 Sobol 筛选点、DE 种群大小 16、最大迭代 60、共 5,856 次目标函数评估。三个种子相互独立。结果如下（完整 JSON 见 `results/multiseed_summary.json`）：

| 种子 | 目标函数评估 | 筛选值最高 | 该最高候选审计（独立 IID） | 该种子 24 个审计中最高 |
| ---: | ---: | ---: | ---: | ---: |
| 329 | 5,856 | 0.051270 | 0.049804（8,000,000 样本；95% CI 0.049653–0.049955） | 0.049947 |
| 330 | 5,856 | 0.051086 | 0.049213（8,000,000 样本） | 0.049871 |
| 331 | 5,856 | 0.051147 | 0.049591（8,000,000 样本） | 0.050015\(^\dagger\) |

\(^\dagger\) 唯一高于 0.05 的审计点估计：2,000,000 样本下 \(X/N=100030/2000000=0.050015\)，95% Wilson 区间 [0.049714, 0.050318]，因此裁决为“未定”，不是违例。随后在同一矩阵上用新种子抽 12,000,000 个样本，仍得 0.050015；但这仍不足以在 95% 水平上排除 0.05。最后用 100,000,000 个全新样本，得 \(X=4{,}987{,}771\)，\(\hat p=0.04987771\)，SE \(=2.18\times10^{-5}\)，相对 0.05 的 \(z=-5.62\)。这说明该边缘读数是小概率抽样波动，不是反例。详见 `results/marginal_recheck.json`、`results/marginal_100m.json` 与图 3。

**审计汇总**：三个种子共审计 72 个候选，71 个直接为 `FAILS_TO_CERTIFY_VIOLATION`，1 个为 `INCONCLUSIVE_POINT_ESTIMATE_ABOVE_ALPHA`；经过 1 亿样本复核后没有任何候选可升级。整个流程没有产生需严格证书的 `STATISTICAL_VIOLATION_NEEDS_EXACT_CERTIFICATE`。

![筛选与审计对比](../results/figures/fig_audit.png)

*图 1：橙色为 DE 的复筛估计；蓝色为独立 IID 审计的点估计与 95% Wilson 区间。筛选时所有前 12 名都高于 α；独立审计后没有一个区间整体高于 α。前 4 名各 800 万样本；其余 200 万。*

![边缘候选的样本量跟踪](../results/figures/fig_marginal_power.png)

*图 2：种子 331 的第 19 名候选：200 万、1200 万样本的点估计均为 0.050015，但 1 亿样本下回落到 0.049878。小样本“显著”点在更大独立样本下消失。*

### 4.2 结构化基准

除无约束 DE 外，我们还测试了三类有解释的结构（全部 \(n=4,\alpha=0.05\)；估计器仍是 Sobol，作用是看现象，不作为证明）：

1. **等相相关族**：\(\Sigma_{ij}=\rho\)（\(i\ne j\)），\(\rho\in[-0.32,0.99]\)。最大点估计 0.049965 出现在 \(\rho=0\)（即独立），其余如下降：\(\rho=0.3\) 时约 0.04853，\(\rho=0.5\) 时约 0.04598，\(\rho=0.85\) 时约 0.03637。没有超过 α。
2. **随机正定相关矩阵**：从无约束 Cholesky 参数空间抽 320 个；每个用 262,144 个 Sobol 点估计。均值 0.04552，中位数 0.04573，最大 0.04916，0 个超过 0.05。分布见图 3。注意这不是 Haar 均匀抽样，只是可行域的压力测试。
3. **一个因子模型** \(\Sigma_{ii}=1,\Sigma_{ij}=a_i a_j\)：随机抽 160 个 loadings，最大 QMC 点估计 0.05006，4 个超过 0.05。这些是未审计的筛选读数，幅度远小于单候选误差；我们只把它们当作进一步检查的线索，而不是反例。

![随机相关矩阵](../results/figures/fig_random_hist.png)

*图 3：320 个随机可行相关矩阵的拒绝概率 Sobol 估计分布；最大值 0.04916。*

![等相相关族](../results/figures/fig_equicorrelation.png)

*图 4：四维等相相关族的拒绝概率估计：在 ρ=0 处最高，随 |ρ| 增加而下降。*

### 4.3 明确“得到了什么、没得到什么”

**得到的**：

- 一个可以复用的 SIEVE 智能体及单元测试：固定种子可完整复现 17,568 次搜索评估、72 条独立审计记录和所有图表。
- 一个把“筛选假阳性”与“独立证据”分开的实验范式；在本例中它能识别 1,881 个筛选超过 0.05 的记录全部没有经受住审计。
- 精确的阈值等价式、正定相关矩阵的无约束表示、Wilson 审计规则和一个相等类的初等闭式证明。
- 对开放问题当前状态的可核查文献梳理；一个公开可验证的阴性结果。

**没有得到的**：

- 没有证明 \(\Pr(S_n\le\alpha)\le\alpha\) 对所有 \(n,\Sigma,\alpha\) 成立。
- 没有找到一个通过独立验证的反例；没有形成严格的有理/区间证书。
- 没有覆盖所有 \(n\) 或连续所有 \(\alpha\)：主实验是 \(n=4,\alpha=0.05\)，基线也只扫了 \(n=4\) 的部分结构族。
- 所以不能说“解决了 Simes 猜想”。如果课程要求必须是完整解决，本项目的正确定位是**阶段性成果与可信的开放问题攻击框架**，而不是一篇已完成的证明。

---

## 5. 可复现性与代码说明

### 5.1 运行环境

- Python 3.12.14（Windows 11；Linux/macOS 应同样可运行）
- NumPy 2.5.5、SciPy 1.18.1、Matplotlib 3.11.2、pytest
- 普通笔记本 CPU 即可；单个搜索种子约 8 秒，审计约 1 分钟。

### 5.2 复现命令

```bash
pip install -r requirements.txt
pip install -e .
pytest -q
python scripts/run_search.py --n 4 --alpha 0.05 --seed 329 --out results/search_n4 --force
python scripts/run_audit.py --search-dir results/search_n4 --out results/audit_n4.json
python scripts/run_baselines.py
python scripts/verify_claims.py
python scripts/make_figures.py
```

其余种子与聚合命令见 `README.md` 第 3 节。所有随机数都由显式整数 seed 传给 `numpy.random.default_rng` 或 `scipy.stats.qmc.Sobol`；不存在隐藏的系统随机性。

### 5.3 仓库文件与结果

| 文件 | 内容 |
| --- | --- |
| `src/sieve/simes.py` | Simes 统计量、阈值化、两类概率 |
| `src/sieve/correlations.py` | 无约束参数到相关矩阵、PSD 自检 |
| `src/sieve/evaluators.py` | Sobol 快筛、IID 审计、Wilson 区间 |
| `src/sieve/search.py` | DE 提议、日志、可复现 search 摘要 |
| `src/sieve/audit.py` | 对候选的独立裁决规则 |
| `scripts/run_search.py` | 运行一个种子 |
| `scripts/run_audit.py` | 审计一个搜索目录的 top 候选 |
| `scripts/run_baselines.py` | 等相相关、随机相关矩阵、单因子扫描 |
| `scripts/verify_claims.py` | 独立数值核验（阈值、相等类、重点候选再复核） |
| `scripts/make_figures.py` | 生成四张图 |
| `results/search_n4*/screen_summary.json` | 种子的 DE 配置、nfev、最佳值、top-32 |
| `results/search_n4*/screen_trace.jsonl` | 筛选阶段写入的高分轨迹（追加式） |
| `results/audit_n4*.json` | 每个种子的 24 条独立审计记录 |
| `results/multiseed_summary.json` | 三种子汇总表 |
| `results/checks.json` | 阈值、事件等价、两块相等类核验 |
| `results/marginal_*.json` | 边缘候选 12M 与 100M 跟进记录 |

### 5.4 测试

`pytest -q` 包含 5 个测试：阈值与事件等价（随机样本逐项比较）、Simes 统计量判别、独立相关矩阵边界与 PSD、等相/两块相关矩阵合法性、Wilson 区间基本性质。全部通过。

---

## 6. 结论与下一步

SIEVE 给出的不是“我解决了 Simes 猜想”的戏剧性标题，而是一条更可靠的科学结论：**在我们覆盖的搜索空间和计算预算内，两侧高斯 Simes 猜想经受住了攻击；所有筛选阶段的“反例”在独立审计后都消失了。** 这个阴性结果本身有价值，因为它把“优化器过拟合了自己的噪声”这一常见错误完整地示范出来，也给出了一个可复用的验证框架。

下一步可以有三条路线：

1. **严格化**：用区间算术/有理算术证明对 \(n=4,\alpha=0.05\) 的全局上界；这需要把 6 维相关矩阵空间做分支定界，并对每个盒子给出 Gaussian 概率的严格区间，难度显著高于本课程作业。
2. **扩大搜索**：使用 \(n=5,6\)，或对 4 阶相关矩阵的结构族（等相相关、双块、因子模型、近边界方向）做半正定参数化与梯度优化。
3. **从数值到符号**：把“独立组重复相等”之外的局部极大结构做二阶展开，判断 \(\alpha=0.05\) 时独立点是否真的是局部最大；若 Hessian 有正方向，就可能出现真正的小违例。这也是我们对后续研究最感兴趣的线索。

无论哪条路线，原则不变：**先让独立验证者说话。**

---

## 参考文献

[1] Z. Chi, A. Ramdas, R. Wang. Multiple testing under negative dependence. *Bernoulli* 31(2) (2025), 1230–1255. DOI: 10.3150/24-BEJ1768. arXiv:2212.09706.

[2] S. K. Sarkar. On controlling the false discovery rate in multiple testing of the means of correlated normals against two-sided alternatives. arXiv:2304.05261 (2023).

[3] X. Zhang. Exact Simes inequalities for two-sided Gaussian tests. arXiv:2611.02513 (2026-11-02).

[4] E. Dobriban. The Benjamini–Hochberg procedure can fail to control the FDR for correlated two-sided Gaussian tests. arXiv:2607.12208 (2026-07-13).

[5] M. Colbrook et al. AIM — Open Applied Problems, Problem 329: Simes error control for two-sided Gaussian tests. https://github.com/MColbrook/AIM/blob/main/problems/329-two-sided-gaussian-simes.md（2026-09-18 最后核查）.

[6] Y. Benjamini, Y. Hochberg. Controlling the false discovery rate: a practical and powerful approach to multiple testing. *JRSS B* 57 (1995), 289–300.

[7] S. K. Sarkar. Some probability inequalities for ordered MTP2 random variables: a proof of the Simes conjecture. *Annals of Statistics* 26 (1998), 494–504.

[8] R. J. Simes. An improved Bonferroni procedure for multiple tests of significance. *Biometrika* 73 (1986), 751–754.

[9] A. Novikov et al. AlphaEvolve: a coding agent for scientific and algorithmic discovery. Google DeepMind, 2025. https://deepmind.google/discover/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/

[10] X. Chen, X. Jiang et al. Moonshine: an autonomous mathematical research agent centered on conjecture generation. arXiv:2606.10806 (2026). https://github.com/DeepMathLLM/Moonshine

---

### 诚实声明

本项目为课程作业。文中的“开放/部分进展”状态是 2026-12-23 对公开资料的有限检索；引用论文中的结论以其原文为准。本文所有数值均为随机化计算结果，不是证明。本仓库不主张 Simes 猜想已被解决，也不主张上述任一数值违例（如果有）是严格反例；只有通过独立审计并进一步取得精确证书的结果才可如此声称。
