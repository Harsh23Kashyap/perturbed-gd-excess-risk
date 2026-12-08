"""Gradient descent on a once-perturbed regularized logistic objective, vectorized over noise draws."""
import numpy as np


def make_data(n, d, seed, spectrum_decay=0.0):
    """Unit-norm features; column k of the raw Gaussian is scaled by (k + 1) ** -spectrum_decay before normalizing."""
    rng = np.random.default_rng(seed)
    X = rng.standard_normal((n, d)) * (np.arange(1, d + 1) ** -float(spectrum_decay))
    X /= np.linalg.norm(X, axis=1, keepdims=True)
    w_true = rng.standard_normal(d)
    w_true *= 3.0 / np.linalg.norm(w_true)
    p = 1 / (1 + np.exp(-X @ w_true))
    y = np.where(rng.random(n) < p, 1.0, -1.0)
    return X, y


def objective(X, y, mu, W):
    """F_S at each column of W (d x m)."""
    t = y[:, None] * (X @ W)
    return np.logaddexp(0, -t).mean(axis=0) + mu / 2 * (W * W).sum(axis=0)


def gradient(X, y, mu, W):
    t = y[:, None] * (X @ W)
    lp = -y[:, None] / (1 + np.exp(t))
    return X.T @ lp / X.shape[0] + mu * W


def hessian(X, y, mu, w):
    s = 1 / (1 + np.exp(-(X @ w)))
    D = s * (1 - s)
    return (X * D[:, None]).T @ X / X.shape[0] + mu * np.eye(X.shape[1])


def minimize(X, y, mu, z=None, tol=1e-12, max_iter=100):
    """Newton's method for F_S(w) + <z, w>; z = None means the unperturbed minimizer."""
    d = X.shape[1]
    z = np.zeros(d) if z is None else z
    w = np.zeros(d)
    for _ in range(max_iter):
        g = gradient(X, y, mu, w[:, None])[:, 0] + z
        if np.linalg.norm(g) < tol:
            return w
        w = w - np.linalg.solve(hessian(X, y, mu, w), g)
    raise RuntimeError("Newton did not converge")


def run_gd(X, y, mu, eta, Z, checkpoints):
    """w_0 = 0, w_{k+1} = w_k - eta (grad F(w_k) + z); returns {N: W_N} for N in checkpoints."""
    W = np.zeros_like(Z)
    out, want = {}, set(checkpoints)
    if 0 in want:
        out[0] = W.copy()
    for k in range(1, max(checkpoints) + 1):
        W = W - eta * (gradient(X, y, mu, W) + Z)
        if k in want:
            out[k] = W.copy()
    return out
