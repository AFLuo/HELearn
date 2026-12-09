# Day 09: Full BFV Construction — Scale-Invariant Multiplication

## 1. BFV's Core Idea: Message in the MSBs
In **BFV** (Brakerski–Fan–Vercauteren), the plaintext $m \in R_t$ is scaled up into the **Most Significant Bits** by $\Delta = \lfloor q / t \rfloor$:
$$c_0 + c_1 s = \Delta m + e + k \cdot q \quad (\text{over } \mathbb{Z}[X]/(X^N + 1))$$
where $k \in R$ is the wrap-around quotient mod $q$.

### Why Can't We Just Multiply $(c_0, c_1)$ Modulo $q$?
Suppose $C_1(s) = \Delta m_1 + e_1 + k_1 q$ and $C_2(s) = \Delta m_2 + e_2 + k_2 q$.
If you just multiply them, you get $\Delta^2 m_1 m_2$ — the scale became $\Delta^2$!
Even worse, if you reduced $(d_0, d_1, d_2)$ modulo $q$ **before** dividing by $\Delta$, the $k_1 q$ and $k_2 q$ terms would scramble everything!

### The BFV Trick: Multiply Over $\mathbb{Z}[X]/(X^N+1)$, Scale by $t/q$, THEN Reduce mod $q$
Look at the exact integer product over $\mathbb{Z}[X]/(X^N+1)$ (using centered representatives in $[-q/2, q/2)$):
$$C_1(s) \cdot C_2(s) = (\Delta m_1 + e_1 + k_1 q)(\Delta m_2 + e_2 + k_2 q)$$
Multiply this **exact integer polynomial** by $\frac{t}{q} \approx \frac{1}{\Delta}$ and round to the nearest integer:
$$\left\lfloor \frac{t}{q} \cdot C_1(s) C_2(s) \right\rceil \equiv \Delta (m_1 m_2 \bmod t) + e_{\text{mult}} \pmod q$$
Wait—check why the $k_1 q$ cross-terms vanish modulo $q$!
- $\frac{t}{q} (\Delta m_1 \cdot k_2 q) = t \Delta m_1 k_2 \equiv k_2 (q - r_t) m_1 \equiv -k_2 r_t m_1 \pmod q$ (where $q = \Delta t + r_t$, $r_t < t$)!
-Wait: $\frac{t}{q} \cdot (k_1 q)(k_2 q) = t k_1 k_2 q \equiv 0 \pmod q$!
- $\frac{t}{q} (\Delta m_1 \cdot \Delta m_2) \approx \Delta m_1 m_2$!
- Cross noise terms scale as $\approx t \cdot (\|e_1\| + \|e_2\|) \cdot N \cdot \|s\|_1$!

Notice the magic: **BFV keeps $\Delta$ constant across multiplications** (no level tracking required during multiplication, unlike BGV/CKKS!), at the cost of lifting intermediate products to $\mathbb{Z}$ (or a larger RNS auxiliary basis in production—Day 11!).

---

## 2. Coding Exercise (`exercise.py`)
1. Implement `bfv_encrypt`, `bfv_decrypt`, `bfv_add`, `bfv_mul_plain`.
2. Implement `bfv_mul(ct1, ct2, rlk)` using exact $\mathbb{Z}[X]/(X^N+1)$ multiplication, rounding $\lfloor \frac{t}{q} d_i \rceil \bmod q$, and relinearization.
3. **Application**: Implement `eval_cubic_polynomial(ct_x, a, b, c, d, pk, rlk)` to evaluate $a x^3 + b x^2 + c x + d \bmod t$ on an encrypted input!
