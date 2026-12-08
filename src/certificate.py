"""Closed-form quantities of Theorem 4.1 and Theorem 4.10 (arXiv 2610.02716v1)."""
import math

from scipy.stats import norm


def q1(t):
    return norm.pdf(t) - t * norm.sf(t)


def constants(n, d, mu, zeta=1.0, L1=1.0, L2=0.25, L3=1 / (6 * math.sqrt(3))):
    L = mu + L2 * zeta**2
    return {
        "n": n, "d": d, "mu": mu, "zeta": zeta, "L1": L1, "L": L,
        "M": L3 * zeta**3, "G": 2 * L1 * zeta / n, "Delta_H": 2 * L2 * zeta**2,
        "L_ell": L1 * zeta, "d_star": min(d, n + 1),
    }


def threshold(c, eta, sigma, u):
    """Smallest integer N satisfying eq. (7); also returns the three log arguments."""
    mu, L, M, G = c["mu"], c["L"], c["M"], c["G"]
    rho = 1 - eta * mu
    r_u = sigma * (math.sqrt(c["d_star"]) + u)
    r_p = r_u + 2 * L * G / mu
    Rbar = (r_p + c["L1"] * c["zeta"]) / mu
    B = 1 / mu
    args = (2 * mu * Rbar * r_p / (G * sigma),
            8 * L * M * B * Rbar / (math.e * rho * mu * min(1.0, M * G / L)),
            4.0)
    bound = 2 / (eta * mu) * math.log(max(args))
    return math.ceil(bound), bound, args


def privacy(c, eta, sigma, u, N, eps):
    mu, L, M, G, n = c["mu"], c["L"], c["M"], c["G"], c["n"]
    rho = 1 - eta * mu
    h = rho ** (N / 2)
    tau = math.log1p(c["Delta_H"] / (2 * n * mu)) + min(1.0, M * G / L) * math.e * eta * mu / 2 * N * h
    eps0 = G / sigma * h + G**2 / (2 * sigma**2) * (1 + h) ** 2 + tau
    trunc = math.exp(-u**2 / 2)
    div = 2 * G / sigma * q1(sigma / G * (eps - eps0))
    return {"rho_half_N": h, "tau_star": tau, "gauss_term": G**2 / (2 * sigma**2) * (1 + h) ** 2,
            "eps0": eps0, "truncation": trunc, "divergence": div, "delta": trunc + div}


def e_opt(L, mu, eta, d, sigma, N, grad0_norm):
    rho = 1 - eta * mu
    a, b = grad0_norm / mu, 1 / mu
    s = sigma * math.sqrt(d)
    return L / 2 * rho ** (2 * N) * (b * b * d * sigma**2 + 2 * a * b * s + a * a) + rho**N * (b * d * sigma**2 + a * s)


def risk_bound(L, mu, eta, d, sigma, N, grad0_norm):
    """Theorem 4.10 right side: d sigma^2 / (2 mu) + E_opt(N)."""
    return d * sigma**2 / (2 * mu) + e_opt(L, mu, eta, d, sigma, N, grad0_norm)
