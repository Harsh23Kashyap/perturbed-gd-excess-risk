import os
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import analyze  # noqa: E402
import run_primary  # noqa: E402


def test_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit, match="no seal"):
        run_primary.check_seal(str(tmp_path))


def test_refuses_existing_run_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(run_primary, "check_seal", lambda: None)
    with pytest.raises(SystemExit, match="overwrite"):
        run_primary.main(str(tmp_path))


def test_eval_seeds_disjoint_from_development():
    assert 0 not in run_primary.EVAL_DATA_SEEDS
    assert not set(run_primary.EVAL_NOISE_SEEDS) & set(range(1000, 1064))


def test_decision_rule():
    assert analyze.decide((1.0, 0.95, 1.05), (0.67, 0.64, 0.70), True) == "supported"
    assert analyze.decide((1.0, 0.95, 1.05), (0.97, 0.96, 0.98), True) == "inconclusive"
    assert analyze.decide((1.3, 1.2, 1.4), (0.2, 0.19, 0.21), True) == "refuted"
