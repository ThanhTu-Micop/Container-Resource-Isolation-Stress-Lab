from __future__ import annotations

import os
import platform
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def parse_key_value_file(path: Path) -> dict[str, int]:
    """Parse cgroup v2 key-value files like cpu.stat, memory.events, memory.stat."""
    result: dict[str, int] = {}
    if not path.exists():
        return result
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.strip().split()
        if len(parts) == 2 and parts[1].isdigit():
            result[parts[0]] = int(parts[1])
    return result


def collect_container_metrics(
    experiment_id: str,
    scenario: str,
    container_id: str,
    container_role: str,
    cgroup_path: Path,
    config_hash: str,
    host_memory_bytes: int = 0,
    docker_version: str = "unknown",
) -> list[dict[str, Any]]:
    """Collect cgroup v2 metrics for a single container."""
    ts = datetime.now(timezone.utc).isoformat()
    base = {
        "experiment_id": experiment_id,
        "scenario": scenario,
        "timestamp": ts,
        "container_id": container_id,
        "container_role": container_role,
        "config_hash": config_hash,
        "host_cpu_count": os.cpu_count() or 1,
        "host_memory_bytes": host_memory_bytes,
        "kernel_version": platform.release(),
        "docker_version": docker_version,
    }

    records: list[dict[str, Any]] = []
    cpu_stat = parse_key_value_file(cgroup_path / "cpu.stat")
    for key in ("usage_usec", "nr_throttled", "throttled_usec"):
        if key in cpu_stat:
            records.append({**base, "metric_name": f"cpu.{key}", "metric_value": cpu_stat[key], "unit": "count" if key == "nr_throttled" else "usec"})

    mem_current = cgroup_path / "memory.current"
    if mem_current.exists():
        val = int(mem_current.read_text(encoding="utf-8").strip())
        records.append({**base, "metric_name": "memory.current", "metric_value": val, "unit": "bytes"})

    mem_events = parse_key_value_file(cgroup_path / "memory.events")
    for key in ("high", "max", "oom", "oom_kill"):
        if key in mem_events:
            records.append({**base, "metric_name": f"memory.events.{key}", "metric_value": mem_events[key], "unit": "count"})

    pids_current = cgroup_path / "pids.current"
    if pids_current.exists():
        val = int(pids_current.read_text(encoding="utf-8").strip())
        records.append({**base, "metric_name": "pids.current", "metric_value": val, "unit": "count"})

    return records
