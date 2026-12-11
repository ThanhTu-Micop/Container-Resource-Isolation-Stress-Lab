from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt


def plot_latency_comparison(summaries: dict[str, dict[str, float]], output_path: Path) -> Path:
    """Generate a bar chart comparing p50/p95/p99 latency across experiments."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    exp_ids = list(summaries.keys())
    p50 = [summaries[k].get("p50_ms", 0.0) for k in exp_ids]
    p95 = [summaries[k].get("p95_ms", 0.0) for k in exp_ids]
    p99 = [summaries[k].get("p99_ms", 0.0) for k in exp_ids]

    x = range(len(exp_ids))
    width = 0.25

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar([i - width for i in x], p50, width, label="p50")
    ax.bar(x, p95, width, label="p95")
    ax.bar([i + width for i in x], p99, width, label="p99")
    ax.set_xticks(list(x))
    ax.set_xticklabels(exp_ids)
    ax.set_ylabel("Latency (ms)")
    ax.set_title("Protected Service Latency Across Scenarios")
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)
    return output_path
