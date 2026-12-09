# Day 17: Hybrid Key Switching (Modulus Raising with Auxiliary Prime $P$)

## 1. The Key-Size & Complexity Bottleneck of Standard Gadget Key Switching
In Day 8, base-$B$ gadget decomposition broke $d_2 \bmod Q$ into $\ell$ digits. In RNS (Day 11), `dnum` equals the number of primes $L + 1$ (e.g., 15 digits $\implies$ 15 RNS base conversions per rotation!). That makes rotations and relinearization memory-bandwidth bound!

---

## 2. Modulus Raising (Special Prime $P$)
What if we introduce an auxiliary modulus $P$ (coprime to $Q$) and encrypt **$P \cdot s_{\text{old}}$** modulo $P Q$?
$$\text{ksk} = \big(-a s_{\text{new}} + e + P \cdot s_{\text{old}}, \quad a\big) \pmod{P Q}$$
To switch $d_2 \in R_Q$:
1. **ModUp**: Lift $d_2$ from $R_Q$ to $R_{PQ}$ (using centered representative in $[-Q/2, Q/2]$).
2. **Multiply**: $(k'_0, k'_1) = (d_2 \cdot \text{ksk}_0, \; d_2 \cdot \text{ksk}_1) \pmod{P Q}$.
   Phase mod $PQ$: $k'_0 + k'_1 s_{\text{new}} = P \cdot (d_2 s_{\text{old}}) + d_2 \cdot e \pmod{P Q}$.
3. **ModDown (Divide by $P$ and round!)**:
   $$k''_0 = \left\lfloor \frac{\text{centered}(k'_0, PQ)}{P} \right\rceil \bmod Q, \qquad k''_1 = \left\lfloor \frac{\text{centered}(k'_1, PQ)}{P} \right\rceil \bmod Q$$
   Look at the remaining noise:
   $$\frac{d_2 \cdot e}{P} + e_{\text{round}}$$
   Since $|d_2| \le Q/2$, choosing $P \approx Q$ keeps $\left|\frac{d_2 \cdot e}{P}\right| \le \frac{1}{2}|e|$ — **the noise doesn't blow up at all**, with **1 key pair** instead of $\ell$!

### Why "Hybrid" in Production?
Wait: increasing the modulus to $P \cdot Q$ reduces RLWE security unless $N$ grows (because security depends on $\log_2(PQ)$, Day 22!).
So **Hybrid Key Switching** (Han–Ki, used in OpenFHE/Lattigo) splits the middle:
- Decompose $d_2$ into a **small number of large digits** `dnum` (e.g., $\text{dnum} = 3$ or $4$, digit size $B \approx Q^{1/\text{dnum}}$), AND
- Choose $P \approx B \approx Q^{1/\text{dnum}}$!
Then $\frac{d_{2,i} \cdot e_i}{P}$ is still $O(|e_i|)$, while $\log(PQ)$ only grows by $\frac{1}{\text{dnum}} \log Q$ instead of $2\times$!

---

## 3. Coding Exercise (`exercise.py`)
1. Implement `hybrid_ksk_gen(s_old, s_new, Q, P, base_B)` generating `dnum` key-switching elements modulo $P \cdot Q$.
2. Implement `hybrid_key_switch(c0, c1, to_switch, ksk_bundle, Q, P)` performing `ModUp -> Multiply mod PQ -> ModDown (divide by P) -> Add mod Q`.
3. Compare noise and key count against Day 8's standard key switching!
