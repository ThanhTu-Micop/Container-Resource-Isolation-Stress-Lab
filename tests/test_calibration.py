from pathlib import Path
from analysis.latency import summarize_latency
from analysis.statistics import classify_failure


def test_summarize_latency(tmp_path: Path):
    csv_path = tmp_path / "lat.csv"
    csv_path.write_text(
        "timestamp,experiment_id,status_code,latency_ms,error\n"
        "2026-01-01T00:00:00Z,EXP-01,200,10.0,\n"
        "2026-01-01T00:00:01Z,EXP-01,200,20.0,\n"
        "2026-01-01T00:00:02Z,EXP-01,200,30.0,\n",
        encoding="utf-8",
    )
    summary = summarize_latency(csv_path)
    assert summary["count"] == 3
    assert summary["p50_ms"] == 20.0
    assert summary["error_rate"] == 0.0


def test_classify_failure():
    assert classify_failure(0, 1, 5, 64, True) == "oom_kill"
    assert classify_failure(0, 0, 64, 64, True) == "pid_exhaustion"
    assert classify_failure(5, 0, 5, 64, True) == "cpu_throttling"
    assert classify_failure(0, 0, 5, 64, True) == "cpu_contention"
    assert classify_failure(0, 0, 5, 64, False) == "none"
