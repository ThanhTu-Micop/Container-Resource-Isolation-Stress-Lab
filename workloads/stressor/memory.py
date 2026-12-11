import os
import signal
import sys
import time

MAX_DURATION_SEC = 120.0
MAX_MEMORY_MB = 1536


def run_memory_stress(target_mb: int, duration: float) -> None:
    """Allocate and touch bounded memory pages until deadline."""
    bounded_mb = max(16, min(target_mb, MAX_MEMORY_MB))
    bounded_duration = max(1.0, min(duration, MAX_DURATION_SEC))
    deadline = time.monotonic() + bounded_duration

    chunks: list[bytearray] = []
    chunk_size = 1024 * 1024  # 1 MiB

    try:
        for _ in range(bounded_mb):
            if time.monotonic() >= deadline:
                break
            buf = bytearray(chunk_size)
            # Touch every 4 KiB page so RSS is actually committed
            for offset in range(0, chunk_size, 4096):
                buf[offset] = 1
            chunks.append(buf)
            time.sleep(0.01)

        while time.monotonic() < deadline:
            time.sleep(0.25)
    finally:
        chunks.clear()


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    target_mb = int(os.getenv("STRESS_MEMORY_MB", "256"))
    duration = float(os.getenv("STRESS_DURATION_SEC", "30"))
    run_memory_stress(target_mb, duration)
