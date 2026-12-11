from __future__ import annotations

import argparse
import csv
import json
import os
import subprocess
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

import httpx

from controller.cleanup import (
    CleanupResult,
    find_leftover_cgroup_paths,
    find_leftover_containers,
    stop_and_remove_compose,
)
from controller.config import ExperimentConfig, load_experiment_config


@dataclass
class SetupResult:
    experiment_id: str
    container_ids: list[str]
    status: Literal["ready", "failed"]


@dataclass
class ExperimentResult:
    experiment_id: str
    status: Literal["completed", "failed", "timed_out"]
    metrics_path: Path
    started_at: str
    finished_at: str


class ExperimentController:
    def __init__(self, compose_file: Path = Path("docker-compose.yml"), results_dir: Path = Path("results/raw")) -> None:
        self.compose_file = compose_file
        self.results_dir = results_dir
        self.config: ExperimentConfig | None = None
        self.profile: dict = {}
        self.config_hash: str = ""
        self.container_ids: list[str] = []
        self.tracked_cgroup_paths: list[Path] = []

    def setup(self, config: ExperimentConfig) -> SetupResult:
        self.config = config
        _, self.profile, self.config_hash = load_experiment_config(config.experiment_id)

        env = os.environ.copy()
        ps_prof = self.profile.get("protected_service", {})
        nj_prof = self.profile.get("normal_job", {})
        st_prof = self.profile.get("stressor", {})

        env["PROTECTED_CPUS"] = str(ps_prof.get("cpus", "1.0"))
        env["PROTECTED_MEM"] = str(ps_prof.get("mem_limit", "512m"))
        env["PROTECTED_PIDS"] = str(ps_prof.get("pids_limit", 64))
        env["NORMAL_CPUS"] = str(nj_prof.get("cpus", "0.5"))
        env["NORMAL_MEM"] = str(nj_prof.get("mem_limit", "256m"))
        env["NORMAL_PIDS"] = str(nj_prof.get("pids_limit", 32))
        env["JOB_DURATION_SEC"] = str(config.duration_seconds + 5)

        cmd = ["docker", "compose", "-f", str(self.compose_file)]
        if config.stressor_mode != "none":
            env["STRESS_MODE"] = config.stressor_mode
            env["STRESS_WORKERS"] = str(config.stressor_workers)
            env["STRESS_MEMORY_MB"] = str(config.stressor_memory_mb)
            env["STRESS_DURATION_SEC"] = str(config.duration_seconds)
            env["STRESS_MEM"] = str(st_prof.get("mem_limit", "1024m"))
            env["STRESS_PIDS"] = str(st_prof.get("pids_limit", 128))
            cmd.extend(["--profile", "stress"])

        cmd.extend(["up", "-d", "--build"])
        res = subprocess.run(cmd, env=env, capture_output=True, text=True, check=False)
        if res.returncode != 0:
            return SetupResult(experiment_id=config.experiment_id, container_ids=[], status="failed")

        ps = subprocess.run(
            ["docker", "ps", "-q", "--filter", "name=lab_"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.container_ids = [line.strip() for line in ps.stdout.splitlines() if line.strip()]
        return SetupResult(
            experiment_id=config.experiment_id,
            container_ids=self.container_ids,
            status="ready" if self.container_ids else "failed",
        )

    def run(self) -> ExperimentResult:
        if self.config is None:
            raise RuntimeError("setup() must be called before run()")

        self.results_dir.mkdir(parents=True, exist_ok=True)
        started_at = datetime.now(timezone.utc).isoformat()
        metrics_path = self.results_dir / f"{self.config.experiment_id}_latency.csv"
        meta_path = self.results_dir / f"{self.config.experiment_id}_meta.json"

        meta_path.write_text(
            json.dumps(
                {
                    "experiment_id": self.config.experiment_id,
                    "scenario": self.config.scenario,
                    "config_hash": self.config_hash,
                    "started_at": started_at,
                    "duration_seconds": self.config.duration_seconds,
                },
                indent=2,
            ),
            encoding="utf-8",
        )

        deadline = time.monotonic() + self.config.duration_seconds
        interval = 1.0 / max(1, self.config.request_rate_rps)
        status: Literal["completed", "failed", "timed_out"] = "completed"

        with metrics_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp", "experiment_id", "status_code", "latency_ms", "error"])
            with httpx.Client(timeout=5.0) as client:
                while time.monotonic() < deadline:
                    req_start = time.perf_counter()
                    ts = datetime.now(timezone.utc).isoformat()
                    try:
                        resp = client.get("http://localhost:8000/work")
                        latency_ms = (time.perf_counter() - req_start) * 1000.0
                        writer.writerow([ts, self.config.experiment_id, resp.status_code, round(latency_ms, 3), ""])
                    except Exception as exc:
                        latency_ms = (time.perf_counter() - req_start) * 1000.0
                        writer.writerow([ts, self.config.experiment_id, 0, round(latency_ms, 3), str(exc)])
                    sleep_time = max(0.0, interval - (time.perf_counter() - req_start))
                    if sleep_time > 0:
                        time.sleep(sleep_time)

        finished_at = datetime.now(timezone.utc).isoformat()
        return ExperimentResult(
            experiment_id=self.config.experiment_id,
            status=status,
            metrics_path=metrics_path,
            started_at=started_at,
            finished_at=finished_at,
        )

    def cleanup(self) -> CleanupResult:
        exp_id = self.config.experiment_id if self.config else "unknown"
        stopped = stop_and_remove_compose(self.compose_file, with_stress_profile=True)
        leftover_containers = find_leftover_containers("lab_")
        leftover_cgroups = find_leftover_cgroup_paths(self.tracked_cgroup_paths)
        return CleanupResult(
            experiment_id=exp_id,
            stopped_containers=stopped,
            leftover_containers=leftover_containers,
            leftover_cgroup_paths=leftover_cgroups,
            cleanup_success=(len(leftover_containers) == 0 and len(leftover_cgroups) == 0),
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a Topic 19 isolation experiment.")
    parser.add_argument("--exp", required=True, help="Experiment ID (e.g. EXP-01)")
    args = parser.parse_args()

    config, _, _ = load_experiment_config(args.exp)
    controller = ExperimentController()
    try:
        setup_res = controller.setup(config)
        print(f"Setup: {setup_res}")
        if setup_res.status != "ready":
            raise RuntimeError("Experiment setup failed")
        run_res = controller.run()
        print(f"Run: {run_res}")
    finally:
        cleanup_res = controller.cleanup()
        print(f"Cleanup: {cleanup_res}")


if __name__ == "__main__":
    main()
