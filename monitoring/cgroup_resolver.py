from __future__ import annotations

import subprocess
from pathlib import Path

CGROUP_V2_ROOT = Path("/sys/fs/cgroup")


def get_container_pid(container_id: str) -> int:
    """Resolve host PID of a running container via docker inspect."""
    res = subprocess.run(
        ["docker", "inspect", "-f", "{{.State.Pid}}", container_id],
        capture_output=True,
        text=True,
        check=True,
    )
    pid = int(res.stdout.strip())
    if pid <= 0:
        raise ValueError(f"Container {container_id} is not running (PID={pid})")
    return pid


def parse_proc_cgroup(cgroup_content: str) -> str:
    """Extract unified cgroup v2 relative path from /proc/<PID>/cgroup content."""
    for line in cgroup_content.splitlines():
        parts = line.strip().split(":", 2)
        if len(parts) == 3 and parts[0] == "0":
            return parts[2]
    raise ValueError("No unified cgroup v2 entry (0::...) found")


def resolve_cgroup_path(
    container_id: str,
    proc_root: Path = Path("/proc"),
    cgroup_root: Path = CGROUP_V2_ROOT,
) -> Path:
    """Resolve the cgroup v2 directory for a container without hardcoding paths."""
    pid = get_container_pid(container_id)
    cgroup_file = proc_root / str(pid) / "cgroup"
    rel_path = parse_proc_cgroup(cgroup_file.read_text(encoding="utf-8")).lstrip("/")
    resolved = cgroup_root / rel_path
    if not resolved.exists():
        raise FileNotFoundError(f"Resolved cgroup path does not exist: {resolved}")
    return resolved
