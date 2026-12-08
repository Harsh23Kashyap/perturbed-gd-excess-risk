# Substance

## What an expert learns

On regularized logistic regression with n = 2000 and d = 50, the large-N excess risk of the perturbed-objective mechanism tracks sigma^2 tr((H*)^-1)/2 to within 2 to 4 percent in 4 of 4 primary cells, so the paper's d sigma^2/(2 mu) term is close to tight at mu = 0.1 but overstates the cost by a factor of about 1.43 (isotropic) and 1.14 (decaying spectrum) at mu = 0.01.

## Strongest objection

The curvature-weighted term needs H* at the non-private optimum, which a private analyst cannot see, so it is a diagnostic of where the bound is loose rather than a usable privacy-utility bound; and the evidence is one synthetic model family at one size, with an unexplained 2 to 4 percent upward offset in Q and a clear departure (Q = 1.293 isotropic) at mu = 0.001.

## Auditor verdict

Accept. 13 of 13 claims trace to existing evidence pointers, the validator recomputed the decisions (54 of 54 checks) and the clean rerun matched at 1e-6 relative. The result is narrow (one synthetic model family, one size) and the strongest objection above is stated on the site and in FINDINGS.md, but it is a measured, falsifiable statement about the paper's own term, not a thin one.
