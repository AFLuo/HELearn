# Day 29: Hoisted BSGS Rotations & Production HE Library Map

## 1. Hoisting Automorphisms (Why Rotation Order Matters)
In a Halevi–Shoup matrix-vector multiply (Day 14), you rotate the same ciphertext `ct` by $k = 1, 2, \dots, d-1$.
Each rotation does:
1. Automorphism $\sigma_k(c_0), \sigma_k(c_1)$ (cheap permutation!)
2. Gadget decomposition / RNS `ModUp` on $\sigma_k(c_1)$ (**EXPENSIVE!**)
3. Key-switch inner product with `rot_key[k]`.

**Key Observation (Hoisting)**: Because $\sigma_k$ only permutes and negates coefficients, it **commutes with digit decomposition**:
$$\mathbf{g}^{-1}\big(\sigma_k(c_1)\big) = \sigma_k\big(\mathbf{g}^{-1}(c_1)\big)$$
So if you need $r$ rotations of the same ciphertext `ct`, you **decompose `c1` ONCE** (`EvalFastRotationPrecompute`), then apply $\sigma_k$ to the cached digits (`EvalFastRotation`)! That eliminates $(r - 1)$ decompositions!

---

## 2. Baby-Step Giant-Step (BSGS) MatVec: $d \to 2\sqrt{d}$ Rotations
Factor $k = g B + b$ with $B \approx \sqrt{d}$, $b \in \{0, \dots, B-1\}$, $g \in \{0, \dots, G-1\}$:
$$M \mathbf{v} = \sum_{g=0}^{G-1} \text{Rot}_{gB}\!\left(\sum_{b=0}^{B-1} \text{Rot}_{-gB}\big(\mathbf{diag}_{gB+b}(M)\big) \odot \text{Rot}_b(\mathbf{v})\right)$$
- **Hoisted Baby Steps**: Compute `v_b = Rot_b(v)` ($b < B$) with **1 decomposition**.
- **Giant Steps**: Only $G - 1$ giant rotations `Rot_{gB}`!
For $d = 1024$: rotations drop from $1023$ down to **$31 + 31 = 62$** (a **16x speedup** and **16x smaller rotation key memory**)!

---

## 3. Mapping Your 30-Day Knowledge to Production Libraries
| Concept You Built | **OpenFHE** (C++ / Python) | **Lattigo** (Go) | **TenSEAL** (Python/SEAL) | **Concrete** (TFHE / Python) |
|---|---|---|---|---|
| Scheme Context | `GenCryptoContext(CCParamsCKKS...)` | `ckks.NewParametersFromLiteral` | `ts.context(ts.SCHEME_TYPE.CKKS, ...)` | `@fhe.compiler` / `tfhe-rs` |
| RNS + NTT | `DCRTPoly` (Double-CRT) | `ring.Poly` in NTT | `MemoryPool` + RNS/NTT | Negacyclic FFT/NTT |
| Key Switching | `HYBRID` (`SetNumLargeDigits`) | `EvaluationKeySet` (`dnum`) | `relin_keys()` / `galois_keys()` | `BSK` (RGSW) + `KSK` (LWE) |
| Hoisted BSGS | `EvalFastRotationPrecompute` + `EvalFastRotation` | `rlwe.Evaluator.RotateHoisted` | Manual / CKKS MatMul | N/A (PBS LUTs) |
| Threshold HE | `MultipartyKeyGen` + `MultipartyDecryptLead/Main` (with noise flooding!) | `dckks` / `dbfv` (`CKG`, `PCKS`) | Not built-in | Threshold TFHE research |

---

## 4. Coding Exercise (`exercise.py`)
1. Implement `hoisted_precompute(ct)` and `hoisted_rotate(ct, precomp_digits, k, rot_key)`.
2. Implement `bsgs_hoisted_matvec(M, ct_v, ckks, rot_keys, B)` and count both `decompositions` and `rotations` compared to naive $d - 1$ MatVec!
