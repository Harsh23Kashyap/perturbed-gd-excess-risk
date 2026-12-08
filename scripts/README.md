# scripts

- baseline.py `<out.json>`: recomputes Example 4.8 (part A) and a small Theorem 4.10 Monte Carlo check (part B).
- run_primary.py `<new_run_dir>`: the sealed primary and secondary run; checks the seal and refuses an existing directory.
- analyze.py: the first analysis, which exited 1 on a JSON type error (kept as it ran).
- analyze_a1.py `<run_dir> <new_out_dir>`: the analysis from AMENDMENT-1.md (one int cast).
- launch.py `<name>` and launch_a1.py: launchers that write one gzip receipt per step into results/receipts/.
