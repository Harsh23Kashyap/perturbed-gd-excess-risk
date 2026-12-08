# Amendment 1: analysis output crashed on a numpy integer

## What failed

Run `primary-1` (2026-12-05, 15:07:35Z to 15:10:15Z UTC) ran the sealed launcher as PROTOCOL.md states. The runner step finished: results/primary-1/cells.json holds all 24 of 24 dataset cells and results/primary-1/progress.jsonl has 24 lines. The analysis step exited 1: `json.dump` raised `TypeError: Object of type int64 is not JSON serializable`, because the `bound_violations` field in scripts/analyze.py is a sum of numpy booleans. The partial results/primary-1/analysis.json (430 bytes, cut off after the first cell) is kept as written. The launcher log is results/primary-1-launch.log; both receipts are in results/receipts/primary-1-*.json.gz.

## Correction

scripts/analyze_a1.py is a copy of scripts/analyze.py with three changes and no others:

1. `bound_violations` is wrapped in `int(...)`.
2. It reads cells.json from the existing run directory results/primary-1/ and writes to a new directory results/primary-1-a1/, which must not exist.
3. It checks both the original seal and results/freeze-amendment-1.json before reading anything.

The bootstrap seed, resample count, endpoints and decision rule are unchanged. The simulation is not rerun: cells.json is the raw first output and the error happened after it was written. The amendment was written and sealed before the corrected analysis ran, and the partial analysis.json was not used to choose anything.

## Command

```
cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/launch_a1.py
```

scripts/launch_a1.py writes one receipt, results/receipts/primary-1-a1-analyze.json.gz.

PROTOCOL.md and every file in results/freeze.json are unchanged.
