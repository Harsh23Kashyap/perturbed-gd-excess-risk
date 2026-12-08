# Findings

Paper: Watkins and Arora, "Differential Privacy of Gradient Descent on Perturbed Objectives", arXiv 2610.02716v1. Question: at large N, how does the measured excess empirical risk of gradient descent on the perturbed objective (Section 3.2) compare with the paper's perturbation term d sigma^2/(2 mu) (Theorem 4.10) and with the second-order prediction sigma^2 tr((H*)^-1)/2?

Setup: synthetic regularized logistic regression, n = 2000, d = 50, unit-norm features, two feature spectra (isotropic, decaying). Each cell uses 4 datasets x 64 noise draws = 256 draws. Protocol sealed before the run (results/freeze.json).

## Primary result

Label: actual local execution, separately implemented local validation, clean rerun.

The second-order prediction matched in 4 of 4 primary cells, and the decision rule gave "supported" overall. Q is measured excess risk divided by sigma^2 tr((H*)^-1)/2, with a 95 percent bootstrap interval:

- isotropic, mu = 0.1: Q = 1.028 [1.005, 1.051]
- isotropic, mu = 0.01: Q = 1.042 [1.018, 1.065]
- decaying, mu = 0.1: Q = 1.025 [1.002, 1.048]
- decaying, mu = 0.01: Q = 1.021 [0.998, 1.044]

All 4 intervals lie inside the pre-stated band [0.9, 1.1]. Interval half-widths are 0.023 to 0.024, under the precision floor of 0.03.

## Control: the paper's term

Measured excess risk divided by d sigma^2/(2 mu):

- mu = 0.01, isotropic: 0.698 [0.682, 0.714]
- mu = 0.01, decaying: 0.881 [0.861, 0.901]
- mu = 0.1, isotropic: 0.979 [0.957, 1.001]
- mu = 0.1, decaying: 0.991 [0.969, 1.013]

At mu = 0.01 the paper's term overstates the measured cost by a factor of about 1.43 (isotropic) and 1.14 (decaying); both upper limits are below the pre-stated 0.95. At mu = 0.1 the term is close to tight. This agrees with the paper: Theorem 4.10 is an upper bound, and 0 of 24 datasets had a mean above the full Theorem 4.10 bound. The paper's term replaces H* with mu I, so it loosens when the data curvature sits well above mu.

## Mechanism checks

Per-draw correlation between measured excess risk and z^T (H*)^-1 z/2 was at least 0.9999 in each primary cell (floor 0.95). The largest distance between the GD output and the Newton solution w*(z) was 4.1e-11 (floor 1e-6).

## What failed

- The first analysis run exited 1: a numpy int64 count could not be written to JSON. AMENDMENT-1.md adds one integer cast, sealed before it ran; the simulation was not rerun. Both runs are kept.
- My baseline check that excess risk is non-increasing over iterations was wrong: GD moves toward w*(z), not w*_S. This was recorded as an error in my tolerance, not in the paper.
- Secondary cells at mu = 0.001 depart from the quadratic prediction: Q = 1.293 [1.257, 1.330] isotropic and 1.109 [1.081, 1.136] decaying. These were moved to secondary before the seal after the development slice showed 1.24.

## Limits

- Q point estimates sit 2 to 4 percent above 1 in all 4 primary cells. This study does not explain the offset.
- One model family (logistic regression), one n, one d, 4 datasets per cell. Results do not cover other losses or sizes.
- Excess risk is measured on the training objective only; no privacy accounting was run.
- The clean rerun used the same locked environment with bytecode writes off. Existing cached bytecode could still have been read; a run with an empty bytecode cache was not done.

## Unrun

- The Theorem C.13 certificate row (N = 519, 9.90e-8) was not recomputed.
- The extension ideas other than the chosen hypothesis (IDEAS.md) were not run. Novelty was not searched.
