import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import certificate as cert  # noqa: E402


@pytest.fixture
def example():
    c = cert.constants(n=10**6, d=10**4, mu=1e-2)
    return c, 1 / c["L"], 5 * c["G"], 6.0


def test_example_4_8_threshold(example):
    c, eta, sigma, u = example
    assert cert.threshold(c, eta, sigma, u)[0] == 1319


def test_example_4_8_privacy(example):
    c, eta, sigma, u = example
    p = cert.privacy(c, eta, sigma, u, 1500, 1.0)
    assert p["rho_half_N"] == pytest.approx(1.7e-13, rel=0.03)
    assert p["delta"] == pytest.approx(5.16e-8, abs=5e-11)
    assert p["truncation"] == pytest.approx(1.52e-8, abs=5e-11)
    assert p["divergence"] == pytest.approx(3.64e-8, abs=5e-11)
    assert p["eps0"] - p["gauss_term"] == pytest.approx(2.5e-5, abs=5e-7)


def test_example_4_8_utility(example):
    c, eta, sigma, _ = example
    assert cert.e_opt(c["L"], c["mu"], eta, c["d"], sigma, 1500, c["L_ell"]) <= 3e-27


def test_q1_at_zero():
    assert cert.q1(0.0) == pytest.approx(0.3989422804, rel=1e-9)
