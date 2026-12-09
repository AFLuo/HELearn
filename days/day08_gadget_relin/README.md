# Day 08: Gadget Decomposition & Relinearization (Key Switching)

## 1. Why Naive Key Switching Fails
Yesterday we got $(d_0, d_1, d_2)$ satisfying $d_0 + d_1 s + d_2 s^2 = \mu + e \pmod q$.
We want to replace $d_2 s^2$ with a linear ciphertext $(k_0, k_1)$ under $s$.

**Attempt 1 (Broken!)**: Publish a single encryption of $s^2$ under $s$:
$$\text{evk} = (-a s + e_{\text{evk}} + s^2, \; a)$$
and compute $(d_0 + d_2 \text{evk}_0, \; d_1 + d_2 \text{evk}_1)$.
What happens to the noise?
$$(d_0 + d_2 \text{evk}_0) + (d_1 + d_2 \text{evk}_1) s = d_0 + d_1 s + d_2 s^2 + \underbrace{d_2 \cdot e_{\text{evk}}}_{\text{CATASTROPHIC!}}$$
Since $d_2 \in R_q$ is **uniformly random modulo $q$** ($\|d_2\|_\infty \approx q/2$), $d_2 \cdot e_{\text{evk}}$ is as big as $q$, completely destroying the plaintext!

---

## 2. The Solution: Gadget Decomposition $\mathbf{g}^{-1}(d_2)$
Instead of multiplying $e_{\text{evk}}$ by huge $d_2$, decompose $d_2$ into $\ell = \lceil \log_B q \rceil$ **small digits** in balanced base $B$:
$$d_2 \equiv \sum_{i=0}^{\ell - 1} d_{2,i} B^i \pmod q, \qquad \|d_{2,i}\|_\infty \le \frac{B}{2}$$
Now publish $\ell$ encryptions of $B^i s^2$ under $s$ (the **Relinearization Key** / Evaluation Key):
$$\text{rlk}_i = \big(-a_i s + e_i + B^i s^2, \quad a_i\big) \pmod q$$
Compute:
$$c'_0 = d_0 + \sum_{i=0}^{\ell-1} d_{2,i} \cdot \text{rlk}_{i,0} \pmod q, \qquad c'_1 = d_1 + \sum_{i=0}^{\ell-1} d_{2,i} \cdot \text{rlk}_{i,1} \pmod q$$
Check the decryption phase:
$$c'_0 + c'_1 s = d_0 + d_1 s + \sum_{i=0}^{\ell-1} d_{2,i} B^i s^2 + \sum_{i=0}^{\ell-1} d_{2,i} e_i = d_0 + d_1 s + d_2 s^2 + \underbrace{\sum_{i=0}^{\ell-1} d_{2,i} e_i}_{\text{tiny: } O(\ell \cdot N \cdot B \cdot \sigma)}$$

### Trade-off: Base $B$ vs Key Size $\ell$ vs Noise
- **Smaller $B$** (e.g. $B = 2$ or $16$): Tiny noise, larger `rlk` ($\ell$ polynomials) and more NTT products.
- **Larger $B$** (e.g. $B = 2^{15}$ or RNS-word $q_i$): Compact `rlk`, slightly larger additive noise $O(B \sigma)$.
- **Hybrid Key Switching** (Day 17) reduces this even further using an auxiliary prime $P$!

---

## 3. Coding Exercise (`exercise.py`)
1. Implement `balanced_digit_decompose(poly, base, q)` so that $\sum_i d_i B^i \equiv \text{poly} \pmod q$ with $|d_{i,j}| \le \lfloor B/2 \rfloor$.
2. Implement `key_switch_keygen(s_old, s_new, q, base)` and `apply_key_switch(c0, c1, to_switch, ksk_bundle, q)`.
3. Implement `relinearize(deg2_ct, rlk_bundle, q)` and verify $(c'_0, c'_1)$ decrypts identically to $(d_0, d_1, d_2)$!
