# ⚡ Lishu-OrnithoCore v2.1 · Causal Unsteady Aerodynamics, Aeroelastic FSI & Ornithopter Digital Wind Tunnel

[![License](https://img.shields.io/badge/License-AGPL_3.0_%2F_Commercial-blue.svg)](LICENSE)
[![Pro Enterprise Demo](https://img.shields.io/badge/OrnithoCore_Pro_Demo-16K_GPU_%26_Inverse_CAD-00C896.svg)](https://github.lishudijun.com/demo/#flapsim)
[![Portal](https://img.shields.io/badge/Lishu_Portal-github.lishudijun.com-111111.svg)](https://github.lishudijun.com/)

**Lishu-OrnithoCore v2.1** *(formerly `Lishu-FlapSim`, renamed in v2.1 to avoid namespace overlap with Mingshan He's 2026 MuJoCo FlapSim project)* is a strictly causal, real-time unsteady aerodynamics, aeroelastic FSI, and Curle compact-dipole aeroacoustics engine for bio-inspired ornithopters — verified across **430 real wind-tunnel dynamic stall runs** (**350 strictly frozen blind held-out runs across 4 unseen airfoil families**) and **71 real built ornithopters (0.8 g – 1,000 g)**.

> **中文简介**：面向高校科研课题组、仿生扑翼无人机研发团队与飞控研究者的非定常气动与设计审计引擎（v2.1 起正式更名为 **Lishu-OrnithoCore**，避免与 2026 年 10 月开源 MuJoCo 项目 FlapSim 重名）。本仓库为严格物理隔离的 **Community v2.1 开源版（AGPL-3.0 / 商业双许可，纯 NumPy 零重依赖）**，开放 2D 因果动态失速核、2D 因果气弹扭转（FSI）演示、500 Hz Curle 偶极子气动载荷声学与宽频底噪审计、纯几何功率审计与 350 组未见翼型盲测复现脚本；**v2.1 Pro 闭源商业版**（RTX 3060 单卡真 6 叶素 3 点高斯-勒让德 Triton 16,384 架并行 **`24.3 亿` 机步/秒** / `1.00e-07` 与 PyTorch 浮点对齐、**巡航 + 悬停双配平可微逆向气动 CAD 设计**、**`1.63 KB` 零泄漏混合微残差核把厚翼 `S809` 盲测从 `0.3416` 推至 `0.7417`**、500 Hz 3D MuJoCo 尾流引擎、白盒断翼自救飞控与 **WarpBit 384B 密钥防盗水印**）仅通过商业授权交付。

---

## Community v2.1 (AGPL-3.0) vs Pro / Enterprise v2.1 (Closed-Source Commercial)

| Capability | Community v2.1 (This Repo · AGPL-3.0) | Pro / Enterprise v2.1 (Closed-Source Commercial) |
| :--- | :---: | :---: |
| **Causal 2D Goman-Khrabrov Dynamic Stall Kernel** (`~2.2 μs/step`) | Included | Included (Cython / C99 accelerated) |
| **2D Causal Aeroelastic FSI (`GJ` Spar Sweep & Flutter Detection)** | Included (`ornithocore fsi-sweep`) | **Coupled 6-Strip & 3D MuJoCo FSI** |
| **500 Hz Curle Compact-Dipole Loading Aeroacoustics + Broadband Floor** | Included (`ornithocore acoustics-demo`) | Integrated into 6-Strip & Inverse Optimizer |
| **Pure-Geometry Lift, Power & Resonant Spring Auditor** (`0.5 g – 2 kg`) | Included (`ornithocore audit-airframe`) | Included + Automated Pareto Sweep |
| **`1.63 KB` Zero-Leakage Causal Micro-Residual Hybrid Core** (`NREL S809` blind `0.3416 → 0.7417`) | Benchmark reported | **Pro / Enterprise** |
| **RTX 3060 Pure-Triton `16,384`-Airframe × `6`-Strip Parallel 500 Hz Kernel** (`2.43B` airframe-steps/s, `1e-7` parity) | Benchmark reported | **Pro / Enterprise** |
| **Differentiable PyTorch Inverse Aero-FSI-Acoustic CAD Designer** (Cruise `-92.7%` W + Hover `-91.2%` W, `\|Fx\| < 0.04 N`) | Benchmark reported | **Pro / Enterprise** |
| **3D 500 Hz Multi-Strip MuJoCo Engine + 500 Hz Fault-Tolerant Controller** (`14 ms` 3-wing recovery, `4.5 m/s` blind gust) | — | **Pro / Enterprise** |
| **Original Digital Twins (`Lishu-Dragonfly`, `Lishu-Swift`, `Lishu-Manta`) + `WarpBit` 384B Key-Lock & Forensic Client Watermark** | Specs only | **Pro / Enterprise** |
| **STM32H7 / PX4 Pure-C99 Firmware Export (`< 32 KB`) & HITL Bench Kit** | — | **Enterprise / Custom Contract** |

---

## Verified Benchmark Results (Strict Zero-Leakage Blind Protocol)

### 1. Real Wind-Tunnel Dynamic Stall (Zenodo `1135424` — 80 Calibration + 350 Completely Unseen Blind Runs)

*Community v2.1 runs the pure white-box GK kernel (`~2.20 μs/step`). Pro v2.1 adds a strictly causal `833`-parameter (`1.63 KB` FP16) bounded micro-residual trained **strictly on the 80 calibration runs only** (zero peeking at the 4 blind airfoils).*

| Airfoil Family | Split | Runs | Quasi-Steady BEM ($R^2$) | Community v2.1 White-Box GK ($R^2$) | **Pro v2.1 Hybrid (`+1.63 KB`, $R^2$)** | Pro Gain vs White-Box |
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

### 3. v2.1 Pro GPU-Parallel 6-Strip, Cruise+Hover Inverse Design, Honest Acoustics & DRM Highlights (RTX 3060 12 GB)

- **True 6-Strip (`3-Point Gauss-Legendre × Tandem`) Triton GPU Kernel**: **`1.69 ms`** per `16,384 × 250` steps = **`2.43 Billion` airframe-steps/sec** (**`14.56 Billion` strip-steps/sec**) on a single consumer RTX 3060 12 GB, verified to **`1.00e-07`** (cruise) and **`0.00e+00`** (hover) relative parity against the differentiable PyTorch mirror (`2,480` flutter-free trimmed designs found in `< 2 ms`).
- **Differentiable Inverse CAD Design (Both Cruise & Hover Strictly Trimmed)**:
  - *`250g Quiet Scout` (`7.5 m/s` cruise + `2.5 m/s` gust)*: `219.17 W → 15.89 W` (**`-92.7%`**), trimmed at `L = 2.521 N` (`W = 2.453 N`), `Fx = -0.012 N`, linear loading OASPL `78.39 → 55.44 dB` (`-22.95 dB`).
  - *`450g Hover Dragonfly` (`0.0 m/s` horizontal-stroke hover + `2.0 m/s` gust)*: `338.09 W → 29.61 W` (**`-91.2%`**), trimmed at `L = 4.670 N` (`W = 4.415 N`), `Fx = -0.035 N` (zero horizontal drift), linear loading OASPL `87.70 → 60.81 dB` (`-26.89 dB`), tandem phase `32.8° → 81.9°`.
- **500 Hz Curle Compact-Dipole Aeroacoustics (Honest Scope)**: Quantifies tandem wing low-frequency aerodynamic loading cancellation — **`90°` phase lag** reduces unweighted Curle loading OASPL by **`-5.86 dB`** (`65.19 → 59.33 dB` at 1 m); **`180°` phase lag** cuts vertical lift ripple by **`-70.8%`** (`2.662 → 0.778 N`). Includes a BPM-scaled broadband trailing-edge self-noise floor (`~32.0 dBA` at 1 m) and explicitly notes that **brushless motor whine, gearbox mesh tones (1–8 kHz), and membrane flutter slap are excluded** (so low-frequency loading cancellation alone does not equal total vehicle A-weighted audibility).
- **`WarpBit v0.6` 384B Key-Lock & Forensic Client Watermark**: `1.48 ms` lock (`auth_cos = 1.000000`, `1-byte tamper cos = -0.023`); survives 2-client averaged collusion + noise (`z = 25.10 / 25.42` vs max innocent `1.91`, `0` false positives).

---

## Honest Scope & Limitations

- **Empirically verified against external measurements**: 2D causal dynamic stall + 1.63 KB micro-residual (430 wind-tunnel runs, 350 unseen blind) and pure-geometry ornithopter lift/power scaling (71/28 built craft).
- **Reduced-order screening models (not replacements for wind-tunnel / flight-test sign-off)**: The 6-strip FSI model, tandem wake-capture scaling, and Curle loading + broadband aeroacoustics model are fast physics-based approximations for early design-space screening and control prototyping; real vehicle acoustics and high-order aeroelastic modes require dedicated acoustic-chamber and flight verification.

---

## Quick Start (Pure NumPy + Pandas — Installs in 2 Seconds)

```bash
git clone https://github.com/Lishu-Technologies/Lishu-OrnithoCore.git
cd Lishu-OrnithoCore
pip install -e .

# 1. List reference airframe templates
ornithocore zoo

# 2. Audit any single-segment or avian ornithopter design
ornithocore audit-airframe --mass 250 --span 652 --hz 6.2 --speed 7.5 --resonant

# 3. Run 2D causal aeroelastic spar-GJ sweep & flutter check
ornithocore fsi-sweep --span 0.80 --chord 0.13 --hz 8.0 --speed 6.5

# 4. Run 500 Hz Curle dipole tandem phase-cancellation loading acoustics demo
ornithocore acoustics-demo --hz 10.0

# 5. Fetch open Zenodo datasets & reproduce all 430 WT + 71 airframe benchmarks
ornithocore fetch-data
ornithocore validate
```

---

## License, Attribution & Commercial Licensing

- **Software License**: Dual-licensed under **GNU AGPL-3.0** (free for academic & open-source use) and **Commercial License** (for closed-source products & Pro/Enterprise editions). See [LICENSE](LICENSE).
- **External Datasets**: External Zenodo datasets (`CC-BY-4.0`, `CC-BY-SA-4.0`, `CC0-1.0`) are fetched on demand by the user and never bundled. See [NOTICE](NOTICE).
- **Commercial Pro / Enterprise Licensing & Custom Engineering** (GPU 16K × 6-strip parallel engine, cruise+hover differentiable inverse CAD design, 3D MuJoCo 500 Hz closed-loop, WarpBit 384B DRM, or STM32H7/PX4 C99 export):
  - **Email**: [founder@lishudijun.com](mailto:founder@lishudijun.com)
  - **WeChat**: `MG31t96`
  - **Related Core Tech**: [Lishu-Technologies/WarpBit](https://github.com/Lishu-Technologies/WarpBit)
