"""Run the sealed primary runner and the analysis, each through one gzip receipt."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

if __name__ == "__main__":
    run_dir = os.path.join(PKG, "results", sys.argv[1])
    py = sys.executable
    os.makedirs(os.path.join(PKG, "results", "receipts"), exist_ok=True)
    for name in ("run_primary", "analyze"):
        rec = integrity.run_with_receipt([py, os.path.join(PKG, "scripts", name + ".py"), run_dir],
                                         os.path.join(PKG, "results", "receipts", f"{sys.argv[1]}-{name}.json.gz"),
                                         cwd=PKG, timeout=3600)
        if rec["returncode"] != 0:
            sys.exit(f"{name} failed: {rec['stderr'][-2000:]}")
