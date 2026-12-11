#!/usr/bin/env bash
set -euo pipefail

# Official execution order: EXP-01 -> EXP-02 -> EXP-05 -> EXP-03 -> EXP-04
for exp in EXP-01 EXP-02 EXP-05 EXP-03 EXP-04; do
  echo "=== Running $exp ==="
  python3 -m controller.experiment --exp "$exp"
done
