# src

- mechanism.py: synthetic data (`make_data`), the regularized logistic objective, its gradient and Hessian, the minimizer with an optional linear perturbation z (`minimize`), and gradient descent on the perturbed objective (`run_gd`).
- certificate.py: the Theorem 4.1 iteration threshold and delta(epsilon), and the Theorem 4.10 risk bound, as used for the Example 4.8 baseline.

Both are covered by tests/. They are sealed in results/freeze.json, so edits break the seal check in scripts/run_primary.py.
