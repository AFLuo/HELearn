# 30-Day Homomorphic Encryption Syllabus

## Phase 1: Algebraic Foundations & Pre-FHE / LWE (Days 01–06)

| Day | Topic | Core Construction Details | Coding & Application Exercise |
|---:|---|---|---|
| **01** | Threat Models, HE Taxonomy & Paillier | PHE vs SHE vs Leveled vs Pure FHE; IND-CPA vs Circuit Privacy; Paillier over $\mathbb{Z}_{n^2}^*$ | Implement Paillier & build encrypted privacy-preserving tallying |
| **02** | Quotient Rings $R_q = \mathbb{Z}_q[X]/(X^N+1)$ | Centered modular lift, cyclotomic polynomials $\Phi_{2N}(X)$, negacyclic wrap-around | Implement centered reduction & schoolbook negacyclic ring arithmetic |
| **03** | Number Theoretic Transform (NTT) | Primitive $2N$-th roots $\psi$, negacyclic twist, Cooley-Tukey butterflies | Implement forward/inverse negacyclic NTT & benchmark vs schoolbook |
| **04** | Lattices, Hardness & Noise Sampling | SVP/CVP/SIS, discrete Gaussian vs CBD, low-dim lattice reduction | Implement CBD/Gaussian samplers & 2D Gauss lattice reduction demo |
| **05** | Regev LWE Encryption | Search/Decision-LWE, $\Delta m + e$, noise growth under addition, failure bounds | Implement Regev LWE PKE/SKE & empirically measure failure probability |
| **06** | Ring-LWE (RLWE) & Vector Inner Products | Moving from $O(n^2)$ LWE to $O(N\log N)$ RLWE, $\ell_\infty$ noise tracking | Implement RLWE PKE/SKE & encrypted weighted-sum evaluation |

## Phase 2: Leveled FHE Core — BFV, BGV, Batching & Rotations (Days 07–14)

| Day | Topic | Core Construction Details | Coding & Application Exercise |
|---:|---|---|---|
| **07** | Ciphertext Tensoring & Noise Explosion | Degree-2 ciphertexts $(d_0, d_1, d_2)$ under $(1, s, s^2)$; cross-term noise | Implement raw degree-2 RLWE multiplication & degree-2 decryption |
| **08** | Gadget Decomposition & Relinearization | Base-$B$ balanced digit decomposition $\mathbf{g}^{-1}(c_2)$, relinearization key | Implement gadget decomposition & `relinearize` from degree 2 back to 1 |
| **09** | Full BFV: Scale-Invariant Multiplication | MSB encoding $\Delta m$, exact $\mathbb{Z}[X]$ tensor product scaled by $\lfloor t/q \cdot \rceil$ | Implement BFV encrypt/decrypt/mul/relin & evaluate encrypted cubic poly |
| **10** | BGV & Modulus Switching | LSB encoding $m + te$, noise scaling via $q_\ell \to q_{\ell-1}$ preserving $\bmod t$ | Implement BGV mod-switching across prime chain & compare noise budget |
| **11** | RNS & Double-CRT Representation | Breaking 200-bit $q = \prod p_i$ into machine-word NTT primes, CRT reconstruction | Implement RNS polynomial arithmetic, CRT lift & RNS modulus dropping |
| **12** | SIMD Batching (CRT over $R_t$) | Splitting $X^N+1 \bmod t$ into $N$ linear factors when $t \equiv 1 \pmod{2N}$ | Implement SIMD slot encoder/decoder & batched vector ops in BFV |
| **13** | Galois Automorphisms & Slot Rotations | Automorphisms $\sigma_k: X \mapsto X^k$, subgroup $\langle 5 \rangle$, rotation key switching | Implement $\sigma_k$ rotation + key-switch & homomorphic vector dot product |
| **14** | Phase 2 Capstone: Encrypted MatVec & PIR | Halevi-Shoup diagonal packing, reducing rotations in private linear queries | Implement Halevi-Shoup encrypted matrix-vector multiply & PIR query |

## Phase 3: Approximate HE (CKKS) & Boolean/LUT FHE (TFHE) (Days 15–22)

| Day | Topic | Core Construction Details | Coding & Application Exercise |
|---:|---|---|---|
| **15** | CKKS Canonical Embedding | Complex roots of $X^N+1$, $\sigma: \mathbb{R}[X]/(X^N+1) \to \mathbb{C}^{N/2}$, $\Delta$ scaling | Implement CKKS Vandermonde/FFT encoder & decoder + precision analysis |
| **16** | CKKS Rescaling & Level Alignment | Dividing by $p_\ell \approx \Delta$ to control scale $\Delta^2 \to \Delta$, mod-drop alignment | Implement CKKS rescale, level-align & encrypted sigmoid Taylor approx |
| **17** | Hybrid Key Switching & LWE-to-RLWE | Auxiliary prime $P$ (`ModUp` / `ModDown`) to slash key size & relin noise | Implement Hybrid Key Switching with prime $P$ & compare noise vs Day 8 |
| **18** | GSW, RGSW & External Product | Matrix gadget encryption, asymmetric noise in $\text{RLWE} \boxdot \text{RGSW}$, CMux | Implement RGSW, External Product & homomorphic `CMux` gate |
| **19** | TFHE Blind Rotation (Accumulator) | Exponent encoding $X^{-\tilde{\mu}} T(X)$, chained CMux controlled by LWE bits | Implement TFHE `BlindRotate` over test polynomial $T(X)$ |
| **20** | Sample Extraction & Programmable Bootstrapping | `SampleExtract`, `LWEKeySwitch`, full PBS evaluating arbitrary LUTs | Implement full PBS pipeline & run homomorphic `NAND` + `ReLU` LUT |
| **21** | CKKS Bootstrapping Overview | `SlotToCoeff`, `RaiseMod`, Chebyshev `EvalMod`, `CoeffToSlot` intuition | Implement Chebyshev `EvalMod` modular-reduction polynomial & `SlotToCoeff` |
| **22** | Parameter Design & Security Estimation | HomomorphicEncryption.org $(N, \log Q, \lambda)$ bounds, scheme trade-offs | Build a Python Parameter & Security Budget Estimator for PET workloads |

## Phase 4: Real-World PET Applications, Attacks & Capstone (Days 23–30)

| Day | Topic | Core Construction Details | Coding & Application Exercise |
|---:|---|---|---|
| **23** | Depth Optimization & Polynomial Approximations | Paterson-Stockmeyer depth-$\log d$ eval, Chebyshev & Newton-Raphson $1/x$ | Implement BSGS polynomial evaluation & encrypted Newton-Raphson division |
| **24** | Private ML Inference (Encrypted MLP) | Linear + quadratic/poly activation packing, rotation minimization | Build an encrypted 2-layer MLP classifier over CKKS packed vectors |
| **25** | Private Logistic Regression Training | Encrypted gradient step, batch mean aggregation, level consumption | Implement encrypted mini-batch logistic regression training step |
| **26** | Private Set Intersection (FHE-PSI) | Unbalanced PSI via $\prod (y - x_i)$, windowing & Fermat equality tests | Implement FHE-PSI server-side batched polynomial matching protocol |
| **27** | Threshold HE & Multi-Party Decryption | Additive secret shares $s = \sum s_i$, partial decryption & smudging noise | Implement $t$-out-of-$t$ Threshold RLWE decryption with smudging |
| **28** | IND-CPA$^D$ & Li-Micciancio Attack | Why sharing CKKS decryptions leaks $s$ via exact noise recovery | Implement a toy Li-Micciancio key-recovery attack & rounding/flooding fix |
| **29** | Hoisted Rotations & Production Libraries | Hoisting decomposition in BSGS; mapping to OpenFHE, Lattigo, TenSEAL, Concrete | Implement Hoisted BSGS rotation & verify multiplication savings |
| **30** | Final Capstone: End-to-End PET System | Combining CKKS inference, homomorphic aggregation & threshold decryption | Complete & test a full privacy-preserving multi-party scoring pipeline |
