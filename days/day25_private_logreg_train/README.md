# Day 25: Private Logistic Regression Training in CKKS

## 1. Training on Encrypted Data
Private inference (Day 24) keeps weights in plaintext and only encrypts inputs.
In **encrypted training** (e.g., collaborative healthcare modeling across hospitals), **both** the features $\mathbf{x}_i$, labels $y_i$, and model weights $\mathbf{w}$ may be encrypted!

Consider a logistic regression mini-batch SGD update with learning rate $\eta$:
1. **Forward pass** (per sample $i$):
   $$z_i = \langle \mathbf{w}, \mathbf{x}_i \rangle, \qquad \hat{y}_i = \sigma(z_i) \approx 0.5 + 0.25 z_i - \frac{1}{48} z_i^3$$
2. **Error & Gradient**:
   $$g_i = (\hat{y}_i - y_i) \cdot \mathbf{x}_i$$
3. **Weight update**:
   $$\mathbf{w}_{\text{new}} = \mathbf{w} - \frac{\eta}{B} \sum_{i=1}^B g_i$$

---

## 2. Managing Scale, Rotations & Level Budget
Notice the level budget of **one** gradient step:
- `w * x_i` (1 level) + `rotate-and-sum` (0 levels, only additions & rotations!)
- `z^3` in degree-3 sigmoid (2 levels)
- `(y_hat - y_i) * x_i` (1 level) + `* (-lr/B)` (1 level)
Total = **5 multiplicative levels per SGD step**!
This illustrates why encrypted training is far more level-hungry than inference: after 1–2 epochs, CKKS requires **Bootstrapping** (Day 21) or **MPC-assisted re-encryption / Threshold Refresh** (Day 27)!

---

## 3. Coding Exercise (`exercise.py`)
1. Implement `ckks_dot_product_broadcast(ct_a, ct_b, ckks, rlk, rot_keys_pow2)` returning a ciphertext where **all slots** hold $\langle \mathbf{a}, \mathbf{b} \rangle$.
2. Implement `encrypted_logreg_step(ct_w, batch_x, batch_y, lr, ckks, rlk, rot_keys_pow2)` performing one encrypted mini-batch gradient update!
