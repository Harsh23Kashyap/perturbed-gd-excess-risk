"""Primary analysis for PROTOCOL.md (AMENDMENT-1 copy; only change: bound_violations cast to int): ratio endpoints with a dataset-stratified bootstrap."""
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


def main(cells_dir, out_dir):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "..", "toolkit"))
    from prt import integrity
    pkg = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    problems = integrity.check_seal(pkg) + integrity.check_seal(pkg, "results/freeze-amendment-1.json")
    if problems:
        raise SystemExit("refusing to run: " + "; ".join(problems))
    os.makedirs(out_dir)
    with open(os.path.join(cells_dir, "cells.json")) as f:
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
                    "bound_violations": int(sum(np.mean(c["excess"]) > c["paper_bound"] for c in group)),
                    "decision": decide(q, p, mu == 0.01) if role == "primary" else "secondary"})
    prim = [o["decision"] for o in out if o["role"] == "primary"]
    overall = "supported" if all(d == "supported" for d in prim) else ("refuted" if "refuted" in prim else "inconclusive")
    with open(os.path.join(out_dir, "analysis.json"), "x") as f:
        json.dump({"cells": out, "overall": overall}, f, indent=1)
    print(json.dumps({"cells": out, "overall": overall}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
