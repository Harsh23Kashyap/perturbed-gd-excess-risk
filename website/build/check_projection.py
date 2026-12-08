"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    analysis = json.load(open(os.path.join(PKG, "results/primary-1-a1/analysis.json")))
    if len(data["cells"]) != len(analysis["cells"]):
        problems.append("cell count differs from analysis.json")
    for row in data["cells"]:
        src = analysis["cells"][row["index"]]
        if [f"{x:.3f}" for x in src["measured_over_quadratic"]] != row["q"]:
            problems.append(f"{row['id']}: q differs")
        if row["paper"] is not None and [f"{x:.3f}" for x in src["measured_over_paper_term"]] != row["paper"]:
            problems.append(f"{row['id']}: paper ratio differs")
        if str(src["bound_violations"]) != row["bound_violations"] or src["decision"] != row["decision"] or str(src["draws"]) != row["draws"]:
            problems.append(f"{row['id']}: counts or decision differ")
        if float(row["mu"]) != src["mu"] or (src["decay"] == 0.0) != (row["spectrum"] == "isotropic") or src["role"] != row["role"]:
            problems.append(f"{row['id']}: setting differs")
        for cid in row["claim_ids"]:
            if cid not in claims:
                problems.append(f"{row['id']}: unknown claim {cid}")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
