# Day 24: Private Machine Learning Inference (Encrypted 2-Layer MLP)

## 1. Architecture of Privacy-Preserving Inference (CryptoNets / Gazelle / Orion)
Consider a client holding private input features $\mathbf{x} \in \mathbb{R}^d$ and a model owner holding trained weights $(W_1, \mathbf{b}_1, W_2, \mathbf{b}_2)$:
$$\mathbf{h} = \phi(W_1 \mathbf{x} + \mathbf{b}_1), \qquad \mathbf{y} = W_2 \mathbf{h} + \mathbf{b}_2$$
How do we execute this in CKKS with minimal multiplicative depth and minimal rotations?

### Key Design Patterns
1. **Halevi–Shoup Diagonal Packing** (Day 14): Evaluates $W \mathbf{x}$ in **depth 1** (`mul_plain` + `rescale`), keeping all $d$ neurons packed in a single ciphertext!
2. **HE-Friendly Polynomial Activations**: Replacing ReLU with **$x^2$** (CryptoNets) or a low-degree polynomial like **$0.125 x^2 + 0.5 x + 0.25$** (smooth ReLU proxy on $[-2, 2]$) avoids expensive bootstrapping while keeping depth tiny:
   - Layer 1 (`W1 * x + b1`): **1 level**
   - Square Activation (`h^2`): **1 level**
   - Layer 2 (`W2 * h + b2`): **1 level**
   Total depth = **3 levels**! (Fits comfortably inside $N = 8192$ at 128-bit security!).

---

## 2. Coding Exercise (`exercise.py`)
1. Implement `ckks_matvec_bias(W, b, ct_x, ckks, rot_keys)` using Halevi–Shoup diagonals + bias addition.
2. Implement `encrypted_mlp_forward(W1, b1, W2, b2, ct_x, ckks, rlk, rot_keys)` with square activation $\phi(z) = z^2$ (or $0.125 z^2 + 0.5 z + 0.25$) and verify predictions match plaintext NumPy MLP forward pass!
