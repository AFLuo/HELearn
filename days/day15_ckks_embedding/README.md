# Day 15: CKKS Construction — Approximate Arithmetic & Canonical Embedding

## 1. Why BFV/BGV Are Awkward for Machine Learning & Real Numbers
BFV and BGV compute **exact arithmetic over $\mathbb{Z}_t$**: every decimal number must be converted to fixed-point integers, and multiplying two numbers scaled by $2^{20}$ produces $2^{40}$ inside $\mathbb{Z}_t$ — you cannot "divide out $2^{20}$" in BFV/BGV without expensive bit decomposition!

**CKKS (Cheon–Kim–Kim–Song)** flips the paradigm:
> **Treat RLWE noise $e$ as floating-point rounding error in the Least Significant Bits!**

In CKKS, there is **no plaintext modulus $t$**. A ciphertext simply satisfies:
$$c_0 + c_1 s = \Delta \cdot m(X) + e(X) \pmod q$$
where $\Delta \approx 2^p$ is the fixed-point **scale**, and decryption just computes $c_0 + c_1 s \pmod q$, divides by $\Delta$, and accepts tiny noise $e/\Delta$!

---

## 2. Canonical Embedding $\sigma: \mathbb{R}[X]/(X^N + 1) \to \mathbb{C}^{N/2}$
How do we pack $N/2$ complex (or real) numbers $\mathbf{z} \in \mathbb{C}^{N/2}$ into a real polynomial $m(X)$ so that polynomial addition/multiplication corresponds to **slotwise complex addition/multiplication**?

Evaluate $m(X)$ at the $N$ complex roots of $X^N + 1$:
$$\zeta_j = \exp\!\left(\frac{i \pi (5^j \bmod 2N)}{N}\right), \qquad j = 0, \dots, \frac{N}{2}-1$$
and their complex conjugates $\overline{\zeta_j}$.
Because $m(X) \in \mathbb{R}[X]$ has real coefficients, $m(\overline{\zeta_j}) = \overline{m(\zeta_j)}$ automatically! Thus, $\mathbf{z} \in \mathbb{C}^{N/2}$ uniquely determines a real polynomial via the inverse Vandermonde transform:
1. Expand $\hat{\mathbf{z}} = [\mathbf{z}, \overline{\mathbf{z}}] \in \mathbb{C}^N$.
2. Compute real coefficients $\mathbf{m}_{\mathbb{R}} = \text{Re}(V^{-1} \hat{\mathbf{z}}) \in \mathbb{R}^N$.
3. Scale & round to integers: $\mathbf{m}_{\mathbb{Z}} = \lfloor \Delta \cdot \mathbf{m}_{\mathbb{R}} \rceil \in \mathbb{Z}^N$.

### Precision vs Scale $\Delta$
- The rounding + RLWE noise error after decoding is roughly $\sim \frac{\|e\|_\infty}{\Delta}$.
- Using $\Delta = 2^{20}$ gives ~15–18 bits of precision; production CKKS uses $\Delta = 2^{40}$ (giving ~30+ bits of precision, comparable to `float32`/`float64`!).

---

## 3. Coding Exercise (`exercise.py`)
1. Implement `ckks_roots(n)` ordered by $5^j \bmod 2N$.
2. Implement `canonical_encode(values, n, scale)` and `canonical_decode(poly, n, scale)`.
3. Verify that polynomial multiplication of two encoded vectors yields the **elementwise product** (scaled by $\Delta^2$) and measure precision loss as $\Delta$ varies from $2^{10}$ to $2^{30}$!
