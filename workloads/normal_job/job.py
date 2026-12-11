import hashlib
import os
import signal
import sys
import time

RUNNING = True


def _handle_signal(signum, frame):
    global RUNNING
    RUNNING = False


def run_job() -> None:
    """Run bounded periodic SHA-256 background work."""
    interval = float(os.getenv("JOB_INTERVAL_SEC", "0.5"))
    duration = float(os.getenv("JOB_DURATION_SEC", "35"))
    deadline = time.monotonic() + min(duration, 120.0)

    iteration = 0
    while RUNNING and time.monotonic() < deadline:
        data = f"normal-job-{iteration}".encode("utf-8")
        for _ in range(2000):
            data = hashlib.sha256(data).digest()
        iteration += 1
        time.sleep(interval)

    print(f"normal_job finished after {iteration} iterations", flush=True)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, _handle_signal)
    signal.signal(signal.SIGINT, _handle_signal)
    run_job()
    sys.exit(0)
