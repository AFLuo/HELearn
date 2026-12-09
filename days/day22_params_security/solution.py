"""Day 22 Reference Solution."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict


HE_STD_MAX_LOG_Q: Dict[int, Dict[int, int]] = {
    128: {1024: 27, 2048: 54, 4096: 109, 8192: 218, 16384: 438, 32768: 881},
    192: {1024: 19, 2048: 37, 4096: 75, 8192: 152, 16384: 305, 32768: 611},
    256: {1024: 14, 2048: 29, 4096: 58, 8192: 118, 16384: 237, 32768: 476},
}


@dataclass
class WorkloadSpec:
    data_type: str
    multiplicative_depth: int
    needs_comparisons: bool
    vector_dim: int
    security_bits: int = 128


def max_log_q_for_security(n: int, security_bits: int = 128) -> int:
    if security_bits not in HE_STD_MAX_LOG_Q:
        raise ValueError(f"Unsupported security level {security_bits}")
    table = HE_STD_MAX_LOG_Q[security_bits]
    if n not in table:
        raise ValueError(f"Unsupported ring degree {n}")
    return table[n]


def estimate_ckks_required_log_pq(
    depth: int,
    scale_bits: int = 40,
    first_prime_bits: int = 60,
    dnum: int = 3,
) -> int:
    log_q = first_prime_bits + depth * scale_bits
    log_p = max(first_prime_bits, math.ceil(log_q / max(1, dnum)))
    return log_q + log_p


def select_min_ring_degree(required_log_pq: int, security_bits: int = 128) -> int:
    table = HE_STD_MAX_LOG_Q[security_bits]
    for n in sorted(table.keys()):
        if table[n] >= required_log_pq:
            return n
    raise ValueError(f"Required log(PQ)={required_log_pq} exceeds N=32768 bound at {security_bits}-bit security")


def recommend_scheme(spec: WorkloadSpec) -> str:
    if spec.needs_comparisons or spec.data_type == "nonlinear_lut":
        return "TFHE"
    if spec.data_type == "real_approx":
        return "CKKS"
    if spec.data_type == "exact_int":
        return "BFV/BGV"
    raise ValueError(f"Unknown data_type: {spec.data_type}")
