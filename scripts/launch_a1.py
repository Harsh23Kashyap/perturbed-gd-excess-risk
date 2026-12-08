"""AMENDMENT-1: run scripts/analyze_a1.py on results/primary-1 into results/primary-1-a1, with one gzip receipt."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

if __name__ == "__main__":
    cmd = [sys.executable, os.path.join(PKG, "scripts", "analyze_a1.py"),
           os.path.join(PKG, "results", "primary-1"), os.path.join(PKG, "results", "primary-1-a1")]
    rec = integrity.run_with_receipt(cmd, os.path.join(PKG, "results", "receipts", "primary-1-a1-analyze.json.gz"),
                                     cwd=PKG, timeout=3600)
    if rec["returncode"] != 0:
        sys.exit(f"analyze_a1 failed: {rec['stderr'][-2000:]}")
