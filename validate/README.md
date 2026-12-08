# validate

Written from PROTOCOL.md and the raw cells only; imports nothing from src/ or scripts/.

- validate_primary.py `<run_dir> <analysis_json> <out_json>`: recomputes every endpoint and decision, checks cell membership and seeds, and runs 8 corruption tests. The saved record is results/primary-1-validation.json.
- compare_rerun.py `<orig_run> <orig_analysis> <new_run> <new_analysis> <out_json> [commands...]`: compares a rerun field by field at 1e-6 relative. The saved record is results/rerun.json.
