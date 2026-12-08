import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import mechanism as mech  # noqa: E402


def test_unit_norm_features():
    X, _ = mech.make_data(200, 10, 3, 1.0)
    assert np.allclose(np.linalg.norm(X, axis=1), 1.0)


def test_gradient_matches_finite_difference():
    X, y = mech.make_data(100, 5, 1)
    w = np.random.default_rng(0).standard_normal((5, 1)) * 0.3
    g = mech.gradient(X, y, 0.1, w)[:, 0]
    h = 1e-6
    fd = [(mech.objective(X, y, 0.1, w + h * e[:, None])[0] - mech.objective(X, y, 0.1, w - h * e[:, None])[0]) / (2 * h)
          for e in np.eye(5)]
    assert np.allclose(g, fd, atol=1e-7)


def test_gd_reaches_perturbed_minimizer():
    X, y = mech.make_data(200, 5, 2)
    mu = 0.1
    z = np.random.default_rng(1).standard_normal(5) * 0.01
    W = mech.run_gd(X, y, mu, 1 / (mu + 0.25), z[:, None], [400])[400]
    assert np.linalg.norm(W[:, 0] - mech.minimize(X, y, mu, z)) < 1e-9
