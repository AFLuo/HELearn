# HELearn: A 30-Day Mastery Course on Homomorphic Encryption Constructions & Applications

Welcome to **HELearn**, a self-contained, 30-day intensive curriculum designed specifically for **Privacy-Enhancing Technologies (PETs) researchers** who already use Homomorphic Encryption (HE) as a cryptographic primitive and want to master:
1. **Exact Mathematical & Algorithmic Constructions** — from Paillier and LWE/RLWE to BFV, BGV, CKKS, RGSW/TFHE Programmable Bootstrapping, RNS/Double-CRT, Galois Automorphisms, Threshold HE, and $\text{IND-CPA}^D$ attacks.
2. **Application Engineering** — implementing real PET workloads from scratch in Python + NumPy (Private Aggregation, Private Dot Products, Halevi-Shoup Encrypted Matrix-Vector Multiplication / PIR, Encrypted Neural Network Inference, Encrypted Logistic Regression, FHE-PSI, Parameter Estimation, and Hoisted BSGS).

---

## Repository Layout

```text
HELearn/
├── README.md                  # Course overview & usage guide
├── SYLLABUS.md                # Day-by-day curriculum, goals, and key concepts
├── run_tests.py               # Automated test runner for exercises and solutions
├── he_core/                   # Clean reference library (NTT, BFV, BGV, CKKS, TFHE)
│   ├── math_utils.py
│   ├── poly.py
│   ├── ntt.py
│   ├── rlwe.py
│   ├── bfv.py
│   ├── bgv.py
│   ├── ckks.py
│   └── tfhe.py
└── days/
    ├── day01_taxonomy_paillier/
    │   ├── README.md          # Construction deep-dive + equations + application notes
    │   ├── exercise.py        # Hands-on coding tasks (with TODO stubs)
    │   ├── solution.py        # Complete reference implementation
    │   └── test_exercise.py   # Automated unittest suite
    ├── ...
    └── day30_capstone_pet_pipeline/
```

---

## How to Study Each Day (~60–90 min/day)

1. **Read** `days/dayXX_<topic>/README.md` carefully. Focus on *why* each algebraic step exists (e.g., why scale $\Delta$ is in MSBs in BFV vs LSBs in BGV, why gadget decomposition tames key-switching noise, why CKKS uses canonical embedding).
2. **Implement** the `TODO` functions in `days/dayXX_<topic>/exercise.py`.
3. **Test your work**:
   ```bash
   python run_tests.py 1
   ```
4. **Verify against reference solutions** (or run the full suite against `solution.py`):
   ```bash
   python run_tests.py 1 --solution
   python run_tests.py all --solution
   ```

---

## Four-Phase Learning Arc

- **Phase 1 (Days 01–06): Algebraic Foundations & LWE/RLWE** — Threat models, Paillier, polynomial quotient rings $R_q = \mathbb{Z}_q[X]/(X^N+1)$, Negacyclic NTT, lattices & noise sampling, Regev LWE, and Ring-LWE.
- **Phase 2 (Days 07–14): Leveled FHE — BFV, BGV, SIMD & Rotations** — Ciphertext tensoring, gadget decomposition & relinearization, BFV scale-invariant multiplication, BGV modulus switching, RNS / Double-CRT, CRT slot batching, Galois automorphisms, and Halevi-Shoup encrypted linear algebra / PIR.
- **Phase 3 (Days 15–22): Approximate HE (CKKS) & Boolean/LUT FHE (TFHE)** — Canonical embedding, CKKS rescaling & level alignment, hybrid key switching, RGSW external product & CMux, Blind Rotation, Sample Extraction & Programmable Bootstrapping, CKKS EvalMod/SlotToCoeff overview, and parameter/security estimation.
- **Phase 4 (Days 23–30): Applied PETs, Attacks & Production Engineering** — Paterson-Stockmeyer & Newton-Raphson approximations, Encrypted MLP inference, Encrypted Logistic Regression, FHE-PSI, Threshold HE with smudging noise, IND-CPA$^D$ / Li-Micciancio key-recovery attack & defenses, Hoisted BSGS rotations, and the Day 30 End-to-End PET Capstone.

---

## Requirements

- Python 3.10+ (tested on Python 3.12)
- `numpy` (used for linear algebra / canonical embedding / ML exercises)
- Zero external C++/Rust HE library dependencies required — every primitive is built transparently in Python so nothing is hidden behind a black box. Day 29 maps every concept directly to **OpenFHE**, **Lattigo**, **TenSEAL**, and **Concrete**.
