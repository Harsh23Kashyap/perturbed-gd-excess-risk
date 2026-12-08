# Paper selection: Raman Arora, Johns Hopkins

Checked 2026-12-05. Shortlist capped at 2 papers for speed; the first paper that passed the feasibility gate was taken. Candidates came from the arXiv author listing for Raman Arora, newest first.

## Candidate 1: Differential Privacy of Gradient Descent on Perturbed Objectives

- Venue and year: arXiv preprint 2610.02716v1, submitted 2026-10-02, 50 pages. No venue stated.
- Authors: Austin Watkins (Johns Hopkins University), Raman Arora (Johns Hopkins University, last author). Affiliations and emails read from the title block of the arXiv source (main.tex). Watkins is listed as a Ph.D. student in the group on https://www.cs.jhu.edu/~raman/Home.html.
- Open access: https://arxiv.org/abs/2610.02716v1, arXiv non-exclusive distribution license 1.0.
- Code: none released. The abstract, comments and full LaTeX source contain no repository link (0 matches for "github"). A reproduction is a separate numpy implementation of the stated mechanism, which is a few lines of gradient descent.
- Data: none in the paper. A test uses synthetic logistic regression data generated locally, so no data license applies.
- What the paper reports: theorems plus one worked numerical illustration (Example 4.8: logistic regression, n = 10^6, d = 10^4, mu = 0.01, giving N >= 1319, delta(1) = 5.16e-8, and a certificate table). It contains no figures and no empirical experiments.

Feasibility gate:

- Authorship: pass (Arora is co-author, JHU affiliation on the paper).
- Access: pass (arXiv PDF and source, sha256 recorded in READ_COVERAGE.json).
- Artifact: pass with a caveat. No upstream code; the mechanism (GD on F(w) + <z, w> from w0 = 0, z drawn once) and every bound are fully specified, so numpy plus scipy from pip suffice.
- Data: pass (synthetic).
- Compute fit: pass. The worked example's certificate values are closed-form and evaluate in seconds. A Monte Carlo check of the excess empirical risk bound (Theorem 4.10, E[F(w_N) - F(w*)] <= d sigma^2 / (2 mu) + E_opt(N)) at n = 2000, d = 50, a few hundred z draws and N up to a few hundred steps is about 10^9 multiply-adds per setting, estimated under 2 minutes on a CPU; the primary experiment plus its clean rerun is estimated under 15 minutes in total.
- Scale: the bounds are stated for every n, d, sigma and N, so the predicted geometric decay of the finite-N correction and the d sigma^2 / (2 mu) limit should show at small scale. The paper's own example size (n = 10^6, d = 10^4) is too large for the Monte Carlo part and is reproduced only for the closed-form certificate.
- Result: pass.

Substance scores (my assessment from the read, not the paper's):

- Scientific value: 21 / 30. A composition-free privacy certificate for a finite GD iterate after a single objective perturbation.
- Centrality to the professor: 21 / 25. Differential privacy in optimization is a stated research area on both official pages and he is the senior author.
- Headroom: 16 / 20. The paper has no empirical section, so how tight the utility bound and the iteration threshold are in practice is untested in the paper.
- Scale invariance: 13 / 15. Statements hold at any size; only constants change.
- Application and fit: 7 / 10. Small numpy experiment, matches the field hint (stochastic optimization and differential privacy).
- Total: 78 / 100.

## Candidate 2: Exact Unlearning in Reinforcement Learning

- Venue and year: arXiv 2606.04182v1, submitted 2026-06-02; arXiv comment says "ICML Spotlight".
- Authors from the arXiv listing: Thanh Nguyen-Tang, Raman Arora. Affiliations not checked.
- Code, data, license: not checked.
- Feasibility gate: not run, because candidate 1 passed first.
- Substance scores: not scored.

## Chosen paper

Chosen paper: Differential Privacy of Gradient Descent on Perturbed Objectives (Watkins and Arora, arXiv 2610.02716v1).

Why it won: it passed every gate item, it was the first candidate checked, and its stated predictions (the excess empirical risk bound with a geometrically decaying correction, and the closed-form privacy certificate in its worked example) can be tested with numpy on a laptop CPU in minutes. Caveat for later stages: there is no upstream code or reported experiment, so any baseline is a "separately implemented local validation" of the paper's formulas, not a replay of released outputs.
