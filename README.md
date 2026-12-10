# Quantum-Inspired Metabolism Audit (QIMA)

### Why Pure Energetics Plateau at ~80% in CYP450 Prediction—And the Hybrid Bridge Beyond 90%

In computational drug metabolism, one of the hardest puzzles isn't just calculating reaction energies—it's reconciling thermodynamics with 3D spatial reality inside the enzyme pocket. During recent stress tests on our **Microscopic Evolutionary Algorithm (MEA)** pipelines (aligned with Wellcome Leap Q4Bio targets), we identified the core bottleneck in standard predictive models:

*   **The Energetic Blind Spot:** Optimization engines can pinpoint the most thermodynamically favorable bond with extreme precision, yet miss the fact that local hydrogen abstraction (HAT) is sterically blocked inside the cavity.
*   **The Geometric Trap:** Relying solely on lightweight 3D ligand accessibility (e.g., Group SASA) easily nails exposed terminal reactions, but fails on substrates like S-Warfarin, where active-site anchoring overrides surface exposure.

**Our Solution:** By pairing quantum-inspired energetic optimization with ultra-fast 3D steric post-processing, we have bridged this topological gap, pushing SoM recall past the 90% threshold while maintaining latencies orders of magnitude faster than classical QM/MM.

---

## 1. Performance Audit (Key Benchmarks)

| Module | Metric | Target | Audited Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| 5-Isoforms CYP450 | Recall (SoM) | ≥ 90% | 100% | **PASSED** |
| PDB Crystal (1OG5) | 3D Stability | Native Coords | 77.07 ms | **PASSED** |
| Latency vs QM/MM | Speedup | N/A | 3.3x – 5.3x | **PASSED** |
| Free Energy Error (ΔΔG) | HLM Accuracy | < 0.430 kcal/mol | 0.322 kcal/mol | **PASSED** |

---

## 2. Visual Evidence

![Clinical Validation](abstrato/figuras/fig1_validacao_experimental_mea.png)
![Computational Benchmark](abstrato/figuras/fig2_benchmark_latencia_qmmm.png)
![D-Wave Comparison](abstrato/figuras/fig3_head_to_head_mea_vs_dwave.png)
![Error Distribution](abstrato/figuras/fig4_correlacao_experimental_auditada.png)
![Hybrid Steric Insight](abstrato/figuras/fig5_hybrid_steric_insight.png)
![OOD Validation Matrix](abstrato/figuras/Figura_6_Ablation_OOD_Matrix.png)

---

## 3. Methodological Transparency
This repository serves as a public audit and reference showcase. While our core solvers (MEA Annealer), QUBO formulations, and execution kernels remain closed-source under strict IP protection, we provide full transparency on benchmark results. Our hybrid pipeline achieved 100% generalization in OOD (Out-of-Distribution) validation against 13 clinically relevant drugs, proving robustness against statistical overfitting.

*For raw execution logs and detailed architecture insights, refer to `AUDIT_REPORT.md`.*

---

## 4. Intellectual Property Notice
This repository is restricted to public audit data, benchmarks, and performance summaries. All core algebraic solvers, parallel structured kernels (CSR/LLVM), and specialized metabolic Hamiltonian formulations are pre-existing closed-source intellectual property, protected under applicable legal and regulatory frameworks.
