# Day 23: Circuit Depth Optimization & Iterative Approximations

## 1. Why Multiplicative Depth Dominates HE Performance
In BFV, BGV, and CKKS, **multiplicative depth $L$** determines $\log Q$, which forces ring degree $N$ to double!
Consider evaluating a degree-$d$ polynomial $P(x) = \sum_{k=0}^d a_k x^k$:
- **Horner's Method** (`a_0 + x*(a_1 + x*(...))`): Takes **$d$ multiplicative levels** (terrible!).
- **Binary Tree Powers + Paterson–Stockmeyer (Baby-Step Giant-Step)**:
  1. **Baby steps**: Compute $x^1, x^2, \dots, x^B$ using binary squaring in depth $\lceil \log_2 B \rceil$.
  2. **Giant steps**: Group $P(x) = \sum_{j=0}^{G-1} P_j(x) \cdot (x^B)^j$ where each block $P_j(x)$ has degree $< B$.
  3. Total multiplicative depth is **$\lceil \log_2 d \rceil + 1$**, and total **ciphertext-ciphertext multiplications** drops from $d$ to **$O(\sqrt{d})$**!

---

## 2. Iterative Approximations: Division ($1/x$) & Inverse Square Root
Many PET workloads need **division** (mean, variance, cosine similarity, softmax). How do you divide without a division gate?
**Newton–Raphson / Goldschmidt Iteration** for $f(y) = \frac{1}{y} - x$:
$$y_{k+1} = y_k \cdot (2 - x \cdot y_k)$$
Notice: if $|1 - x y_0| < 1$, the error **squares** every iteration ($e_{k+1} = x \cdot e_k^2$)!
Starting with $y_0 \approx \frac{1}{\text{mid}}$ (say $x \in [0.5, 1.5]$, $y_0 = 1.0$), **just 3 iterations** give $< 10^{-5}$ error in depth 6!

---

## 3. Coding Exercise (`exercise.py`)
1. Implement `bsgs_poly_eval_ckks(ct_x, coeffs, ckks, rlk_dict)` (Paterson–Stockmeyer baby-step giant-step evaluation in CKKS).
2. Implement `encrypted_reciprocal(ct_x, y0, num_iters, ckks, rlk_dict)` via Newton–Raphson $y_{k+1} = y_k(2 - x y_k)$ and compute encrypted `a / b`!
