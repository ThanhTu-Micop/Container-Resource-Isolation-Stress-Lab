from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any
import yaml


@dataclass
class ExperimentConfig:
    experiment_id: str
    scenario: str
    duration_seconds: int
    sampling_interval_seconds: float
    config_path: Path
    request_rate_rps: int = 20
    stressor_mode: str = "none"
    stressor_workers: int = 2
    stressor_memory_mb: int = 256


def compute_config_hash(payload: dict[str, Any]) -> str:
    """Compute a deterministic SHA-256 fingerprint for an experiment configuration."""
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_experiment_config(
    experiment_id: str,
    experiments_path: Path = Path("config/experiments.yaml"),
    limits_path: Path = Path("config/resource_limits.yaml"),
) -> tuple[ExperimentConfig, dict[str, Any], str]:
    """Load experiment config, validate against lab safety caps, and return (config, profile, config_hash)."""
    exp_data = load_yaml(experiments_path).get("experiments", {})
    if experiment_id not in exp_data:
        raise ValueError(f"Unknown experiment_id: {experiment_id}")

    limits_data = load_yaml(limits_path)
    safety_caps = limits_data.get("lab_safety_caps", {})
    max_duration = int(safety_caps.get("max_experiment_duration_seconds", 120))

    raw = exp_data[experiment_id]
    duration = int(raw.get("duration_seconds", 30))
    if duration <= 0 or duration > max_duration:
        raise ValueError(
            f"duration_seconds={duration} violates lab safety cap (1..{max_duration})"
        )

    scenario = raw["scenario"]
    profile = limits_data.get("profiles", {}).get(scenario, {})

    config = ExperimentConfig(
        experiment_id=experiment_id,
        scenario=scenario,
        duration_seconds=duration,
        sampling_interval_seconds=float(
            raw.get(
                "sampling_interval_seconds",
                safety_caps.get("default_sampling_interval_seconds", 1.0),
            )
        ),
        config_path=experiments_path,
        request_rate_rps=int(raw.get("request_rate_rps", 20)),
        stressor_mode=str(raw.get("stressor_mode", "none")),
        stressor_workers=int(raw.get("stressor_workers", 2)),
        stressor_memory_mb=int(raw.get("stressor_memory_mb", 256)),
    )

    fingerprint_payload = {
        "experiment_id": config.experiment_id,
        "scenario": config.scenario,
        "duration_seconds": config.duration_seconds,
        "sampling_interval_seconds": config.sampling_interval_seconds,
        "request_rate_rps": config.request_rate_rps,
        "stressor_mode": config.stressor_mode,
        "stressor_workers": config.stressor_workers,
        "stressor_memory_mb": config.stressor_memory_mb,
        "profile": profile,
    }
    return config, profile, compute_config_hash(fingerprint_payload)
