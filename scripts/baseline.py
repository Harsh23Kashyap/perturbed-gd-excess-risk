"""Baseline: Example 4.8 closed form (part A) and Theorem 4.10 ordering on the development slice (part B)."""
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
from src import certificate as cert, mechanism as mech  # noqa: E402

DEV_DATA_SEED = 0
DEV_NOISE_SEEDS = range(64)
GRID = [0, 25, 50, 100, 200, 400, 800, 1600]


def part_a():
    c = cert.constants(n=10**6, d=10**4, mu=1e-2)
    eta, sigma, u = 1 / c["L"], 5 * c["G"], 6.0
    n_min, n_real, args = cert.threshold(c, eta, sigma, u)
    p1500 = cert.privacy(c, eta, sigma, u, 1500, 1.0)
    p1319 = cert.privacy(c, eta, sigma, u, n_min, 1.0)
    eo = cert.e_opt(c["L"], c["mu"], eta, c["d"], sigma, 1500, c["L_ell"])
    sample = 16 * c["L_ell"] ** 2 * (32 + np.log(100)) / (c["mu"] * c["n"])
    return {"threshold_int": n_min, "threshold_real": n_real, "log_args": args,
            "at_1500": p1500, "at_threshold": p1319, "e_opt_1500": eo,
            "d_sigma2_over_mu": c["d"] * sigma**2 / c["mu"], "sample_term": sample,
            "expected_excess_bound": 2 * (c["d"] * sigma**2 / (2 * c["mu"]) + eo) + sample}


def part_b(n=2000, d=50, mu=1e-2, data_seed=DEV_DATA_SEED, noise_seeds=DEV_NOISE_SEEDS, grid=GRID):
    X, y = mech.make_data(n, d, data_seed)
    L = mu + 0.25
    eta, sigma = 1 / L, 5 * (2 / n)
    w_star = mech.minimize(X, y, mu)
    f_star = mech.objective(X, y, mu, w_star[:, None])[0]
    Z = np.stack([np.random.default_rng(1000 + s).standard_normal(d) * sigma for s in noise_seeds], axis=1)
    iters = mech.run_gd(X, y, mu, eta, Z, grid)
    g0 = float(np.linalg.norm(mech.gradient(X, y, mu, np.zeros((d, 1)))[:, 0]))
    rows = []
    for N in grid:
        ex = mech.objective(X, y, mu, iters[N]) - f_star
        rows.append({"N": N, "mean": float(ex.mean()), "se": float(ex.std(ddof=1) / np.sqrt(len(ex))),
                     "bound": cert.risk_bound(L, mu, eta, d, sigma, N, g0)})
    return {"n": n, "d": d, "mu": mu, "sigma": sigma, "eta": eta, "draws": len(list(noise_seeds)), "rows": rows}


if __name__ == "__main__":
    out = sys.argv[1]
    res = {"part_a": part_a(), "part_b": part_b()}
    with open(out, "x") as f:
        json.dump(res, f, indent=1, default=float)
    print(json.dumps(res, indent=1, default=float))
