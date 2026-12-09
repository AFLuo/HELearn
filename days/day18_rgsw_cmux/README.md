# Day 18: GSW, RGSW & External Product — Asymmetric Noise Growth

## 1. Why TFHE Uses RGSW Instead of Standard RLWE Multiplication
In BFV/BGV/CKKS, multiplying two RLWE ciphertexts causes **multiplicative noise** ($\|e_1\| \cdot \|e_2\|$) and requires relinearization.
What if we encrypt one operand as a **gadget matrix ciphertext** (**RGSW**, Ring-GSW) and the other as a standard **RLWE** ciphertext?

### RGSW Construction
Represent an RLWE ciphertext as a row vector $(a, b)$ satisfying $(a, b) \cdot (-S, 1)^T = b - a S = \mu + e \pmod Q$.
Define gadget vector $\mathbf{g} = (B^0, B^1, \dots, B^{\ell-1})^T$ and gadget matrix $G = \begin{pmatrix} \mathbf{g} & 0 \\ 0 & \mathbf{g} \end{pmatrix} \in R^{2\ell \times 2}$.
An **RGSW encryption** of polynomial $m \in R$ is:
$$\text{RGSW}(m) = \mathbf{Z} + m \cdot G \in R_Q^{2\ell \times 2}$$
where each of the $2\ell$ rows of $\mathbf{Z}$ is a fresh $\text{RLWE}(0)$!
Specifically:
- Top $\ell$ rows: $(a_j + B^j m, \; b_j) \implies$ phase $= e_j - B^j m S$.
- Bottom $\ell$ rows: $(a'_j, \; b'_j + B^j m) \implies$ phase $= e'_j + B^j m$.

---

## 2. The External Product $\boxdot: \text{RLWE}(\mu) \times \text{RGSW}(m) \to \text{RLWE}(m \cdot \mu)$
Given an RLWE ciphertext $(a, b)$:
1. Gadget-decompose $a$ and $b$ into small digits: $\mathbf{d}_a = \mathbf{g}^{-1}(a)$, $\mathbf{d}_b = \mathbf{g}^{-1}(b)$ ($\|\mathbf{d}\|_\infty \le B/2$).
2. Multiply the digit row vector by the RGSW matrix:
   $$(a', b') = \sum_{j=0}^{\ell-1} d_{a,j} \cdot \text{TopRow}_j + \sum_{j=0}^{\ell-1} d_{b,j} \cdot \text{BotRow}_j \pmod Q$$

### Check the Magic Noise Formula!
$$b' - a' S = m \cdot (\mu + e_{\text{RLWE}}) + \underbrace{\sum_j d_{a,j} e_j + \sum_j d_{b,j} e'_j}_{\text{additive!}}$$
When $m \in \{0, \pm X^k\}$ (a **monomial**!), $\|m\|_1 = 1$, so:
> **Chaining $n$ external products grows noise ADDITIVELY ($O(n \cdot B \cdot \sigma)$), NOT exponentially ($O(\sigma^{2^n})$)!**

---

## 3. The Homomorphic CMux Gate
Given selector `sel` $\in \{0, 1\}$ encrypted as $\text{RGSW}(\text{sel})$ and two RLWE ciphertexts $\text{ct}_0, \text{ct}_1$:
$$\text{CMux}(\text{sel}, \text{ct}_0, \text{ct}_1) = \text{ct}_0 + \big((\text{ct}_1 - \text{ct}_0) \boxdot \text{RGSW}(\text{sel})\big)$$
- If $\text{sel} = 0$: returns $\text{ct}_0 + 0 = \text{ct}_0$.
- If $\text{sel} = 1$: returns $\text{ct}_0 + (\text{ct}_1 - \text{ct}_0) = \text{ct}_1$.

---

## 4. Coding Exercise (`exercise.py`)
1. Implement `rgsw_encrypt(m_poly, sk, Q, base)`.
2. Implement `external_product(rlwe_ct, rgsw_ct, base)` and verify its **additive** noise growth across a chain of 10 monomial products!
3. Implement `cmux(sel_rgsw, ct0, ct1)`.
