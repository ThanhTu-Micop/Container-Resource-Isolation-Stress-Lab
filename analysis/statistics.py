from __future__ import annotations

from typing import Literal


def classify_failure(
    cpu_nr_throttled: int,
    mem_oom_kill: int,
    pids_current: int,
    pids_max: int | None,
    slo_violated: bool,
) -> Literal["none", "oom_kill", "pid_exhaustion", "cpu_throttling", "cpu_contention"]:
    """Classify failure using multiple OS-level evidence signals."""
    if mem_oom_kill > 0:
        return "oom_kill"
    if pids_max is not None and pids_max > 0 and pids_current >= pids_max:
        return "pid_exhaustion"
    if cpu_nr_throttled > 0:
        return "cpu_throttling"
    if slo_violated:
        return "cpu_contention"
    return "none"
