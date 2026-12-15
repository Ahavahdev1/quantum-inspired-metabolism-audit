# CYP450 Site-of-Metabolism QUBO & Steric Pipeline (Thrust D PoC)
### Numba/LLVM Compressed Sparse Row (CSR) Annealer Coupled with 3D Cavity Accessibility

[![Scope](https://img.shields.io/badge/Scope-Q4Bio%202.0%20Thrust%20D%20(Classical)-blue.svg)](AUDIT_REPORT.md)
[![HLM MAE](https://img.shields.io/badge/Canonical%20MAE%20(N%3D5)-0.322%20kcal%2Fmol-success.svg)](AUDIT_REPORT.md)
[![Live Sandbox](https://img.shields.io/badge/Live%20Verifier-Render%20Sandbox-10b981.svg)](https://mea-q4bio-69vr.onrender.com)

---

## Executive Overview

Predicting human Cytochrome P450 (CYP450) Sites of Metabolism (SoM) requires balancing electronic hydrogen atom transfer (HAT) barriers against three-dimensional steric accessibility inside deep catalytic pockets. This proof-of-concept (PoC) focuses strictly on **Thrust D (classical end-to-end integration)** of the Wellcome Leap Q4Bio 2.0 framework:

1. **Energetic-Only Blind Spots:** Purely thermodynamic models identify chemically reactive C-H/N-H/O-H bonds, yet fail when those positions are sterically occluded inside the enzyme cavity.
2. **Geometric-Only Traps:** Purely spatial accessibility heuristics (e.g., 3D Group SASA) accurately capture exposed terminal groups (`8/8` on our exposed OOD subset), yet fail on anchored substrates such as *S-Warfarin*, where pocket interactions (Arg108 salt bridge and Phe114 π-π stacking in human CYP2C9 PDB `1OG5`) orient C7 toward the catalytic heme iron.

**Approach:** We pair a fast **Numba/LLVM Compressed Sparse Row (CSR)** simulated/concave annealer (solving conformational and spin-state QUBO formulations) with lightweight 3D steric post-processing.

> **Program Scope Clarification:** This repository targets **Thrust D** (classical conformational/kinetic integration). It does **not** claim to address the strongly correlated, multi-reference heme Compound I active-space electronic structure problem targeted by **Thrust Q**.

---

## 1. Preliminary Benchmark Summary (N=13 PoC Panel, Cycle 2026-12-11)

Core modules executed sequentially in **28.05s** total batch runtime ([`AUDIT_REPORT.md`](AUDIT_REPORT.md) | [`audit_summary.json`](audit_summary.json)):

| Pipeline Module | Sample Size & Scope | Audited Result | Notes / Limitations |
| :--- | :--- | :---: | :--- |
| **CYP450 5-Isoforms (PoC)** | **N=13** (`5 Canonical + 8 OOD`, block-wise one-hot) | **100% Top-2 SoM Recall (13/13)** | Preliminary PoC; 8 OOD cases feature exposed terminal sites also captured by 3D SASA |
| **Real PDB Crystal (`1OG5`)** | Human CYP2C9 + *S-Warfarin* (QUBO + 3D SASA) | **56.36 ms (End-to-End)** | Recovers C7 SoM where pure 3D SASA fails |
| **Baseline Comparison** | **vs. D-Wave Ocean `SimulatedAnnealingSampler` (C++)** | **-0.4000 dE (Lower QUBO Energy)** | Compared against CPU Ocean SDK SA under identical inputs (not a physical QPU) |
| **Canonical HLM MAE** | **N=5** Literature HLM Assays | **0.322 kcal/mol** | Initial sanity check (< 0.430 kcal/mol bound); **not** statistical proof of broad generalization |
| **CPU Thread Pinning** | Numba worker threads aligned to 16T host cores | **31.8% Speedup (`1.02x` overlap)** | Prevents L3 cache thrashing across concurrent threads |

### Engineering Implementation Notes
1. **Upper-Triangular QUBO Consolidation (`np.triu`):** Dense input matrices are folded into upper-triangular form ($Q_{ij} + Q_{ji}$) prior to Ising translation, preventing asymmetric linear-bias drift.
2. **Block-Wise One-Hot Constraints:** Instead of a single global exclusion constraint, `cyp450_qubo.py` enforces disjoint one-hot blocks per competing site (`penalty = 80.0`), enabling simultaneous relaxation of competing pathways for Boltzmann branching estimates.
3. **Thread-Count Pinning:** Restricting Numba worker pools to match host core topology avoids memory-bus saturation and L3 cache contention under batch loads.

---

## 2. Visual Benchmarks & Ablation Gallery

### Figure 1: Predicted Metabolic Flux vs. Experimental In Vitro Data (N=5 Canonical)
![Pharmacological Validation MEA vs In Vitro](abstract/figures/fig1_validacao_experimental_mea.png)

### Figure 2: End-to-End Runtime Comparison (MEA CSR vs. Classical Docking & QM/MM)
![Latency Benchmark vs Classical Docking and QMMM](abstract/figures/fig2_benchmark_latencia_qmmm.png)

### Figure 3: QUBO Energy Comparison (MEA CSR vs. D-Wave Ocean `SimulatedAnnealingSampler`)
![Head to Head MEA vs D-Wave Ocean Sampler](abstract/figures/fig3_head_to_head_mea_vs_dwave.png)

### Figure 4: Empirical HLM Correlation & Free Energy Error Distribution (N=5)
![Empirical Clinical HLM Correlation](abstract/figures/fig4_correlacao_experimental_auditada.png)

### Figure 5: Hybrid Steric Cavity Insight (3D Pocket vs. Group SASA on CYP2C9 `1OG5`)
![Hybrid Steric Cavity Insight](fig5_hybrid_steric_insight.png)

### Figure 6: Controlled Ablation & Out-of-Distribution Matrix (N=13: 5 Canonical + 8 OOD)
![Controlled OOD Ablation Matrix](fig6_controlled_ablation_ood.png)

---

## 3. Reproducibility & Live Zero-Trust Verification

While the compiled CSR solver kernel remains closed-source, the input graphs, physical metadata, and verification scripts are open so any reviewer can test optimality on small instances and inspect execution telemetry.

* **Live API Sandbox (Render Cloud):** [`https://mea-q4bio-69vr.onrender.com`](https://mea-q4bio-69vr.onrender.com)
* **Open CLI Verifier:** Run [`verify_empirically.py`](verify_empirically.py) locally to send QUBO matrices to the hosted solver, recompute $E = x^T Q x$ independently on your machine, and compare against `dwave-samplers` or exhaustive brute force:
  ```bash
  # 12-qubit CYP2C9 (1OG5) check + local D-Wave Ocean SA comparison:
  python verify_empirically.py

  # Exhaustive 2^20 (1,048,576 states) brute-force optimality check:
  python verify_empirically.py --brute-force
  ```
* **Dataset Breakdown & N=500 Throughput Audit:** See [`METADATA_AND_PHYSICS.md`](METADATA_AND_PHYSICS.md) for full details on the $N=13$ dataset, Hamiltonian parameterization, and the `N=500` dense QUBO throughput test (`100.0%` graph density, `500/500` one-hot feasibility, `10.21 ms` QUBO E2E).
* **Static File Checksum:** `SHA256-86ABDB410C714ABD2EACE99AEF838C5E9A93BADDB596812162FFA5FCBDA3120F` (verifies immutability of the `2026-12-11 14:01:03` raw JSON/report bundle in [`AUDIT_REPORT.md`](AUDIT_REPORT.md); does not replace blinded external benchmarking).

> **Infrastructure Note (Render Free-Tier Cold Start):** The live verification endpoint runs on a free-tier cloud container (`0.1 vCPU`) without persistent keep-alive. After 15 minutes of inactivity, the first request incurs a ~30–50s container wake-up and JIT warmup delay before returning ~8–50 ms pure solver inference (`verify_empirically.py` uses `timeout=75s`).

---

## 4. Known Limitations & Roadmap

1. **Sample Size (N=13 vs. N=30–50 Blinded):** Evaluating `0.322 kcal/mol` MAE across 5 textbook substrates is a preliminary sanity check. Demonstrating industrial generalization requires blinded validation on 30–50+ diverse compounds (Thrust V scope), including sterically frustrated non-terminal OOD substrates.
2. **Optimality vs. Feasibility at Scale:** Exhaustive `--brute-force` confirms exact global optimality on $N=20$, whereas the `N=500` stress test (~24.4 qubits, `100%` density) validates **constraint feasibility (`100%` valid one-hot)** and **throughput (`97.4 mol/s`)**, not global optimality vs. exact MIP solvers (`HiGHS`/`Gurobi`)—which is scheduled as the next benchmark milestone.
3. **Semi-Rigid Cavity Assumption:** The current formulation captures static pocket constraints and electronic barriers without full molecular dynamics for large induced-fit conformational shifts or allosteric effects.

---

## 5. Intellectual Property Notice

This repository contains public audit logs, figures, physical metadata, and open verification clients. The underlying Numba/LLVM CSR annealer kernels and proprietary QUBO mapping internals remain closed-source intellectual property.
