"""Independent validator for results/<run>/cells.json and the reported analysis.

Written from PROTOCOL.md and the paper's definitions only; imports nothing from src/ or scripts/.
Usage: python validate/validate_primary.py <run_dir> <analysis_json> <out_json>
"""
import copy
import hashlib
import json
import os
import sys

import numpy as np

N, D = 2000, 50
DATA_SEEDS = [1, 2, 3, 4]
DRAWS = 64
STEPS = {0.1: 300, 0.01: 2000, 0.001: 12000}
PRIMARY = [(0.0, 0.1), (0.0, 0.01), (1.0, 0.1), (1.0, 0.01)]
SECONDARY = [(0.0, 0.001), (1.0, 0.001)]
B, BOOT_SEED = 10000, 20261205
CI_TOL = 0.01


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def cell_ratio(rows, den):
    per = [(np.asarray(r["excess"]), den(r)) for r in rows]
    point = float(np.mean([e.mean() / d for e, d in per]))
    rng = np.random.default_rng(BOOT_SEED)
    boots = np.array([np.mean([e[rng.integers(0, e.size, e.size)].mean() / d for e, d in per]) for _ in range(B)])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return point, float(lo), float(hi)


def decide(q, p, check_paper):
    if q[1] >= 0.9 and q[2] <= 1.1 and (not check_paper or p[2] < 0.95):
        return "supported"
    if q[2] < 0.9 or q[1] > 1.1:
        return "refuted"
    return "inconclusive"


def validate(cells, reported):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    check("cell count 24", len(cells) == 24, f"{len(cells)} of 24")
    sigma = 5 * 2 / N
    groups = {}
    for c in cells:
        groups.setdefault((c["role"], float(c["decay"]), float(c["mu"])), []).append(c)
    want = {("primary", d, m) for d, m in PRIMARY} | {("secondary", d, m) for d, m in SECONDARY}
    check("roles and cells match protocol", set(groups) == want, str(sorted(groups)))
    bad_const, bad_len, bad_seeds, bad_pos = [], [], [], []
    for key, rows in groups.items():
        if sorted(r["data_seed"] for r in rows) != DATA_SEEDS:
            bad_seeds.append(key)
        for r in rows:
            mu = float(r["mu"])
            if len(r["excess"]) != DRAWS or len(r["quad_draw"]) != DRAWS:
                bad_len.append((key, r["data_seed"]))
            if (r["N"] != STEPS.get(mu) or abs(r["sigma"] - sigma) > 1e-15
                    or abs(r["eta"] - 1 / (mu + 0.25)) > 1e-12
                    or abs(r["paper_term"] - D * sigma**2 / (2 * mu)) > 1e-15 * max(1, r["paper_term"])
                    or r["paper_bound"] < r["paper_term"] * (1 - 1e-12)):
                bad_const.append((key, r["data_seed"]))
            if min(r["excess"]) < 0 or min(r["quad_draw"]) < 0 or r["lambda_min_H"] < mu * (1 - 1e-9):
                bad_pos.append((key, r["data_seed"]))
    check("data seeds 1 to 4 per cell, dev seed 0 absent", not bad_seeds, str(bad_seeds))
    check("64 draws per dataset", not bad_len, str(bad_len))
    check("constants sigma, eta, N, paper term, bound >= term", not bad_const, str(bad_const))
    check("excess, quadratic terms nonnegative and lambda_min(H*) >= mu", not bad_pos, str(bad_pos))
    # quad_mean is sigma^2 tr(H^-1)/2; the per-draw z^T H^-1 z/2 must average to it within sampling error.
    zs = []
    for rows in groups.values():
        for r in rows:
            q = np.asarray(r["quad_draw"])
            zs.append(abs(q.mean() - r["quad_mean"]) / (q.std(ddof=1) / np.sqrt(q.size)))
    check("quad_draw mean consistent with quad_mean (|z| < 5)", max(zs) < 5, f"max |z| {max(zs):.2f} over {len(zs)}")

    rep = {(c["role"], float(c["decay"]), float(c["mu"])): c for c in reported["cells"]}
    recomputed, decisions = {}, []
    for key in sorted(groups):
        rows = sorted(groups[key], key=lambda r: r["data_seed"])
        role, decay, mu = key
        q = cell_ratio(rows, lambda r: r["quad_mean"])
        p = cell_ratio(rows, lambda r: r["paper_term"])
        ex = np.concatenate([r["excess"] for r in rows])
        qd = np.concatenate([r["quad_draw"] for r in rows])
        corr = float(np.corrcoef(ex, qd)[0, 1])
        gap = max(r["max_gd_newton_gap"] for r in rows)
        viol = int(sum(np.mean(r["excess"]) > r["paper_bound"] for r in rows))
        dec = decide(q, p, mu == 0.01) if role == "primary" else "secondary"
        tag = f"{role} decay={decay} mu={mu}"
        recomputed[tag] = {"Q": q, "measured_over_paper_term": p, "corr": corr, "draws": int(ex.size),
                           "bound_violations": viol, "decision": dec}
        r0 = rep.get(key)
        if r0 is None:
            check(f"{tag}: reported cell present", False)
            continue
        check(f"{tag}: Q point exact (1e-9 rel)", abs(q[0] - r0["measured_over_quadratic"][0]) <= 1e-9 * abs(q[0]),
              f"{q[0]:.6f} vs {r0['measured_over_quadratic'][0]:.6f}")
        check(f"{tag}: paper-term ratio point exact", abs(p[0] - r0["measured_over_paper_term"][0]) <= 1e-9 * abs(p[0]))
        check(f"{tag}: CI within {CI_TOL}",
              max(abs(q[1] - r0["measured_over_quadratic"][1]), abs(q[2] - r0["measured_over_quadratic"][2]),
                  abs(p[1] - r0["measured_over_paper_term"][1]), abs(p[2] - r0["measured_over_paper_term"][2])) <= CI_TOL)
        check(f"{tag}: draws 256", ex.size == 256 and r0["draws"] == 256, f"{ex.size}")
        check(f"{tag}: correlation matches (1e-9)", abs(corr - r0["per_draw_corr_with_quadratic"]) <= 1e-9, f"{corr:.10f}")
        check(f"{tag}: gap and violations match", gap == r0["max_gd_newton_gap"] and viol == r0["bound_violations"])
        check(f"{tag}: decision {dec}", dec == r0["decision"])
        if role == "primary":
            check(f"{tag}: mechanism corr >= 0.95 and gap < 1e-6", corr >= 0.95 and gap < 1e-6)
        if role == "primary":
            decisions.append(dec)
    overall = ("supported" if all(d == "supported" for d in decisions) else
               "refuted" if "refuted" in decisions else "inconclusive")
    check(f"overall {overall} matches reported", overall == reported["overall"])
    passed = all(c["ok"] for c in checks)
    return passed, checks, recomputed, overall


def corruptions(cells):
    out = []

    def mk(name, fn):
        c = copy.deepcopy(cells)
        fn(c)
        out.append((name, c))

    mk("reorder: shuffle excess within one dataset (breaks draw pairing)",
       lambda c: c[0].__setitem__("excess", c[0]["excess"][::-1]))
    mk("reorder: swap excess lists of two cells", lambda c: (lambda a, b: (a.__setitem__("excess", b["excess"]),))(
        c[0], copy.deepcopy(c[5])))
    mk("score change: one excess value x1.5", lambda c: c[4]["excess"].__setitem__(3, c[4]["excess"][3] * 1.5))
    mk("membership change: drop one draw", lambda c: (c[1]["excess"].pop(), c[1]["quad_draw"].pop()))
    mk("membership change: dataset seed 1 replaced by dev seed 0", lambda c: c[0].__setitem__("data_seed", 0))
    mk("membership change: remove one dataset", lambda c: c.pop(2))
    mk("label flip: primary cell marked secondary", lambda c: c[0].__setitem__("role", "secondary"))
    mk("label flip: decay 0 marked 1", lambda c: c[0].__setitem__("decay", 1.0))
    return out


if __name__ == "__main__":
    run_dir, analysis_path, out_path = sys.argv[1:4]
    pkg = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cells_path = os.path.join(run_dir, "cells.json")
    with open(cells_path) as f:
        cells = json.load(f)
    with open(analysis_path) as f:
        reported = json.load(f)
    passed, checks, recomputed, overall = validate(cells, reported)
    ctests = []
    for name, bad in corruptions(cells):
        try:
            ok, *_ = validate(bad, reported)
        except Exception as e:  # a crash on corrupt input counts as rejection
            ok = False
            name += f" (raised {type(e).__name__})"
        ctests.append({"name": name, "rejected": not ok})
    rel = lambda p: os.path.relpath(p, pkg)
    rec = {"validator": rel(os.path.abspath(__file__)),
           "inputs": {rel(cells_path): sha(cells_path), rel(analysis_path): sha(analysis_path)},
           "passed": passed and all(t["rejected"] for t in ctests),
           "checks": checks, "corruption_tests": ctests,
           "recomputed": {"primary_endpoint": {k: v["Q"] for k, v in recomputed.items() if k.startswith("primary")},
                          "overall": overall, "cells": recomputed}}
    with open(out_path, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "checks_ok": sum(c["ok"] for c in checks), "checks": len(checks),
                      "rejected": sum(t["rejected"] for t in ctests), "corruptions": len(ctests)}))
