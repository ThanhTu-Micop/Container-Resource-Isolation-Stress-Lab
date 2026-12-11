# Service Level Objectives (SLO) — Version 1.0 (Draft)

> **Note:** Per Section 8.1 of the project plan, final SLO thresholds must be derived from at least 3 baseline runs (`EXP-01`) on the target Ubuntu 24.04 VM.

## Calibration Procedure
1. Run `EXP-01` at fixed `request_rate_rps: 20` for 30s (minimum 3 runs).
2. Record `p50`, `p95`, `p99`, and `error_rate` from `results/raw/EXP-01_latency.csv`.
3. Update the thresholds below with the observed baseline + margin before running `EXP-02`..`EXP-05`.

## Target Metrics
- **Availability / Error Rate:** `error_rate == 0.0` during baseline
- **Latency p95:** *TBD from EXP-01 baseline calibration*
- **Latency p99:** *TBD from EXP-01 baseline calibration*
