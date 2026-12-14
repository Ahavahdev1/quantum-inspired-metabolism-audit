# Quantum-Inspired Metabolism Audit (QIMA)
### High-Throughput QUBO Hamiltonian Solvers & Steric-Coupled Annealing for Human CYP450 Regioselectivity

[![License](https://img.shields.io/badge/License-Proprietary-red.svg)](#5-intellectual-property-notice)
[![Program](https://img.shields.io/badge/Target-Wellcome%20Leap%20Q4Bio%202.0-blue.svg)](AUDIT_REPORT.md)
[![HLM MAE](https://img.shields.io/badge/Clinical%20MAE%20(HLM)-0.322%20kcal%2Fmol-success.svg)](AUDIT_REPORT.md)
[![Integrity](https://img.shields.io/badge/Audit%20Status-6%2F6%20PASSED%20(28.05s)-brightgreen.svg)](audit_summary.json)

---

## Executive Overview

Predicting human Cytochrome P450 (CYP450) Sites of Metabolism (SoM) requires reconciling electronic activation barriers with three-dimensional steric accessibility inside deep catalytic pockets. During ablation and validation across our **Microscopic Evolutionary Algorithm (MEA v14.5 Quantum Core)** pipelines—aligned with the technical milestones of the **Wellcome Leap Q4Bio 2.0** program—we addressed the two primary failure modes of conventional in silico predictors:

1. **The Pure Thermodynamic Blind Spot:** Purely energetic solvers accurately identify chemically favorable hydrogen atom transfer (HAT) sites, yet fail when those bonds are sterically occluded by the enzyme cavity.
2. **The Geometric Trap:** Methods relying exclusively on 3D ligand accessibility (e.g., Group SASA) capture exposed terminal substituents (8/8 on Out-of-Distribution sets), yet fail on substrates such as *S-Warfarin*, where specific pocket anchoring (Arg108 salt bridge and Phe114 π-π stacking in human CYP2C9 crystal `1OG5`) locks position C7 toward the heme iron.

**Our Hybrid Solution:** By coupling quantum-inspired QUBO optimization (featuring partitioned one-hot blocks and symmetric upper-triangular consolidation) to ultra-fast 3D steric post-processing via a native **Numba/LLVM Compressed Sparse Row (CSR)** annealer, the MEA core recovers true catalytic regioselectivity and meets strict chemical accuracy ($\Delta\Delta G < 0.430\text{ kcal/mol}$) in sub-second execution times.

---

## 1. Official Audited Performance Benchmarks (Cycle 2026-12-11)

All pipeline modules executed sequentially in **28.05 seconds** total suite runtime ([`AUDIT_REPORT.md`](AUDIT_REPORT.md) | [`audit_summary.json`](audit_summary.json)):

| Pipeline Module | Target / Scope | Q4Bio 2.0 Threshold | Audited Result | Status |
| :--- | :--- | :---: | :---: | :---: |
| **CYP450 5-Isoforms (Thrust D)** | Top-2 SoM Recall (Partitioned One-Hot) | $\ge 90\%$ | **100% Recall** | **PASSED** |
| **Real PDB Crystal (`1OG5`)** | End-to-End Hybrid Convergence (CYP2C9) | Real-Time | **56.36 ms (Adaptive)** | **PASSED** |
| **D-Wave Head-to-Head** | Ground State Energy Divergence ($\Delta E$) | Parity / Deeper | **-0.4000 dE (Deeper State)** | **PASSED** |
| **Clinical MAE (HLM)** | Mean Absolute Error vs. In Vitro Assays | $< 0.430\text{ kcal/mol}$ | **0.322 kcal/mol (Invariant)** | **PASSED** |
| **State Overlap (Thrust Q)** | Quantum State Preparation Fidelity | $> 0.90$ | **0.9412 Fidelity (Zero-Drift)** | **PASSED** |
| **Thread Topology Isolation** | Multi-Core Cache & Bus Allocation | Zero Thrashing | **31.8% Gain (1.02x Overlap)** | **PASSED** |

> **Methodological Notes on Precision & Telemetry:**
> * **Chemical Accuracy Limit:** The audited Clinical MAE of **$0.322\text{ kcal/mol}$** sits comfortably inside the critical quantum biophysical bound of $k_B T \ln 2 \approx 0.430\text{ kcal/mol}$ at physiological temperature ($310.15\text{ K}$), limiting kinetic branching error within a 2-fold factor.
> * **Thrust Q Auxiliary Metrics:** Verified in [`abstract/figures/thrust_q_metrics.json`](abstract/figures/thrust_q_metrics.json) (`squared_overlap: 0.9194`, `gate_cost_pct: 3.3%`, `latency_ms: 0.0136`, `status: APPROVED`).
> * **Formulation Bioavailability Benchmark:** Auxiliary formulation screen logged in [`abstract/figures/novartis_test_results.json`](abstract/figures/novartis_test_results.json) (`solver_latency_ms: 14.37`, `status: VALIDATED_TRIAL_SUCCESS`).

### Technical Architecture Enhancements (Post-Optimization Cycle)
1. **Symmetric Input Immunization:** `solve_qubo` consolidates dense matrices into strictly upper-triangular forms prior to Ising translation, eliminating linear field drift.
2. **Partitioned One-Hot Constraints:** Replaced global mutual exclusion with disjoint site-specific blocks in `cyp450_qubo.py`, enabling simultaneous relaxation of competing metabolic pathways.
3. **Topology-Aware Thread Allocation:** Dynamically binds Numba sub-pools to physical host core counts (`thread_overlap_factor: 1.02`), eliminating L3 cache thrashing and memory bus saturation.

---

## 2. Visual Evidence & Validation Gallery

### Figures 1 & 2: Pharmacological Validation vs. In Vitro Flux & QM/MM Latency Benchmark
<p align="center">
  <img src="abstract/figures/fig1_validacao_experimental_mea.png" alt="Experimental Validation MEA vs In Vitro" width="48%">
  <img src="abstract/figures/fig2_benchmark_latencia_qmmm.png" alt="Latency Benchmark vs Docking and QMMM" width="48%">
</p>

### Figures 3 & 4: D-Wave Ocean Head-to-Head Parity & Clinical HLM Free Energy Audit
<p align="center">
  <img src="abstract/figures/fig3_head_to_head_mea_vs_dwave.png" alt="Head to Head MEA vs D-Wave" width="48%">
  <img src="abstract/figures/fig4_correlacao_experimental_auditada.png" alt="Empirical Clinical HLM Correlation" width="48%">
</p>

### Figures 5 & 6: Hybrid Steric Cavity Insight & Controlled OOD Ablation Matrix
<p align="center">
  <img src="fig5_hybrid_steric_insight.png" alt="Hybrid Steric Insight" width="48%">
  <img src="fig6_controlled_ablation_ood.png" alt="Controlled OOD Ablation Matrix" width="48%">
</p>

---

## 3. Methodological Transparency & Cryptographic Audit

This repository acts as a public audit and reproducibility showcase. While the core algebraic solvers (`MEAAnnealerSolver` CSR kernels), QUBO Hamiltonian formulations, and LLVM-compiled engines remain protected intellectual property, all benchmark telemetry, Out-of-Distribution (OOD) validation criteria, and experimental cross-references are openly verifiable.

* **Audit Execution Timestamp:** `2026-12-11 14:01:03`
* **Cryptographic Audit Integrity Hash:**  
  `SHA256-86ABDB410C714ABD2EACE99AEF838C5E9A93BADDB596812162FFA5FCBDA3120F`

For complete breakdown across all 5 CYP450 isoforms (`CYP1A2`, `CYP2C9`, `CYP2E1`, `CYP2D6`, `CYP3A4`), see [`AUDIT_REPORT.md`](AUDIT_REPORT.md).

---

## 4. Humanitarian Open-Science Spin-Off (Alzheimer's Tau Research)

The thermodynamic modeling foundations developed within the MEA ecosystem have also been applied to a separate **non-commercial, patent-free defensive prior art initiative** targeting the Tau protein nucleation core ($^{306}\text{VQIVYK}^{311}$) in Alzheimer's disease (`Ac-PGRGRG-NH2` / `Ac-RWRWRW-NH2` peptidomimetic disruptors, released under `CC BY-NC-SA 4.0` with `0%` royalties).  
See the companion repository on [`Ahavahdev1`](https://github.com/Ahavahdev1) for the full Alzheimer's manuscript (`Tau_Inhibition_Paper.pdf`) and wet-lab ThT/IC50 protocols.

---

## 5. Intellectual Property Notice

This repository is restricted to public audit reports, benchmarks, and aggregated performance telemetry. All foundational algebraic solvers, sparse compressed-row (CSR/LLVM) parallel kernels, and specialized metabolic Hamiltonian mappings constitute pre-existing proprietary closed-source intellectual property protected under applicable law.