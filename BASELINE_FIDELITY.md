# Baseline fidelity

Evidence label for everything below: separately implemented local validation. The paper releases no code, outputs, logs or checkpoints, so nothing can be replayed. The baseline has two parts: (A) recompute the closed-form numbers of Example 4.8 from the stated constants, and (B) run the mechanism on a small synthetic development slice and check the ordering Theorem 4.10 states.

## Reported

Source: Watkins and Arora, arXiv 2610.02716v1, Example 4.8 (page 11) and Theorem 4.10 (page 12).

Part A, Example 4.8 (logistic regression, zeta = 1, n = 10^6, d = 10^4, mu = 0.01, L1 = 1, L2 = 1/4, L3 = 1/(6 sqrt 3), L = 0.26, G = 2e-6, Delta_H = 1/2, eta = 1/L, sigma = 5G, u = 6):

- Threshold (7) of Theorem 4.1: N >= 1319.
- rho^(N/2) = 1.7e-13 at N = 1500.
- epsilon_0 = 0.0200 + 2.5e-5.
- delta(1) = 5.16e-8 = truncation e^-18 = 1.52e-8 plus divergence term 3.64e-8.
- E_opt(1500) <= 3e-27; d sigma^2 / mu = 1e-4; sample term 16 L_ell^2 (32 + log 100)/(mu n) = 0.0586.
- Theorem C.13 row: N = 519, delta(1) = 9.90e-8.

Part B, Theorem 4.10: for every N, E_z[F(w_N) - F(w*_S)] <= d sigma^2/(2 mu) + E_opt(N), with E_opt(N) decaying geometrically in rho = 1 - eta mu. The paper reports no measured value of the left side.

## Ours

- Part A uses the formulas of Theorem 4.1 and eq. (9) as printed in the arXiv LaTeX source, with d_star = min(d, n + 1) = 10^4, M = L3 zeta^3, B = 1/mu, L_ell = L1 zeta = 1, and Q1(t) = phi(t) - t (1 - Phi(t)). The Theorem C.13 row is out of scope: Appendix C was only skimmed, so its certificate is not reimplemented (recorded as unrun).
- Part B differs from the paper's example in size: synthetic logistic regression with n = 2000, d = 50, unit-norm features, labels from a fixed planted vector, mu = 0.01, eta = 1/L with L = mu + 1/4, sigma = 5G = 10/n. Development slice: dataset seed 0, noise seeds 0 to 63 (64 draws), N in {0, 25, 50, 100, 200, 400, 800, 1600}. w*_S is computed by Newton's method to gradient norm below 1e-12.

## Tolerance

Stated before running.

- Part A: the integer threshold must equal 1319 exactly (a difference of 1 is accepted only if the log argument sits within 1e-9 of an integer boundary, which will be reported). Every other number must agree with the paper to the digits it prints (for example delta(1) in [5.155e-8, 5.165e-8], E_opt(1500) <= 3e-27, sample term in [0.05855, 0.05865]).
- Part B: the check is one-sided. At every N in the grid the development-slice mean excess risk minus 3 standard errors must lie below the Theorem 4.10 bound (0 of 8 grid points above), and the mean must be non-increasing in N up to Monte Carlo noise (no increase larger than 3 standard errors between consecutive grid points).

## Verdict

Run 2026-12-05 through `prt heavy` (wall time 65 s including the lock wait). Output: results/baseline/baseline.json, log results/baseline/baseline.log.

Part A: within tolerance on every number checked (7 of 7).

- Threshold: 1318.90, so N >= 1319 (paper 1319). Log arguments 1.17e8, 1.04e11 and 4; the second one sets the count.
- rho^(N/2) at N = 1500: 1.68e-13 (paper 1.7e-13).
- epsilon_0 = 0.0200000 + 2.49997e-5 (paper 0.0200 + 2.5e-5).
- delta(1) = 5.1639e-8 = 1.5230e-8 + 3.6409e-8 (paper 5.16e-8 = 1.52e-8 + 3.64e-8).
- E_opt(1500) = 2.82e-27 (paper <= 3e-27); d sigma^2 / mu = 1.0e-4; sample term 0.058568 (paper 0.0586).
- Not checked: the Theorem C.13 row (519, 9.90e-8), unrun as stated above.

Part B: the bound check passes and my monotonicity check fails, and the failure is in my tolerance, not in the paper.

- Bound: 0 of 8 grid points have a mean above the Theorem 4.10 bound. At N >= 400 the mean is 0.0418 (SE 0.0011, 64 draws) against a bound of 0.0625.
- Monotonicity: the mean rises from 0.0088 at N = 0 to 0.0418 at N = 1600. I wrote "non-increasing" before running, and that was wrong. w_0 = 0 lies close to w*_S at this mu, and GD moves toward the perturbed minimizer w*(z), not toward w*_S. The paper claims only that the bound holds and that the bound's correction term decays, so this is a mistake in my tolerance, not a discrepancy with the paper. Decision: keep the result as recorded; the protocol measures the limit value rather than a monotone path.
- The limit 0.0418 is 0.669 of the paper's term d sigma^2/(2 mu) = 0.0625. The protocol takes up this gap.
- numpy 2.2.6 with Apple Accelerate prints divide-by-zero and overflow RuntimeWarnings inside matmul even though every output is finite (each mean and bound above is a finite number). The runner suppresses them with np.errstate.
