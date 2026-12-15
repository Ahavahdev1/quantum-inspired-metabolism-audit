# Methodological Metadata, Physics & Limitations

## 1. Preliminary Dataset Composition (N=13)
The initial PoC dataset was curated across two partitions with pairwise Tanimoto structural similarity between `0.12` and `0.22`:

| Subset | Count | Description & Caveats |
| :--- | :---: | :--- |
| **Canonical Panel** | 5 | Literature CYP450 substrates (Codeine, S-Warfarin, Midazolam, Caffeine, Paracetamol). Used for HLM MAE (`0.322 kcal/mol`) sanity check. |
| **Out-of-Distribution (OOD)** | 8 | Unseen structural scaffolds. Note: These 8 substrates primarily involve exposed terminal metabolic sites where pure 3D Group SASA also achieves `8/8`. |
| **Total (N)** | 13 | Preliminary PoC (`100%` Top-2 SoM Recall). Does not substitute blinded 30–50 compound validation (Q4Bio Thrust V). |

*Key Discriminating Case:* The primary demonstration of QUBO superiority over pure 3D geometry in this PoC is **S-Warfarin** inside human CYP2C9 (`1OG5.pdb`), where Arg108 salt bridging and Phe114 π-π stacking orient C7 toward the heme iron despite lower raw solvent exposure.

---

## 2. Hamiltonian Construction (Matrix $Q$)
Each candidate site is expanded into conformational rotamers and heme Compound I spin-state variables (Doublet $S=1/2$ vs. Quartet $S=3/2$):

* **Linear Terms ($Q_{{i,i}}$):** Encode local activation barriers ($\Delta G_i^\ddagger$) and spin-state preferences.
* **Quadratic Terms ($Q_{{i,j}}$):** Encode inter-site steric coupling and block-wise one-hot constraints (`penalty = 80.0`), ensuring exactly one active rotamer/spin state per competing site.
* **Matrix Consolidation:** Dense matrices are folded into upper-triangular representation (`np.triu`) prior to Ising conversion ($x_i \in \{0,1\} \mapsto s_i \in \{-1,+1\}$) so off-diagonal pairs do not distort local magnetic fields.

### On Brute-Force Optimality (`N=20`)
For $N=20$ ($2^{{20}} = 1,048,576$ states), `verify_empirically.py --brute-force` runs exhaustive classical enumeration locally and checks $E = x^T Q x$ against the MEA Render API (`gap = 0.000000`). While $N=20$ is small enough for classical exact solvers, this check verifies that the hosted solver computes valid low-energy ground states deterministically.

---

## 3. Dense QUBO Throughput & Feasibility Stress-Test (N=500)
To verify behavior under dense constraints (unlike sparse toy graphs), we benchmarked **500 heterogeneous multi-isoform QUBOs** generated via `CYP450QUBOMapper` (`penalty_one_hot = 80.0`, `restarts = 64`):

| Benchmark Metric | Audited Result (Local CPU Host) |
| :--- | :--- |
| **Mean Qubit Count / Graph Density** | `24.4 qubits` \| **`100.0%` graph density** (fully connected blocks) |
| **Block-Wise One-Hot Feasibility** | **`500 / 500` (`100.00%` valid — 0 constraint violations)** |
| **1. QUBO Matrix Build Mean Time** | `0.25 ms` / molecule |
| **2. MEA Solver Mean Time (64 Restarts)** | `9.93 ms` / molecule |
| **3. Boltzmann Thermodynamic Decode** | `0.028 ms` / molecule |
| **Total QUBO E2E Mean Latency** | **`10.21 ms` / molecule** (**`97.37 molecules/sec`**, `5.14s` total) |

> **Important Scope Caveats:**
> 1. **Pre-Processing Overhead:** The `10.21 ms` figure excludes 3D PDB parsing and SASA cavity geometry computation. When raw 3D crystal pre-processing is included (as in `1OG5.pdb`), end-to-end latency is **`56.36 ms`**.
> 2. **Feasibility vs. Optimality:** Reaching `500/500` valid one-hot bitstrings proves constraint satisfaction and steady-state throughput at scale; it does **not** prove global energy optimality on larger ($N > 20$) frustrated graphs without benchmarking against an exact MIP solver (e.g., `HiGHS` or `Gurobi`).
> 3. **Physical Scope:** The model assumes a semi-rigid pocket and relies on empirically parameterized barrier terms; large induced-fit conformational rearrangements and allosteric modulation require downstream MD/QM-MM validation.
