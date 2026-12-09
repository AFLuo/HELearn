# Day 05: Learning With Errors (LWE) & Regev Encryption

## 1. The LWE Problem
Fix dimension $n$, modulus $q$, and error distribution $\chi$ (with small standard deviation $\sigma \ll q$). Choose a secret $\mathbf{s} \leftarrow \mathbb{Z}_q^n$ (or ternary $\{-1, 0, 1\}^n$).
An **LWE sample** is $(\mathbf{a}, b) \in \mathbb{Z}_q^n \times \mathbb{Z}_q$ where:
$$\mathbf{a} \leftarrow \mathbb{Z}_q^n, \qquad e \leftarrow \chi, \qquad b = \langle \mathbf{a}, \mathbf{s} \rangle + e \pmod q$$
- **Search-LWE**: Given polynomial many samples $(\mathbf{a}_i, b_i)$, find $\mathbf{s}$.
- **Decision-LWE**: Distinguish $(\mathbf{a}_i, b_i)$ from uniform random pairs in $\mathbb{Z}_q^n \times \mathbb{Z}_q$.

Notice why this is **linear algebra + noise**: without $e$, Gaussian elimination recovers $\mathbf{s}$ in $O(n^3)$. Adding tiny $e$ destroys Gaussian elimination!

---

## 2. Regev Symmetric & Public-Key Encryption
Suppose plaintext $m \in \mathbb{Z}_t$ (e.g., $t = 2$ for bits, or $t = 16$). Let $\Delta = \lfloor q / t \rfloor$.

### Secret-Key Encryption
Sample $\mathbf{a} \leftarrow \mathbb{Z}_q^n$, $e \leftarrow \chi$:
$$\text{ct} = (\mathbf{a}, b) = \big(\mathbf{a}, \; \langle \mathbf{a}, \mathbf{s} \rangle + e + \Delta m \bmod q\big)$$
**Decryption**: Compute the **phase**:
$$\phi = \text{centered\_mod}(b - \langle \mathbf{a}, \mathbf{s} \rangle, \; q) = \Delta m + e$$
Recover $m = \left\lfloor \frac{t}{q} \cdot \phi \right\rceil \bmod t$.
**Correctness Condition**: Decryption succeeds **iff** $|e| < \frac{\Delta}{2} = \frac{q}{2t}$!

### Public-Key Encryption (Why Regev Uses $m$ Samples)
In Regev's PKE, the public key is a matrix $\mathbf{A} \in \mathbb{Z}_q^{m \times n}$ and vector $\mathbf{b} = \mathbf{A}\mathbf{s} + \mathbf{e}_{\text{pk}} \pmod q$ ($m$ LWE encryptions of $0$).
To encrypt $m \in \mathbb{Z}_t$, sample a sparse random subset vector $\mathbf{r} \in \{0, 1\}^m$ (Leftover Hash Lemma):
$$\text{ct} = \left(\mathbf{a}' = \mathbf{A}^T \mathbf{r}, \quad b' = \mathbf{b}^T \mathbf{r} + \Delta m\right) \pmod q$$
Check: $b' - \langle \mathbf{a}', \mathbf{s} \rangle = \mathbf{r}^T(\mathbf{A}\mathbf{s} + \mathbf{e}_{\text{pk}}) + \Delta m - \mathbf{r}^T \mathbf{A}\mathbf{s} = \Delta m + \langle \mathbf{r}, \mathbf{e}_{\text{pk}} \rangle$!
Notice the noise grew from $e$ to $\langle \mathbf{r}, \mathbf{e}_{\text{pk}} \rangle$ (standard deviation $\approx \sqrt{m/2} \cdot \sigma$).

---

## 3. Additive Homomorphism & Noise Budget
Adding two LWE ciphertexts $(\mathbf{a}_1, b_1) + (\mathbf{a}_2, b_2) \pmod q$ gives:
$$(b_1 + b_2) - \langle \mathbf{a}_1 + \mathbf{a}_2, \mathbf{s} \rangle = \Delta(m_1 + m_2) + (e_1 + e_2) \pmod q$$
After $K$ additions, total noise variance grows by $K$ (std dev grows by $\sqrt{K}$). Once $|e_{\text{total}}| \ge \frac{q}{2t}$, **wrap-around corruption** happens!

---

## 4. Coding Exercise (`exercise.py`)
1. Implement Regev LWE `lwe_keygen_sk`, `lwe_keygen_pk`, `lwe_encrypt_sk`, `lwe_encrypt_pk`, `lwe_decrypt`, and `lwe_add`.
2. Implement `measure_noise(ct, sk, m, t)` and `estimate_max_additions` to observe how noise accumulates and when decryption fails.
