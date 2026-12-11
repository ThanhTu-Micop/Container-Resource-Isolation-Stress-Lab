from __future__ import annotations

from pathlib import Path
import pandas as pd


def summarize_latency(csv_path: Path) -> dict[str, float]:
    """Compute p50, p95, p99, error_rate, and throughput from an experiment latency CSV."""
    df = pd.read_csv(csv_path)
    if df.empty:
        return {"count": 0, "p50_ms": 0.0, "p95_ms": 0.0, "p99_ms": 0.0, "error_rate": 0.0}

    ok = df[df["status_code"] == 200]["latency_ms"]
    error_rate = float((df["status_code"] != 200).mean())
    if ok.empty:
        return {"count": len(df), "p50_ms": 0.0, "p95_ms": 0.0, "p99_ms": 0.0, "error_rate": error_rate}

    return {
        "count": int(len(df)),
        "p50_ms": round(float(ok.quantile(0.50)), 3),
        "p95_ms": round(float(ok.quantile(0.95)), 3),
        "p99_ms": round(float(ok.quantile(0.99)), 3),
        "error_rate": round(error_rate, 4),
    }
