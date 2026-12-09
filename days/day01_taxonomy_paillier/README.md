# Day 01: Threat Models, HE Taxonomy & Paillier Cryptosystem

## 1. Why Start Here as a PET Researcher?
Before diving into lattices, you need a crisp map of **what HE guarantees** and **what it does not**:
- **IND-CPA Security**: Ciphertexts hide messages against passive (honest-but-curious) adversaries. Standard HE does **not** authenticate inputs or prove correct evaluation (that requires ZK proofs, signatures, or malicious-secure MPC).
- **Circuit Privacy**: Does the evaluated ciphertext leak *which function* $f$ the server ran (beyond $f(m)$)? Raw FHE evaluation often leaks noise structure tied to the circuit unless **noise flooding / rerandomization** is applied.
- **IND-CPA$^D$ (Important for PETs!)**: In approximate HE (CKKS), releasing *decrypted outputs* to an adversary can leak the secret key (Day 28).

### HE Taxonomy
| Class | Supported Operations | Noise / Depth | Canonical Examples |
|---|---|---|---|
| **PHE** (Partial HE) | Either $+$ OR $\times$ | No noise (algebraic) | Paillier ($+$), ElGamal ($\times$) |
| **SHE** (Somewhat HE) | Both $+, \times$ for small circuits | Noise grows exponentially | Raw LWE/RLWE without mod-switch |
| **Leveled FHE** | $+, \times$ up to pre-selected depth $L$ | Noise controlled via mod-switch/rescale | BFV, BGV, CKKS (without bootstrap) |
| **Pure FHE** | Arbitrary depth via Bootstrapping | Noise refreshed homomorphically | TFHE/FHEW, Bootstrapped BGV/CKKS |

---

## 2. Construction Details: Paillier (Additive PHE)
Paillier operates over the multiplicative group $\mathbb{Z}_{n^2}^*$, where $n = p q$ is an RSA modulus ($\gcd(n, \varphi(n)) = 1$).

### Why $(1 + n)^m \pmod{n^2}$?
By the Binomial Theorem:
$$(1 + n)^m = \sum_{k=0}^{m} \binom{m}{k} n^k \equiv 1 + m \cdot n \pmod{n^2}$$
Notice that **exponentiation in $\mathbb{Z}_{n^2}^*$ turns into addition in the exponent**:
$$(1 + n)^{m_1} (1 + n)^{m_2} \equiv (1 + n)^{m_1 + m_2} \equiv 1 + (m_1 + m_2)n \pmod{n^2}$$
Wait: $(1 + n)^m \bmod n^2$ is deterministic! To make it **IND-CPA** secure (under the Decisional Composite Residuosity Assumption, DCRA), we multiply by a blinding $n$-th power $r^n \bmod n^2$ for random $r \leftarrow \mathbb{Z}_n^*$:
$$\text{Enc}(m; r) = (1 + n)^m \cdot r^n \bmod n^2$$

### KeyGen & Decryption
- **KeyGen**: Pick primes $p, q$, set $n = p q$, $\lambda = \text{lcm}(p-1, q-1)$ (or $\varphi(n) = (p-1)(q-1)$), and $\mu = \lambda^{-1} \bmod n$.
  - Public key: $n$ (using $g = 1 + n$).
  - Secret key: $(\lambda, \mu)$.
- **Decryption**: Raise ciphertext $c$ to $\lambda \pmod{n^2}$:
  $$c^\lambda \equiv (1 + n)^{m \lambda} \cdot r^{n \lambda} \equiv 1 + (m \lambda) n \pmod{n^2}$$
  because $r^{n \lambda} \equiv 1 \pmod{n^2}$ by Carmichael's theorem ($\lambda(\mathbb{Z}_{n^2}^*) = n \lambda$)!
  Define $L(u) = \frac{u - 1}{n}$. Then $L(c^\lambda \bmod n^2) = m \lambda \bmod n$, so:
  $$m = L(c^\lambda \bmod n^2) \cdot \mu \bmod n$$

### Homomorphic Operations
- **Add**: $\text{Enc}(m_1) \cdot \text{Enc}(m_2) \bmod n^2 = \text{Enc}(m_1 + m_2 \bmod n)$
- **Scalar Multiply**: $\text{Enc}(m)^k \bmod n^2 = \text{Enc}(k \cdot m \bmod n)$
- **Rerandomization**: Multiply by $\text{Enc}(0; r') = r'^n \bmod n^2$ (essential for circuit privacy / unlinkability!).

---

## 3. Application: Privacy-Preserving Federated Tallying / Aggregation
In PET protocols (e.g., encrypted voting, federated histogram aggregation, secure linear scoring with plaintext weights), clients encrypt local counts $x_i$ under a shared Paillier key, an untrusted aggregator computes $\prod_i c_i^{w_i} \bmod n^2$, and only the threshold/decryption authority recovers $\sum_i w_i x_i \bmod n$.

---

## 4. Coding Exercise (`exercise.py`)
1. Implement `paillier_keygen`, `paillier_encrypt`, `paillier_decrypt`.
2. Implement `paillier_add`, `paillier_scalar_mul`, and `paillier_rerandomize`.
3. Implement `encrypted_weighted_tally(ciphers, weights, n)` for a secure aggregation application.
