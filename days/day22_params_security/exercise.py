"""Day 22 Exercise: HE Parameter Design, Security Bounds & Scheme Selection Estimator."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict


# Standard HomomorphicEncryption.org v1.1 max log2(P*Q) bounds for ternary secret, sigma ~ 3.2
HE_STD_MAX_LOG_Q: Dict[int, Dict[int, int]] = {
    128: {1024: 27, 2048: 54, 4096: 109, 8192: 218, 16384: 438, 32768: 881},
    192: {1024: 19, 2048: 37, 4096: 75, 8192: 152, 16384: 305, 32768: 611},
    256: {1024: 14, 2048: 29, 4096: 58, 8192: 118, 16384: 237, 32768: 476},
}


@dataclass
class WorkloadSpec:
    data_type: str             # "exact_int", "real_approx", or "nonlinear_lut"
    multiplicative_depth: int  # Number of sequential multiplications
    needs_comparisons: bool    # True if arbitrary comparisons / ReLU / branching required
    vector_dim: int            # Number of elements to process in parallel
    security_bits: int = 128


def max_log_q_for_security(n: int, security_bits: int = 128) -> int:
    """Return max allowed log2(P * Q) for ring degree N and target security level."""
    # TODO
    raise NotImplementedError


def estimate_ckks_required_log_pq(
    depth: int,
    scale_bits: int = 40,
    first_prime_bits: int = 60,
    dnum: int = 3,
) -> int:
    """Estimate total bit-length log2(P * Q) for a depth-L CKKS circuit with Hybrid Key Switching.

    Hints:
    - Q has `first_prime_bits` + `depth * scale_bits` bits.
    - Auxiliary modulus P needs roughly ceil(log2(Q) / dnum) bits (or at least max prime size `first_prime_bits`).
    - Return log2(Q) + log2(P).
    """
    # TODO
    raise NotImplementedError


def select_min_ring_degree(required_log_pq: int, security_bits: int = 128) -> int:
    """Choose smallest power-of-2 ring degree N in [1024..32768] supporting required_log_pq."""
    # TODO
    raise NotImplementedError


def recommend_scheme(spec: WorkloadSpec) -> str:
    """Recommend 'TFHE', 'CKKS', or 'BFV/BGV' based on workload requirements."""
    # TODO
    raise NotImplementedError
