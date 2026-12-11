# Topic 19: Container Resource-Isolation Stress Lab

A controlled measurement and stress-testing lab for Linux container resource isolation (Ubuntu 24.04, Docker Compose, cgroup v2, Python).

## Architecture
- **Container A (`protected_service`)**: FastAPI HTTP service (`/health`, `/work`) for latency and throughput measurement.
- **Container B (`normal_job`)**: Bounded background SHA-256 computation job.
- **Container C (`stressor`)**: Bounded CPU and/or memory stressor with hard timeout and lab safety caps.
- **Controller (`controller/`)**: `ExperimentController` (`setup`, `run`, `cleanup`) with configuration fingerprinting and timeout enforcement.
- **Monitoring (`monitoring/`)**: Host `/proc` collector and container cgroup v2 collector with dynamic `/proc/<PID>/cgroup` path resolution.
- **Analysis (`analysis/`)**: Latency percentiles (p50, p95, p99), throughput, and comparison plots.

## Quick Start
```bash
# 1. Verify environment (Ubuntu, Docker, cgroup v2)
bash scripts/check_env.sh

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Run unit tests
pytest -v

# 4. Run an experiment (e.g. EXP-01)
python -m controller.experiment --exp EXP-01
```
