"""Check an exported setting comparison against the published data.json. Exit 0 only if every field matches."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def load_data():
    for path in DATA_CANDIDATES:
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("FAIL no data.json next to the site")


def main(path):
    exp = json.load(open(path))
    data = load_data()
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256"):
        if exp.get(key) != data.get(key):
            problems.append(f"{key} differs from data.json")
    if exp.get("kind") != "setting-comparison":
        problems.append("kind is not setting-comparison")
    claim_ids = {c["id"] for c in data["claims"]}
    cells = {c["id"]: c for c in data["cells"]}
    for cid in exp.get("claim_ids", []):
        if cid not in claim_ids:
            problems.append(f"unknown claim id {cid}")
    for side in ("selected", "compared"):
        row = exp.get(side)
        if not isinstance(row, dict) or row.get("id") not in cells:
            problems.append(f"{side} is not a published setting")
            continue
        if row != cells[row["id"]]:
            problems.append(f"{side} {row['id']} differs from data.json")
        missing = set(row["claim_ids"]) - set(exp.get("claim_ids", []))
        if missing:
            problems.append(f"{side} claims {sorted(missing)} not listed in claim_ids")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
