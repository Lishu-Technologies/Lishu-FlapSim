# Lishu-FlapSim · Causal Unsteady Aerodynamics & Ornithopter Digital Wind Tunnel

**Lishu-FlapSim** is a real-time (`~2.2 μs/step`), strictly causal unsteady aerodynamics engine and physics-complete design auditor for bio-inspired ornithopters (single-segment membrane wings, tandem 4-wing flappers, and avian gliders) — verified on **430 real wind-tunnel dynamic stall runs** (including **350 strictly frozen blind held-out runs across 4 unseen airfoil families**) and **71 real built ornithopters (0.8 g – 1,000 g)**.

> **中文简介**：面向高校科研课题组、单段/多段仿生扑翼研发团队与飞控研究者的实时非定常气动内核与设计审计工具。本仓库为 **Community 开源引流版（AGPL-3.0 / 商业双许可）**，提供 2D 因果动态失速核、纯几何电功率与共振扭簧审计器及公开风洞盲测复现脚本；**500 Hz 3D 多翼 MuJoCo 尾流引擎、白盒容错飞控（14 ms 单翼断电三翼自救 / 4.5 m/s 盲阵风）与定制整机数字风洞**属于闭源 **Pro / Enterprise 商业版**。

---

## Community (AGPL-3.0) vs Pro / Enterprise (Commercial)

| Capability | Community Edition (This Repo · AGPL-3.0) | Pro / Enterprise Edition (Closed-Source Commercial) |
| :--- | :---: | :---: |
| **Causal 2D Goman-Khrabrov Dynamic Stall Kernel** (`~2.2 μs/step`) | Included | Included (Cython / C99 accelerated) |
| **Pure-Geometry Lift, Power & Resonant Spring Auditor** (`0.5 g – 2 kg`) | Included (`flapsim audit-airframe`) | Included + Batch Design Space Sweep |
| **Zenodo Open Benchmark Fetcher & Reproducible Validation** (430 WT + 71 airframes) | Included (`flapsim fetch-data` / `validate`) | Included |
| **3D 500 Hz Multi-Strip MuJoCo Unsteady Engine** (Tandem wake capture, ground effect, rain, wing damage) | — | **Pro / Enterprise** (`.pyd/.so` binary or source) |
| **500 Hz White-Box Fault-Tolerant Flight Controller** (14 ms single-wing cutout 3-wing recovery, 4.5 m/s blind gust, zero-power glide, two-stage perch arrest) | — | **Pro / Enterprise** |
| **Original Airframe Digital Twins** (`Lishu-Dragonfly` 4-wing, `Lishu-Swift` 2-wing, `Lishu-Manta` conceptual 6-DOF) | Specs only | **Pro / Enterprise** |
| **Custom Single-Segment / Crank-Rocker Wing Modeling, Gymnasium RL Wrapper & STM32H7 C99 Export** | — | **Enterprise / Custom Contract** |

---

## Honest, Reproducible Benchmark Results

We strictly separate **in-sample calibration** from **frozen-parameter blind held-out testing** on completely unseen airfoils. Zero per-run fitting; zero platform-name lookup.

### 1. Real Wind-Tunnel Dynamic Stall (Zenodo `1135424`, `~2.20 μs/step` ≈ 900× faster than 500 Hz)

| Airfoil Family | Split | Valid Runs | Quasi-Steady BEM ($R^2$) | **Lishu-FlapSim GK ($R^2$)** | Hysteresis Ratio | $R^2$ Gain vs BEM |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| Glasgow NACA 0015 | In-sample calibration | 40 | +0.971 | **+0.9825** | 0.976 | +0.012 |
| NREL NACA 4415 (deep stall to 29.2°) | In-sample calibration | 40 | -1.5915 | **+0.5780** | 0.932 | **+2.170** |
| **Glasgow NACA 0030** (30% thick) | **Blind held-out (unseen)** | **218** | +0.2053 | **+0.5891** | 0.746 | **+0.384** |
| **CENER NACA 64418** (cambered) | **Blind held-out (unseen)** | **22** | -0.4541 | **+0.7341** | 0.682 | **+1.188** |
| **NREL LS(1)-0417MOD** (GA(W)-1) | **Blind held-out (unseen)** | **60** | -2.3302 | **+0.5668** | 0.995 | **+2.897** |
| **NREL S809** (21% thick laminar) | **Blind held-out (unseen)** | **50** | -0.1216 | **+0.3416** | 0.741 | **+0.463** |

*Across all **350 unseen held-out wind-tunnel runs** (4 totally unseen airfoil families, strictly frozen parameters), the causal GK kernel beats quasi-steady BEM by `+0.38` to `+2.90 R²` while capturing `68%–99.5%` of physical dynamic stall hysteresis loop area.*

### 2. Global Built Ornithopter Audit (Zenodo `25057327`, 0.8 g – 1,000 g, Pure Geometry Only)

- **Lift vs Weight** (`n = 71` real built airframes): $\log_{10} R^2 = \mathbf{0.7414}$
- **Total Electrical Power** (`n = 28` real built airframes, **zero platform-name peeking**, in-sample calibrated scaling law):
  - Overall: $\log_{10} R^2 = \mathbf{0.8791}$, **89.3% (25/28) within 2× error band**
  - Mass-stratified audit: `0–50 g` (`n=12`): **91.7%** within 2× | `50–250 g` (`n=4`): **100.0%** within 2× | `250–1,500 g` (`n=12`): **83.3%** within 2×

---

## Quick Start (Pure NumPy + Pandas — Installs in 2 Seconds)

```bash
git clone https://github.com/Lishu-Technologies/Lishu-FlapSim.git
cd Lishu-FlapSim
pip install -e .

# 1. List reference airframe templates & open validation benchmarks
flapsim zoo

# 2. Audit any single-segment or avian ornithopter design in 1 command
#    (e.g., 510g, 1500mm span, 5.5 Hz flapping, 5.63 m/s cruise)
flapsim audit-airframe --mass 510 --span 1500 --hz 5.5 --speed 5.63

# 3. Download open Zenodo datasets at runtime (never bundled in repo; respects upstream licenses)
flapsim fetch-data

# 4. Reproduce the 80 in-sample + 350 blind held-out wind-tunnel & 71/28 airframe benchmarks
flapsim validate
```

---

## License & Attribution

- **Software License**: Dual-licensed under **GNU AGPL-3.0** (free for academic & open-source use) and **Commercial License** (for proprietary / closed-source products & Pro/Enterprise modules). See [LICENSE](LICENSE).
- **External Datasets & Trademarks**: External Zenodo datasets (`CC-BY-4.0`, `CC-BY-SA-4.0`, `CC0-1.0`) are **not** bundled in this repository and are fetched directly from Zenodo by the user. Third-party benchmark names (`SmartBird`, `DelFly`, `E-Flap`, `RoboFalcon`, `JT-fly`) belong to their respective owners. See [NOTICE](NOTICE).

## Commercial Licensing & Custom Engineering Inquiries

Need a **500 Hz 3D closed-loop digital wind tunnel** for your own **single-segment membrane wing, crank-rocker bird, or tandem flapping UAV** (Pro compiled binary `.pyd/.so`, fault-tolerant flight control, RL domain randomization, or STM32H7 C99 export)?

Open an Issue or contact **Lishu Technologies** (`https://github.com/Lishu-Technologies`).
