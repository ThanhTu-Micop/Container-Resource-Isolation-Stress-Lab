from pathlib import Path
from controller.cleanup import find_leftover_cgroup_paths


def test_leftover_cgroup_paths_detection(tmp_path: Path):
    existing = tmp_path / "cgroup_a"
    existing.mkdir()
    missing = tmp_path / "cgroup_b"

    leftovers = find_leftover_cgroup_paths([existing, missing])
    assert leftovers == [str(existing)]
