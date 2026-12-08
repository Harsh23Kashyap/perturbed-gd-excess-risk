"""Primary run for PROTOCOL.md. Checks the seal and refuses to overwrite results.

Usage: python scripts/run_primary.py <run_dir>
The run directory must not exist. One gzip receipt per cell is written by scripts/launch.py.
"""
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(os.path.dirname(PKG), "..", "toolkit"))
from src import certificate as cert, mechanism as mech  # noqa: E402

N_SAMPLES, DIM = 2000, 50
EVAL_DATA_SEEDS = (1, 2, 3, 4)
EVAL_NOISE_SEEDS = tuple(range(5000, 5064))
PRIMARY_CELLS = [(0.0, 0.1, 300), (0.0, 0.01, 2000), (1.0, 0.1, 300), (1.0, 0.01, 2000)]
SECONDARY_CELLS = [(0.0, 0.001, 12000), (1.0, 0.001, 12000)]
SEAL_FILES_REQUIRED = ("PROTOCOL.md", "scripts/run_primary.py", "src/mechanism.py", "src/certificate.py")


def check_seal(pkg=PKG):
    from prt import integrity
    path = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(path):
        raise SystemExit("refusing to run: no seal at results/freeze.json")
    with open(path) as f:
        files = json.load(f)["files"]
    missing = [r for r in SEAL_FILES_REQUIRED if r not in files]
    problems = integrity.check_seal(pkg) + [f"not sealed: {r}" for r in missing]
    if problems:
        raise SystemExit("refusing to run: " + "; ".join(problems))


def run_cell(decay, mu, n_steps, data_seed, noise_seeds):
    X, y = mech.make_data(N_SAMPLES, DIM, data_seed, decay)
    L = mu + 0.25
    eta, sigma = 1 / L, 5 * (2 / N_SAMPLES)
    w_star = mech.minimize(X, y, mu)
    f_star = mech.objective(X, y, mu, w_star[:, None])[0]
    H = mech.hessian(X, y, mu, w_star)
    Hinv = np.linalg.inv(H)
    Z = np.stack([np.random.default_rng(s).standard_normal(DIM) * sigma for s in noise_seeds], axis=1)
    W = mech.run_gd(X, y, mu, eta, Z, [n_steps])[n_steps]
    excess = mech.objective(X, y, mu, W) - f_star
    quad_draw = 0.5 * np.einsum("ij,ik,kj->j", Z, Hinv, Z)
    w_newton = np.stack([mech.minimize(X, y, mu, Z[:, j]) for j in range(Z.shape[1])], axis=1)
    g0 = float(np.linalg.norm(mech.gradient(X, y, mu, np.zeros((DIM, 1)))[:, 0]))
    return {
        "decay": decay, "mu": mu, "N": n_steps, "data_seed": data_seed, "sigma": sigma, "eta": eta,
        "excess": excess.tolist(), "quad_draw": quad_draw.tolist(),
        "quad_mean": float(sigma**2 * np.trace(Hinv) / 2), "paper_term": DIM * sigma**2 / (2 * mu),
        "paper_bound": cert.risk_bound(L, mu, eta, DIM, sigma, n_steps, g0),
        "max_gd_newton_gap": float(np.linalg.norm(W - w_newton, axis=0).max()),
        "lambda_min_H": float(np.linalg.eigvalsh(H)[0]),
    }


def main(run_dir):
    check_seal()
    if os.path.exists(run_dir):
        raise SystemExit(f"refusing to overwrite existing run directory {run_dir}")
    os.makedirs(run_dir)
    progress = os.path.join(run_dir, "progress.jsonl")
    cells = []
    for role, grid in (("primary", PRIMARY_CELLS), ("secondary", SECONDARY_CELLS)):
        for decay, mu, n_steps in grid:
            for ds in EVAL_DATA_SEEDS:
                t0 = time.time()
                with np.errstate(all="ignore"):
                    rec = run_cell(decay, mu, n_steps, ds, EVAL_NOISE_SEEDS)
                rec["role"] = role
                cells.append(rec)
                with open(progress, "a") as f:
                    f.write(json.dumps({"role": role, "decay": decay, "mu": mu, "data_seed": ds,
                                        "seconds": round(time.time() - t0, 2)}) + "\n")
    with open(os.path.join(run_dir, "cells.json"), "x") as f:
        json.dump(cells, f)


if __name__ == "__main__":
    main(sys.argv[1])
