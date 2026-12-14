# -*- coding: utf-8 -*-
"""
==============================================================================
 MEA-Q4Bio2: ZERO-TRUST EMPIRICAL VERIFIER (OPEN CLIENT)
 Sends public QUBO matrices to the hosted MEA Render API, independently verifies
 E = x^T Q x locally, and compares head-to-head against local D-Wave Ocean SA.
==============================================================================
"""
import argparse
import json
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


def main():
    parser = argparse.ArgumentParser(description="MEA-Q4Bio2 Empirical Zero-Trust Verifier")
    parser.add_argument("--url", default=DEFAULT_RENDER_URL, help="Hosted MEA /solve_qubo endpoint")
    args = parser.parse_args()

    print("=" * 80)
    print(" MEA-Q4Bio2 | ZERO-TRUST EMPIRICAL VERIFIER")
    print("=" * 80)
    print(f"[*] Target Endpoint : {args.url}")
    print("[*] Sending 12-qubit CYP2C9 (1OG5) QUBO payload...")

    payload = json.dumps({"Q": BENCHMARK_QUBO, "num_variables": 12, "top_k": 1}).encode("utf-8")
    req = urllib.request.Request(args.url, data=payload, headers={"Content-Type": "application/json"}, method="POST")

    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=75) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print(f"[!] Could not reach Render API: {exc}")
        sys.exit(1)
    dt_http = (time.perf_counter() - t0) * 1000.0

    sample = {int(k): int(v) for k, v in data["sample"].items()}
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