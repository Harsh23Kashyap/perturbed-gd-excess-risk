# Ideas

## Candidates

1. Curvature-weighted perturbation cost. Predict the limit of E_z[F(w_N) - F(w*_S)] as sigma^2 tr((H*)^-1)/2 (second-order expansion around w*_S) and compare it with the paper's d sigma^2/(2 mu). Testable in minutes with numpy. Chosen.
2. Empirical tightness of the iteration threshold. Measure, at small n and d, how many GD steps it takes before w_N is within numerical precision of w*(z), and compare with eq. (7). Weaker: eq. (7) is a privacy condition, and convergence of w_N does not by itself say when privacy holds, so the comparison cannot tell a loose threshold from a needed one.
3. Decay rate of the finite-N gap. Fit the decay of the GD gap against rho = 1 - eta mu and against 1 - eta lambda_min(H*). Easy to run, but on the development slice the gap at mu = 0.01 had already vanished by N = 400 (64 draws), so the fit would rest on 3 or 4 grid points; weak discrimination at quick depth.

## Novelty check

Not searched (quick depth). The closest paper I already met in the reading is Bassily et al. 2019 (SVRG with output noise), which the paper cites in Section 5.3 for gradient cost; it is not about the curvature of the perturbation cost. Candidate 1 may already be known in the objective-perturbation literature; that is not checked and any write-up must say so.

## Chosen hypothesis

Mechanism: in the limit N to infinity, GD reaches w*(z), the minimizer of F_S + <z, .>. To second order, w*(z) - w*_S = -(H*)^-1 z and F(w*(z)) - F(w*_S) = z^T (H*)^-1 z / 2, whose mean is sigma^2 tr((H*)^-1)/2 <= d sigma^2/(2 mu). The paper's step uses ||z||^2/(2 mu), which replaces H* by its floor mu I.

Hypothesis: for synthetic regularized logistic regression (n = 2000, d = 50, sigma = 5G) at mu in {0.1, 0.01}, the measured mean excess risk at large N divided by sigma^2 tr((H*)^-1)/2 lies in [0.9, 1.1], and at mu = 0.01 the measured mean divided by d sigma^2/(2 mu) has an upper 95 percent limit below 0.95.

Outcomes that can be told apart: (a) supported, as stated; (b) tie with the paper's term (measured / paper term in [0.95, 1.0]), which the development slice makes unlikely at mu = 0.01 (0.669, 64 draws); (c) refuted, measured / quadratic outside [0.9, 1.1]. At mu = 0.001 the development slice already showed 1.24 on isotropic features (64 draws), so that regime is a secondary measure where the expansion is expected to fail, not part of the primary claim.
