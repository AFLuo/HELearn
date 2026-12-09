# Day 22: Scheme Selection, Parameter Design & Security Estimation

## 1. The Fundamental Security vs Depth Trade-Off
In RLWE, **security depends on the ratio $N / \log_2(Q)$** (for fixed noise $\sigma \approx 3.2$ and ternary/CBD secret):
- **Larger $\log_2(Q)$** gives you more multiplicative depth $L$ (more primes $p_i$ in your chain).
- **Larger $\log_2(Q)$** ALSO **weakens security** (easier for BKZ / uSVP lattice reduction)!
- To restore $\lambda = 128$-bit security when $\log_2(Q)$ increases, you must **double $N$**!

### Standard HomomorphicEncryption.org Bounds ($\lambda = 128$-bit, Ternary Secret, $\sigma \approx 3.2$)
| Ring Degree $N$ | Max $\log_2(Q_{\text{total}})$ (approx) | Typical Use Case |
|---:|---:|---|
| $1024$ | $\le 27$ bits | Tiny 1-addition / LWE tests |
| $2048$ | $\le 54$ bits | Depth 1–2 BFV/BGV |
| $4096$ | $\le 109$ bits | Depth 2–3 BFV/CKKS |
| $8192$ | $\le 218$ bits | Depth 4–5 CKKS/BFV (ML inference) |
| $16384$ | $\le 438$ bits | Depth 8–10 CKKS/BFV |
| $32768$ | $\le 881$ bits | Bootstrappable CKKS (~18–22 primes) |

> [!WARNING]
> **Remember Hybrid Key Switching ($P$)!** The security bound applies to **$\log_2(P \cdot Q)$** (including the special auxiliary prime(s) $P$ used in key-switching keys!), NOT just $Q$ alone!

---

## 2. How to Choose Between BFV, BGV, CKKS, and TFHE
| Requirement in Your PET Application | Best Scheme | Why? |
|---|---|---|
| Exact integer/modular arithmetic, counters, PSI, PIR | **BFV** or **BGV** | Exact $\mathbb{Z}_t$ slots; BFV is simpler for shallow depth, BGV is faster for deep exact circuits |
| Real numbers, ML inference, statistics, cosine similarity | **CKKS** | Native fixed-point complex/real SIMD slots + cheap rescaling |
| Branching, comparisons ($a < b$), ReLU, max, bitwise AES/SHA | **TFHE / FHEW** | Programmable Bootstrapping evaluates exact non-linear LUTs in milliseconds per scalar |
| Mixed Linear Algebra + Exact Non-Linearities | **Hybrid / Scheme Switching** | Run MatMul in CKKS/BFV, switch to TFHE for ReLU/ArgMax, switch back! |

---

## 3. Coding Exercise (`exercise.py`)
Build a practical **HE Parameter & Scheme Planner** for PET researchers:
1. Implement `max_log_q_for_security(n, security_bits)` using standard HE security table interpolation/lookup.
2. Implement `estimate_ckks_required_log_pq(depth, scale_bits=40, base_bits=60, dnum=3)` accounting for special prime $P$!
3. Implement `select_min_ring_degree(required_log_pq, security_bits)` and `recommend_scheme(workload_spec)`!
