import multiprocessing
import os
import signal
import sys
import time

MAX_DURATION_SEC = 120.0
MAX_WORKERS = 8


def _cpu_worker(deadline: float) -> None:
    x = 1.0001
    while time.monotonic() < deadline:
        x = (x * 1.000001) % 1000.0


def run_cpu_stress(workers: int, duration: float) -> None:
    """Spawn bounded CPU stressor processes with a hard deadline."""
    bounded_workers = max(1, min(workers, MAX_WORKERS))
    bounded_duration = max(1.0, min(duration, MAX_DURATION_SEC))
    deadline = time.monotonic() + bounded_duration

    procs = [
        multiprocessing.Process(target=_cpu_worker, args=(deadline,))
        for _ in range(bounded_workers)
    ]
    for p in procs:
        p.start()

    for p in procs:
        remaining = max(0.1, deadline - time.monotonic() + 1.0)
        p.join(timeout=remaining)
        if p.is_alive():
            p.terminate()
            p.join(timeout=2.0)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    workers = int(os.getenv("STRESS_WORKERS", "2"))
    duration = float(os.getenv("STRESS_DURATION_SEC", "30"))
    run_cpu_stress(workers, duration)
