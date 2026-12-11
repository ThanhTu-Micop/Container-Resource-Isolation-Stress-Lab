from __future__ import annotations

import os
import platform
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def read_proc_meminfo(proc_root: Path = Path("/proc")) -> dict[str, int]:
    """Read MemTotal and MemAvailable (in bytes) from /proc/meminfo."""
    info: dict[str, int] = {}
    meminfo = proc_root / "meminfo"
    if not meminfo.exists():
        return info
    for line in meminfo.read_text(encoding="utf-8").splitlines():
        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        tokens = val.strip().split()
        if tokens and tokens[0].isdigit():
            info[key.strip()] = int(tokens[0]) * 1024
    return info


def read_proc_loadavg(proc_root: Path = Path("/proc")) -> dict[str, float]:
    loadavg = proc_root / "loadavg"
    if not loadavg.exists():
        return {}
    parts = loadavg.read_text(encoding="utf-8").strip().split()
    if len(parts) < 3:
        return {}
    return {"load_1m": float(parts[0]), "load_5m": float(parts[1]), "load_15m": float(parts[2])}


def collect_host_metrics(
    experiment_id: str,
    scenario: str,
    config_hash: str,
    docker_version: str = "unknown",
    proc_root: Path = Path("/proc"),
) -> list[dict[str, Any]]:
    """Collect host-level metrics conforming to the unified experiment data schema."""
    ts = datetime.now(timezone.utc).isoformat()
    mem = read_proc_meminfo(proc_root)
    load = read_proc_loadavg(proc_root)
    host_cpu_count = os.cpu_count() or 1
    host_memory_bytes = mem.get("MemTotal", 0)
    kernel_version = platform.release()

    base = {
        "experiment_id": experiment_id,
        "scenario": scenario,
        "timestamp": ts,
        "container_id": "host",
        "container_role": "host",
        "config_hash": config_hash,
        "host_cpu_count": host_cpu_count,
        "host_memory_bytes": host_memory_bytes,
        "kernel_version": kernel_version,
        "docker_version": docker_version,
    }

    records: list[dict[str, Any]] = []
    if "MemAvailable" in mem and host_memory_bytes > 0:
        used_bytes = host_memory_bytes - mem["MemAvailable"]
        records.append({**base, "metric_name": "host_memory_used_bytes", "metric_value": used_bytes, "unit": "bytes"})
    if "load_1m" in load:
        records.append({**base, "metric_name": "host_load_1m", "metric_value": load["load_1m"], "unit": "load"})
    return records
