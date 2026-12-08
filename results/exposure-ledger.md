# Exposure ledger

Every look at data or results before the seal, in order. Evaluation-cohort seeds are never used before the seal.

| When | What was run | Seeds touched | Purpose |
|---|---|---|---|
| 2026-12-05 | scripts/baseline.py (part A closed form; part B GD, n = 2000, d = 50, mu = 0.01, N grid 0 to 1600) | data seed 0; noise seeds 0 to 63 (generator seeds 1000 to 1063) | baseline fidelity |
| 2026-12-05 | inline discriminating-power calculation (Newton perturbed minimizers; decay in {0, 1}; mu in {0.1, 0.01, 0.001}) | data seed 0; noise seeds 0 to 63 (generator seeds 1000 to 1063) | check the design resolves the endpoint before the seal |
