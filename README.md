# ⚡ Lishu-FlapSim v2.0 · Causal Unsteady Aerodynamics, Aeroelastic FSI & Ornithopter Digital Wind Tunnel

[![License](https://img.shields.io/badge/License-AGPL_3.0_%2F_Commercial-blue.svg)](LICENSE)
[![Pro Enterprise Demo](https://img.shields.io/badge/FlapSim_Pro_Demo-16K_GPU_%26_Inverse_CAD-00C896.svg)](https://github.lishudijun.com/demo/#flapsim)
[![Portal](https://img.shields.io/badge/Lishu_Portal-github.lishudijun.com-111111.svg)](https://github.lishudijun.com/)

**Lishu-FlapSim v2.0** is a strictly causal, real-time unsteady aerodynamics, aeroelastic FSI, and compact-dipole aeroacoustics engine for bio-inspired ornithopters — verified across **430 real wind-tunnel dynamic stall runs** (**350 strictly frozen blind held-out runs across 4 unseen airfoil families**) and **71 real built ornithopters (0.8 g – 1,000 g)**.

> **中文简介**：面向高校科研课题组、仿生扑翼无人机研发团队与飞控研究者的非定常气动与设计审计引擎。本仓库为严格物理隔离的 **Community v2.0 开源引流版（AGPL-3.0 / 商业双许可，纯 NumPy 零重依赖）**，开放 2D 因果动态失速核、2D 因果气弹扭转（FSI）演示、500 Hz Curle 声学 dBA 计算器、纯几何功率审计与 350 组未见翼型盲测复现脚本；**v2.0 Pro 闭源商业版**（RTX 3060 单卡 **`71.0 亿` 机步/秒 Triton 16,384 架万机并行**、**可微逆向气动 CAD 自动设计**、**`1.63 KB` 零泄漏混合微残差核把厚翼 `S809` 盲测从 `0.3416` 推至 `0.7417`**、500 Hz 3D MuJoCo 尾流引擎、白盒断翼自救飞控与 **WarpBit 384B 密钥防盗水印**）仅通过商业授权交付。

---

## Community v2.0 (AGPL-3.0) vs Pro / Enterprise v2.0 (Closed-Source Commercial)

| Capability | Community v2.0 (This Repo · AGPL-3.0) | Pro / Enterprise v2.0 (Closed-Source Commercial) |
| :--- | :---: | :---: |
| **Causal 2D Goman-Khrabrov Dynamic Stall Kernel** (`~2.2 μs/step`) | Included | Included (Cython / C99 accelerated) |
| **2D Causal Aeroelastic FSI (`GJ` Spar Sweep & Flutter Detection)** | Included (`flapsim fsi-sweep`) | **Full 3D Multi-Strip Coupled FSI** |
| **500 Hz Curle / FWH Compact-Dipole Aeroacoustics (1m / 10m dBA)** | Included (`flapsim acoustics-demo`) | Integrated into 3D & Inverse Optimizer |
| **Pure-Geometry Lift, Power & Resonant Spring Auditor** (`0.5 g – 2 kg`) | Included (`flapsim audit-airframe`) | Included + Automated Pareto Sweep |
| **`1.63 KB` Zero-Leakage Causal Micro-Residual Hybrid Core** (`NREL S809` blind `0.3416 → 0.7417`) | Benchmark reported | **Pro / Enterprise** |
| **RTX 3060 Pure-Triton `16,384`-Airframe Parallel 500 Hz Simulator** (`7.10 Billion` airframe-steps/sec!) | Benchmark reported | **Pro / Enterprise** |
| **Differentiable PyTorch Inverse Aero-FSI-Acoustic CAD Designer** (`-93.3%` power / `-23.8 dB`) | Benchmark reported | **Pro / Enterprise** |
| **3D 500 Hz Multi-Strip MuJoCo Engine + 500 Hz Fault-Tolerant Controller** (`14 ms` 3-wing recovery, `4.5 m/s` blind gust) | — | **Pro / Enterprise** |
| **Original Digital Twins (`Lishu-Dragonfly`, `Lishu-Swift`, `Lishu-Manta`) + `WarpBit` 384B Key-Lock & Forensic Client Watermark** | Specs only | **Pro / Enterprise** |
| **STM32H7 / PX4 Pure-C99 Firmware Export (`< 32 KB`) & HITL Bench Kit** | — | **Enterprise / Custom Contract** |

---

## Verified Benchmark Results (Strict Zero-Leakage Blind Protocol)

### 1. Real Wind-Tunnel Dynamic Stall (Zenodo `1135424` — 80 Calibration + 350 Completely Unseen Blind Runs)

*Community v2.0 runs the pure white-box GK kernel (`~2.20 μs/step`). Pro v2.0 adds a strictly causal `833`-parameter (`1.63 KB` FP16) bounded micro-residual trained **strictly on the 80 calibration runs only** (zero peeking at the 4 blind airfoils).*

| Airfoil Family | Split | Runs | Quasi-Steady BEM ($R^2$) | Community v2.0 White-Box GK ($R^2$) | **Pro v2.0 Hybrid (`+1.63 KB`, $R^2$)** | Pro Gain vs v1.5 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| Glasgow NACA 0015 | In-sample calibration | 40 | +0.971 | +0.9825 | **+0.9919** | +0.0094 |
| NREL NACA 4415 *(deep stall)* | In-sample calibration | 40 | -1.5915 | +0.5780 | **+0.8611** | **+0.2831** |
| **Glasgow NACA 0030** *(30% thick)* | **Blind held-out (unseen)** | **218** | +0.2053 | +0.5891 | **+0.6985** | **+0.1094** |
| **CENER NACA 64418** *(cambered)* | **Blind held-out (unseen)** | **22** | -0.4541 | +0.7341 | **+0.8028** | **+0.0687** |
| **NREL LS(1)-0417MOD** *(GA(W)-1)* | **Blind held-out (unseen)** | **60** | -2.3302 | +0.5668 | **+0.5896** | +0.0228 |
| **NREL S809** *(21% thick laminar)* | **Blind held-out (unseen)** | **50** | -0.1216 | +0.3416 | **+0.7417** | **+0.4001** *(RMSE -45.5%)* |

### 2. Global Built Ornithopter Audit (Zenodo `25057327`, 0.8 g – 1,000 g, Pure Geometry Only)

- **Lift vs Weight** (`n = 71`): $\log_{10} R^2 = \mathbf{0.7414}$
- **Total Electrical Power** (`n = 28`, zero platform-name peeking): $\log_{10} R^2 = \mathbf{0.8791}$, **89.3% (25/28) within 2×** (`0–50 g`: `91.7%` | `50–250 g`: `100.0%` | `250–1,500 g`: `83.3%`).

### 3. v2.0 Pro GPU-Parallel, Differentiable Inverse Design, Acoustics & DRM Highlights (RTX 3060 12 GB)

- **16,384-Airframe Parallel Triton GPU Kernel**: **`0.58 ms`** per `16,384 × 250` steps = **`7.10 Billion` airframe-steps/sec** on a single consumer RTX 3060 12 GB (`1,341` flutter-free trimmed Pareto designs discovered in `< 1 ms`).
- **Differentiable Inverse CAD Design (`250g Quiet Scout`, `7.5 m/s` cruise + `2.5 m/s` gust)**: Automatically synthesizes `span=652 mm, chord=97.4 mm, f=6.21 Hz, spar GJ=0.0807 N·m², spring_eta=75.6%, phase=74.4°` → trims `2.53 N` lift at **`13.03 W`** (`-93.3%` vs rough initial guess), **`55.17 dB`** (`-23.78 dB`), and `-91.1%` lift ripple.
- **500 Hz Curle Dipole Aeroacoustics**: Quantifies tandem wing phase cancellation — **`90°` phase lag** cancels the A-weighted 2nd harmonic (`-5.86 dB` OASPL, **`-22.53 dBA`** perceived stealth!); **`180°` phase lag** cuts vertical lift ripple by **`-70.8%`** (`2.662 → 0.778 N`).
- **`WarpBit v0.6` 384B Key-Lock & Forensic Client Watermark**: `1.37 ms` lock (`auth_cos = 1.000000`, `1-byte tamper cos = -0.023`); survives 2-client averaged collusion + noise (`z = 25.10 / 25.42` vs max innocent `1.91`, `0` false positives).

---

## Quick Start (Pure NumPy + Pandas — Installs in 2 Seconds)

```bash
git clone https://github.com/Lishu-Technologies/Lishu-FlapSim.git
cd Lishu-FlapSim
pip install -e .

# 1. List reference airframe templates
flapsim zoo

# 2. Audit any single-segment or avian ornithopter design
flapsim audit-airframe --mass 250 --span 652 --hz 6.2 --speed 7.5 --resonant

# 3. Run NEW v2.0 2D causal aeroelastic spar-GJ sweep & flutter check
flapsim fsi-sweep --span 0.80 --chord 0.13 --hz 8.0 --speed 6.5

# 4. Run NEW v2.0 500 Hz Curle dipole tandem phase-cancellation acoustic stealth demo
flapsim acoustics-demo --hz 10.0

# 5. Fetch open Zenodo datasets & reproduce all 430 WT + 71 airframe benchmarks
flapsim fetch-data
flapsim validate
```

---

## License, Attribution & Commercial Licensing

- **Software License**: Dual-licensed under **GNU AGPL-3.0** (free for academic & open-source use) and **Commercial License** (for closed-source products & Pro/Enterprise editions). See [LICENSE](LICENSE).
- **External Datasets**: External Zenodo datasets (`CC-BY-4.0`, `CC-BY-SA-4.0`, `CC0-1.0`) are fetched on demand by the user and never bundled. See [NOTICE](NOTICE).
- **Commercial Pro / Enterprise Licensing & Custom Engineering** (GPU 16K parallel engine, differentiable inverse CAD design, 3D MuJoCo 500 Hz closed-loop, WarpBit 384B DRM, or STM32H7/PX4 C99 export):
  - **Email**: [founder@lishudijun.com](mailto:founder@lishudijun.com)
  - **WeChat**: `MG31t96`
  - **Related Core Tech**: [Lishu-Technologies/WarpBit](https://github.com/Lishu-Technologies/WarpBit)
