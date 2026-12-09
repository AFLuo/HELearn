# Day 20: Sample Extraction, LWE Key Switching & Programmable Bootstrapping (PBS)

## 1. Completing the TFHE Bootstrapping Loop
Yesterday, **Blind Rotation** produced an RLWE accumulator $\text{ACC} = (a(X), b(X)) \in R_Q^2$ whose **constant term** (coefficient $0$ of $b(X) - a(X) S(X)$) holds $f(\mu) + e_0$.
To feed this back into another LWE gate (or repeat bootstrapping indefinitely!), we need two final steps:

### Step 2: `SampleExtract` (RLWE $\to$ Large LWE)
Recall Day 2's constant-term trick! Look at the $X^0$ coefficient of $b(X) - a(X) S(X) \bmod (X^N + 1)$:
$$\big(b(X) - a(X) S(X)\big)_0 = b_0 - \left(a_0 S_0 - \sum_{k=1}^{N-1} a_{N-k} S_k\right)$$
Define $\mathbf{a}' = (a_0, \; -a_{N-1}, \; -a_{N-2}, \; \dots, \; -a_1) \bmod Q$ and $b' = b_0 \bmod Q$.
Then $(\mathbf{a}', b') \in \mathbb{Z}_Q^N \times \mathbb{Z}_Q$ is a valid **LWE ciphertext** encrypting $f(\mu)$ under the flattened RLWE secret key $\mathbf{S} = (S_0, \dots, S_{N-1})$!

### Step 3: `LWEKeySwitch` + `ModSwitch` (Large LWE $\to$ Small LWE)
Right now $(\mathbf{a}', b')$ has dimension $N$ and modulus $Q$ under $\mathbf{S}$, whereas our bootstrapping key expects dimension $n$ and modulus $q$ under $\mathbf{s}$.
Publish an **LWE Key-Switching Key** encrypting $B^j S_k$ under $\mathbf{s}$:
$$\text{KSK}_{k,j} = \text{LWE}_{\mathbf{s}}(B^j S_k) \pmod Q$$
Decompose each $a'_k = \sum_j d_{k,j} B^j \pmod Q$, subtract $\sum_{k,j} d_{k,j} \cdot \text{KSK}_{k,j}$ from $(\mathbf{0}, b')$, and modulus-switch $Q \to q$!

---

## 2. Programmable Bootstrapping (PBS) & Applications
Because `BlindRotate` evaluates **any** test polynomial $T(X)$ for **free** during noise refresh:
1. **Boolean Gates (`NAND`)**: Encode bits $b_1, b_2 \in \{0, 1\}$ with $\Delta = q/8$. Compute linear combination $\text{ct}_{\text{in}} = \text{ct}_0 + \text{ct}_1 - \text{const}$? Even simpler: $b_1 + b_2 \in \{0, 1, 2\}$! A single PBS with LUT $[1, 1, 0]$ outputs $\text{NAND}(b_1, b_2)$ with fresh noise!
2. **Non-linear ML Activations (`ReLU` / `Sign`)**: Encode $m \in \{-3, -2, -1, 0, 1, 2, 3\}$ (shifted by $+4$ or using negacyclic symmetry $T(k) = \max(0, \text{val}(k))$!) and evaluate `ReLU(m)` in **one PBS call**!

---

## 3. Coding Exercise (`exercise.py`)
1. Implement `sample_extract(acc)` and `lwe_key_switch(ct_in, ksk_bundle, tfhe)`.
2. Implement `programmable_bootstrap(lwe_ct, lut_fn, bk, ksk_bundle, tfhe)`.
3. **Applications**: Implement `homomorphic_nand(ct1, ct2, bk, ksk_bundle, tfhe)` and `homomorphic_lut_relu(ct_x, bk, ksk_bundle, tfhe)`!
