from pathlib import Path
import pytest

from controller.config import compute_config_hash, load_experiment_config
from workloads.stressor.cpu import MAX_DURATION_SEC, MAX_WORKERS
from workloads.stressor.memory import MAX_MEMORY_MB


def test_inv01_safety_caps_enforced():
    """INV-01: Stressor constants and experiment config respect lab safety caps."""
    assert MAX_DURATION_SEC <= 120.0
    assert MAX_WORKERS <= 8
    assert MAX_MEMORY_MB <= 1536

    cfg, _, _ = load_experiment_config("EXP-01")
    assert 1 <= cfg.duration_seconds <= 120


def test_inv05_config_fingerprint_changes_on_diff():
    """INV-05: Different configurations produce different SHA-256 fingerprints."""
    h1 = compute_config_hash({"scenario": "baseline", "cpus": "1.0"})
    h2 = compute_config_hash({"scenario": "baseline", "cpus": "0.5"})
    assert h1 != h2
    assert len(h1) == 64


def test_invalid_duration_rejected(tmp_path: Path):
    exp_file = tmp_path / "experiments.yaml"
    exp_file.write_text(
        "experiments:\n  BAD:\n    scenario: baseline\n    duration_seconds: 999\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="safety cap"):
        load_experiment_config("BAD", experiments_path=exp_file)
