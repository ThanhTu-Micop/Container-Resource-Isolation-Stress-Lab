from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class CleanupResult:
    experiment_id: str
    stopped_containers: list[str]
    leftover_containers: list[str]
    leftover_cgroup_paths: list[str]
    cleanup_success: bool


def stop_and_remove_compose(compose_file: Path, with_stress_profile: bool = True) -> list[str]:
    """Stop and remove lab containers via docker compose."""
    cmd = ["docker", "compose", "-f", str(compose_file)]
    if with_stress_profile:
        cmd.extend(["--profile", "stress"])
    cmd.extend(["down", "--remove-orphans", "--timeout", "5"])
    subprocess.run(cmd, check=False, capture_output=True, text=True)

    ps = subprocess.run(
        ["docker", "ps", "-a", "--filter", "name=lab_", "--format", "{{.Names}}"],
        check=False,
        capture_output=True,
        text=True,
    )
    remaining = [line.strip() for line in ps.stdout.splitlines() if line.strip()]
    for name in remaining:
        subprocess.run(["docker", "rm", "-f", name], check=False, capture_output=True, text=True)
    return remaining


def find_leftover_containers(prefix: str = "lab_") -> list[str]:
    res = subprocess.run(
        ["docker", "ps", "-a", "--filter", f"name={prefix}", "--format", "{{.Names}}"],
        check=False,
        capture_output=True,
        text=True,
    )
    return [line.strip() for line in res.stdout.splitlines() if line.strip()]


def find_leftover_cgroup_paths(cgroup_paths: list[Path]) -> list[str]:
    return [str(p) for p in cgroup_paths if p.exists()]
