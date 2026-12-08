"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


ANALYSIS = "results/primary-1-a1/analysis.json"
CLAIM_FOR = {(0.0, 0.01): ["C2", "C4"], (0.0, 0.1): ["C2", "C5"], (1.0, 0.01): ["C3", "C4"], (1.0, 0.1): ["C3", "C5"],
             (0.0, 0.001): ["C8"], (1.0, 0.001): ["C8"]}


def r3(v):
    return [f"{x:.3f}" for x in v]


def mu_text(mu):
    return {0.1: "0.1", 0.01: "0.01", 0.001: "0.001"}[mu]


def project_cells():
    """One row per analysed cell. The paper-term ratio is kept only where claims.json reports it (primary cells)."""
    analysis = json.load(open(os.path.join(PKG, ANALYSIS)))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    rows = []
    for i, c in enumerate(analysis["cells"]):
        spectrum = "isotropic" if c["decay"] == 0.0 else "decaying"
        ids = CLAIM_FOR[(c["decay"], c["mu"])]
        row = {"id": f"{spectrum}-mu-{mu_text(c['mu'])}", "index": i, "spectrum": spectrum, "mu": mu_text(c["mu"]), "role": c["role"],
               "draws": str(c["draws"]), "q": r3(c["measured_over_quadratic"]),
               "paper": r3(c["measured_over_paper_term"]) if c["role"] == "primary" else None,
               "bound_violations": str(c["bound_violations"]), "decision": c["decision"], "claim_ids": ids,
               "evidence": f"{ANALYSIS}#/cells/{i}"}
        shown = set(row["q"] + (row["paper"] or []) + [row["mu"]])
        backed = {v for cid in ids for v in claims[cid]["display_values"]}
        assert shown <= backed, f"{row['id']} shows values not in its claims: {sorted(shown - backed)}"
        rows.append(row)
    return rows


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["cells"] = project_cells()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
