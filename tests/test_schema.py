from pathlib import Path
from monitoring.cgroup_resolver import parse_proc_cgroup
from monitoring.container_collector import collect_container_metrics
from monitoring.host_collector import collect_host_metrics

REQUIRED_FIELDS = {
    "experiment_id",
    "scenario",
    "timestamp",
    "container_id",
    "container_role",
    "metric_name",
    "metric_value",
    "unit",
    "config_hash",
    "host_cpu_count",
    "host_memory_bytes",
    "kernel_version",
    "docker_version",
}


def test_parse_proc_cgroup_unified():
    content = "0::/system.slice/docker-abc123.scope\n"
    assert parse_proc_cgroup(content) == "/system.slice/docker-abc123.scope"


def test_container_and_host_schema(tmp_path: Path):
    (tmp_path / "cpu.stat").write_text("usage_usec 12345\nnr_throttled 2\nthrottled_usec 500\n", encoding="utf-8")
    (tmp_path / "memory.current").write_text("1048576\n", encoding="utf-8")
    (tmp_path / "memory.events").write_text("oom_kill 0\n", encoding="utf-8")
    (tmp_path / "pids.current").write_text("4\n", encoding="utf-8")

    records = collect_container_metrics(
        experiment_id="EXP-01",
        scenario="baseline",
        container_id="cid123",
        container_role="protected_service",
        cgroup_path=tmp_path,
        config_hash="abc",
    )
    assert len(records) >= 5
    for rec in records:
        assert REQUIRED_FIELDS.issubset(rec.keys())

    proc_dir = tmp_path / "proc"
    proc_dir.mkdir()
    (proc_dir / "meminfo").write_text("MemTotal: 4096000 kB\nMemAvailable: 2048000 kB\n", encoding="utf-8")
    (proc_dir / "loadavg").write_text("0.50 0.40 0.30 1/100 1234\n", encoding="utf-8")

    host_records = collect_host_metrics("EXP-01", "baseline", "abc", proc_root=proc_dir)
    assert len(host_records) == 2
    for rec in host_records:
        assert REQUIRED_FIELDS.issubset(rec.keys())
