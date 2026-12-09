# Day 06: Ring-LWE (RLWE) & Compact Encrypted Linear Algebra

## 1. From LWE to Ring-LWE
Regev LWE (Day 5) encrypts **1 scalar** per vector $\mathbf{a} \in \mathbb{Z}_q^n$ and needs an $m \times n$ public key matrix.
**Ring-LWE** (Lyubashevsky–Peikert–Regev) replaces $\mathbb{Z}_q^n$ with $R_q = \mathbb{Z}_q[X]/(X^N + 1)$:
- One polynomial $s \in R$ (ternary $\{-1, 0, 1\}^N$) is the secret key.
- One ciphertext $(c_0, c_1) \in R_q \times R_q$ encrypts **$N$ plaintext coefficients** $m(X) \in R_t$ simultaneously!
- Public key shrinks from $O(n^2)$ to just **two polynomials** $(p_0, p_1) = (-a s + e_{\text{pk}}, \; a) \pmod q$!
- Multiplication in $R_q$ takes $O(N \log N)$ via NTT (Day 3) instead of $O(n^2)$.

---

## 2. Standard Polynomial Evaluation Convention
We use the standard FHE convention (used in BFV/BGV/CKKS):
- **Secret-Key Encrypt**: Sample $a \leftarrow R_q$, small $e \leftarrow \chi$:
  $$c_0 = -a \cdot s + e + \Delta m \pmod q, \qquad c_1 = a$$
  Check: $c_0 + c_1 \cdot s = \Delta m + e \pmod q$.
- **Public-Key Encrypt**: Sample small $u \in \{-1, 0, 1\}^N$ and small $e_1, e_2 \leftarrow \chi$:
  $$c_0 = p_0 \cdot u + e_1 + \Delta m \pmod q, \qquad c_1 = p_1 \cdot u + e_2 \pmod q$$
  Check: $c_0 + c_1 \cdot s = (p_0 + p_1 s) u + e_1 + e_2 s + \Delta m = \Delta m + (\underbrace{e_{\text{pk}} u + e_1 + e_2 s}_{e_{\text{fresh}}}) \pmod q$.
- **Decryption**:
  $$\phi = \text{centered\_mod}(c_0 + c_1 \cdot s, \; q), \qquad m_i = \left\lfloor \frac{t}{q} \cdot \phi_i \right\rceil \bmod t$$

---

## 3. Application: Encrypted Inner Product via Coefficient Packing
Combine Day 2's inner-product polynomial packing with RLWE!
Given an encrypted vector $\mathbf{x}$ packed into $c = \text{RLWE}(X\text{-coeffs of } \mathbf{x})$ and a plaintext weight vector $\mathbf{w}$ packed into $W(X) = w_0 - \sum_{i=1}^{N-1} w_i X^{N-i}$:
$$\text{ct}_{\text{dot}} = (c_0 \cdot W, \; c_1 \cdot W) \pmod q$$
Decrypting $\text{ct}_{\text{dot}}$ puts $\langle \mathbf{x}, \mathbf{w} \rangle \bmod t$ directly in **coefficient 0**!
Wait: what happens to the noise?
Since $W(X)$ has coefficients up to $t-1$, multiplying by $W$ amplifies noise by up to $N \cdot \|W\|_\infty \le N t$. So $\Delta = \lfloor q/t \rfloor$ must exceed $2 N t \|e_{\text{fresh}}\|_\infty$.

---

## 4. Coding Exercise (`exercise.py`)
1. Implement `rlwe_keygen_pk`, `rlwe_encrypt_pk`, `rlwe_decrypt`, `rlwe_add`, and `rlwe_mul_plain`.
2. Implement `encrypted_inner_product(ct_vec, weights, t)` using coefficient packing + plaintext-ciphertext RLWE multiplication!
