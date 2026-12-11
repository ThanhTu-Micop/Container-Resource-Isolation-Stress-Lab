import hashlib
import time
from fastapi import FastAPI

app = FastAPI(title="Protected Service", version="1.0.0")


@app.get("/health")
def health() -> dict:
    """Health check endpoint for INV-02 verification."""
    return {"status": "ok", "timestamp": time.time()}


@app.get("/work")
def work(iterations: int = 5000) -> dict:
    """Bounded CPU work endpoint to measure latency and throughput under contention."""
    bounded_iters = max(100, min(iterations, 50000))
    start = time.perf_counter()
    digest = b"protected-service-seed"
    for _ in range(bounded_iters):
        digest = hashlib.sha256(digest).digest()
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return {
        "status": "ok",
        "iterations": bounded_iters,
        "elapsed_ms": round(elapsed_ms, 3),
        "digest_prefix": digest[:4].hex(),
    }
