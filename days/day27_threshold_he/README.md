# Day 27: Threshold HE, Multi-Party HE & Smudging Noise

## 1. Why Single-Key HE Is Rarely Enough in PETs
In real multi-party PET deployments (federated learning, multi-hospital analytics, sealed-bid auctions), no single party should hold the decryption key $s$!
**Threshold / Multi-Party HE** (Asharov et al. / Mouchet et al., implemented in Lattigo & OpenFHE) splits $s$ across $P$ parties so **all $P$ (or $t$-out-of-$P$) parties must collaborate to decrypt**.

---

## 2. Additive Secret-Key Sharing & Common Reference String (CRS)
In the $P$-out-of-$P$ model:
1. Each party $i \in \{1, \dots, P\}$ samples its own ternary secret share $s_i \in R$. The joint secret key is $s = \sum_{i=1}^P s_i$.
2. Using a shared random polynomial $a \leftarrow R_q$ (from a CRS), each party publishes its **public-key share**:
   $$p_{0, i} = -a \cdot s_i + e_i \pmod q$$
   The **joint public key** is simply the sum:
   $$\text{pk} = \left(\sum_{i=1}^P p_{0, i} \bmod q, \; a\right) = \left(-a s + \sum e_i, \; a\right)$$
3. Anyone can encrypt under $\text{pk}$ using standard RLWE/BFV/CKKS!

---

## 3. Threshold Decryption & Why Smudging Noise Is Mandatory!
Given an evaluated ciphertext $(c_0, c_1)$ where $c_0 + c_1 s = \Delta m + e_{\text{ct}}$:
- **Naive (INSECURE!) Partial Decryption**: Party $i$ sends $d_i = c_1 s_i \pmod q$, and the combiner sums $c_0 + \sum_i d_i = c_0 + c_1 s = \Delta m + e_{\text{ct}}$.
  **Why is this broken?!** Because $c_1 s_i$ is an **exact noiseless linear equation** in $s_i$! Wait: even worse, if an adversary knows $m$ (or observes $e_{\text{ct}}$), $d_i$ leaks $s_i$ directly (especially if combined with IND-CPA$^D$, Day 28)!
- **Secure Partial Decryption with Smudging Noise**:
  Each party adds a **large fresh smudging error** $e_{\text{smudge}, i}$ (much larger than the ciphertext noise $e_{\text{ct}}$, e.g. $2^\kappa \cdot \|e_{\text{ct}}\|_\infty$, while still $< q / (2t)$):
  $$d_i = c_1 \cdot s_i + e_{\text{smudge}, i} \pmod q$$
  Summing gives:
  $$c_0 + \sum_{i=1}^P d_i = \Delta m + \underbrace{e_{\text{ct}} + \sum_{i=1}^P e_{\text{smudge}, i}}_{\text{drowns out } e_{\text{ct}} \text{ and hides } s_i!} \pmod q$$
  Statistically, $e_{\text{ct}} + e_{\text{smudge}}$ is indistinguishable from $e_{\text{smudge}}$ alone (providing **simulation security** AND **circuit privacy**)!

---

## 4. Coding Exercise (`exercise.py`)
1. Implement `threshold_keygen(num_parties, n, q, rng)` producing secret shares `[s_1, ..., s_P]` and joint public key `pk`.
2. Implement `partial_decrypt(ct_c1, s_i, q, smudge_bound, rng)` adding uniform smudging noise in `[-smudge_bound, smudge_bound]`.
3. Implement `combine_partial_decrypts(ct_c0, partials, q, t)` and verify that:
   - Joint decryption recovers `m` accurately.
   - Without smudging (`smudge_bound=0`), `d_i` leaks `s_i` via linear solve mod $q$, whereas with smudging, `d_i` masks `c_1 * s_i`!
