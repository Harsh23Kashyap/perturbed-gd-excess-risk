"""Compare a clean rerun with the original run under the PROTOCOL.md rerun rule.

Rule: every Q point estimate within 1e-6 relative and the same decision in every cell.
Raw per-draw fields are also compared at 1e-6 relative; the GD to Newton gap (about 1e-13 to 1e-10,
rounding noise) is compared against the 1e-6 mechanism threshold only.
Usage: python validate/compare_rerun.py <orig_run> <orig_analysis> <rerun_run> <rerun_analysis> <out_json> <cmd>...
"""
import json
import sys

import numpy as np

REL = 1e-6


def rel_ok(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return a.shape == b.shape and bool(np.all(np.abs(a - b) <= REL * np.maximum(np.abs(a), 1e-300)))


def main(orig_run, orig_an, new_run, new_an, out, cmds):
    o, n = json.load(open(orig_run + "/cells.json")), json.load(open(new_run + "/cells.json"))
    oa, na = json.load(open(orig_an)), json.load(open(new_an))
    diffs, compared = [], []
    if len(o) != len(n):
        diffs.append(f"cell count {len(o)} vs {len(n)}")
    for i, (a, b) in enumerate(zip(o, n)):
        for k in ("role", "decay", "mu", "N", "data_seed"):
            if a[k] != b[k]:
                diffs.append(f"cells[{i}].{k}: {a[k]} vs {b[k]}")
        for k in ("excess", "quad_draw", "quad_mean", "paper_term", "paper_bound", "lambda_min_H", "sigma", "eta"):
            if not rel_ok(a[k], b[k]):
                diffs.append(f"cells[{i}].{k}")
        if max(a["max_gd_newton_gap"], b["max_gd_newton_gap"]) >= 1e-6:
            diffs.append(f"cells[{i}].max_gd_newton_gap above 1e-6")
    compared += ["cells[*].{role,decay,mu,N,data_seed} exact",
                 "cells[*].{excess,quad_draw,quad_mean,paper_term,paper_bound,lambda_min_H,sigma,eta} 1e-6 rel",
                 "cells[*].max_gd_newton_gap below 1e-6 in both"]
    key = lambda c: (c["role"], c["decay"], c["mu"])
    om, nm = {key(c): c for c in oa["cells"]}, {key(c): c for c in na["cells"]}
    if set(om) != set(nm):
        diffs.append("analysis cell sets differ")
    for k in om:
        if k not in nm:
            continue
        for f in ("measured_over_quadratic", "measured_over_paper_term"):
            if not rel_ok(om[k][f][0], nm[k][f][0]):
                diffs.append(f"analysis {k} {f} point: {om[k][f][0]} vs {nm[k][f][0]}")
            if not rel_ok(om[k][f][1:], nm[k][f][1:]):
                diffs.append(f"analysis {k} {f} interval")
        for f in ("decision", "draws", "bound_violations"):
            if om[k][f] != nm[k][f]:
                diffs.append(f"analysis {k} {f}: {om[k][f]} vs {nm[k][f]}")
    if oa["overall"] != na["overall"]:
        diffs.append(f"overall {oa['overall']} vs {na['overall']}")
    compared += ["analysis.cells[*].measured_over_quadratic[0..2] 1e-6 rel",
                 "analysis.cells[*].measured_over_paper_term[0..2] 1e-6 rel",
                 "analysis.cells[*].{decision,draws,bound_violations} exact", "analysis.overall exact"]
    rec = {"label": "clean rerun",
           "environment": "same locked venv (environment/.venv, uv.lock), no rebuild; python -B, "
                          "PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1; new run directory",
           "commands": cmds, "compared": compared,
           "excluded_fields": ["progress.jsonl seconds", "max_gd_newton_gap exact value (rounding noise, checked against 1e-6)"],
           "tolerances": {"Q point": "1e-6 relative (PROTOCOL.md)", "decision": "exact (PROTOCOL.md)",
                          "raw fields and intervals": "1e-6 relative (stricter than protocol)"},
           "matched": not diffs, "differences": diffs}
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "differences": len(diffs)}))


if __name__ == "__main__":
    main(*sys.argv[1:6], sys.argv[6:])
