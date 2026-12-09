# Day 11: Residue Number System (RNS) & Double-CRT Representation

## 1. Why Real FHE Libraries Never Use Big Integers
In Day 9 and Day 10, our Python `int` held $q_\ell = p_0 p_1 p_2 \dots$. In real FHE with depth $L = 10$, $q_L$ is **300 to 800 bits** wide! Doing 600-bit multiplications on a 64-bit CPU is slow and requires multi-precision carry propagation.

### The RNS (Chinese Remainder Theorem) Solution
Choose $k$ distinct 30-to-60-bit primes $p_0, p_1, \dots, p_{k-1}$ such that each $p_i \equiv 1 \pmod{2N}$, and set:
$$Q = \prod_{i=0}^{k-1} p_i$$
By the Chinese Remainder Theorem (CRT):
$$\mathbb{Z}_Q[X]/(X^N+1) \;\cong\; \prod_{i=0}^{k-1} \mathbb{Z}_{p_i}[X]/(X^N+1)$$
A single polynomial $a(X) \bmod Q$ is stored as **$k$ independent 64-bit polynomials**:
$$a \;\longleftrightarrow\; \big(a^{(0)}, a^{(1)}, \dots, a^{(k-1)}\big), \qquad a^{(i)} = a \bmod p_i$$
When each limb $a^{(i)}$ is ALSO kept in NTT evaluation form mod $p_i$, we get **Double-CRT representation**:
- **Addition**: $k \cdot N$ scalar word additions mod $p_i$ (embarrassingly parallel!).
- **Multiplication**: $k \cdot N$ scalar word multiplications mod $p_i$ (zero carries, SIMD/GPU friendly!).

---

## 2. RNS Rescaling Without Big Integers!
How do we rescale $x \mapsto \lfloor x / p_{k-1} \rceil \pmod{Q / p_{k-1}}$ using **only** word-sized mod-$p_i$ operations?
Let $r = \text{centered\_mod}(x^{(k-1)}, p_{k-1}) \in [-p_{k-1}/2, p_{k-1}/2]$.
Notice two facts:
1. $x - r \equiv 0 \pmod{p_{k-1}}$, so $x - r$ is **exactly divisible** by $p_{k-1}$ over $\mathbb{Z}$!
2. $\frac{x - r}{p_{k-1}} = \left\lfloor \frac{x}{p_{k-1}} \right\rceil$!
Therefore, for every remaining prime $p_i$ ($i = 0, \dots, k-2$), the rescaled limb is simply:
$$x'^{(i)} = \big(x^{(i)} - r\big) \cdot p_{k-1}^{-1} \pmod{p_i}$$
Zero big-integer arithmetic! (In BGV, we instead scale by $t$ or adjust $r$ mod $t$ similarly.)

---

## 3. Coding Exercise (`exercise.py`)
1. Implement `to_rns(poly, primes)` and `from_rns_crt(limbs, primes)` (big-int CRT reconstruction for verification).
2. Implement `rns_add`, `rns_mul` (using per-prime `NTTContext`!), and `rns_rescale(limbs, primes)` using the exact RNS division formula above!
