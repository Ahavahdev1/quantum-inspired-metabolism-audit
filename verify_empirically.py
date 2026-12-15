# -*- coding: utf-8 -*-
"""
==============================================================================
 MEA-Q4Bio2: ZERO-TRUST EMPIRICAL VERIFIER (OPEN CLIENT)
 Modes:
   1. Default        : Sends 12-qubit CYP2C9 (1OG5) QUBO to Render API, verifies
                       E = x^T Q x locally, and compares vs. local D-Wave Ocean SA.
   2. --brute-force  : Exhaustively enumerates all 2^20 (1,048,576) states of a
                       deterministic 20-qubit QUBO and verifies exact ground state.
==============================================================================
"""
import argparse
import json
import random
import sys
import time
import urllib.request

DEFAULT_RENDER_URL = "https://mea-q4bio-69vr.onrender.com/solve_qubo"

# Partitioned 12-qubit CYP2C9 (1OG5 S-Warfarin) benchmark Hamiltonian (3 sites x 4 states)
BENCHMARK_QUBO = {
    "0,0": -12.40, "1,1": -10.85, "2,2": -9.60, "3,3": -8.10,
    "0,1": 80.0, "0,2": 80.0, "0,3": 80.0, "1,2": 80.0, "1,3": 80.0, "2,3": 80.0,
    "4,4": -11.96, "5,5": -10.20, "6,6": -9.15, "7,7": -7.80,
    "4,5": 80.0, "4,6": 80.0, "4,7": 80.0, "5,6": 80.0, "5,7": 80.0, "6,7": 80.0,
    "8,8": -7.45,  "9,9": -6.90,  "10,10": -6.10, "11,11": -5.50,
    "8,9": 80.0, "8,10": 80.0, "8,11": 80.0, "9,10": 80.0, "9,11": 80.0, "10,11": 80.0,
    "0,4": 0.45, "4,8": 0.30,
}


def compute_energy_locally(Q_str_dict, sample):
    energy = 0.0
    for k, w in Q_str_dict.items():
        parts = [int(p.strip()) for p in k.split(",")]
        u = parts[0]
        v = parts[1] if len(parts) > 1 else u
        energy += w * sample.get(str(u), sample.get(u, 0)) * sample.get(str(v), sample.get(v, 0))
    return energy


def verify_partitioned_one_hot(sample):
    blocks = [range(0, 4), range(4, 8), range(8, 12)]
    return all(sum(sample.get(i, 0) for i in blk) == 1 for blk in blocks)


def call_render_api(url, Q_dict, n_vars):
    payload = json.dumps({"Q": Q_dict, "num_variables": n_vars, "top_k": 1}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=75) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print(f"[!] Could not reach Render API: {exc}")
        sys.exit(1)
    dt_http = (time.perf_counter() - t0) * 1000.0
    sample = {int(k): int(v) for k, v in data["sample"].items()}
    return data, sample, dt_http


def run_brute_force_mode(url):
    n = 20
    print("=" * 80)
    print(f" MEA-Q4Bio2 | EXHAUSTIVE BRUTE-FORCE VERIFICATION (N={n} -> 2^{n} = {1<<n:,} STATES)")
    print("=" * 80)

    rng = random.Random(42)
    Q_bf = {}
    for i in range(n):
        for j in range(i, n):
            Q_bf[f"{i},{j}"] = round(rng.uniform(-1.0, 1.0), 4)

    # Vectorized exact enumeration over all 2^20 states via NumPy (with pure-Python fallback)
    t_bf0 = time.perf_counter()
    try:
        import numpy as np
        Q_mat = np.zeros((n, n), dtype=np.float64)
        for k, w in Q_bf.items():
            u, v = [int(p) for p in k.split(",")]
            Q_mat[u, v] = w

        best_e = float("inf")
        best_bits = None
        bit_shifts = np.arange(n, dtype=np.uint32)
        chunk_size = 65536
        for start in range(0, 1 << n, chunk_size):
            end = min(start + chunk_size, 1 << n)
            ints = np.arange(start, end, dtype=np.uint32)
            X = ((ints[:, None] & (1 << bit_shifts)) > 0).astype(np.float64)
            energies = np.sum((X @ Q_mat) * X, axis=1)
            idx_min = int(np.argmin(energies))
            if energies[idx_min] < best_e:
                best_e = float(energies[idx_min])
                best_bits = [int(b) for b in X[idx_min]]
    except ImportError:
        import itertools
        print("[!] NumPy not found; running pure-Python enumeration on N=16 for speed...")
        n = 16
        Q_bf = {k: v for k, v in Q_bf.items() if max(int(p) for p in k.split(",")) < n}
        best_e = float("inf")
        best_bits = None
        for bits in itertools.product([0, 1], repeat=n):
            e = compute_energy_locally(Q_bf, {i: bits[i] for i in range(n)})
            if e < best_e:
                best_e = e
                best_bits = list(bits)

    dt_bf_ms = (time.perf_counter() - t_bf0) * 1000.0
    print(f"[+] Brute-Force Exact Optimum : {best_e:.6f} (Evaluated {1<<n:,} states in {dt_bf_ms:.1f} ms)")

    print(f"[*] Querying MEA Render Core ({url})...")
    data, sample, dt_http = call_render_api(url, Q_bf, n)
    local_mea_energy = compute_energy_locally(Q_bf, sample)
    gap = abs(local_mea_energy - best_e)

    print(f"[+] Engine Mode               : {data.get('engine')}")
    print(f"[+] MEA Server Latency        : {data.get('latency_ms')} ms (HTTP total: {dt_http:.1f} ms)")
    print(f"[+] MEA Local Check (x^T Q x) : {local_mea_energy:.6f}  [INDEPENDENTLY VERIFIED]")
    print(f"[+] Optimality Gap |MEA - BF| : {gap:.6f}")
    print(f"[+] MATHEMATICAL VERDICT      : {'EXACT GLOBAL OPTIMUM MATCH (100%)' if gap < 1e-4 else 'SUB-OPTIMAL'}")
    print("=" * 80)


def main():
    parser = argparse.ArgumentParser(description="MEA-Q4Bio2 Empirical Zero-Trust Verifier")
    parser.add_argument("--url", default=DEFAULT_RENDER_URL, help="Hosted MEA /solve_qubo endpoint")
    parser.add_argument("--brute-force", action="store_true", help="Run exhaustive 2^20 brute-force check")
    args = parser.parse_args()

    if args.brute_force:
        run_brute_force_mode(args.url)
        return

    print("=" * 80)
    print(" MEA-Q4Bio2 | ZERO-TRUST EMPIRICAL VERIFIER")
    print("=" * 80)
    print(f"[*] Target Endpoint : {args.url}")
    print("[*] Sending 12-qubit CYP2C9 (1OG5) QUBO payload...")

    data, sample, dt_http = call_render_api(args.url, BENCHMARK_QUBO, 12)
    local_energy = compute_energy_locally(BENCHMARK_QUBO, sample)
    active = sorted([k for k, v in sample.items() if v == 1])
    one_hot_ok = verify_partitioned_one_hot(sample)

    print(f"[+] Engine Mode           : {data.get('engine')}")
    print(f"[+] Server Latency        : {data.get('latency_ms')} ms (HTTP total: {dt_http:.1f} ms)")
    print(f"[+] Returned Active Bits  : {active}")
    print(f"[+] Partitioned One-Hot   : {'VALID (0 steric/spin violations)' if one_hot_ok else 'INVALID'}")
    print(f"[+] Local Check (x^T Q x) : {local_energy:.4f} kcal/mol  [INDEPENDENTLY VERIFIED]")

    try:
        from dwave.samplers import SimulatedAnnealingSampler
        Q_tuples = {(int(k.split(",")[0]), int(k.split(",")[1])): w for k, w in BENCHMARK_QUBO.items()}
        t_dw0 = time.perf_counter()
        dw_res = SimulatedAnnealingSampler().sample_qubo(Q_tuples, num_reads=64, num_sweeps=600)
        dw_ms = (time.perf_counter() - t_dw0) * 1000.0
        dw_energy = float(dw_res.first.energy)
        print("-" * 80)
        print(f"[*] Local D-Wave Ocean SA : {dw_energy:.4f} kcal/mol ({dw_ms:.2f} ms)")
        print(f"[*] Energy Delta (MEA-DW) : {local_energy - dw_energy:+.4f} kcal/mol")
    except ImportError:
        print("[i] Install 'dwave-samplers' locally to run live head-to-head SA comparison.")
    print("=" * 80)


if __name__ == "__main__":
    main()
