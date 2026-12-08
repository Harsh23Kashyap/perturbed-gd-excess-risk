# Gap

Paper: Watkins and Arora, "Differential Privacy of Gradient Descent on Perturbed Objectives", arXiv 2610.02716v1. Reading was express depth (18 of 50 pages read in full, 32 skimmed); nothing below rests on a skimmed page.

## Demonstrated

- Mechanism: draw z ~ N(0, sigma^2 I_d) once, run full-batch GD on F_S(w) + <z, w> from the public point w_0 = 0 with step eta <= 1/L, release w_N.
- Theorem 4.1: past an explicit iteration count (eq. 7), the release is (epsilon, delta(epsilon))-DP with no per-step composition. The budget has no explicit dimension dependence; d enters only through d_star = min(d, n + 1) inside a logarithm. Assumptions: regularized GLM loss, ||x_i|| <= zeta, bounded first and second loss derivatives, Lipschitz second derivative.
- Theorem 4.10: E_z[F(w_N) - F(w*_S)] <= d sigma^2/(2 mu) + E_opt(N), with E_opt(N) decaying like rho^N, rho = 1 - eta mu.
- Evidence: proofs and one closed-form worked example (Example 4.8, logistic regression, n = 10^6, d = 10^4, mu = 0.01). No experiments, no figures, no code.

## Reproducible here

- Every Example 4.8 number in Theorem 4.1 and Theorem 4.10 that I checked: reproduced from the printed formulas (7 of 7 within the printed digits; BASELINE_FIDELITY.md). The Theorem C.13 row is not reimplemented.
- The mechanism itself on synthetic logistic regression (n = 2000, d = 50) runs in seconds on a laptop CPU, so the left side of Theorem 4.10 can be measured directly.

## Weakness

- The perturbation term d sigma^2/(2 mu) uses only the strong-convexity floor mu. It comes from the step F(w*(z)) - F(w*_S) <= ||z||^2/(2 mu) (Appendix D.2). When the data add curvature, so the Hessian H* at w*_S has eigenvalues above mu, the true cost should be closer to sigma^2 tr((H*)^-1)/2, which is smaller. On the development slice (one dataset, 64 draws, mu = 0.01) the measured limit was 0.669 of the paper's term. The paper does not measure the left side of its bound anywhere.
- The paper's utility discussion and Example 4.8 use this term to judge the privacy and utility trade-off, so a loose term overstates the utility cost of a given sigma.
- Scope limits the paper states, which I leave as they are: full-batch GD only, public fixed initialization (Remark 4.3), unconstrained strongly convex GLM objectives.

## Prior work

- Not searched (quick depth). Within the reading, the closest comparison the paper itself makes is to the SVRG plus output-noise route of Bassily et al. 2019 (Section 5.3), which concerns gradient cost, not the curvature of the perturbation cost. Whether a curvature-dependent perturbation cost for objective perturbation is already stated in earlier objective-perturbation work is not checked.

## Outcomes

- Useful: the measured limit matches sigma^2 tr((H*)^-1)/2 within plus or minus 10 percent at mu in {0.1, 0.01}, and at mu = 0.01 it sits clearly below the paper's term (upper 95 percent limit of measured / paper term below 0.95). That would mean the perturbation term can be sharpened to a curvature-dependent quantity. H* depends on the private data, so this diagnoses looseness in the bound; it is not a new private estimator.
- Tie: the measured limit matches the paper's term (ratio CI inside [0.95, 1.0]); the bound is then tight in this regime and the curvature reading adds nothing.
- Failure: the quadratic prediction misses by more than 10 percent at mu >= 0.01, so the second-order mechanism does not explain the gap.
