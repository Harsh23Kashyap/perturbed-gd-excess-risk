"""Primary analysis for PROTOCOL.md: ratio endpoints with a dataset-stratified bootstrap."""
import json
import os
import sys

import numpy as np

B, SEED = 10000, 20261205


def ratio_ci(cells, num_key, den_key):
    per = [(np.asarray(c["excess"]), c[den_key]) for c in cells]
    point = np.mean([e.mean() / den for e, den in per])
    rng = np.random.default_rng(SEED)
    boots = np.empty(B)
    for b in range(B):
        boots[b] = np.mean([e[rng.integers(0, len(e), len(e))].mean() / den for e, den in per])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return float(point), float(lo), float(hi)


def decide(q, p, tight_mu):
    """q: measured / quadratic prediction CI; p: measured / paper term CI."""
    if 0.9 <= q[1] and q[2] <= 1.1 and (not tight_mu or p[2] < 0.95):
        return "supported"
    if q[2] < 0.9 or q[1] > 1.1:
        return "refuted"
    return "inconclusive"


def main(run_dir):
    with open(os.path.join(run_dir, "cells.json")) as f:
        cells = json.load(f)
    out = []
    keys = sorted({(c["role"], c["decay"], c["mu"]) for c in cells})
    for role, decay, mu in keys:
        group = [c for c in cells if (c["role"], c["decay"], c["mu"]) == (role, decay, mu)]
        q = ratio_ci(group, "excess", "quad_mean")
        p = ratio_ci(group, "excess", "paper_term")
        r = np.corrcoef(np.concatenate([c["excess"] for c in group]), np.concatenate([c["quad_draw"] for c in group]))[0, 1]
        out.append({"role": role, "decay": decay, "mu": mu, "draws": sum(len(c["excess"]) for c in group),
                    "measured_over_quadratic": q, "measured_over_paper_term": p,
                    "per_draw_corr_with_quadratic": float(r),
                    "max_gd_newton_gap": max(c["max_gd_newton_gap"] for c in group),
                    "bound_violations": sum(np.mean(c["excess"]) > c["paper_bound"] for c in group),
                    "decision": decide(q, p, mu == 0.01) if role == "primary" else "secondary"})
    prim = [o["decision"] for o in out if o["role"] == "primary"]
    overall = "supported" if all(d == "supported" for d in prim) else ("refuted" if "refuted" in prim else "inconclusive")
    with open(os.path.join(run_dir, "analysis.json"), "x") as f:
        json.dump({"cells": out, "overall": overall}, f, indent=1)
    print(json.dumps({"cells": out, "overall": overall}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
