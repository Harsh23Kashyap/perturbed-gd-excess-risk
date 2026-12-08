# Claims

Every sentence and number intended for the site or the email. Evidence pointers are package-relative.

## C1

The second-order prediction sigma^2 tr((H*)^-1)/2 matched the measured excess risk in 4 of 4 primary cells, 256 noise draws each, and the sealed decision rule gave supported overall.

- Label: actual local execution
- Evidence: results/primary-1-a1/analysis.json#/overall, results/primary-1-a1/analysis.json#/cells/0/decision, results/primary-1-validation.json#/passed, results/rerun.json#/matched
- Display values: 4, 256

## C2

Isotropic features: Q = 1.028 [1.005, 1.051] at mu = 0.1 and 1.042 [1.018, 1.065] at mu = 0.01.

- Label: actual local execution
- Evidence: results/primary-1-a1/analysis.json#/cells/1/measured_over_quadratic, results/primary-1-a1/analysis.json#/cells/0/measured_over_quadratic
- Display values: 1.028, 1.005, 1.051, 0.1, 1.042, 1.018, 1.065, 0.01

## C3

Decaying spectrum: Q = 1.025 [1.002, 1.048] at mu = 0.1 and 1.021 [0.998, 1.044] at mu = 0.01.

- Label: actual local execution
- Evidence: results/primary-1-a1/analysis.json#/cells/3/measured_over_quadratic, results/primary-1-a1/analysis.json#/cells/2/measured_over_quadratic
- Display values: 1.025, 1.002, 1.048, 0.1, 1.021, 0.998, 1.044, 0.01

## C4

At mu = 0.01, measured excess risk divided by the paper's term d sigma^2/(2 mu) was 0.698 [0.682, 0.714] on isotropic features and 0.881 [0.861, 0.901] on the decaying spectrum.

- Label: actual local execution
- Evidence: results/primary-1-a1/analysis.json#/cells/0/measured_over_paper_term, results/primary-1-a1/analysis.json#/cells/2/measured_over_paper_term
- Display values: 0.01, 0.698, 0.682, 0.714, 0.881, 0.861, 0.901

## C5

At mu = 0.1 the paper's term was close to tight: 0.979 [0.957, 1.001] isotropic and 0.991 [0.969, 1.013] decaying.

- Label: actual local execution
- Evidence: results/primary-1-a1/analysis.json#/cells/1/measured_over_paper_term, results/primary-1-a1/analysis.json#/cells/3/measured_over_paper_term
- Display values: 0.1, 0.979, 0.957, 1.001, 0.991, 0.969, 1.013

## C6

0 of 24 datasets had a mean excess risk above the full Theorem 4.10 bound.

- Label: actual local execution
- Evidence: results/primary-1-a1/analysis.json#/cells/0/bound_violations to #/cells/5/bound_violations (6 of 6 cells, 4 datasets each)
- Display values: 0, 24, 4.10

## C7

Per-draw correlation with z^T (H*)^-1 z/2 was at least 0.9999 in each primary cell, and GD ended within 4.1e-11 of the Newton solution.

- Label: actual local execution
- Evidence: results/primary-1-a1/analysis.json#/cells/0/per_draw_corr_with_quadratic, results/primary-1-a1/analysis.json#/cells/0/max_gd_newton_gap
- Display values: 0.9999, 4.1e-11

## C8

At mu = 0.001 (secondary) the quadratic prediction departs: Q = 1.293 [1.257, 1.330] isotropic and 1.109 [1.081, 1.136] decaying.

- Label: actual local execution
- Evidence: results/primary-1-a1/analysis.json#/cells/4/measured_over_quadratic, results/primary-1-a1/analysis.json#/cells/5/measured_over_quadratic
- Display values: 0.001, 1.293, 1.257, 1.330, 1.109, 1.081, 1.136

## C9

A separate validator recomputed every decision from the raw cells and passed 54 of 54 checks; it rejected 8 of 8 corrupted inputs.

- Label: separately implemented local validation
- Evidence: results/primary-1-validation.json#/passed, results/primary-1-validation.json#/checks, results/primary-1-validation.json#/corruption_tests
- Display values: 54, 8

## C10

A clean rerun reproduced every raw per-draw value, interval and decision with 0 differences at 1e-6 relative.

- Label: clean rerun
- Evidence: results/rerun.json#/matched
- Display values: 0, 1e-6

## C11

Setup: regularized logistic regression, n = 2000, d = 50, 4 datasets x 64 noise draws per cell.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json
- Display values: 2000, 50, 4, 64

## C12

The Theorem C.13 certificate row was not recomputed.

- Label: unrun
- Evidence: BASELINE_FIDELITY.md
- Display values: 13

## C13

Baseline: our separate numpy recomputation of the paper's Example 4.8 matched 7 of 7 printed numbers to the digits printed, including the iteration threshold N >= 1319 and delta(1) = 5.16e-8.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md
- Display values: 4.8, 7, 1319, 5.16e-8
